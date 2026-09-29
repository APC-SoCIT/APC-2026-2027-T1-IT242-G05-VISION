frappe.query_reports["Revenue by Client"] = {
    filters: [
        {
            fieldname: "group_by",
            label: __("Break down by"),
            fieldtype: "Select",
            options: "Client\nMonth\nStatus\nContract",
            default: "Client",
        },
        { fieldname: "from_date", label: __("From Date"), fieldtype: "Date" },
        { fieldname: "to_date", label: __("To Date"), fieldtype: "Date" },
        {
            fieldname: "status",
            label: __("Status"),
            fieldtype: "Select",
            options: "\nPaid\nUnpaid\nOverdue",
            default: "Paid",
        },
        { fieldname: "client_name", label: __("Client"), fieldtype: "Data" },
        {
            fieldname: "contract",
            label: __("Contract"),
            fieldtype: "Link",
            options: "Contract Value Register",
        },
    ],
};
