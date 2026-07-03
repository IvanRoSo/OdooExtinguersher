LIFECYCLE_STATES = [
    ("received", "Arrived at Warehouse"),
    ("warehouse", "In Warehouse"),
    ("demo", "In Demonstration"),
    ("sales_vehicle", "In Sales Vehicle"),
    ("sold", "Sold"),
    ("delivered", "Delivered"),
    ("repair", "Under Repair"),
    ("returned", "Returned"),
]

ALLOWED_TRANSITIONS = {
    "received": {"warehouse"},
    "warehouse": {"demo", "sales_vehicle", "sold", "repair", "returned"},
    "demo": {"warehouse", "sales_vehicle", "sold", "returned"},
    "sales_vehicle": {"warehouse", "demo", "sold", "returned"},
    "sold": {"delivered", "repair", "returned"},
    "delivered": {"repair", "returned"},
    "repair": {"warehouse", "delivered", "returned"},
    "returned": {"warehouse", "repair"},
}

TRACE_SOURCES = [
    ("odoo_ui", "Odoo UI"),
    ("xmlrpc", "XML-RPC"),
    ("extintrack_mobile", "ExtinTrack Mobile"),
    ("flutter", "Flutter App (Legacy)"),
    ("other", "Other"),
]