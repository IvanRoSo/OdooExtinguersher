from odoo import fields, models

from .constants import LIFECYCLE_STATES, TRACE_SOURCES


class ExtinguisherTraceEvent(models.Model):
    """Append-only lifecycle event model for extinguisher traceability audits."""

    _name = "extinguisher.trace.event"
    _description = "Extinguisher Trace Event"
    _order = "event_datetime desc, id desc"

    lot_id = fields.Many2one(
        "stock.lot",
        string="Extinguisher Unit",
        required=True,
        ondelete="cascade",
        index=True,
    )
    product_id = fields.Many2one("product.product", related="lot_id.product_id", store=True)
    from_state = fields.Selection(selection=LIFECYCLE_STATES, string="From State")
    to_state = fields.Selection(
        selection=LIFECYCLE_STATES,
        string="To State",
        required=True,
    )
    event_datetime = fields.Datetime(default=fields.Datetime.now, required=True)
    user_id = fields.Many2one("res.users", string="User", default=lambda self: self.env.user, required=True)
    location_id = fields.Many2one("stock.location", string="Location")
    partner_id = fields.Many2one("res.partner", string="Customer/Contact")
    commercial_vehicle_ref = fields.Char(string="Sales Vehicle Reference")
    source_channel = fields.Selection(
        selection=TRACE_SOURCES,
        string="Source",
        default="odoo_ui",
        required=True,
    )
    nfc_uid = fields.Char(string="NFC UID")
    qr_code = fields.Char(string="QR Code")
    note = fields.Text(string="Notes")
