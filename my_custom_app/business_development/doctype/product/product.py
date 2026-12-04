import frappe
from frappe import _
from frappe.model.document import Document


class Product(Document):
	def on_trash(self):
		if frappe.db.exists("Deal Item", {"product": self.name}):
			frappe.throw(
				_("This product cannot be deleted while it has linked deals."),
				frappe.ValidationError,
			)
