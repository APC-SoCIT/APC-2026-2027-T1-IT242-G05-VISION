import frappe
from frappe.exceptions import ValidationError
from frappe.tests.utils import FrappeTestCase

from my_custom_app.tests.cleanup import delete_created


class TestPipelineStageLock(FrappeTestCase):
	def setUp(self):
		super().setUp()
		frappe.set_user("Administrator")
		self.created = []
		self.suffix = frappe.generate_hash(length=8)
		stage = frappe.get_doc(
			{
				"doctype": "Pipeline Stage",
				"stage_name": f"Locked Stage {self.suffix}",
				"is_locked": 1,
			}
		)
		stage.insert(ignore_permissions=True)
		self.created.append(("Pipeline Stage", stage.name))
		self.stage_name = stage.name

	def tearDown(self):
		frappe.set_user("Administrator")
		# Unlock so the guard does not block cleanup, then delete through Frappe.
		if frappe.db.exists("Pipeline Stage", self.stage_name):
			frappe.db.set_value("Pipeline Stage", self.stage_name, "is_locked", 0)
		delete_created(self.created)
		super().tearDown()

	def test_locked_cannot_be_renamed(self):
		with self.assertRaises(ValidationError) as ctx:
			frappe.rename_doc("Pipeline Stage", self.stage_name, f"Renamed Stage {self.suffix}")
		self.assertIn("cannot be renamed", str(ctx.exception).lower())

	def test_locked_cannot_be_deleted(self):
		with self.assertRaises(ValidationError) as ctx:
			frappe.delete_doc("Pipeline Stage", self.stage_name, force=True)
		self.assertIn("cannot be deleted", str(ctx.exception).lower())

	def test_locked_cannot_be_modified(self):
		stage = frappe.get_doc("Pipeline Stage", self.stage_name)
		stage.stage_name = f"Changed Stage {self.suffix}"
		with self.assertRaises(ValidationError) as ctx:
			stage.save(ignore_permissions=True)
		self.assertIn("cannot be modified", str(ctx.exception).lower())
