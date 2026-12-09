import frappe

DELETE_ORDER = {
	"Stage Log": 0,
	"Expense": 1,
	"Client Payment": 2,
	"Invoice": 3,
	"Deployment": 4,
	"Project": 5,
	"Service Contract": 6,
	"Deal": 7,
	"Client Engagement Log": 8,
	"Client": 9,
	"Product": 10,
	"User": 11,
}


def delete_created(created):
	"""Delete records created by a test in dependency order, including generated links."""
	targets = list(dict.fromkeys(created))
	_add_generated_links(targets)
	for doctype, name in sorted(set(targets), key=lambda row: (DELETE_ORDER.get(row[0], 99), row[1])):
		_delete(doctype, name)


def _add_generated_links(targets):
	deals = [name for doctype, name in targets if doctype == "Deal"]
	if deals:
		for name in frappe.get_all("Stage Log", filters={"deal": ["in", deals]}, pluck="name"):
			targets.append(("Stage Log", name))

	contracts = [name for doctype, name in targets if doctype == "Service Contract"]
	if contracts:
		for name in frappe.get_all("Project", filters={"contract": ["in", contracts]}, pluck="name"):
			targets.append(("Project", name))

	projects = [name for doctype, name in targets if doctype == "Project"]
	if projects:
		for name in frappe.get_all("Deployment", filters={"project": ["in", projects]}, pluck="name"):
			targets.append(("Deployment", name))

	clients = [name for doctype, name in targets if doctype == "Client"]
	if clients:
		for name in frappe.get_all(
			"Client Engagement Log", filters={"client": ["in", clients]}, pluck="name"
		):
			targets.append(("Client Engagement Log", name))


def _delete(doctype, name):
	if not frappe.db.exists(doctype, name):
		return
	try:
		frappe.delete_doc(doctype, name, force=True, ignore_permissions=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), f"Test cleanup failed: {doctype} {name}")
