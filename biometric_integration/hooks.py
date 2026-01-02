app_name = "biometric_integration"
app_title = "Biometric Integration"
app_publisher = "Your Company"
app_description = "ZKTeco Biometric Device Integration for Frappe HRMS"
app_email = "your@email.com"
app_license = "MIT"
required_apps = ["frappe/hrms"]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/biometric_integration/css/biometric_integration.css"
# app_include_js = "/assets/biometric_integration/js/biometric_integration.js"

# include js, css files in header of web template
# web_include_css = "/assets/biometric_integration/css/biometric_integration.css"
# web_include_js = "/assets/biometric_integration/js/biometric_integration.js"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "biometric_integration.utils.jinja_methods",
# 	"filters": "biometric_integration.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "biometric_integration.install.before_install"
# after_install = "biometric_integration.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "biometric_integration.uninstall.before_uninstall"
# after_uninstall = "biometric_integration.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "biometric_integration.utils.before_app_install"
# after_app_install = "biometric_integration.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "biometric_integration.utils.before_app_uninstall"
# after_app_uninstall = "biometric_integration.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "biometric_integration.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

scheduler_events = {
	"hourly_long": [
		"biometric_integration.biometric.doctype.biometric_device.biometric_device.sync_all_devices",
	],
}

# Testing
# -------

# before_tests = "biometric_integration.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "biometric_integration.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "biometric_integration.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["biometric_integration.utils.before_request"]
# after_request = ["biometric_integration.utils.after_request"]

# Job Events
# ----------
# before_job = ["biometric_integration.utils.before_job"]
# after_job = ["biometric_integration.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"biometric_integration.auth.validate"
# ]
