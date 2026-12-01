import frappe
from frappe.utils import flt


def execute():
	contracts = frappe.get_all(
		"Service Contract",
		fields=["name", "status", "deal", "value", "finalized_on", "modified"],
		order_by="name asc",
	)
	mismatched = []

	for c in contracts:
		milestones = frappe.get_all(
			"Contract Payment Milestone",
			filters={"parent": c.name, "parenttype": "Service Contract"},
			fields=["name", "milestone_name", "amount", "payment_condition", "payment_percent", "idx"],
			order_by="idx asc",
		)

		sum_amounts = flt(sum(flt(m.amount) for m in milestones), 2)
		deal_value = flt(frappe.db.get_value("Deal", c.deal, "value")) if c.deal else 0

		if milestones and sum_amounts > 0:
			running = 0.0
			for i, m in enumerate(milestones):
				if i == len(milestones) - 1:
					percent = flt(100 - running, 6)
				else:
					percent = flt(flt(m.amount) / sum_amounts * 100, 6)
					running = flt(running + percent, 6)
				condition = (m.payment_condition or "").strip() or "As agreed"
				frappe.db.set_value(
					"Contract Payment Milestone",
					m.name,
					{
						"payment_condition": condition,
						"payment_percent": percent,
					},
					update_modified=False,
				)

		# Keep stored amounts; contract value = sum for existing contracts.
		if milestones:
			frappe.db.set_value("Service Contract", c.name, "value", sum_amounts, update_modified=False)
		elif c.value is None:
			frappe.db.set_value("Service Contract", c.name, "value", 0, update_modified=False)

		if deal_value > 0 and milestones and abs(flt(sum_amounts) - flt(deal_value, 2)) > 0.01:
			mismatched.append(c.name)

		if c.status in ("Finalized", "Sent to Finance") and not c.finalized_on:
			frappe.db.set_value(
				"Service Contract",
				c.name,
				"finalized_on",
				c.modified,
				update_modified=False,
			)

	if mismatched:
		print("Service Contracts with milestone sum differing from deal value (amounts kept):")
		for name in mismatched:
			print(f"- {name}")
