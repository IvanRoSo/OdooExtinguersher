# Security Gate - ExtinTrack

## Scope

Security review baseline for ExtinTrack lifecycle traceability module.

## Access Control

- Groups:
  - ExtinTrack User
  - ExtinTrack Manager
- ACL model covered:
  - `extinguisher.trace.event`
- Rule isolation:
  - events constrained to user company set via `lot_id.company_id`.

## Backend Enforcement

Business validations are server-side and cannot be bypassed by UI-only changes:

- extinguisher eligibility check on write paths,
- lifecycle transition matrix enforcement,
- explicit ValidationError for non-compliant requests.

## Integration Surface

Exposed XML-RPC methods are intentionally narrow and domain-specific:

- register token,
- trace by NFC/QR,
- receive unit,
- fetch trace payload.

No generic unrestricted write endpoint is exposed.

## OWASP-Oriented Quick Review

- Broken Access Control: mitigated with groups + ACL + company rule.
- Injection: ORM-based domains and write operations only.
- Security Misconfiguration: controlled source channels and strict transition validation.
- Identification/Auth Failures: relies on Odoo auth/session for XML-RPC user context.
- Logging/Monitoring: immutable event rows form operational audit trail.

## Residual Risks

- XML-RPC endpoint family is deprecated in Odoo 19 roadmap horizon; migration plan to JSON-2 API is recommended.
- Credentials used by mobile integrations must be rotated and least-privilege scoped.

## Gate Result

- Status: PASS
- Conditions:
  - keep company rule enabled,
  - keep manager-only event write access,
  - preserve backend transition validation in service layer.
