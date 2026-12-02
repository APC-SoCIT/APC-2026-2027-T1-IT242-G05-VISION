import frappe

PROJECTS = ("PRJ-00045", "PRJ-00046")
CONTRACTS = ("kla7gtti81", "m8ej2di1vi")
DEALS = ("kl9pq7e615", "m8d76f37s2")
CLIENTS = ("UC11 Client 2b9fd12b", "UC11 Client 08bac61a")

PROTECTED = {
	"Service Contract": {"g5ho345e7i", "g5ivt73jvu", "g5iv7ntk0a", "jjk2r9ilrr", "jk2r9ilrr"},
	"Client": {
		"Trench Inc.",
		"Tropicana Resort & Spa",
		"Sierra Fresh Water Distribution",
		"Bayview Hotel Group",
		"Golden Harvest Agri Corp",
		"Meridian Business Solutions",
	},
}

# Parent doctype -> (linked doctype, fieldname). Used to refuse deleting a target that
# still has links outside this cleanup set.
LINK_FIELDS = {
	"Project": (("Expense", "project"), ("Tool Project Link", "project")),
	"Service Contract": (("Invoice", "contract"), ("Project", "contract")),
	"Deal": (("Service Contract", "deal"), ("Stage Log", "deal")),
	"Client": (
		("Deal", "client"),
		("Service Contract", "client"),
		("Client Payment", "client"),
		("Invoice", "client"),
		("Client Engagement Log", "client"),
		("Project", "client"),
	),
}

HISTORY = {
	"Comment": ("reference_doctype", "reference_name"),
	"Version": ("ref_doctype", "docname"),
	"Communication": ("reference_doctype", "reference_name"),
	"Activity Log": ("reference_doctype", "reference_name"),
	"Document Follow": ("ref_doctype", "ref_docname"),
	"File": ("attached_to_doctype", "attached_to_name"),
}


def _truthy(value):
	return str(value).strip().lower() in ("1", "true", "yes", "y")


def _existing(doctype, names):
	return [name for name in names if frappe.db.exists(doctype, name)]


def _history_counts(doctype, name):
	return {
		history_doctype: frappe.db.count(history_doctype, {field[0]: doctype, field[1]: name})
		for history_doctype, field in HISTORY.items()
	}


def _child_counts(doctype, name):
	meta = frappe.get_meta(doctype)
	return {
		field.options: frappe.db.count(field.options, {"parent": name, "parenttype": doctype})
		for field in meta.get_table_fields()
	}


def _external_links(doctype, name, targets):
	links = []
	for linked_doctype, fieldname in LINK_FIELDS[doctype]:
		for row in frappe.get_all(linked_doctype, filters={fieldname: name}, fields=["name"]):
			if row.name in targets.get(linked_doctype, set()):
				continue
			links.append(f"{linked_doctype} {row.name}")
	return links


def _validate_relations():
	"""Return (targets, problems). Targets are the records that are safe to delete."""
	targets = {
		"Project": set(_existing("Project", PROJECTS)),
		"Service Contract": set(_existing("Service Contract", CONTRACTS)),
		"Deal": set(_existing("Deal", DEALS)),
		"Client": set(_existing("Client", CLIENTS)),
	}
	problems = []

	for doctype, names in (
		("Project", targets["Project"]),
		("Service Contract", targets["Service Contract"]),
		("Deal", targets["Deal"]),
		("Client", targets["Client"]),
	):
		for name in sorted(names & PROTECTED.get(doctype, set())):
			problems.append(f"refusing protected record {doctype} {name}")
			targets[doctype].discard(name)

	for name in sorted(targets["Project"]):
		values = frappe.db.get_value("Project", name, ["contract", "client"], as_dict=True)
		if values.contract not in targets["Service Contract"]:
			problems.append(f"Project {name} contract {values.contract} is not in the cleanup set")
			targets["Project"].discard(name)
		elif values.client not in targets["Client"]:
			problems.append(f"Project {name} client {values.client} is not in the cleanup set")
			targets["Project"].discard(name)

	for name in sorted(targets["Service Contract"]):
		values = frappe.db.get_value("Service Contract", name, ["client", "deal"], as_dict=True)
		if values.client not in targets["Client"]:
			problems.append(
				f"Service Contract {name} client {values.client} is not in the cleanup set"
			)
			targets["Service Contract"].discard(name)
		elif values.deal not in targets["Deal"]:
			problems.append(f"Service Contract {name} deal {values.deal} is not in the cleanup set")
			targets["Service Contract"].discard(name)

	for name in sorted(targets["Deal"]):
		client = frappe.db.get_value("Deal", name, "client")
		if client not in targets["Client"]:
			problems.append(f"Deal {name} client {client} is not in the cleanup set")
			targets["Deal"].discard(name)

	targets["Stage Log"] = set(
		frappe.get_all("Stage Log", filters={"deal": ["in", sorted(targets["Deal"])]}, pluck="name")
	)

	return targets, problems


