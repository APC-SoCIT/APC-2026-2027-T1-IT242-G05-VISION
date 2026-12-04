# VISION

VISION is a unified platform for MSMEs and others to manage business development, operations, and finance in one place.

---

## 1. Login & Executive Dashboard

### Logging In
1. Navigate to the Frappe login page.
2. Enter your assigned email address (such as `cbo@test.com`, `cfo@test.com`, `coo@test.com`, or `Administrator`) and password.
3. Click **Login** to open your role-assigned workspace.

### Navigating the Dashboard
1. Use the left-hand navigation sidebar to switch between **Dashboard**, **Business Development**, **Finance**, and **Operations**.
2. Click **Dashboard** at the top of the sidebar to view consolidated performance indicators, trend charts, and Red-Amber-Green (RAG) status flags across all departments.
3. Click **Log out** at the bottom-left corner of the sidebar when finished.

---

## 2. Business Development Module

Select **Business Development** in the left sidebar and use the top navigation tabs (**Overview**, **Pipeline**, **Clients**, **Products**, **Contracts**) to manage sales and client records.

### Viewing the Overview
1. Open the **Overview** tab.
2. Adjust the date range picker or click quick-filter buttons (**This quarter**, **Last quarter**, **This year**), stage filters (**All stages**), or the **Filter by client...** search bar.
3. Review **Product Type Performance**, **Geographic Distribution of Clients**, **Deals per Stage**, **Open Deal Value**, **Draft Contracts**, **Finalized Contracts**, and the **Business Development Records** list.
4. Click **View Pipeline -** on the top right to jump straight to the deal board.

### Managing the Deal Pipeline
1. Open the **Pipeline** tab to view the Kanban board organized by stages (**Lead**, **Qualified**, **Proposal**, **Negotiation**, **Won**, **Lost**).
2. Check the stage duration badges on deal cards to monitor aging deals.
3. Click **+ Add deal** under any stage column to create a new deal.
4. Enter the **Deal Title**, select or create a **Client**, set the **Expected Close Date**, add **Line Items** (Product, Qty, Price), and click **Save Deal**.
5. Drag and drop deal cards across stage columns as they progress toward **Won** or **Lost**.

### Managing Clients
1. Open the **Clients** tab and click **+ Add Client** on the top right (or click **Edit** next to an existing client row).
2. Fill in the **Client Name**, **Address**, **Contact Person**, **Contact Email**, **Contact Phone**, and **Territory**.
3. Click **Save Client** to store the record.

### Managing Products
1. Open the **Products** tab and click **+ Add Product** (or click **Edit** on an existing product).
2. Enter the **Product Name**, choose the **Type** (Consulting, Software, Hardware, or Support), and add a **Description**.
3. Click **Save Changes**.

### Drafting and Finalizing Contracts
1. Open the **Contracts** tab and click **+ Add Contract**.
2. Select a **Won Deal** from the dropdown (this automatically populates the **Client** and **Project value**).
3. Set the **Start Date** and **End Date**.
4. Under **Payment Milestones**, choose a preset from **Fill from template...** or click **+ Add milestone** to define custom payment splits until the milestone total matches the full project value.
5. Enter any **Terms and conditions** and click **Save Contract**.
6. Once verified, update the contract status from **Draft** to **Finalized** to automatically generate a linked project in the Operations module.

---

## 3. Finance Module

Select **Finance** in the left sidebar and use the top navigation tabs (**Overview**, **Invoices**, **Expenses**) to track revenue, receivables, and company burn rate.

### Reviewing Financial Overview
1. Open the **Overview** tab.
2. Filter metrics using the date range inputs, quick-period buttons (**This quarter**, **Last quarter**, **This year**), record type selector (**All record types**), or **Filter by client...** search bar.
3. Monitor top summary cards (**Total Paid Revenue**, **Outstanding (A/R)**, **Latest Net Burn**, **Net Profit**) alongside **Revenue per Client**, **Net Burn Rate by Month**, **Total Revenue by Period**, and **Project Profitability**.

### Managing Invoices & Client Payments
1. Open the **Invoices** tab to view all issued, unpaid, and paid invoices.
2. Click **+ Add Invoice**, link a finalized contract or client, enter the billing amount and due date, and save the invoice.
3. Open an unpaid invoice record to log a **Client Payment**, enter the amount paid and payment date, and save to update the remaining Accounts Receivable balance.

### Recording Expenses
1. Open the **Expenses** tab to view categorized company and project expenses.
2. Click **+ Add Expense**, enter the vendor, expense date, category, linked project (if applicable), and itemized line amounts.
3. Click **Save Expense** to update the monthly Net Burn Rate and Project Profitability metrics.

---

## 4. Operations Module

Select **Operations** in the left sidebar to track active project execution and delivery timelines.

### Managing & Tracking Projects
1. Open the **Operations** screen to review projects automatically generated from finalized contracts alongside standalone internal projects.
2. Filter projects by status (**Not started**, **In progress**, **Completed**) or date range.
3. Click **+ Add Project** to create a standalone project, or select an existing project to update its progress status, start date, planned due date, and actual completion date.



Commit for Issue #26:
 
Modified:
- README.md
 
Added the VISION project overview and step-by-step user operation guides covering Login & Executive Dashboard navigation, Business Development (Overview, Pipeline, Clients, Products, and Contracts), Finance (Overview, Invoices & Client Payments, and Expenses), and Operations project tracking.