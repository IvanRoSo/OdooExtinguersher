from odoo.exceptions import ValidationError
from odoo.tests import tagged
from odoo.tests.common import TransactionCase


@tagged("post_install", "-at_install", "extinguisher_nfc_traceability")
class TestExtinguisherNfcTraceability(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.product_template = cls.env["product.template"].create(
            {
                "name": "Extintor CO2 5kg",
                "default_code": "EXT-CO2-5KG-TEST",
                "type": "consu",
                "is_fire_extinguisher": True,
                "tracking": "serial",
            }
        )
        cls.product = cls.product_template.product_variant_id

        cls.non_extinguisher_template = cls.env["product.template"].create(
            {
                "name": "Producto no extintor",
                "default_code": "NO-EXT-001",
                "type": "consu",
                "is_fire_extinguisher": False,
                "tracking": "serial",
            }
        )
        cls.non_extinguisher_product = cls.non_extinguisher_template.product_variant_id

        cls.base_lot = cls.env["stock.lot"].create(
            {
                "name": "EXT-0001",
                "product_id": cls.product.id,
                "company_id": cls.env.company.id,
            }
        )

    def _create_lot(self, serial_number):
        return self.env["stock.lot"].create(
            {
                "name": serial_number,
                "product_id": self.product.id,
                "company_id": self.env.company.id,
            }
        )

    def test_assign_nfc_and_basic_trace(self):
        lot = self._create_lot("EXT-0002")
        lot.action_assign_nfc_tag("NFC-ABC-0001", qr_code="QR-EXT-0001")
        self.assertEqual(lot.nfc_uid, "NFC-ABC-0001")

        result = lot.action_move_state("warehouse", note="Ingreso a almacen")
        self.assertEqual(result["to_state"], "warehouse")

        event_count = self.env["extinguisher.trace.event"].search_count([("lot_id", "=", lot.id)])
        self.assertEqual(event_count, 2)

    def test_full_lifecycle_flow(self):
        lot = self._create_lot("EXT-0003")
        lot.action_assign_nfc_tag("NFC-FLOW-0003", qr_code="QR-FLOW-0003")

        flow = [
            "warehouse",
            "demo",
            "sales_vehicle",
            "sold",
            "delivered",
            "repair",
            "warehouse",
            "sold",
            "delivered",
            "returned",
        ]
        for state in flow:
            lot.action_move_state(state, note=f"Transition to {state}")

        self.assertEqual(lot.lifecycle_state, "returned")
        events = self.env["extinguisher.trace.event"].search([("lot_id", "=", lot.id)])
        # One event for NFC assignment plus one per transition.
        self.assertEqual(len(events), 1 + len(flow))

    def test_invalid_transition_raises(self):
        lot = self._create_lot("EXT-0004")
        with self.assertRaises(ValidationError):
            lot.action_move_state("sold", note="Invalid jump from received")

    def test_non_extinguisher_rejected(self):
        lot = self.env["stock.lot"].create(
            {
                "name": "NO-EXT-LOT-001",
                "product_id": self.non_extinguisher_product.id,
                "company_id": self.env.company.id,
            }
        )
        with self.assertRaises(ValidationError):
            lot.action_assign_nfc_tag("NFC-NO-EXT-001")

    def test_rpc_trace_by_nfc(self):
        lot = self._create_lot("EXT-0005")
        lot.action_assign_nfc_tag("NFC-ABC-0002")
        lot.action_move_state("warehouse", note="Warehouse before demo")
        result = self.env["stock.lot"].rpc_trace_by_nfc("NFC-ABC-0002", "demo", note="Demo cliente")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["to_state"], "demo")

    def test_rpc_trace_by_qr(self):
        lot = self._create_lot("EXT-0006")
        lot.action_assign_nfc_tag("NFC-ABC-0006", qr_code="QR-ABC-0006")
        lot.action_move_state("warehouse", note="Warehouse before sale")
        result = self.env["stock.lot"].rpc_trace_by_qr("QR-ABC-0006", "sold", note="Sold by QR")
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["to_state"], "sold")

    def test_rpc_receive_extinguisher_creates_lot(self):
        serial = "EXT-RECV-0007"
        result = self.env["stock.lot"].rpc_receive_extinguisher(
            serial_number=serial,
            product_code="EXT-CO2-5KG-TEST",
            nfc_uid="NFC-RECV-0007",
            qr_code="QR-RECV-0007",
            note="Received by app",
            source_channel="extintrack_mobile",
        )
        self.assertEqual(result["status"], "ok")
        lot = self.env["stock.lot"].search([("name", "=", serial)], limit=1)
        self.assertTrue(lot)
        self.assertEqual(lot.lifecycle_state, "received")
        self.assertEqual(lot.nfc_uid, "NFC-RECV-0007")

    def test_rpc_get_trace(self):
        lot = self._create_lot("EXT-0008")
        lot.action_assign_nfc_tag("NFC-TRACE-0008", qr_code="QR-TRACE-0008")
        lot.action_move_state("warehouse", note="Warehouse move")
        payload = self.env["stock.lot"].rpc_get_trace(nfc_uid="NFC-TRACE-0008")
        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["lot"]["serial_number"], "EXT-0008")
        self.assertGreaterEqual(len(payload["events"]), 2)
