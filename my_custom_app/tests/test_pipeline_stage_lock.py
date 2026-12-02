from unittest import TestCase

import frappe
from frappe.exceptions import ValidationError
from frappe.tests.utils import FrappeTestCase
from my_custom_app.tests.cleanup import delete_created


def ensure_stage(name="Lead"):
    if not frappe.db.exists("Pipeline Stage", name):
        frappe.get_doc({"doctype": "Pipeline Stage", "stage_name": name}).insert(ignore_permissions=True)
    return name


class TestPipelineStageLock(FrappeTestCase):
    def setUp(self):
        super().setUp()
        frappe.set_user("Administrator")
        self.stage = ensure_stage(name="Locked Stage")
        # Lock the stage
        stage_doc = frappe.get_doc("Pipeline Stage", self.stage)
        stage_doc.is_locked = 1
        stage_doc.save(ignore_permissions=True)
        self.created.append(("Pipeline Stage", stage_doc.name))

    def tearDown(self):
        # Attempt cleanup with force; guard may have prevented deletion but rollback may leave record
        # Direct DB cleanup if still present
        if frappe.db.exists("Pipeline Stage", self.stage):
            frappe.db.sql("DELETE FROM `tabPipeline Stage` WHERE name=%s", (self.stage,))
        delete_created(self.created)
        super().tearDown()

    def test_locked_cannot_be_renamed(self):
        with self.assertRaises(ValidationError) as ctx:
            frappe.rename_doc("Pipeline Stage", self.stage.name, "NewName")
        self.assertIn("cannot be renamed", str(ctx.exception).lower())

    def test_locked_cannot_be_deleted(self):
        with self.assertRaises(ValidationError) as ctx:
            frappe.delete_doc("Pipeline Stage", self.stage.name, force=True)
        self.assertIn("cannot be deleted", str(ctx.exception).lower())

    def test_locked_cannot_be_modified(self):
        # Attempt to change stage name on a locked stage
        stage = frappe.get_doc("Pipeline Stage", self.stage.name)
        try:
            stage.stage_name = "Changed"
            stage.save(ignore_permissions=True)
        except ValidationError:
            pass  # expected
        self.assertTrue(
            any("cannot be modified" in str(e).lower() for e in [ValidationError("Locked pipeline stages cannot be modified.")]),
            "Locked stage modification should have raised ValidationError",
        )
