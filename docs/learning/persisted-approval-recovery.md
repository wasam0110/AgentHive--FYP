# Persisted approval recovery

## User flow

1. A customer message is processed and its worker outcome, proposal, messages, and traces are committed to the database.
2. The conversation waits for customer consent. A later API request can read this state from another app instance.
3. Customer consent records a version-bound decision and moves the conversation to `waiting_admin`.
4. After another app-instance restart, an authorized administrator can read the waiting state, revalidate the proposal and consent, and approve it.
5. The executor writes the simulated service request and receipt transactionally. Replaying the approval returns the existing receipt instead of repeating the mutation.

## Existing implementation

- `backend/services/jobs.py::materialize` commits worker results in `Run.checkpoint` and writes the proposal, messages, and traces before the run is marked complete.
- `backend/services/approvals.py::confirm` validates the proposal version and persists the customer decision and waiting state.
- `backend/services/approvals.py::decide` checks authorization, consent, expiry and current proposal terms before recording a result and receipt.
- REST reads in `backend/api/conversations.py` and `backend/api/operations.py` expose database state; the in-memory LangGraph instance is not the recovery source.

This keeps the database as the authoritative record and avoids a second workflow checkpoint store. A persistent LangGraph checkpointer is a possible later alternative, but would duplicate state for the current flow, where read-only work is complete before customer/admin waiting begins.

## Verification

`tests/test_workflow.py::test_pending_approval_resumes_after_restart_without_losing_completed_work` covers recovery of both customer and admin waiting states across app instances, preservation of completed worker results, and receipt replay without a second mutation.

Run:

```powershell
python -m pytest -q -p no:cacheprovider tests/test_workflow.py tests/test_approvals.py
python -m ruff check tests/test_workflow.py tests/test_approvals.py
```

On 2026-12-25, the focused workflow/approval tests passed (21 tests), the full suite passed (113 tests), and full-repository Ruff passed. Verification used synthetic SQLite and deterministic fixtures. No live provider, PostgreSQL, connected browser journey, or remote CI run is claimed. This W09 entry records additional test coverage of existing shared behavior, not new production implementation.
