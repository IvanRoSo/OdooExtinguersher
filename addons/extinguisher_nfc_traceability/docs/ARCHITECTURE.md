# Architecture - Extinguisher NFC Traceability

## Scope

This module implements end-to-end traceability for serialized fire extinguishers using NFC/QR identifiers and lifecycle event history.

## Design Principles

- SOLID-first implementation.
- Domain logic isolated from transport layer (XML-RPC/UI).
- Append-only audit trail for trace events.
- Multi-company safe access controls.

## Layered Structure

1. Domain Model Layer
- `stock.lot` extension:
  - lifecycle state,
  - NFC/QR identifiers,
  - last trace metadata.
- `extinguisher.trace.event`:
  - immutable lifecycle event rows.

2. Domain Service Layer
- `extinguisher.traceability.service`:
  - extinguisher eligibility validation,
  - transition matrix validation,
  - event creation,
  - payload serialization for integrations.

3. Integration Layer
- XML-RPC entrypoints in `stock.lot`:
  - `rpc_register_nfc`
  - `rpc_trace_by_nfc`
  - `rpc_trace_by_qr`
  - `rpc_receive_extinguisher`
  - `rpc_get_trace`

4. Presentation Layer
- Product form extension with extinguisher flag.
- Stock lot form and search enhancements.
- Dedicated menu/actions for units and lifecycle events.

## Key Decisions

- Transition rules are centralized in constants + service validation.
- RPC methods delegate business behavior to the service.
- Source channel default for mobile traffic is `extintrack_mobile`.
- Legacy source value `flutter` is retained for backward compatibility.

## Security Model

- Functional groups:
  - Extinguisher NFC User
  - Extinguisher NFC Manager
- ACL:
  - Users: read-only event access.
  - Managers: full event CRUD.
- Record rule:
  - company isolation for trace events.

## Extension Points

Recommended extension point is the domain service:

- Override `move_state` for custom workflows.
- Override `create_trace_event` for enriched telemetry.
- Override `get_trace_payload` for custom API contracts.

Avoid overriding RPC methods unless transport requirements change.

## Operational Notes

- Compatible with Odoo 19 field model (`product.template.type`).
- SQL uniqueness uses `models.Constraint` declarations.
- View inherit xpaths are anchored to stable base nodes.
