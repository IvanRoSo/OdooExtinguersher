from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

from .constants import LIFECYCLE_STATES


class StockLot(models.Model):
    _inherit = "stock.lot"

    _MOBILE_DEFAULT_SOURCE = "extintrack_mobile"

    lifecycle_state = fields.Selection(
        selection=LIFECYCLE_STATES,
        string="Lifecycle State",
        default="received",
        tracking=True,
        required=True,
    )
    nfc_uid = fields.Char(string="NFC UID", index=True, copy=False)
    qr_code = fields.Char(string="QR Code", index=True, copy=False)
    nfc_assigned_on = fields.Datetime(string="NFC Assigned On")
    nfc_assigned_by = fields.Many2one("res.users", string="NFC Assigned By", copy=False)
    last_trace_datetime = fields.Datetime(string="Last Trace Datetime", copy=False)
    last_trace_user_id = fields.Many2one("res.users", string="Last Trace User", copy=False)
    trace_event_ids = fields.One2many("extinguisher.trace.event", "lot_id", string="Trace Events")
    trace_event_count = fields.Integer(compute="_compute_trace_event_count")

    _extinguisher_nfc_uid_unique = models.Constraint(
        "unique(nfc_uid)",
        "NFC UID must be unique.",
    )
    _extinguisher_qr_code_unique = models.Constraint(
        "unique(qr_code)",
        "QR code must be unique.",
    )

    def _traceability_service(self):
        """Service locator kept in one place to simplify overrides in inherited modules."""
        return self.env["extinguisher.traceability.service"]

    @api.depends("trace_event_ids")
    def _compute_trace_event_count(self):
        for lot in self:
            lot.trace_event_count = len(lot.trace_event_ids)

    def _validate_extinguisher_product(self):
        for lot in self:
            self._traceability_service()._validate_extinguisher_lot(lot)

    def action_assign_nfc_tag(self, nfc_uid, qr_code=False):
        """Assign NFC/QR identifiers and append a trace event."""
        self.ensure_one()
        return self._traceability_service().assign_nfc_tag(self, nfc_uid=nfc_uid, qr_code=qr_code)

    def _validate_transition(self, to_state):
        self.ensure_one()
        self._traceability_service()._validate_transition(self, to_state)

    def action_move_state(
        self,
        to_state,
        note=False,
        source_channel="odoo_ui",
        location_id=False,
        partner_id=False,
        commercial_vehicle_ref=False,
    ):
        """Move lifecycle state through domain service validations."""
        self.ensure_one()
        return self._traceability_service().move_state(
            lot=self,
            to_state=to_state,
            note=note,
            source_channel=source_channel,
            location_id=location_id,
            partner_id=partner_id,
            commercial_vehicle_ref=commercial_vehicle_ref,
        )

    def _create_trace_event(
        self,
        from_state,
        to_state,
        source_channel,
        note=False,
        location_id=False,
        partner_id=False,
        commercial_vehicle_ref=False,
        nfc_uid=False,
        qr_code=False,
    ):
        self.ensure_one()
        self._traceability_service().create_trace_event(
            lot=self,
            from_state=from_state,
            to_state=to_state,
            source_channel=source_channel,
            note=note,
            location_id=location_id,
            partner_id=partner_id,
            commercial_vehicle_ref=commercial_vehicle_ref,
            nfc_uid=nfc_uid,
            qr_code=qr_code,
        )

    @api.model
    def rpc_register_nfc(self, serial_number, nfc_uid, qr_code=False):
        """Public XML-RPC entrypoint to bind NFC/QR by serial."""
        lot = self.search([("name", "=", serial_number)], limit=1)
        if not lot:
            raise ValidationError(_("No extinguisher unit found for serial '%s'.") % serial_number)
        lot.action_assign_nfc_tag(nfc_uid=nfc_uid, qr_code=qr_code)
        return {
            "status": "ok",
            "lot_id": lot.id,
            "serial_number": lot.name,
            "nfc_uid": lot.nfc_uid,
            "qr_code": lot.qr_code,
        }

    @api.model
    def rpc_trace_by_qr(
        self,
        qr_code,
        to_state,
        note=False,
        source_channel=_MOBILE_DEFAULT_SOURCE,
        location_id=False,
        partner_id=False,
        commercial_vehicle_ref=False,
    ):
        """Public XML-RPC entrypoint to move state using QR token."""
        lot = self.search([("qr_code", "=", qr_code)], limit=1)
        if not lot:
            raise ValidationError(_("No extinguisher unit found for QR code '%s'.") % qr_code)
        result = lot.action_move_state(
            to_state=to_state,
            note=note,
            source_channel=source_channel,
            location_id=location_id,
            partner_id=partner_id,
            commercial_vehicle_ref=commercial_vehicle_ref,
        )
        result.update({"status": "ok", "qr_code": qr_code})
        return result

    @api.model
    def rpc_trace_by_nfc(
        self,
        nfc_uid,
        to_state,
        note=False,
        source_channel=_MOBILE_DEFAULT_SOURCE,
        location_id=False,
        partner_id=False,
        commercial_vehicle_ref=False,
    ):
        """Public XML-RPC entrypoint to move state using NFC token."""
        lot = self.search([("nfc_uid", "=", nfc_uid)], limit=1)
        if not lot:
            raise ValidationError(_("No extinguisher unit found for NFC UID '%s'.") % nfc_uid)
        result = lot.action_move_state(
            to_state=to_state,
            note=note,
            source_channel=source_channel,
            location_id=location_id,
            partner_id=partner_id,
            commercial_vehicle_ref=commercial_vehicle_ref,
        )
        result.update({"status": "ok", "nfc_uid": nfc_uid})
        return result

    @api.model
    def rpc_receive_extinguisher(
        self,
        serial_number,
        product_code,
        nfc_uid=False,
        qr_code=False,
        location_id=False,
        note=False,
        source_channel="xmlrpc",
    ):
        """Public XML-RPC entrypoint to register/refresh an incoming extinguisher unit."""
        product = self.env["product.product"].search([("default_code", "=", product_code)], limit=1)
        if not product:
            raise ValidationError(_("No product found with internal reference '%s'.") % product_code)
        if not product.product_tmpl_id.is_fire_extinguisher:
            raise ValidationError(_("Product '%s' is not marked as fire extinguisher.") % product.display_name)

        lot = self.search([("name", "=", serial_number), ("product_id", "=", product.id)], limit=1)
        if not lot:
            lot = self.create(
                {
                    "name": serial_number,
                    "product_id": product.id,
                    "company_id": self.env.company.id,
                    "lifecycle_state": "received",
                }
            )
        from_state = lot.lifecycle_state

        vals = {
            "lifecycle_state": "received",
            "last_trace_datetime": fields.Datetime.now(),
            "last_trace_user_id": self.env.user.id,
        }
        if nfc_uid:
            vals["nfc_uid"] = nfc_uid
            vals["nfc_assigned_on"] = fields.Datetime.now()
            vals["nfc_assigned_by"] = self.env.user.id
        if qr_code:
            vals["qr_code"] = qr_code
        lot.write(vals)

        lot._create_trace_event(
            from_state=from_state,
            to_state="received",
            source_channel=source_channel,
            note=note or _("Unit received at warehouse."),
            location_id=location_id,
            nfc_uid=lot.nfc_uid,
            qr_code=lot.qr_code,
        )

        return {
            "status": "ok",
            "lot_id": lot.id,
            "serial_number": lot.name,
            "product": lot.product_id.display_name,
            "lifecycle_state": lot.lifecycle_state,
            "nfc_uid": lot.nfc_uid,
            "qr_code": lot.qr_code,
        }

    @api.model
    def rpc_get_trace(self, nfc_uid=False, serial_number=False, limit=100):
        """Public XML-RPC entrypoint returning lot header and chronological event payload."""
        domain = []
        if nfc_uid:
            domain = [("nfc_uid", "=", nfc_uid)]
        elif serial_number:
            domain = [("name", "=", serial_number)]
        else:
            raise ValidationError(_("Provide nfc_uid or serial_number."))

        lot = self.search(domain, limit=1)
        if not lot:
            return {"status": "not_found"}

        return self._traceability_service().get_trace_payload(lot=lot, limit=limit)
