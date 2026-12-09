# Keep for now. Use as the primary admin file for Finals

import re

import frappe
from frappe.sessions import clear_sessions

ALLOWED_ROLES = ("System Admin", "COO", "CFO", "CTO", "CBO")

SYSTEM_ADMIN_ROLE = "System Admin"
PROTECTED_USERS = ("Administrator", "Guest")

# Support functions
def _require_system_admin(): # Determine if a user is a system administrator or not
	if frappe.session.user == "Administrator":
		return
	if SYSTEM_ADMIN_ROLE in frappe.get_roles(frappe.session.user):
		return
	if SYSTEM_ADMIN_ROLE not in frappe.get_roles(frappe.session.user):
		frappe.throw("Not permitted", frappe.PermissionError)

def _load_users():
	roles_by_user = defaultdict(list)
	for row in frappe.get_all(
		"Has Role",
		filters={"parenttype": "User"},
		fields=["parent", "role"],
		order_by="idx asc",
	):
		roles_by_user[row.parent].append(row.role)

	managed = {
		name: [r for r in roles if r in ALLOWED_ROLES] for name, roles in roles_by_user.items()
	}
	users = frappe.get_all(
		"User",
		filters={"name": ("in", [name for name, roles in managed.items() if roles])},
		fields=["name", "username", "enabled"],
	)

	active_admins = cache(_active_system_admin_count)
	items = [
		{
			"account_name": user.username or user.name,
			"role": managed[user.name][0],
			"roles": managed[user.name],
			"has_extra_roles": len(roles_by_user[user.name]) > len(managed[user.name]),
			"enabled": bool(user.enabled),
			"is_self": _user_is_current(user.name, user.username),
			"is_last_active_system_admin": bool(
				user.enabled and SYSTEM_ADMIN_ROLE in managed[user.name] and active_admins() <= 1
			),
		}
		for user in users
		if not _is_protected(user)
	]
	return sorted(items, key=lambda item: item["account_name"].lower())

# REST API functions
@frappe.whitelist()
def get_managed_roles(): # Return the roles an administrator may assign on the users page
	_require_system_admin()
	return list(ALLOWED_ROLES)

@frappe.whitelist()
def list_users(): #Return every non-protected user with at least one managed role
	_require_system_admin()

	try:
		return _load_users()
	except Exception:
		frappe.log_error(message=frappe.get_traceback(), title="Administration: list users")
		frappe.throw("Unable to load users. Please try again.")

@frappe.whitelist()
def get_user(account_name):-# Return the account name and managed role for one user
	_require_system_admin()

	try:
		return _load_user(account_name)
	except frappe.DoesNotExistError:
		raise
	except Exception:
		frappe.log_error(message=frappe.get_traceback(), title="Administration: get user")
		frappe.throw("Unable to load user. Please try again.")