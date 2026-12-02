import frappe
from frappe.tests.utils import FrappeTestCase

from my_custom_app.operations.seed_reports import REPORTS
from my_custom_app.patches.update_active_client_reports import (
	DISTINCT_NAME,
	DISTINCT_QUERY,
	NAME,
	QUERY,
)


class TestOperationsActiveClients(FrappeTestCase):
	def setUp(self):
		frappe.set_user("Administrator")
		self.suffix = frappe.generate_hash(length=8)
		self.created = []
		self.product = self._insert(
			frappe.get_doc(
				{
					"doctype": "Product",
					"product_name": self._name("product"),
					"type": "Software",
				}
			)
		)

	def tearDown(self):
		frappe.set_user("Administrator")
		for doctype, name in reversed(self.created):
			if frappe.db.exists(doctype, name):
				frappe.delete_doc(doctype, name, force=True, ignore_permissions=True)

	def _name(self, label):
		return f"{label}-{self.suffix}"

	def _insert(self, doc):
		doc.insert(ignore_permissions=True)
		self.created.append((doc.doctype, doc.name))
		return doc

	def _client(self):
		last_name = self._name("client")
		return self._insert(
			frappe.get_doc(
				{
					"doctype": "Client",
					"first_name": "Test",
					"last_name": last_name,
					"client_name": f"Test {last_name}",
					"territory": "Metro",
				}
			)
		)

	def _deal(self, client, value):
		return self._insert(
			frappe.get_doc(
				{
					"doctype": "Deal",
					"deal_title": self._name("deal"),
					"client": client.name,
					"stage": "Lead",
					"value": value,
					"expected_close_date": "2026-03-01",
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

	def _contract(self, client, deal):
		return self._insert(
			frappe.get_doc(
				{
					"doctype": "Service Contract",
					"client": client.name,
					"deal": deal.name,
					"value": deal.value,
					"start_date": "2026-03-01",
					"status": "Draft",
				}
			)
		)

	def _project(self, client, contract, project_type, stage):
		return self._insert(
			frappe.get_doc(
				{
					"doctype": "Project",
					"contract": contract.name,
					"client": client.name,
					"project_type": project_type,
					"stage": stage,
					"committed_date": "2026-04-01",
				}
			)
		)

	def test_report_queries_use_distinct_clients_and_unspecified_label(self):
		self.assertIn("COUNT(DISTINCT client)", QUERY)
		self.assertIn("'Unspecified'", QUERY)
		self.assertIn("COUNT(DISTINCT client)", DISTINCT_QUERY)

		seed = {name: query for name, _ref, query in REPORTS}
		self.assertEqual(seed[NAME].strip(), QUERY.strip())
		self.assertEqual(seed[DISTINCT_NAME].strip(), DISTINCT_QUERY.strip())

	def test_distinct_total_matches_unique_active_clients(self):
		client = self._client()
		deal = self._deal(client, 1000)
		contract = self._contract(client, deal)
		self._project(client, contract, self._name("type-a"), "Development")
		self._project(client, contract, self._name("type-b"), "Testing")
		self._project(client, contract, self._name("type-c"), "Deployed")

		expected = frappe.db.sql(
			"SELECT COUNT(DISTINCT client) FROM `tabProject` WHERE stage != 'Deployed'"
		)[0][0]
		actual = frappe.db.sql(DISTINCT_QUERY)[0][0]

		self.assertEqual(actual, expected)

		grouped = frappe.db.sql(QUERY)
		grouped_total = sum(row[1] for row in grouped)
		self.assertGreaterEqual(grouped_total, actual)
		self.assertGreater(grouped_total, actual)

	def test_blank_project_type_is_reported_as_unspecified(self):
		client = self._client()
		deal = self._deal(client, 1000)
		contract = self._contract(client, deal)
		self._project(client, contract, "", "Not started")

		grouped = frappe.db.sql(QUERY)
		self.assertIn("Unspecified", [row[0] for row in grouped])
