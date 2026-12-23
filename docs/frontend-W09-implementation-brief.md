# Asad W09: Frontend Implementation Brief and Test Plan

**Owner:** Asad
**Status:** Week 9 API/fixture verification and implementation brief; no frontend UI is claimed.
**Baseline:** `main` at `bc5b79a` (2026-12-22).
**Scope:** Prepare the W10 frontend foundation and verify that current synthetic interaction fixtures still match the backend API.

## Implementation brief for the frontend phase

Build the planned authenticated chat simulator and operations views against the existing `/api/v1` REST API. Treat persisted API responses as authoritative; do not create a second source of truth in browser state. The frontend is a simulator over synthetic data, not a production customer portal. Backend permissions and policy remain authoritative even when the UI hides a control.

Before scaffolding, confirm the frontend framework, supported Node version, package manager, and CI commands with the team. Next.js and TypeScript are identified as planned technologies, but this repository baseline has no frontend source tree or package manifest; do not imply those tools are already configured.

### Required client behavior

- Restore and end sessions through `/auth/login`, `/auth/me`, and `/auth/logout`. Keep the `HttpOnly` session cookie in the browser; send the returned CSRF token and browser `Origin` on authenticated mutations.
- Load `/profile`, `/reference-data`, `/overview`, conversation list/detail, proposal queue, and trace data from the server. Use returned IDs, prices, slots, currency, timezone, terminology, and capabilities; never hardcode authoritative values.
- Keep an unsent message as a local draft. Submit the same body with the same `Idempotency-Key` after a timeout; show `202` as queued/processing, then recover state through conversation detail and trace.
- Bind consent and administrator decisions to the current proposal version. Keep customer consent separate from admin approval; reload on `409`; do not retry an approval blindly.
- Show an action as complete only when the persisted proposal and execution receipt establish success. Mark staff-performed customer confirmation as simulated consent.
- Show distinct loading, empty, denied, conflict, and service-error states. Keep drafts on failure and never convert an error into empty data or success.
- Render only safe trace summaries and allowlisted evidence. Do not expose raw trace details, credentials, or hidden model reasoning.
- Apply the W06 accessibility/localization checklist, including keyboard use, responsive layouts, English/Roman Urdu LTR, Urdu RTL, and mixed-direction user content.

### Current implementation boundaries

- The backend exposes session, profile/reference-data, conversation, trace, overview, confirmation, approval, and refresh routes. The fixture request paths and body fields are checked against the generated OpenAPI document by `tests/test_frontend_api_contract.py`.
- The support-plus-quote fixture's current API-supported path is exercised through the authenticated API and synthetic SQLite data, including consent, admin approval, and the simulated receipt.
- The sensitive-request fixture describes rejected/expired branches; backend safety behavior is covered in `tests/test_approvals.py`. The mixed-language clarification interaction remains **target-only**: the deterministic backend does not persist a clarification question or follow-up state. Do not fabricate that response in the UI.
- No frontend app, API client, rendered screen, browser journey, production integration, or hosted deployment is established by this Week 9 work.

## Frontend test plan

Keep all routine tests deterministic and use synthetic accounts/data. The test categories below are acceptance requirements for the frontend work; only the Week 9 API/fixture checks and existing backend tests are claimed as run.

| Layer | Cases to cover | Pass condition |
|---|---|---|
| API client | Cookie session restore/logout; CSRF and `Origin`; methods, paths, request fields; `202`; idempotent retry; error mapping | Requests follow the reviewed API contract; failed requests do not create success-shaped state or lose drafts. |
| Components | Conversation list/detail; waiting/loading/empty/error; proposal version/expiry; separate consent and admin controls; receipt; safe trace/evidence | Displayed state comes from API data, decisions remain version-bound, and no completion appears without a receipt. |
| Role and capability behavior | Customer/operator/admin/evaluator sessions; Profile A/B labels/currency/timezone; disabled booking and absent slots | UI affordances match returned role/profile data; backend denials remain visible and authoritative. |
| Browser journey: support plus quote | Create conversation; load choices; submit; recover detail/trace; confirm; approve | Dynamic catalog/slot values are used; confirmation and approval are distinct; simulated receipt is shown only after backend success. |
| Browser journey: rejected/expired | Reject with reason; attempt stale/expired approval; reload current state | Rejection has no receipt; stale/expired action is not retried or shown as successful. |
| Recovery and safety | Reload detail/trace after disconnect; same-key retry; changed-body key conflict; duplicate approval | Persisted state returns without duplicate runs or mutations. |
| Accessibility/localization | Keyboard/focus, accessible labels, non-color status, narrow/wide layouts, Urdu RTL, Roman Urdu LTR, mixed-direction text | Implemented controls meet `docs/frontend-W06-accessibility.md`; record manual browser/screen-reader checks separately. |

### Week 9 API/fixture checks

- The contract test walks the supported and target-only fixture requests, matches each method/path to the backend OpenAPI routes, checks successful documented status codes, validates request-body property names, and verifies declared fixture headers.
- The support-plus-quote contract test uses the real API routes, current seeded reference data, demo workflow, and disposable SQLite test database. It compares response states with the fixture through proposal consent, admin approval, and simulated service-request/booking receipt creation.
- A fixture-driven test exercises the rejection and expired-offer branches, including required rejection state, expired flag, conflict response, and no service-request or booking mutation.
- Existing backend approval/workflow tests cover rejection reasons, expiry, stale terms, authorization, duplicate execution, booking conflicts, and pending-approval recovery. These backend checks do not substitute for a future browser suite.
- All API tests use synthetic data and the deterministic demo provider; no live model, production database, real customer, or external business system is used.
- The focused verification command `pytest -q tests/test_frontend_api_contract.py tests/unit/test_frontend_journey_fixtures.py tests/test_auth.py tests/test_approvals.py tests/test_workflow.py tests/test_overview_models.py` passed (40 tests) in a disposable Python 3.12 Docker container with the pinned requirements. Ruff, Python compilation, fixture JSON parsing, and whitespace checks passed. The local Python 3.9.6 environment lacks FastAPI, so the dependency-complete container was used.
- These checks establish backend/API behavior with synthetic SQLite fixtures only; they do not establish a frontend, browser journey, production integration, or external deployment.
