// Copyright (c) 2024, Your Company and contributors
// For license information, please see license.txt

frappe.ui.form.on("Biometric Device", {
    refresh(frm) {
        // Test Connection button
        frm.add_custom_button(__("Test Connection"), function() {
            frappe.call({
                method: "test_connection",
                doc: frm.doc,
                freeze: true,
                freeze_message: __("Testing connection..."),
                callback: function(r) {
                    frm.reload_doc();
                }
            });
        });

        // Sync Now button
        frm.add_custom_button(__("Sync Now"), function() {
            frappe.call({
                method: "sync_now",
                doc: frm.doc,
                freeze: true,
                freeze_message: __("Syncing attendance..."),
                callback: function(r) {
                    frm.reload_doc();
                }
            });
        }, __("Actions"));

        // Get Device Users button
        frm.add_custom_button(__("View Device Users"), function() {
            frappe.call({
                method: "biometric_integration.biometric.doctype.biometric_device.biometric_device.get_device_users",
                args: { device_name: frm.doc.name },
                freeze: true,
                freeze_message: __("Fetching users from device..."),
                callback: function(r) {
                    if (r.message && r.message.length) {
                        show_device_users_dialog(r.message);
                    } else {
                        frappe.msgprint(__("No users found on device"));
                    }
                }
            });
        }, __("Actions"));

        // Clear Device Attendance
        frm.add_custom_button(__("Clear Device Attendance"), function() {
            frappe.confirm(
                __("Are you sure you want to clear all attendance records from the device? This cannot be undone."),
                function() {
                    frappe.call({
                        method: "biometric_integration.biometric.doctype.biometric_device.biometric_device.clear_device_attendance",
                        args: { device_name: frm.doc.name },
                        freeze: true,
                        freeze_message: __("Clearing attendance..."),
                        callback: function(r) {
                            frm.reload_doc();
                        }
                    });
                }
            );
        }, __("Actions"));

        // Show sync logs link
        if (!frm.is_new()) {
            frm.add_custom_button(__("View Sync Logs"), function() {
                frappe.set_route("List", "Biometric Sync Log", {
                    device: frm.doc.name
                });
            }, __("View"));
        }
    },

    test_connection(frm) {
        frappe.call({
            method: "test_connection",
            doc: frm.doc,
            freeze: true,
            freeze_message: __("Testing connection..."),
            callback: function(r) {
                frm.reload_doc();
            }
        });
    },

    sync_now(frm) {
        frappe.call({
            method: "sync_now",
            doc: frm.doc,
            freeze: true,
            freeze_message: __("Syncing attendance..."),
            callback: function(r) {
                frm.reload_doc();
            }
        });
    }
});

function show_device_users_dialog(users) {
    let html = `
        <div class="mb-3">
            <input type="text" class="form-control" id="user-search" placeholder="${__("Search users...")}">
        </div>
        <table class="table table-bordered table-sm">
            <thead>
                <tr>
                    <th>${__("User ID")}</th>
                    <th>${__("Name")}</th>
                    <th>${__("Card")}</th>
                    <th>${__("Mapped Employee")}</th>
                </tr>
            </thead>
            <tbody id="users-table-body">
    `;

    users.forEach(user => {
        html += `
            <tr class="user-row" data-search="${(user.user_id + ' ' + (user.name || '')).toLowerCase()}">
                <td><strong>${user.user_id}</strong></td>
                <td>${user.name || "-"}</td>
                <td>${user.card || "-"}</td>
                <td>
                    <button class="btn btn-xs btn-default map-employee-btn" data-user-id="${user.user_id}">
                        ${__("Map Employee")}
                    </button>
                </td>
            </tr>
        `;
    });

    html += "</tbody></table>";

    let dialog = new frappe.ui.Dialog({
        title: __("Device Users ({0})", [users.length]),
        size: "large"
    });

    dialog.$body.html(html);

    // Search functionality
    dialog.$body.find("#user-search").on("keyup", function() {
        let search = $(this).val().toLowerCase();
        dialog.$body.find(".user-row").each(function() {
            let row = $(this);
            if (row.data("search").includes(search)) {
                row.show();
            } else {
                row.hide();
            }
        });
    });

    // Map employee button
    dialog.$body.find(".map-employee-btn").on("click", function() {
        let user_id = $(this).data("user-id");
        show_map_employee_dialog(user_id);
    });

    dialog.show();
}

function show_map_employee_dialog(user_id) {
    let d = new frappe.ui.Dialog({
        title: __("Map Employee to Device User {0}", [user_id]),
        fields: [
            {
                fieldname: "employee",
                fieldtype: "Link",
                label: __("Employee"),
                options: "Employee",
                reqd: 1,
                filters: {
                    status: "Active"
                }
            }
        ],
        primary_action_label: __("Map"),
        primary_action: function(values) {
            frappe.call({
                method: "biometric_integration.biometric.api.map_employee_to_device",
                args: {
                    employee: values.employee,
                    device_user_id: user_id
                },
                callback: function(r) {
                    if (r.message && r.message.success) {
                        frappe.show_alert({
                            message: __("Employee mapped successfully"),
                            indicator: "green"
                        });
                        d.hide();
                    }
                }
            });
        }
    });

    d.show();
}
