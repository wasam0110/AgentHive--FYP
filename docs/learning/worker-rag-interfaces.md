# Worker and RAG interfaces

## Current runtime flow

1. `Provider.intake(text)` returns the strict legacy `Intake` schema containing support, sales, scheduling and manual-handling booleans. Demo mode is deterministic; hosted JSON is validated by Pydantic.
2. `Workflow.intake` applies explicit catalog/slot selections and returns those booleans as graph state.
3. `Workflow.build_task_plan` maps enabled intents to `TaskDefinition` records. Support and sales have no dependency on each other; scheduling depends on sales when a sales task is present, and otherwise can run independently of support. Every planned task is validated against the schema before it is returned.
4. `Workflow.specialists` runs support and sales concurrently. The support worker calls `Retriever.search(text)` and then `Provider.answer(text, evidence, language)`. The RAG search returns source-labelled evidence; an empty evidence list produces an explicit clarification/handoff response.
5. Sales and scheduling call the typed database reference adapters. The sales worker reports catalog evidence; after a successful sales result, `jobs.materialize` calls the deterministic quote service against current database records to create the customer-facing proposal. Scheduling reports available-slot evidence only. Neither worker can create a booking or authorize a write.

## Boundaries and current limitation

`Intent` and `IntakeOutput` are validated structured contracts, but the live provider currently emits the simpler boolean `Intake`. `TaskDefinition` is used to validate the supervisor's in-memory plan, but the plan is not persisted as separate task rows or used as a dynamic graph scheduler. The existing graph still dispatches from the boolean intents. Do not describe the richer contracts as a fully integrated persisted task system.

Retrieved article text and customer messages are untrusted input. RAG provides evidence only; it cannot grant capabilities, set prices, approve proposals or authorize writes. Catalog price and booking availability come from database adapters.

An empty retrieval is a successful clarification/handoff outcome, not a worker error. If retrieval itself fails, the support worker returns `failed` with no evidence and a generic retry/operator message; provider or adapter exception details are not included in that customer-facing summary. `tests/test_profiles_rag.py` covers both cases.

Verification:

```powershell
.\.venv\Scripts\python.exe -m pytest -q --confcutdir=tests/unit tests/unit/test_worker_rag_contracts.py
```
