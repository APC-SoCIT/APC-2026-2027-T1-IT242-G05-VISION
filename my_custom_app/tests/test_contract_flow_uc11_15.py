import frappe
from frappe.exceptions import ValidationError
from frappe.tests.utils import FrappeTestCase
from frappe.utils import flt
from unittest.mock import patch

from my_custom_app.administration.admin_roles import ensure_roles
from my_custom_app.business_development.doctype.service_contract.service_contract import (
	edit_finalized_contract,
	finalize_contract,
)


class TestContractFlowUC1115(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		ensure_roles()
		self.suffix = frappe.generate_hash(length=8)
		self.created = []
		self.product = self._insert(
			frappe.get_doc(
				{
					"doctype": "Product",
					"product_name": f"UC11 Product {self.suffix}",
					"type": "Software",
				}
			)
		)

	def tearDown(self):
		frappe.set_user("Administrator")
		for doctype, name in reversed(self.created):
			if frappe.db.exists(doctype, name):
				frappe.delete_doc(doctype, name, force=True, ignore_permissions=True)

	def _insert(self, doc):
		doc.insert(ignore_permissions=True)
		self.created.append((doc.doctype, doc.name))
		return doc

	def _client(self):
		return self._insert(
			frappe.get_doc({"doctype": "Client", "client_name": f"UC11 Client {self.suffix}"})
		)

	def _deal(self, client, value=100000):
		return self._insert(
			frappe.get_doc(
				{
					"doctype": "Deal",
					"deal_title": f"UC11 Deal {self.suffix}",
					"client": client.name,
					"stage": "Won",
					"value": value,
					"expected_close_date": "2026-12-31",
					"items": [
						{
							"product": self.product.name,
							"quantity": 1,
							"price": value,
						}
					],
				}
			)
		)

	def _contract(self, client, deal, milestones=None, status="Draft"):
		if milestones is None:
			milestones = [
				{
					"milestone_name": "Down Payment",
					"payment_condition": "On signing",
					"payment_percent": 40,
					"amount": 40000,
				},
				{
					"milestone_name": "Final Payment",
					"payment_condition": "On completion",
					"payment_percent": 60,
					"amount": 60000,
				},
			]
		doc = frappe.get_doc(
			{
				"doctype": "Service Contract",
				"client": client.name,
				"deal": deal.name,
				"start_date": "2026-01-01",
				"end_date": "2026-12-31",
				"status": status,
				"payment_milestones": milestones,
			}
		)
		if status == "Finalized":
			doc.flags.allow_finalize_transition = True
			doc.finalized_on = frappe.utils.now_datetime()
		return self._insert(doc)

	def test_percent_total_validation(self):
		client = self._client()
		deal = self._deal(client)
		with self.assertRaises(ValidationError) as err:
			self._contract(
				client,
				deal,
				milestones=[
					{
						"milestone_name": "Down Payment",
						"payment_condition": "On signing",
						"payment_percent": 40,
						"amount": 40000,
					},
					{
						"milestone_name": "Final Payment",
						"payment_condition": "On completion",
						"payment_percent": 50,
						"amount": 50000,
					},
				],
			)
		self.assertIn("Payment split must total 100%", str(err.exception))

	def test_duplicate_milestone_name_rejected(self):
		client = self._client()
		deal = self._deal(client)
		with self.assertRaises(ValidationError) as err:
			self._contract(
				client,
				deal,
				milestones=[
					{
						"milestone_name": "Down Payment",
						"payment_condition": "On signing",
						"payment_percent": 50,
						"amount": 50000,
					},
					{
						"milestone_name": "Down Payment",
						"payment_condition": "On completion",
						"payment_percent": 50,
						"amount": 50000,
					},
				],
			)
		self.assertIn("Duplicate milestone name", str(err.exception))

	def test_draft_percent_split_syncs_amounts(self):
		client = self._client()
		deal = self._deal(client)
		contract = self._contract(
			client,
			deal,
			milestones=[
				{
					"milestone_name": "Down Payment",
					"payment_condition": "On signing",
					"payment_percent": 40,
					"amount": 1,
				},
				{
					"milestone_name": "Final Payment",
					"payment_condition": "On completion",
					"payment_percent": 60,
					"amount": 1,
				},
			],
		)
		self.assertEqual(flt(contract.value, 2), 100000)
		self.assertEqual(flt(contract.payment_milestones[0].amount, 2), 40000)
		self.assertEqual(flt(contract.payment_milestones[1].amount, 2), 60000)

	def _finalize_error(self, contract):
		with self.assertRaises(ValidationError) as err:
			finalize_contract(contract.name)
		return str(err.exception)

	def test_finalize_completeness_missing_milestone(self):
		client = self._client()
		deal = self._deal(client)
		contract = self._contract(client, deal, milestones=[])
		msg = self._finalize_error(contract)
		self.assertIn("Cannot finalize contract", msg)
		self.assertIn("At least one payment milestone is required", msg)

	def test_finalize_completeness_missing_required_details(self):
		client = self._client()
		deal = self._deal(client)
		contract = self._contract(client, deal)
		frappe.db.set_value("Service Contract", contract.name, {"start_date": None, "end_date": None})
		contract = frappe.get_doc("Service Contract", contract.name)
		msg = self._finalize_error(contract)
		self.assertIn("Start Date is required", msg)
		self.assertIn("End Date is required", msg)

	def test_finalize_completeness_split_not_100(self):
		client = self._client()
		deal = self._deal(client)
		contract = self._contract(client, deal)
		frappe.db.set_value(
			"Contract Payment Milestone",
			contract.payment_milestones[0].name,
			{"payment_percent": 30, "amount": 30000},
		)
		contract = frappe.get_doc("Service Contract", contract.name)
		msg = self._finalize_error(contract)
		self.assertIn("Payment split must total 100%", msg)

	def test_finalize_revert_on_project_failure(self):
		client = self._client()
		deal = self._deal(client)
		contract = self._contract(client, deal)
		with patch(
			"my_custom_app.business_development.doctype.service_contract.service_contract.ensure_project",
			side_effect=Exception("boom"),
		):
			with self.assertRaises(ValidationError) as err:
				finalize_contract(contract.name)
		self.assertIn("Finalization Failed - Please Retry", str(err.exception))
		doc = frappe.get_doc("Service Contract", contract.name)
		self.assertEqual(doc.status, "Draft")
		self.assertFalse(doc.finalized_on)

	def test_finalized_edit_guard(self):
		client = self._client()
		deal = self._deal(client)
		contract = self._contract(client, deal, status="Finalized")
		contract.start_date = "2026-02-01"
		with self.assertRaises(ValidationError) as err:
			contract.save(ignore_permissions=True)
		self.assertIn("Finalized contracts can only change milestones or payment terms", str(err.exception))

		result = edit_finalized_contract(
			contract.name,
			payment_milestones=[
				{
					"milestone_name": "Down Payment",
					"payment_condition": "On signing",
					"payment_percent": 50,
					"amount": 50000,
					"is_paid": 0,
				},
				{
					"milestone_name": "Final Payment",
					"payment_condition": "On completion",
					"payment_percent": 50,
					"amount": 50000,
					"is_paid": 0,
				},
			],
		)
		self.assertTrue(result["ok"])
		updated = frappe.get_doc("Service Contract", contract.name)
		self.assertEqual(updated.status, "Finalized")
		self.assertEqual(flt(updated.payment_milestones[0].payment_percent, 2), 50)
