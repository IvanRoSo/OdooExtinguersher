# XML-RPC Contract - ExtinTrack Mobile

## Authentication

Use standard Odoo XML-RPC authentication against `/xmlrpc/2/common` and `/xmlrpc/2/object`.

## Model

All calls are executed on model `stock.lot`.

## Methods

### 1) rpc_register_nfc

Purpose: bind NFC/QR identifiers to an existing serialized unit.

Inputs:
- `serial_number` (str, required)
- `nfc_uid` (str, required)
- `qr_code` (str, optional)

Output:
- `status` = `ok`
- `lot_id`
- `serial_number`
- `nfc_uid`
- `qr_code`

### 2) rpc_trace_by_nfc

Purpose: perform lifecycle transition from scanned NFC tag.

Inputs:
- `nfc_uid` (str, required)
- `to_state` (str, required)
- `note` (str, optional)
- `source_channel` (str, optional, default `extintrack_mobile`)
- `location_id` (int, optional)
- `partner_id` (int, optional)
- `commercial_vehicle_ref` (str, optional)

Output:
- `status` = `ok`
- `lot_id`
- `serial`
- `from_state`
- `to_state`
- `nfc_uid`

### 3) rpc_trace_by_qr

Purpose: perform lifecycle transition from scanned QR code.

Inputs:
- `qr_code` (str, required)
- `to_state` (str, required)
- `note` (str, optional)
- `source_channel` (str, optional, default `extintrack_mobile`)
- `location_id` (int, optional)
- `partner_id` (int, optional)
- `commercial_vehicle_ref` (str, optional)

Output:
- `status` = `ok`
- `lot_id`
- `serial`
- `from_state`
- `to_state`
- `qr_code`

### 4) rpc_receive_extinguisher

Purpose: create or refresh incoming extinguisher lot in `received` state.

Inputs:
- `serial_number` (str, required)
- `product_code` (str, required)
- `nfc_uid` (str, optional)
- `qr_code` (str, optional)
- `location_id` (int, optional)
- `note` (str, optional)
- `source_channel` (str, optional, default `xmlrpc`)

Output:
- `status` = `ok`
- `lot_id`
- `serial_number`
- `product`
- `lifecycle_state`
- `nfc_uid`
- `qr_code`

### 5) rpc_get_trace

Purpose: retrieve header + event history for a unit.

Inputs:
- `nfc_uid` (str, optional)
- `serial_number` (str, optional)
- `limit` (int, optional, default 100)

Output when found:
- `status` = `ok`
- `lot` (header object)
- `events` (list ordered by `event_datetime desc, id desc`)

Output when not found:
- `status` = `not_found`

## Error Model

Business errors are raised as `ValidationError` and returned by Odoo XML-RPC as fault responses.

Typical faults:
- serial/NFC/QR not found,
- invalid lifecycle transition,
- product not marked as extinguisher,
- invalid destination state.

## Recommended Client Behavior

- Treat lifecycle transitions as non-idempotent operations.
- Cache `lot_id` locally for short sessions, but re-query before critical writes.
- Always show backend validation fault details to field operators.
- Use `extintrack_mobile` as the canonical source channel.
