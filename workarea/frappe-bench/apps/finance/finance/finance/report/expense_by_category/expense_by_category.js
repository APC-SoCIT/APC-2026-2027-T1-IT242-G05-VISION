frappe.query_reports["Expense by Category"] = {
    filters: [
        {
            fieldname: "group_by",
            label: __("Break down by"),
            fieldtype: "Select",
            options: "Category\nProject/Department\nMonth",
            default: "Category",
        },
        {
            fieldname: "from_date",
            label: __("From Date"),
            fieldtype: "Date",
        },
        {
            fieldname: "to_date",
            label: __("To Date"),
            fieldtype: "Date",
        },
        {
            fieldname: "category",
            label: __("Category"),
            fieldtype: "Link",
            options: "Expense Category",
        },
        {
            fieldname: "project_department",
            label: __("Project/Department"),
            fieldtype: "Link",
            options: "Department",
        },
    ],
};
