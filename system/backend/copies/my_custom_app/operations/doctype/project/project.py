import frappe
from frappe import _
from frappe.model.document import Document


class Project(Document):
	def on_trash(self):
		if frappe.db.exists("Deployment", {"project": self.name}):
			frappe.throw(
				_("This project cannot be deleted while it has linked deployed applications."),
				frappe.ValidationError,
			)
