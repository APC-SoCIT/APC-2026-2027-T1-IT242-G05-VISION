import frappe
from frappe import _
from frappe.utils import flt, getdate, nowdate


def execute(filters=None):
    columns = get_columns()
    data = get_data()
    chart = get_chart(data)
    return columns, data, None, chart


def get_columns():
    return [
        {"label": _("Aging Bucket"), "fieldname": "bucket", "fieldtype": "Data", "width": 200},
        {"label": _("Invoice Count"), "fieldname": "count", "fieldtype": "Int", "width": 150},
        {"label": _("Total Amount"), "fieldname": "total", "fieldtype": "Currency", "width": 200},
    ]


def get_data():
    buckets = {
        "Current (not due)": {"count": 0, "total": 0},
        "1-30 days overdue": {"count": 0, "total": 0},
        "31-60 days overdue": {"count": 0, "total": 0},
        "61-90 days overdue": {"count": 0, "total": 0},
        "90+ days overdue": {"count": 0, "total": 0},
    }

    today = getdate(nowdate())

    invoices = frappe.db.sql("""
        SELECT due_date, amount
        FROM `tabInvoice Register`
        WHERE status IN ('Unpaid', 'Overdue')
    """, as_dict=True)

    for inv in invoices:
        if not inv.due_date:
            continue
        due = getdate(inv.due_date)
        days = (today - due).days
        amount = flt(inv.amount)

        if days <= 0:
            buckets["Current (not due)"]["count"] += 1
            buckets["Current (not due)"]["total"] += amount
        elif days <= 30:
            buckets["1-30 days overdue"]["count"] += 1
            buckets["1-30 days overdue"]["total"] += amount
        elif days <= 60:
            buckets["31-60 days overdue"]["count"] += 1
            buckets["31-60 days overdue"]["total"] += amount
        elif days <= 90:
            buckets["61-90 days overdue"]["count"] += 1
            buckets["61-90 days overdue"]["total"] += amount
        else:
            buckets["90+ days overdue"]["count"] += 1
            buckets["90+ days overdue"]["total"] += amount

    rows = []
    for name, vals in buckets.items():
        rows.append({"bucket": name, "count": vals["count"], "total": vals["total"]})
    return rows


def get_chart(data):
    if not data:
        return None
    return {
        "data": {
            "labels": [d["bucket"] for d in data],
            "datasets": [{"name": "Outstanding Amount", "values": [d["total"] for d in data]}],
        },
        "type": "bar",
    }