def plan():
	targets, problems = _validate_relations()
	rows = []
	for doctype in ("Project", "Service Contract", "Deal", "Client"):
		for name in sorted(targets[doctype]):
			rows.append(
				{
					"doctype": doctype,
					"name": name,
					"children": _child_counts(doctype, name),
					"history": _history_counts(doctype, name),
					"external_links": _external_links(doctype, name, targets),
				}
			)
	stage_logs = sorted(targets["Stage Log"])
	return {
		"targets": targets,
		"problems": problems,
		"rows": rows,
		"stage_logs": stage_logs,
		"blocked": [row for row in rows if row["external_links"]],
	}


def _purge_history(doctype, name, include_files=False):
	for history_doctype, (reference_field, name_field) in HISTORY.items():
		if history_doctype == "File" and not include_files:
			continue
		frappe.db.delete(history_doctype, {reference_field: doctype, name_field: name})


def _purge_deletion_artifacts(doctype, name):
	frappe.db.delete(
		"Comment",
		{
			"reference_doctype": doctype,
			"comment_type": "Deleted",
			"subject": f"{doctype} {name}",
		},
	)
	frappe.db.delete("Deleted Document", {"deleted_doctype": doctype, "deleted_name": name})


def _delete_doc(doctype, name):
	_purge_history(doctype, name)
	frappe.delete_doc(doctype, name, force=True, ignore_permissions=True)
	_purge_history(doctype, name, include_files=True)
	_purge_deletion_artifacts(doctype, name)


def execute(dry_run=1, confirm=0):
	dry_run = _truthy(dry_run)
	confirm = _truthy(confirm)
	if not dry_run and not confirm:
		frappe.throw("Refusing to delete without confirm=1.")

	report = plan()
	targets = report["targets"]

	print("DRY RUN - nothing will be deleted" if dry_run else "DELETE MODE")
	print("Protected demo records are never touched.")
	print("")

	for problem in report["problems"]:
		print(f"WARNING: {problem}")
	if report["problems"]:
		print("")

	for row in report["rows"]:
		children = ", ".join(
			f"{doctype}={count}" for doctype, count in row["children"].items() if count
		)
		history = ", ".join(
			f"{doctype}={count}" for doctype, count in row["history"].items() if count
		)
		print(f"{row['doctype']}: {row['name']}")
		if children:
			print(f"  child rows: {children}")
		if history:
			print(f"  history: {history}")
		if row["external_links"]:
			print(f"  BLOCKED by links: {', '.join(row['external_links'])}")

	if report["stage_logs"]:
		print(f"Stage Log: {', '.join(report['stage_logs'])}")
	print("")

	if report["blocked"]:
		frappe.throw(
			"Cleanup aborted: some targets are still linked to records outside this set."
		)

	if dry_run:
		print("Dry run complete. Re-run with dry_run=0, confirm=1 to delete.")
		return {"dry_run": True, "rows": len(report["rows"]) + len(report["stage_logs"])}

	savepoint = f"cleanup_uc11_{frappe.generate_hash(length=8)}"
	frappe.db.savepoint(savepoint)
	try:
		for name in sorted(targets["Project"]):
			_delete_doc("Project", name)
		for name in sorted(targets["Service Contract"]):
			_delete_doc("Service Contract", name)
		for name in sorted(targets["Stage Log"]):
			_delete_doc("Stage Log", name)
		for name in sorted(targets["Deal"]):
			_delete_doc("Deal", name)
		for name in sorted(targets["Client"]):
			_delete_doc("Client", name)
	except Exception:
		frappe.db.rollback(save_point=savepoint)
		raise
	frappe.db.commit()

	print("Deleted:")
	for row in report["rows"]:
		print(f"  {row['doctype']} {row['name']}")
	for name in report["stage_logs"]:
		print(f"  Stage Log {name}")
	return {"dry_run": False, "rows": len(report["rows"]) + len(report["stage_logs"])}
