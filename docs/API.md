# Frontend/API screen contract

**Status:** W01 design draft; not an implemented API or frontend.

This draft maps the committed shared contracts to Asad's chat, approval and trace
screens. Its source of truth is `backend/schemas/contracts/`; the sample amounts
in those files are illustrative and must never become production defaults. The
original design baseline had no API router or frontend client. As of 2026-11-17,
`main` includes backend routes, including `/api/v1/overview`, but not a connected
frontend API client. This document remains a design contract, not evidence that
the proposed screens are implemented.

## Data shown by the screens

| Screen data | Shared contract fields | UI rule |
|---|---|---|
| Conversation list and chat | `conversation_id`, `status`, `language_preference`, `created_at`, `updated_at`; messages use `message_id`, `sender`, `content`, `language`, `created_at` | Treat IDs and status as server state. Keep an unsent message draft local; sending it does not mean it was accepted or completed. |
| Task progress and trace | `run_id`, trace `sequence`, `agent`, `status`, `summary`, `created_at`; trace details may contain evidence | Show safe summaries and allowlisted evidence sources, not raw trace details or hidden model reasoning. An absent result is not a successful result. |
| Approval detail | `proposal_id`, `proposal_version`, `action_type`, typed `payload`, confirmation/approval requirements, policy/profile versions and expiry; decisions identify actor, decision type and the same proposal version | Customer consent and administrator approval are distinct decisions. A changed proposal version invalidates earlier decisions. |
| Business context | `display_name`, `currency`, `timezone`, `terminology`, and enabled `capabilities` | Use configured display values. A visible capability is not authorization to call an action. |

The W05 REST client binding, current request/response shapes, acceptance cases,
and synthetic journey fixtures are documented in
[Asad's W05 API client contract](frontend-W05-api-client.md). That contract
reflects current routes and explicitly marks the mixed-language clarification
journey as blocked on backend support; it does not claim a frontend is integrated.
Every changed proposal version requires fresh review and consent.

The shared contracts require the backend to bind customer and business identity.
A customer ID or role displayed or selected in a screen is not proof of identity;
every read and action must be authorized by the backend.

## Operations overview counts

The live `/api/v1/overview` response is defined in
[Asad's W05 API client contract](frontend-W05-api-client.md). It counts
conversation records, not tasks or messages, and returns a dynamic
`status_counts` object: statuses with no records may be absent, and a status not
known to the current UI must not be discarded. The following fixed-bucket shape
is the earlier W02 standalone proposal, not the live route contract:

```json
{
   "total": 0,
   "status_counts": {
      "queued": 0,
      "running": 0,
      "waiting_customer": 0,
      "waiting_admin": 0,
      "partially_completed": 0,
      "completed": 0,
      "failed": 0,
      "cancelled": 0
   }
}
```

The live route's `total` equals the sum of its returned `status_counts`.
`queued` has not started processing;
`running` is being processed; `waiting_customer` or `waiting_admin` is paused for
that decision; `partially_completed` has resolved some but not all intents;
`completed` means every intent has a documented final disposition, not that every
requested action succeeded; `failed` could not reach a valid final disposition;
and `cancelled` was stopped before completion. These meanings follow the shared
conversation contract. The live route preserves unknown stored statuses in its
dynamic counts; only the separate W02 helper rejects an unknown status.

The pure W02 aggregator has no database, network, or authorization side effects.
The authenticated, role-checked and business-scoped route in
`backend/api/operations.py` intentionally returns dynamic status buckets and does
not call that helper. The UI may show absent known statuses as zero, but must
preserve unknown statuses. Overview `pending` and `oldest_pending` refer to
unexpired proposals awaiting administrator action; they do not count customer
consent requests.

## Screen journeys

1. **Chat:** show the active conversation and persisted messages. For the shared
   complaint-plus-quote sample, show the support task and its evidence separately
   from the service-request clarification. If the catalog item is missing, ask
   for it rather than inventing a quote.
2. **Approval:** show the exact proposal terms, expiry and version. Keep customer
   confirmation separate from administrator approval, and show pending,
   rejected, expired and executed outcomes distinctly. `completed` does not mean
   every requested action succeeded.
3. **Trace:** follow the conversation/run/task identifiers and display task
   status, worker, safe summary and evidence source. A failed or missing worker
   result must remain visible as a failure or pending state, not a fabricated
   success.

## Low-fidelity screen layouts (W01-B)

These sketches show information hierarchy only. They are not rendered UI or an
API implementation.

### Chat

```text
+----------------------+---------------------------+----------------------+
| Conversations        | Active conversation       | Tasks and evidence   |
| [status] title       | Customer / status         | Task status          |
| [status] title       | Message history           | Safe summary         |
|                      | Clarification if needed   | Source IDs / excerpts|
|                      | Local draft       [Send]  | Waiting state        |
++----------------------+---------------------------+----------------------+
```

### Approval

```text
+----------------------+-----------------------------------------------+
| Approval queue       | Exact proposal, version, terms and expiry     |
| Pending              | Proposal payload and supporting evidence      |
| Expired              | Customer confirmation: accepted / pending     |
| Rejected             | Administrator decision: pending / recorded    |
|                      | Reject reason or approve/reject controls       |
++----------------------+-----------------------------------------------+
```

### Trace

```text
+----------------------+-----------------------------------------------+
| Runs and tasks       | Selected task details                         |
| Run status           | Timestamp / worker / task status               |
| Task status          | Safe result summary                            |
|                      | Evidence source IDs and excerpts               |
|                      | Failure or waiting reason, when present        |
++----------------------+-----------------------------------------------+
```

The approval layout keeps customer consent distinct from administrator
approval, both tied to the displayed proposal version. The trace layout shows
evidence and failure/waiting states, never hidden model reasoning or inferred
success.

## State and open integration questions

Loading, empty, permission-denied and service-error states need distinct UI
states. Empty data is not an error, and an authorization error must not be
relabelled as an empty list. Form selections and drafts are local state; saved
conversations, proposals, decisions and receipts are server state.

The backend now contains authentication, role enforcement and overview
aggregation. The frontend API client and its response mapping remain unimplemented.
Use the current dynamic `status_counts` response from W05, not the earlier W02
fixed-bucket proposal. Do not infer cookie/CSRF behavior or permission from this
screen draft. Proposal status and receipt display requirements are recorded in
the [W07 screen/API review](frontend-W07-review.md).
