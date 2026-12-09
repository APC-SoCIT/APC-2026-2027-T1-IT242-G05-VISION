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
		changed = self.has_value_changed("first_name") or self.has_value_changed("last_name")
		if self.first_name or self.last_name:
			if self.is_new() or changed:
				self.contact_person = " ".join(p for p in (self.first_name, self.last_name) if p)
		elif not self.is_new() and changed:
			# both names were emptied on an existing client
			self.contact_person = ""
	# otherwise leave contact_person untouched

	def on_trash(self):
		if frappe.db.exists("Deal", {"client": self.name}) or frappe.db.exists(
			"Service Contract", {"client": self.name}
		):
			frappe.throw(
				_("This client cannot be deleted while it has linked deals or contracts."),
				frappe.ValidationError,
			)
