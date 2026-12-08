import frappe
from frappe import _
from frappe.model.document import Document


class Client(Document):
	def autoname(self):
		self._clean_names()
		self.name = self.client_name

	def validate(self):
		self._clean_names()

	def _clean_names(self):
		self.client_name = (self.client_name or "").strip()
		if not self.client_name:
			frappe.throw(_("Client name is required."))
		self.first_name = (self.first_name or "").strip()
		self.last_name = (self.last_name or "").strip()
		# contact_person is optional; just trim if set
		if hasattr(self, "contact_person") and self.contact_person:
			self.contact_person = (self.contact_person or "").strip()