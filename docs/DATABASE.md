# Database guide

This document describes storage responsibilities for the proposal and controlled
execution flow. The shared relational schema defines proposal, decision, request, booking
and receipt records; `backend/services/approvals.py` implements the authorized sandbox
executor that uses them.

| Record | Purpose | Required safety boundary |
|---|---|---|
| `proposals` | Store the exact action terms, `proposal_version`, profile/policy fingerprints and expiry | A changed price, slot, payload or expiry creates a new version |
| `decisions` | Append customer-consent and administrator-approval decisions | Each decision records the proposal ID, exact version, actor and decision time |
| `service_requests` / `bookings` | Store the controlled business mutation | Writes occur in one transaction after final permission, price, availability and expiry checks |
| `receipts` | Store the canonical result of an execution | One receipt per proposal; a repeated successful admin approval returns that canonical receipt |

Amounts are represented as decimal strings at the contract boundary and calculated with
`Decimal`; binary floating-point values are not authoritative for money. Proposal records
retain the profile and policy versions used to produce them, so a later configuration
change triggers revalidation instead of silently changing historical terms.

The executor does not trust a decision merely because it exists. The approval service
checks ownership and admin role, the exact proposal version, consent, current quote and
expiry before writing. Service-request and optional booking records, the receipt,
decision/trace and completed conversation response are committed in the surrounding
database transaction. A failure during flush rolls those writes back together.
Unique proposal constraints prevent duplicate service requests, and a unique slot
constraint prevents competing bookings from both committing. Message submission has a
separate `(conversation_id, request_key)` idempotency constraint; there is no distinct
executor request-idempotency field in the receipt schema.

The committed synthetic application connects quote calculation, proposal revalidation,
customer consent, administrator decisions, sandbox execution and receipt replay. As
rechecked on 18 December 2026, tests cover duplicate approvals and competing bookings
against SQLite. PostgreSQL transaction isolation and external production adapters remain
unverified; the sandbox does not charge real payments or create an external booking.
