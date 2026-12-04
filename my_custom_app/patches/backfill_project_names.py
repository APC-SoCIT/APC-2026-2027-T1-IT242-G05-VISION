import frappe


def execute():
	projects = frappe.get_all(
		"Project",
		filters={"project_name": ["in", [None, ""]]},
		fields=["name", "contract", "description"],
	)
	for project in projects:
		title = ""
		scope = ""
		if project.contract:
			contract = frappe.db.get_value(
				"Service Contract",
				project.contract,
				["contract_title", "deal", "scope"],
				as_dict=True,
			)
			if contract:
				title = (contract.contract_title or "").strip()
				scope = contract.scope or ""
				if not title and contract.deal:
					title = frappe.db.get_value("Deal", contract.deal, "deal_title") or ""
		updates = {"project_name": title or project.name}
		if not project.description and scope:
			updates["description"] = scope
		frappe.db.set_value("Project", project.name, updates, update_modified=False)
