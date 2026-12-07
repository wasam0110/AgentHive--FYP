# Asad W07: Screen Flow, API Data, and Overview Review

**Owner:** Asad  
**Status:** Standalone review; frontend and live browser integration remain unimplemented.  
**Reviewed against:** `main` at `74e6023`, `docs/PRD.md`, `docs/API.md`, the W04/W05/W06 interface documents, current API routes, and synthetic demo journeys.

## Screen flow checked against current routes

1. **Session and business context:** sign in, restore the session with `/auth/me`, then load `/profile` and `/reference-data`. The server session determines identity and permissions; profile capabilities only affect display and available choices.
2. **Overview and conversation list:** staff/evaluator roles can read `/overview`; customers cannot. Overview counts are conversation counts. `status_counts` is dynamic, `pending` means unexpired proposals awaiting administrator action, and empty aggregates are valid.
3. **Chat and recovery:** create a conversation and use its returned `id`. Keep a draft local until message submission returns `202`; show queued/processing, then recover persisted messages and proposals from detail and trace through REST. A timeout retry uses the same body and idempotency key.
4. **Proposal and decision:** render the exact server payload, version, expiry, and current status. Customer consent and administrator approval are separate. A staff-run customer step must be labelled simulated. Reload after a conflict or expiry before offering another decision.
5. **Completion and trace:** show an action as successful only after the approval response includes its receipt. Rejection has no receipt. Trace output is a safe summary plus allowlisted evidence; do not render arbitrary `details`.

The W04 `mock_conversation_detail` and task-shaped sketch are conceptual only:
the live detail route returns messages and proposals, while trace rows are
available from the trace route. The W05 fixtures remain synthetic interactions,
not captured server responses. The mixed-language clarification journey is
still target-only until the backend persists clarification and follow-up state.

## Resolved contract points

| Topic | Current decision |
|---|---|
| Overview status buckets | Use the live dynamic `status_counts`; absent known states may display as zero, while unknown statuses remain visible. The W02 fixed-bucket helper remains standalone and is not wired into the route. |
| Overview pending values | `pending` and `oldest_pending` describe unexpired `awaiting_admin` proposals, not proposals waiting for customer consent. |
| Proposal lifecycle | `awaiting_customer`, `awaiting_admin`, `executing`, `succeeded`, and `rejected` are proposal statuses. Expiry is the separate `expired` flag on an open proposal, not a proposal status. |
| Success evidence | A successful approval includes a receipt. Rejected, waiting, and expired proposals do not establish execution; display completion only from persisted outcome/receipt data. |
| Trace display | The API returns trace `sequence`, `agent`, `status`, `summary`, and `details`; only safe, allowlisted summary/evidence fields belong in the UI. |

These are UI-consumer decisions based on current backend behavior; no shared
backend contract or endpoint was changed. A future backend state/schema change
requires this mapping and the fixtures to be reviewed again.

## Overview regression checks

Added focused API tests for preserving an unknown status bucket and excluding a
conversation assigned to a different business from the authenticated user's
overview. The existing route already implements these behaviors; the tests pin
the W05 client contract and business-scope boundary.

## Verification boundary

Source review, `git diff --check`, Ruff, and the three standard-library overview
unit tests passed. The local Python 3.9 virtual environment lacks FastAPI, so the
focused API suite was run in a temporary Python 3.12 container with the
repository requirements: `pytest -q tests/test_auth.py` passed all 12 tests,
including the two new regression cases. This review does not establish a
rendered screen, live browser journey, real customer workflow, screen-reader
result, or integrated frontend.
