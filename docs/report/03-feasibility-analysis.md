# Chapter 3 — Feasibility Analysis

Status: Draft assumptions to validate. Shizza consolidates estimates supplied by all owners.

## 3.1 Technical feasibility

Planned stack: FastAPI, LangGraph, PostgreSQL, ChromaDB and Next.js. Verify supported versions, developer-machine capacity and provider access. Demonstrate the smallest complete workflow before expanding.

## 3.2 Economic feasibility

The following are planning scenarios, not provider quotes or measured usage. The PRD's future evaluation target is 150 development plus 30 holdout cases, three configurations, and up to three repetitions: `180 × 3 × 3 = 1,620` attempted cases. The token figures below are illustrative per-case assumptions and must be replaced with logged usage from a pilot.

| Scenario | Assumed input / output tokens per attempted case | Total input / output tokens for 1,620 cases | Estimated hosted-model cost |
|---|---|---|---|
| Low | 4,000 / 1,000 | 6.48M / 1.62M | Unknown until provider, model, and dated rates are selected |
| Planning | 10,000 / 2,000 | 16.2M / 3.24M | Unknown until provider, model, and dated rates are selected |
| High | 20,000 / 5,000 | 32.4M / 8.1M | Unknown until provider, model, and dated rates are selected |

For a selected provider, calculate cost as `(input_tokens / 1,000,000 × input_rate) + (output_tokens / 1,000,000 × output_rate)`, recording the rate source and date. Embedding volume/rates, hosting, storage, electricity, and existing equipment costs are not estimated because the corpus, provider, deployment target, and local cost data are not confirmed. Actual project spend remains unreported, not zero.

Separate existing equipment from new project spending. Do not treat unknown costs as zero.

## 3.3 Operational feasibility

Assess whether the demo users can understand offers, evidence and approval decisions. Plan short observed user journeys; no usability results have been collected yet.

## 3.4 Schedule feasibility

See ../planning/FYP-I-plan.md. The initial plan assumes 24 sessions per person at approximately 3–4 focused hours each: 72–96 planned hours per person, or 288–384 across four members. These are planning estimates, not recorded attendance or actual effort. The schedule still uses a 7 January feature-integration target and 15 January internal completion target; neither is an official submission date. As of 2026-12-19, Shizza's W01–W08 entries remain open or pending review, so the original schedule is at risk. Exam dates, remaining member capacity, supervisor-approved milestones, and any revised dates have not been supplied. Do not treat catch-up work as attendance or silently move dates; obtain team/supervisor agreement before revising schedule files. Supervisor meetings remain separate.

## 3.5 Summary

Feasibility is provisional until environment, budget, workload and supervisor scope are confirmed.
