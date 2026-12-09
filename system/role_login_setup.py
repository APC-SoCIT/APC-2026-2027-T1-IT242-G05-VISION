import sys
import frappe

ROLES = ("System Admin", "CBO", "CFO", "COO", "CTO")

# Create user roles
def create_user_roles():
  for role in ROLES:
    if not frappe.db.exists("Role", role):
      frappe.get_doc(
        {
          "doctype": "Role",
          "role_name": role,
          "desk_access": 1,
        }
      ).insert()

# Allow users to login through their username
def allow_username_login():
  frappe.db.set_single_value("System Settings", "allow_login_using_user_name", 1)
  frappe.clear_cache()

def main(site):
  frappe.init(site=site)
  frappe.connect()
  try:
    create_user_roles()
    allow_username_login()
    frappe.db.commit()
  finally:
    frappe.destroy()


if __name__ == "__main__":
  main(sys.argv[1])