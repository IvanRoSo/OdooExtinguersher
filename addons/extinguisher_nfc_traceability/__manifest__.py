{
    "name": "Extinguisher NFC Traceability",
    "summary": "QR/NFC traceability lifecycle for fire extinguishers",
    "version": "19.0.1.0.0",
    "category": "Inventory/Inventory",
    "author": "By Ivan Rosario",
    "license": "Other proprietary",
    "depends": ["base", "mail", "stock"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "security/ir_rule.xml",
        "views/product_template_views.xml",
        "views/stock_lot_views.xml",
        "views/extinguisher_trace_event_views.xml",
        "views/menuitems.xml"
    ],
    "demo": [
        "views/demo_data.xml"
    ],
    "installable": True,
    "application": True,
}
