import frappe
from frappe import _
from frappe.utils import flt

GROUP_BY = {
    "Category": "category",
    "Project/Department": "project_department",
    "Month": "CONCAT(YEAR(date), '-', LPAD(MONTH(date), 2, '0'))",
}


def execute(filters=None):
    filters = frappe._dict(filters or {})
    group_by = filters.get("group_by") or "Category"
    if group_by not in GROUP_BY:
        group_by = "Category"

    columns = get_columns(group_by)
    data = get_data(filters, group_by)
    chart = get_chart(data, group_by)
    summary = get_summary(data)
    return columns, data, None, chart, summary


def get_columns(group_by):
    return [
        {"label": _(group_by), "fieldname": "label", "fieldtype": "Data", "width": 250},
        {"label": _("Total Amount"), "fieldname": "total", "fieldtype": "Currency", "options": "PHP", "width": 200},
    ]


def get_data(filters, group_by):
    expr = GROUP_BY[group_by]
    conditions = ["amount IS NOT NULL"]
    values = {}

    if filters.get("from_date"):
        conditions.append("date >= %(from_date)s")
        values["from_date"] = filters.from_date
    if filters.get("to_date"):
        conditions.append("date <= %(to_date)s")
        values["to_date"] = filters.to_date
    if filters.get("category"):
        conditions.append("category = %(category)s")
        values["category"] = filters.category
    if filters.get("project_department"):
        conditions.append("project_department LIKE %(project_department)s")
        values["project_department"] = "%" + filters.project_department + "%"

    order = "label ASC" if group_by == "Month" else "total DESC"

    return frappe.db.sql(
        """
        SELECT COALESCE({expr}, '(None)') AS label,
               COALESCE(SUM(amount), 0) AS total
        FROM `tabExpense Register`
        WHERE {where}
        GROUP BY 1
        ORDER BY {order}
        """.format(expr=expr, where=" AND ".join(conditions), order=order),
        values,
        as_dict=True,
    )


def get_chart(data, group_by):
    if not data:
        return None
    return {
        "data": {
            "labels": [d.label for d in data],
            "datasets": [{"name": "Expenses", "values": [flt(d.total) for d in data]}],
        },
        "type": "bar" if group_by == "Month" else "pie",
    }


def get_summary(data):
    total = sum(flt(d.total) for d in data)
    return [
        {"value": total, "label": _("Total Expenses"), "datatype": "Currency", "currency": "PHP", "indicator": "Red"},
    ]
