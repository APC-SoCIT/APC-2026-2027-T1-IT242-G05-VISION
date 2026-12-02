import frappe
from frappe import _
from frappe.model.document import Document


class PipelineStage(Document):
	def validate(self):
		if self.is_new():
			return
		is_locked = frappe.db.get_value("Pipeline Stage", self.name, "is_locked")
		if not is_locked:
			return
		before = self.get_doc_before_save()
		if not before:
			return
		if (
			before.stage_name != self.stage_name
			or before.sequence != self.sequence
			or before.is_locked != self.is_locked
		):
			frappe.throw(_("Locked pipeline stages cannot be modified."), frappe.ValidationError)

	def before_rename(self, old, new, merge=False):
		if frappe.db.get_value("Pipeline Stage", old, "is_locked"):
			frappe.throw(_("Locked pipeline stages cannot be renamed."), frappe.ValidationError)

	def on_trash(self):
		if self.is_locked:
			frappe.throw(_("Locked pipeline stages cannot be deleted."), frappe.ValidationError)
