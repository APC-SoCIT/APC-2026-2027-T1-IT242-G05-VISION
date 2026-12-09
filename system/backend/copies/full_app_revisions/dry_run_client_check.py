import frappe


def dry_run_client_check():
	"""Dry-run check on Client records.
	
	Reports:
	- Clients with first_name/last_name but no contact_person
	- Clients whose first_name or last_name look like company name pieces
	- Does NOT modify any records (dry run only)
	- Does NOT add to patches.txt
	"""
	
	dry_run = True
	
	clients = frappe.get_all("Client", pluck="name")
	
	no_contact_person = 0
	company_pieces = 0
	
	for name in clients:
		doc = frappe.get_doc("Client", name)
		first = (doc.first_name or "").strip()
		last = (doc.last_name or "").strip()
		client_name = (doc.client_name or "").strip()
		contact_person = (doc.contact_person or "").strip()
		
		# Count clients with first/last but no contact_person
		if first or last:
			if not contact_person:
				no_contact_person += 1
		
		# Count clients whose first/last look like company name pieces
		# Simple heuristic: if first_name or last_name contains corporate suffixes or is very long
		corporate_suffixes = ["Inc.", "Corp.", "Ltd.", "LLC", "Co."]
		is_company_piece = False
		if first:
			for suffix in corporate_suffixes:
				if first.upper().endswith(suffix):
					is_company_piece = True
					break
		if not is_company_piece and last:
			for suffix in corporate_suffixes:
				if last.upper().endswith(suffix):
					is_company_piece = True
					break
		if is_company_piece:
			company_pieces += 1
	
	if dry_run:
		print(f"\n=== DRY-RUN CLIENT CHECK ===")
		print(f"Total clients scanned: {len(clients)}")
		print(f"\nClients with first_name/last_name but NO contact_person: {no_contact_person}")
		print(f"Clients with first/last that look like company pieces: {company_pieces}")
		print(f"\n(No records modified - dry run only)")
		print(f"(Not added to patches.txt)")
	else:
		print("Running live check (not recommended without backup)")


if __name__ == "__main__":
	dry_run_client_check()