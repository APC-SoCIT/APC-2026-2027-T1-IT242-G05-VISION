import frappe

NAME = "Active Client Count"
QUERY = """
SELECT COALESCE(NULLIF(project_type, ''), 'Unspecified') AS `Project Type:Data:180`,
       COUNT(DISTINCT client) AS `Active Clients:Int:120`
FROM `tabProject`
WHERE stage != 'Deployed'
GROUP BY COALESCE(NULLIF(project_type, ''), 'Unspecified')
ORDER BY `Active Clients:Int:120` DESC
""".strip()

DISTINCT_NAME = "Active Client Distinct Count"
DISTINCT_QUERY = """
SELECT COUNT(DISTINCT client) AS `Active Clients:Int:120`
FROM `tabProject`
WHERE stage != 'Deployed'
""".strip()

ROLES = ("System Manager", "CBO", "COO", "CFO", "CTO")


def ensure_report(name, query):
	if frappe.db.exists("Report", name):
		doc = frappe.get_doc("Report", name)
	else:
		doc = frappe.get_doc(
			{
				"doctype": "Report",
				"report_name": name,
				"ref_doctype": "Project",
				"report_type": "Query Report",
				"is_standard": "No",
				"module": "Operations",
			}
		)
	doc.query = query
	existing = {row.role for row in doc.roles}
	for role in ROLES:
		if role not in existing:
			doc.append("roles", {"role": role})
	doc.save(ignore_permissions=True)


def execute():
	ensure_report(NAME, QUERY)
	ensure_report(DISTINCT_NAME, DISTINCT_QUERY)
