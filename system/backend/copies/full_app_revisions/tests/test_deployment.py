import frappe
from frappe.exceptions import ValidationError
from frappe.tests.utils import FrappeTestCase

from vision_system.administration.admin_roles import ensure_roles
from vision_system.operations.doctype.deployment.deployment import (
	get_deployment,
	get_deployment_secret,
)
from vision_system.tests.cleanup import delete_created


class TestDeployment(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		ensure_roles()
		self.suffix = frappe.generate_hash(length=8)
		self.created = []
		self.user_index = 0
		self.project = self._insert(
			frappe.get_doc(
				{
					"doctype": "Project",
					"project_name": f"Deployment Project {self.suffix}",
					"stage": "Deployed",
					"committed_date": "2026-12-01",
				}
			)
		)

	def tearDown(self):
		frappe.set_user("Administrator")
		delete_created(self.created)

	def _insert(self, doc):
		doc.insert(ignore_permissions=True)
		self.created.append((doc.doctype, doc.name))
		return doc

	def _user_with_role(self, role):
		self.user_index += 1
		account_name = f"deployment-{role.lower()}-{self.suffix}-{self.user_index}"
		doc = frappe.get_doc(
			{
				"doctype": "User",
				"email": f"{account_name}@vision.local",
				"first_name": account_name,
				"username": account_name,
				"send_welcome_email": 0,
				"user_type": "System User",
				"roles": [{"role": role}],
			}
		)
		doc.insert(ignore_permissions=True)
		self.created.append(("User", doc.name))
		return doc

	def _deployment(self, **overrides):
		values = {
			"doctype": "Deployment",
			"application_name": f"Deployment App {self.suffix}",
			"project": self.project.name,
			"hosting_platform": "Vercel",
			"url": "https://deployment.example.com",
			"status": "Live",
			"deployment_details": "Production release",
			"last_deployed": "2026-02-01 10:00:00",
			"last_checked": "2026-02-01 11:00:00",
			"api_key": "secret-api-key",
			"api_token": "secret-api-token",
		}
		values.update(overrides)
		return self._insert(frappe.get_doc(values))

	def test_cto_can_create_update_and_delete_deployment(self):
		cto = self._user_with_role("CTO")
		frappe.set_user(cto.name)
		try:
			deployment = frappe.get_doc(
				{
					"doctype": "Deployment",
					"application_name": f"CTO App {self.suffix}",
					"project": self.project.name,
					"hosting_platform": "Netlify",
					"url": "https://cto.example.com",
					"status": "Live",
					"last_deployed": "2026-02-01 10:00:00",
					"last_checked": "2026-02-01 11:00:00",
				}
			)
			deployment.insert()
			self.created.append((deployment.doctype, deployment.name))

			deployment.status = "Maintenance"
			deployment.save()
			self.assertEqual(frappe.db.get_value("Deployment", deployment.name, "status"), "Maintenance")

			deployment.delete()
			self.assertFalse(frappe.db.exists("Deployment", deployment.name))
		finally:
			frappe.set_user("Administrator")

	def test_executive_roles_can_read_but_not_modify_deployments(self):
		for role in ("CBO", "COO", "CFO"):
			with self.subTest(role=role):
				user = self._user_with_role(role)
				frappe.set_user(user.name)
				try:
					self.assertTrue(frappe.has_permission("Deployment", "read"))
					self.assertFalse(frappe.has_permission("Deployment", "create"))
					self.assertFalse(frappe.has_permission("Deployment", "write"))
					self.assertFalse(frappe.has_permission("Deployment", "delete"))
				finally:
					frappe.set_user("Administrator")

	def test_required_fields_are_validated(self):
		with self.assertRaises(ValidationError) as ctx:
			self._deployment(application_name="   ")
		self.assertIn("complete all required deployment details", str(ctx.exception).lower())

	def test_last_checked_cannot_precede_last_deployed(self):
		with self.assertRaises(ValidationError) as ctx:
			self._deployment(last_checked="2026-01-01 10:00:00")
		self.assertIn("last checked cannot be earlier than last deployed", str(ctx.exception).lower())

	def test_updating_other_fields_preserves_credentials(self):
		deployment = self._deployment()
		deployment = frappe.get_doc("Deployment", deployment.name)
		deployment.api_key = "********"
		deployment.api_token = "********"
		deployment.status = "Maintenance"
		deployment.save(ignore_permissions=True)

		frappe.set_user(self._user_with_role("CTO").name)
		try:
			self.assertEqual(get_deployment_secret(deployment.name, "api_key"), "secret-api-key")
			self.assertEqual(get_deployment_secret(deployment.name, "api_token"), "secret-api-token")
		finally:
			frappe.set_user("Administrator")

	def test_credentials_are_masked_and_only_authorized_roles_can_reveal_them(self):
		deployment = self._deployment()

		coo = self._user_with_role("COO")
		frappe.set_user(coo.name)
		try:
			masked = get_deployment(deployment.name)
			self.assertEqual(masked["api_key"], "********")
			self.assertEqual(masked["api_token"], "********")
			self.assertTrue(masked["has_api_key"])
			self.assertTrue(masked["has_api_token"])
			self.assertNotIn("secret-api-key", str(masked))
			self.assertNotIn("secret-api-token", str(masked))
			with self.assertRaises(frappe.PermissionError):
				get_deployment_secret(deployment.name, "api_key")
		finally:
			frappe.set_user("Administrator")

		cto = self._user_with_role("CTO")
		frappe.set_user(cto.name)
		try:
			self.assertEqual(get_deployment_secret(deployment.name, "api_key"), "secret-api-key")
			self.assertEqual(get_deployment_secret(deployment.name, "api_token"), "secret-api-token")
			self.assertEqual(get_deployment(deployment.name)["api_key"], "********")
		finally:
			frappe.set_user("Administrator")
