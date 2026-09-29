import frappe
from frappe.utils import get_first_day, get_last_day, add_months, nowdate, flt


def _burn_for_month(ref_date):
    first_day = get_first_day(ref_date)
    last_day = get_last_day(ref_date)

    expenses = frappe.db.sql("""
        SELECT COALESCE(SUM(amount), 0)
        FROM `tabExpense Register`
        WHERE date BETWEEN %s AND %s
    """, (first_day, last_day))[0][0] or 0

    revenue = frappe.db.sql("""
        SELECT COALESCE(SUM(amount), 0)
        FROM `tabInvoice Register`
        WHERE issue_date BETWEEN %s AND %s
          AND status = 'Paid'
    """, (first_day, last_day))[0][0] or 0

    return flt(expenses) - flt(revenue)


@frappe.whitelist()
def get_net_burn_rate():
    """Current month's burn: this month's expenses minus this month's paid revenue."""
    burn = _burn_for_month(nowdate())
    return {
        "value": burn,
        "fieldtype": "Currency",
        "options": "PHP"
    }


def get_average_net_burn(months=3):
    """Average monthly burn over the trailing `months` months, current month included."""
    total = sum(_burn_for_month(add_months(nowdate(), -i)) for i in range(months))
    return total / months if months else 0


@frappe.whitelist()
def get_cash_runway():
    cash = frappe.db.sql("""
        SELECT COALESCE(SUM(current_balance), 0)
        FROM `tabCash Account`
    """)[0][0] or 0

    avg_burn = get_average_net_burn(months=3)

    if not avg_burn or avg_burn <= 0:
        return {
            "value": "Unlimited",
            "fieldtype": "Data"
        }

    runway = round(flt(cash) / flt(avg_burn), 2)

    return {
        "value": f"{runway} months",
        "fieldtype": "Data"
    }
