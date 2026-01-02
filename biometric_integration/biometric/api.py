# Copyright (c) 2024, Your Company and contributors
# For license information, please see license.txt

"""
Biometric Integration API

This module provides REST API endpoints for biometric device integration.
These can be called from external systems or scripts.
"""

import frappe
from frappe import _
from frappe.utils import now_datetime


@frappe.whitelist(allow_guest=False)
def push_attendance(
    device_user_id: str,
    timestamp: str,
    device_id: str = None,
    log_type: str = None,
    employee_fieldname: str = "attendance_device_id"
):
    """
    Push a single attendance record from an external system.

    Args:
        device_user_id: The user ID on the biometric device
        timestamp: Punch time in format 'YYYY-MM-DD HH:MM:SS'
        device_id: Optional device identifier
        log_type: Optional punch type ('IN' or 'OUT')
        employee_fieldname: Employee field to match device_user_id against

    Returns:
        dict: Created Employee Checkin document details

    Example:
        POST /api/method/biometric_integration.biometric.api.push_attendance
        {
            "device_user_id": "123",
            "timestamp": "2024-01-15 09:00:00",
            "device_id": "ZK_Main_Entrance",
            "log_type": "IN"
        }
    """
    from hrms.hr.doctype.employee_checkin.employee_checkin import add_log_based_on_employee_field

    doc = add_log_based_on_employee_field(
        employee_field_value=device_user_id,
        timestamp=timestamp,
        device_id=device_id,
        log_type=log_type,
        employee_fieldname=employee_fieldname
    )

    return {
        "success": True,
        "name": doc.name,
        "employee": doc.employee,
        "time": str(doc.time)
    }


@frappe.whitelist(allow_guest=False)
def bulk_push_attendance(records: list):
    """
    Push multiple attendance records at once.

    Args:
        records: List of dicts with keys: device_user_id, timestamp, device_id, log_type

    Returns:
        dict: Summary of created/failed records

    Example:
        POST /api/method/biometric_integration.biometric.api.bulk_push_attendance
        {
            "records": [
                {"device_user_id": "123", "timestamp": "2024-01-15 09:00:00", "log_type": "IN"},
                {"device_user_id": "123", "timestamp": "2024-01-15 18:00:00", "log_type": "OUT"}
            ]
        }
    """
    if isinstance(records, str):
        records = frappe.parse_json(records)

    results = {
        "success": [],
        "failed": [],
        "total": len(records)
    }

    for record in records:
        try:
            result = push_attendance(
                device_user_id=record.get("device_user_id"),
                timestamp=record.get("timestamp"),
                device_id=record.get("device_id"),
                log_type=record.get("log_type"),
                employee_fieldname=record.get("employee_fieldname", "attendance_device_id")
            )
            results["success"].append(result)
        except Exception as e:
            results["failed"].append({
                "record": record,
                "error": str(e)
            })

    frappe.db.commit()
    return results


@frappe.whitelist(allow_guest=False)
def get_unmapped_device_users(device_name: str):
    """
    Get device users that don't have a matching employee.

    Args:
        device_name: Name of the Biometric Device

    Returns:
        list: Device users without employee mapping
    """
    from biometric_integration.biometric.doctype.biometric_device.biometric_device import get_device_users

    device_users = get_device_users(device_name)
    device = frappe.get_doc("Biometric Device", device_name)
    field_name = device.employee_field or "attendance_device_id"

    employees = frappe.get_all(
        "Employee",
        filters={field_name: ["is", "set"]},
        fields=["name", field_name]
    )
    mapped_ids = {str(e.get(field_name)) for e in employees}

    unmapped = [
        u for u in device_users
        if str(u.get("user_id")) not in mapped_ids
    ]

    return unmapped


@frappe.whitelist(allow_guest=False)
def get_sync_status():
    """
    Get sync status for all enabled devices.

    Returns:
        list: Status of each device with last sync time and counts
    """
    devices = frappe.get_all(
        "Biometric Device",
        filters={"enabled": 1},
        fields=["name", "device_name", "ip_address", "last_sync", "connection_status"]
    )

    for device in devices:
        today_count = frappe.db.count(
            "Employee Checkin",
            filters={
                "device_id": device.device_name,
                "creation": [">=", frappe.utils.today()]
            }
        )
        device["today_checkins"] = today_count

    return devices


@frappe.whitelist(allow_guest=False)
def map_employee_to_device(employee: str, device_user_id: str, fieldname: str = "attendance_device_id"):
    """
    Map an employee to a device user ID.

    Args:
        employee: Employee name/ID
        device_user_id: User ID on the biometric device
        fieldname: Field to store the mapping (default: attendance_device_id)

    Returns:
        dict: Updated employee details
    """
    frappe.db.set_value("Employee", employee, fieldname, device_user_id)
    frappe.db.commit()

    return {
        "success": True,
        "employee": employee,
        "device_user_id": device_user_id
    }


@frappe.whitelist(allow_guest=False)
def trigger_sync(device_name: str = None, days: int = 7):
    """
    Manually trigger attendance sync.

    Args:
        device_name: Specific device to sync (or all if None)
        days: Number of days to sync (default: 7)

    Returns:
        dict: Sync results
    """
    if device_name:
        device = frappe.get_doc("Biometric Device", device_name)
        return device.download_attendance(days=days)
    else:
        from biometric_integration.biometric.doctype.biometric_device.biometric_device import sync_all_devices
        return sync_all_devices()
