from odoo import _, fields, models
from odoo.exceptions import ValidationError

from .constants import ALLOWED_TRANSITIONS, LIFECYCLE_STATES


class ExtinguisherTraceabilityService(models.AbstractModel):
    _name = "extinguisher.traceability.service"
    _description = "Extinguisher Traceability Domain Service"

    def _validate_extinguisher_lot(self, lot):
        """Guard clause used by all write paths that affect extinguisher lifecycle."""
        lot.ensure_one()
        if not lot.product_id.product_tmpl_id.is_fire_extinguisher:
            raise ValidationError(
                _(
                    "Product '%s' is not marked as a fire extinguisher. "
                    "Enable 'Is Fire Extinguisher' on the product first."
                )
                % lot.product_id.display_name
            )

    def _validate_transition(self, lot, to_state):
        """Validate target state and allowed transition matrix."""
        lot.ensure_one()
        valid_states = {state[0] for state in LIFECYCLE_STATES}
        if to_state not in valid_states:
            raise ValidationError(_("Invalid lifecycle state '%s'.") % to_state)

        allowed = ALLOWED_TRANSITIONS.get(lot.lifecycle_state, set())
        if to_state not in allowed:
            raise ValidationError(
                _(
                    "Invalid transition from '%(from)s' to '%(to)s'. Allowed: %(allowed)s"
                )
                % {
                    "from": lot.lifecycle_state,
                    "to": to_state,
                    "allowed": ", ".join(sorted(allowed)) or "none",
                }
            )

    def create_trace_event(
        self,
        lot,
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
        """Persist immutable audit row for each lifecycle operation."""
        lot.ensure_one()
        # Trace rows are append-only; callers must never mutate historical events.
        self.env["extinguisher.trace.event"].create(
            {
                "lot_id": lot.id,
                "from_state": from_state,
                "to_state": to_state,
                "source_channel": source_channel or "other",
                "event_datetime": fields.Datetime.now(),
                "user_id": self.env.user.id,
                "location_id": location_id or False,
                "partner_id": partner_id or False,
                "commercial_vehicle_ref": commercial_vehicle_ref or False,
                "nfc_uid": nfc_uid or False,
                "qr_code": qr_code or False,
                "note": note or False,
            }
        )

    def assign_nfc_tag(self, lot, nfc_uid, qr_code=False):
        """Assign hardware identifiers and create a same-state audit event."""
        lot.ensure_one()
        self._validate_extinguisher_lot(lot)

        if not nfc_uid:
            raise ValidationError(_("NFC UID is required."))

        vals = {
            "nfc_uid": nfc_uid,
            "nfc_assigned_on": fields.Datetime.now(),
            "nfc_assigned_by": self.env.user.id,
        }
        if qr_code:
            vals["qr_code"] = qr_code

        lot.write(vals)
        self.create_trace_event(
            lot=lot,
            from_state=lot.lifecycle_state,
            to_state=lot.lifecycle_state,
            source_channel="odoo_ui",
            note=_("NFC tag assigned."),
            nfc_uid=nfc_uid,
            qr_code=qr_code or lot.qr_code,
        )
        return True

    def move_state(
        self,
        lot,
        to_state,
        note=False,
        source_channel="odoo_ui",
        location_id=False,
        partner_id=False,
        commercial_vehicle_ref=False,
    ):
        """Apply lifecycle state transition and audit metadata update."""
        lot.ensure_one()
        self._validate_extinguisher_lot(lot)

        if to_state == lot.lifecycle_state:
            raise ValidationError(_("The unit is already in state '%s'.") % lot.lifecycle_state)

        self._validate_transition(lot, to_state)

        from_state = lot.lifecycle_state
        lot.write(
            {
                "lifecycle_state": to_state,
                "last_trace_datetime": fields.Datetime.now(),
                "last_trace_user_id": self.env.user.id,
            }
        )

        self.create_trace_event(
            lot=lot,
            from_state=from_state,
            to_state=to_state,
            source_channel=source_channel,
            note=note,
            location_id=location_id,
            partner_id=partner_id,
            commercial_vehicle_ref=commercial_vehicle_ref,
            nfc_uid=lot.nfc_uid,
            qr_code=lot.qr_code,
        )

        return {
            "lot_id": lot.id,
            "serial": lot.name,
            "from_state": from_state,
            "to_state": to_state,
        }

    def get_trace_payload(self, lot, limit=100):
        """Build integration-friendly payload for mobile or external consumers."""
        lot.ensure_one()
        events = self.env["extinguisher.trace.event"].search_read(
            [("lot_id", "=", lot.id)],
            [
                "event_datetime",
                "to_state",
                "source_channel",
                "user_id",
                "location_id",
                "partner_id",
                "commercial_vehicle_ref",
                "nfc_uid",
                "qr_code",
                "note",
            ],
            order="event_datetime desc, id desc",
            limit=limit,
        )
        return {
            "status": "ok",
            "lot": {
                "id": lot.id,
                "serial_number": lot.name,
                "product": lot.product_id.display_name,
                "nfc_uid": lot.nfc_uid,
                "qr_code": lot.qr_code,
                "lifecycle_state": lot.lifecycle_state,
            },
            "events": events,
        }
