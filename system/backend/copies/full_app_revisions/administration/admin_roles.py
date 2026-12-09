#consolidate to administration.py
import os
import re

import frappe

ALLOWED_ROLES = ("System Admin", "COO", "CFO", "CTO", "CBO")

SYSTEM_ADMIN_ROLE = "System Admin"
PROTECTED_USERS = ("Administrator", "Guest")

@frappe.whitelist()
def get_user(account_name):
	"""Return the account name and managed role for one user."""
	_require_system_admin()

	try:
		return _load_user(account_name)
	except frappe.DoesNotExistError:
		raise
	except Exception:
		frappe.log_error(message=frappe.get_traceback(), title="Administration: get user")
		frappe.throw("Unable to load user. Please try again.")