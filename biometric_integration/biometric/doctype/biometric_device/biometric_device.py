# Copyright (c) 2024, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import now_datetime, get_datetime
from datetime import timedelta
import logging

_logger = logging.getLogger(__name__)

try:
    from zk import ZK
    ZK_AVAILABLE = True
except ImportError:
    ZK_AVAILABLE = False
    _logger.warning("pyzk library not installed. Install with: pip install pyzk")


class BiometricDevice(Document):
    def validate(self):
        if not ZK_AVAILABLE:
            frappe.msgprint(
                _("pyzk library is not installed. Install it with: pip install pyzk"),
                indicator="orange",
                alert=True
            )

    @frappe.whitelist()
    def test_connection(self):
        """Test connection to the biometric device"""
        if not ZK_AVAILABLE:
            frappe.throw(_("pyzk library is not installed. Install it with: pip install pyzk"))

        try:
            conn = self._connect()
            if conn:
                users = conn.get_users()
                user_count = len(users) if users else 0
                conn.disconnect()

                self.connection_status = f"Connected - {user_count} users on device"
                self.save()
                frappe.msgprint(
                    _("Connection successful! Found {0} users on device.").format(user_count),
                    indicator="green",
                    alert=True
                )
                return True
        except Exception as e:
            self.connection_status = f"Failed: {str(e)}"
            self.save()
            frappe.throw(_("Connection failed: {0}").format(str(e)))

        return False

    @frappe.whitelist()
    def sync_now(self):
        """Manually trigger attendance sync"""
        return self.download_attendance()

    def _connect(self):
        """Establish connection to ZKTeco device"""
        if not ZK_AVAILABLE:
            raise ImportError("pyzk library not installed")

        zk = ZK(
            self.ip_address,
            port=self.port or 4370,
            timeout=self.timeout or 30,
            password=int(self.password) if self.password else 0,
            force_udp=False,
            ommit_ping=True
        )

        conn = zk.connect()
        if conn:
            conn.enable_device()
            return conn
        return None

    def download_attendance(self, days=7):
        """Download attendance records from the device and create Employee Checkins"""
        if not ZK_AVAILABLE:
            frappe.throw(_("pyzk library is not installed. Install it with: pip install pyzk"))

        log_messages = []
        synced_count = 0
        skipped_count = 0
        error_count = 0

        try:
            conn = self._connect()
            if not conn:
                raise Exception("Could not connect to device")

            log_messages.append(f"Connected to {self.ip_address}:{self.port}")

            end_date = now_datetime()
            start_date = end_date - timedelta(days=days)

            try:
                attendance = conn.get_attendance()
            except Exception:
                attendance = conn.get_attendance()

            if not attendance:
                log_messages.append("No attendance records found on device")
                conn.disconnect()
                self._update_sync_status(log_messages, synced_count, skipped_count, error_count)
                return {"synced": 0, "skipped": 0, "errors": 0}

            log_messages.append(f"Found {len(attendance)} total records on device")

            filtered_attendance = [
                att for att in attendance
                if att.timestamp and start_date <= get_datetime(att.timestamp) <= end_date
            ]
            log_messages.append(f"Processing {len(filtered_attendance)} records from last {days} days")

            for record in filtered_attendance:
                try:
                    result = self._process_attendance_record(record)
                    if result == "created":
                        synced_count += 1
                    elif result == "skipped":
                        skipped_count += 1
                except Exception as e:
                    error_count += 1
                    log_messages.append(f"Error processing record: {str(e)}")

            conn.disconnect()

        except Exception as e:
            log_messages.append(f"Error: {str(e)}")
            error_count += 1

        self._update_sync_status(log_messages, synced_count, skipped_count, error_count)

        # Create sync log
        self._create_sync_log(synced_count, skipped_count, error_count, log_messages)

        frappe.msgprint(
            _("Sync completed: {0} created, {1} skipped, {2} errors").format(
                synced_count, skipped_count, error_count
            ),
            indicator="green" if error_count == 0 else "orange",
            alert=True
        )

        return {
            "synced": synced_count,
            "skipped": skipped_count,
            "errors": error_count
        }

    def _process_attendance_record(self, record):
        """Process a single attendance record from the device"""
        user_id = str(record.user_id)
        timestamp = record.timestamp
        punch_type = getattr(record, 'punch', 0)

        # ZKTeco punch: 0=IN, 1=OUT, 2=Break Out, 3=Break In, 4=OT In, 5=OT Out
        log_type = "OUT" if punch_type in (1, 2, 5) else "IN"

        employee = self._find_employee(user_id)
        if not employee:
            _logger.debug(f"No employee found for device user_id: {user_id}")
            return "skipped"

        if self._is_duplicate(employee, timestamp, log_type):
            return "skipped"

        try:
            checkin = frappe.new_doc("Employee Checkin")
            checkin.employee = employee
            checkin.time = timestamp
            checkin.device_id = self.device_name
            checkin.log_type = log_type
            checkin.insert(ignore_permissions=True)
            frappe.db.commit()
            return "created"
        except frappe.DuplicateEntryError:
            return "skipped"
        except Exception as e:
            _logger.error(f"Error creating checkin: {str(e)}")
            raise

    def _find_employee(self, device_user_id):
        """Find employee by the configured lookup field"""
        field_name = self.employee_field or "attendance_device_id"

        employee = frappe.db.get_value(
            "Employee",
            {field_name: device_user_id, "status": "Active"},
            "name"
        )
        return employee

    def _is_duplicate(self, employee, timestamp, log_type):
        """Check if this checkin already exists"""
        exists = frappe.db.exists(
            "Employee Checkin",
            {
                "employee": employee,
                "time": timestamp,
                "log_type": log_type
            }
        )
        return bool(exists)

    def _update_sync_status(self, log_messages, synced, skipped, errors):
        """Update the device with sync status"""
        summary = f"Synced: {synced}, Skipped: {skipped}, Errors: {errors}"
        log_messages.insert(0, summary)

        self.last_sync = now_datetime()
        self.sync_log = "\n".join(log_messages[-20:])
        self.save()
        frappe.db.commit()

    def _create_sync_log(self, synced, skipped, errors, log_messages):
        """Create a sync log entry"""
        status = "Success" if errors == 0 else ("Partial" if synced > 0 else "Failed")

        log = frappe.new_doc("Biometric Sync Log")
        log.device = self.name
        log.sync_time = now_datetime()
        log.status = status
        log.records_synced = synced
        log.records_skipped = skipped
        log.errors = errors
        log.log_details = "\n".join(log_messages)
        log.insert(ignore_permissions=True)
        frappe.db.commit()


