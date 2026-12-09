import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_datetime
from frappe.utils.password import get_decrypted_password

CREDENTIAL_FIELDS = ("api_key", "api_token")
MASKED_CREDENTIAL = "********"


def _has_credential(doctype, name, fieldname):
	return bool(get_decrypted_password(doctype, name, fieldname, raise_exception=False))


@frappe.whitelist()
def get_deployment(name):
	"""Return a deployment for the edit form without exposing its credentials."""
	if not name or not frappe.db.exists("Deployment", name):
		frappe.throw(_("Deployment not found."), frappe.ValidationError)

	doc = frappe.get_doc("Deployment", name)
	doc.check_permission("read")

	data = doc.as_dict()
	for fieldname in CREDENTIAL_FIELDS:
		has_credential = _has_credential(doc.doctype, doc.name, fieldname)
		data[fieldname] = MASKED_CREDENTIAL if has_credential else ""
		data[f"has_{fieldname}"] = has_credential
	return data


@frappe.whitelist()
def get_deployment_secret(name, fieldname):
	"""Reveal a stored credential to users authorised to manage deployments."""
	if fieldname not in CREDENTIAL_FIELDS:
		frappe.throw(_("Invalid credential field."), frappe.ValidationError)
	if not name or not frappe.db.exists("Deployment", name):
		frappe.throw(_("Deployment not found."), frappe.ValidationError)

	doc = frappe.get_doc("Deployment", name)
	doc.check_permission("write")
	return get_decrypted_password(doc.doctype, doc.name, fieldname, raise_exception=False) or ""


class Deployment(Document):
	def validate(self):
		self._preserve_masked_credentials()
		self._validate_required_details()
		self._validate_timestamps()

	def _preserve_masked_credentials(self):
		if self.is_new():
			return
		for fieldname in CREDENTIAL_FIELDS:
			if getattr(self, fieldname, None) == MASKED_CREDENTIAL:
				setattr(
					self,
					fieldname,
					get_decrypted_password(self.doctype, self.name, fieldname, raise_exception=False),
				)

	def _validate_required_details(self):
		required = (
			("Application Name", self.application_name),
			("Hosting Platform", self.hosting_platform),
			("URL", self.url),
			("Status", self.status),
		)
		if any(not str(value or "").strip() for _, value in required):
			frappe.throw(
				_("Please complete all required deployment details."),
				frappe.ValidationError,
			)

	def _validate_timestamps(self):
		if self.last_deployed and self.last_checked:
			if get_datetime(self.last_checked) < get_datetime(self.last_deployed):
				frappe.throw(
					_("Last checked cannot be earlier than last deployed."),
					frappe.ValidationError,
				)
