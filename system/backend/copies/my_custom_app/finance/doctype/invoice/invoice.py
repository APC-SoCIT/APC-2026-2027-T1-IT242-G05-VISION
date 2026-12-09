import frappe
from frappe.model.document import Document
from frappe.utils import flt


class Invoice(Document):
	def validate(self):
		self._sync_amounts()
		self._sync_payment_totals()

	def on_update(self):
		if self.contract and self.milestone:
			frappe.db.set_value(
				"Contract Payment Milestone",
				{"parent": self.contract, "milestone_name": self.milestone},
				"is_paid",
				1 if self.status == "Paid" else 0,
			)

	def on_trash(self):
		if frappe.db.exists("Client Payment", {"invoice": self.name}):
			frappe.throw("This invoice cannot be deleted while it has linked client payments.")

	def _sync_amounts(self):
		if self.items:
			for row in self.items:
				row.amount = flt((row.quantity or 0) * (row.rate or 0), 2)
			self.subtotal = flt(sum((row.amount or 0) for row in self.items), 2)
			self.charges_total = flt(sum((row.amount or 0) for row in (self.charges or [])), 2)
			self.amount = flt(self.subtotal + self.charges_total, 2)
		else:
			self.amount = flt(self.amount, 2)
			self.charges_total = flt(sum((row.amount or 0) for row in (self.charges or [])), 2)

	def _sync_payment_totals(self):
		if self.is_new():
			paid = 0
		else:
			paid = flt(
				sum(
					flt(row.amount)
					for row in frappe.get_all(
						"Client Payment", filters={"invoice": self.name}, fields=["amount"]
					)
				),
				2,
			)
		self.paid_amount = paid
		self.outstanding_amount = flt(max(flt(self.amount) - paid, 0), 2)
