import frappe
from frappe import _
from frappe.utils import flt

GROUP_BY = {
    "Client": "client_name",
    "Month": "CONCAT(YEAR(issue_date), '-', LPAD(MONTH(issue_date), 2, '0'))",
    "Status": "status",
    "Contract": "contract",
}


def execute(filters=None):
    filters = frappe._dict(filters or {})
    group_by = filters.get("group_by") or "Client"
    if group_by not in GROUP_BY:
        group_by = "Client"

    data = get_data(filters, group_by)
    total = sum(flt(d.total) for d in data)
    for d in data:
        d["share"] = round(flt(d.total) / total * 100, 1) if total else 0

    columns = [
        {"label": _(group_by), "fieldname": "label", "fieldtype": "Data", "width": 250},
        {"label": _("Total Revenue"), "fieldname": "total", "fieldtype": "Currency", "options": "PHP", "width": 180},
        {"label": _("Share %"), "fieldname": "share", "fieldtype": "Percent", "width": 100},
        {"label": _("Invoices"), "fieldname": "invoice_count", "fieldtype": "Int", "width": 100},
    ]
    chart = get_chart(data, group_by)
    summary = [
        {"value": total, "label": _("Total Revenue"), "datatype": "Currency", "currency": "PHP", "indicator": "Green"},
    ]
    return columns, data, None, chart, summary


def get_data(filters, group_by):
    conditions = ["amount IS NOT NULL"]
    values = {}

    if filters.get("from_date"):
        conditions.append("issue_date >= %(from_date)s")
        values["from_date"] = filters.from_date
    if filters.get("to_date"):
        conditions.append("issue_date <= %(to_date)s")
        values["to_date"] = filters.to_date
    if filters.get("status"):
        conditions.append("status = %(status)s")
        values["status"] = filters.status
    if filters.get("client_name"):
        conditions.append("client_name LIKE %(client_name)s")
        values["client_name"] = "%" + filters.client_name + "%"
    if filters.get("contract"):
        conditions.append("contract = %(contract)s")
        values["contract"] = filters.contract

    order = "label ASC" if group_by == "Month" else "total DESC"

    return frappe.db.sql(
        """
        SELECT COALESCE({expr}, '(None)') AS label,
               COALESCE(SUM(amount), 0) AS total,
               COUNT(*) AS invoice_count
        FROM `tabInvoice Register`
        WHERE {where}
        GROUP BY 1
        ORDER BY {order}
        """.format(expr=GROUP_BY[group_by], where=" AND ".join(conditions), order=order),
        values,
        as_dict=True,
    )


def get_chart(data, group_by):
    if not data:
        return None
    return {
        "data": {
            "labels": [d.label for d in data],
            "datasets": [{"name": "Revenue", "values": [flt(d.total) for d in data]}],
        },
        "type": "bar" if group_by == "Month" else "donut",
    }
