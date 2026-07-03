# Operations Runbook - ExtinTrack

## Objective

Provide a practical operation guide for functional teams, support, and rollout leads.

## Roles

- ExtinTrack User
  - Can consult extinguisher units.
  - Can review lifecycle status and metadata.
- ExtinTrack Manager
  - Full lifecycle event management.
  - Supervises exception handling and audits.

## Daily Flow

1. Receiving
- Register or update incoming extinguisher with `rpc_receive_extinguisher`.
- Confirm state is `received`.

2. NFC/QR Binding
- Bind identifiers with `rpc_register_nfc`.
- Verify uniqueness of NFC/QR.

3. Lifecycle Tracking
- Move state from mobile scanner by NFC (`rpc_trace_by_nfc`) or QR (`rpc_trace_by_qr`).
- Allowed transitions are validated by backend policy.

4. Trace Review
- Retrieve complete audit with `rpc_get_trace`.
- Confirm chronology and source channel integrity.

## Incident Playbook

### A) Invalid transition fault
- Cause: destination not allowed by current state.
- Action:
  1. Read current state with `rpc_get_trace`.
  2. Apply required intermediate transition.
  3. Retry operation.

### B) Unknown NFC/QR fault
- Cause: token not mapped to any unit.
- Action:
  1. Validate scanner input.
  2. Check serial registration.
  3. Bind token using `rpc_register_nfc` if needed.

### C) Product not marked as extinguisher
- Cause: master data misconfiguration.
- Action:
  1. Open product template.
  2. Enable flag Is Fire Extinguisher.
  3. Retry receiving/binding flow.

## Deployment Checklist

- [ ] Module upgraded on target DB.
- [ ] Security groups assigned to users.
- [ ] Mobile source channel uses `extintrack_mobile`.
- [ ] XML-RPC credentials rotated and validated.
- [ ] Smoke test completed on receiving + tracing + history retrieval.

## Post-Deployment Validation

- Unit appears under ExtinTrack menu.
- Lifecycle events visible in list/form.
- Tests pass on CI or staging DB before production rollout.
