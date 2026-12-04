import frappe
from frappe import _
from frappe.model.document import Document


class PipelineStage(Document):
	def validate(self):
		if self.is_new():
			return
		if not frappe.db.get_value("Pipeline Stage", self.name, "is_locked"):
			return
		before = self.get_doc_before_save()
		if not before:
			return
		if (
			before.get("stage_name") != self.get("stage_name")
			or before.get("sequence") != self.get("sequence")
			or not self.get("is_locked")
		):
			frappe.throw(_("Locked pipeline stages cannot be modified."), frappe.ValidationError)

	def before_rename(self, old, new, merge=False):
		if frappe.db.get_value("Pipeline Stage", old, "is_locked"):
			frappe.throw(_("Locked pipeline stages cannot be renamed."), frappe.ValidationError)

	def on_trash(self):
		if frappe.db.get_value("Pipeline Stage", self.name, "is_locked"):
			frappe.throw(_("Locked pipeline stages cannot be deleted."), frappe.ValidationError)
		if frappe.db.exists("Deal", {"stage": self.name}):
			frappe.throw(
				_("This stage cannot be deleted while it has linked deals."),
				frappe.ValidationError,
			)