@frappe.whitelist()
def sync_all_devices():
    """Sync attendance from all enabled devices - called by scheduler"""
    if not ZK_AVAILABLE:
        _logger.error("pyzk library not installed, skipping biometric sync")
        return

    devices = frappe.get_all(
        "Biometric Device",
        filters={"enabled": 1},
        pluck="name"
    )

    results = []
    for device_name in devices:
        try:
            device = frappe.get_doc("Biometric Device", device_name)
            result = device.download_attendance()
            results.append({
                "device": device_name,
                "result": result
            })
        except Exception as e:
            _logger.error(f"Error syncing device {device_name}: {str(e)}")
            results.append({
                "device": device_name,
                "error": str(e)
            })

    return results


@frappe.whitelist()
def get_device_users(device_name):
    """Get list of users from a biometric device"""
    if not ZK_AVAILABLE:
        frappe.throw(_("pyzk library is not installed"))

    device = frappe.get_doc("Biometric Device", device_name)
    conn = device._connect()

    if conn:
        users = conn.get_users()
        conn.disconnect()

        return [
            {
                "user_id": u.user_id,
                "name": u.name,
                "privilege": u.privilege,
                "card": getattr(u, 'card', ''),
            }
            for u in users
        ]

    return []


@frappe.whitelist()
def clear_device_attendance(device_name):
    """Clear attendance records from the device (use with caution!)"""
    if not ZK_AVAILABLE:
        frappe.throw(_("pyzk library is not installed"))

    device = frappe.get_doc("Biometric Device", device_name)
    conn = device._connect()

    if conn:
        conn.clear_attendance()
        conn.disconnect()
        frappe.msgprint(_("Attendance cleared from device"), indicator="green", alert=True)
        return True

    return False
