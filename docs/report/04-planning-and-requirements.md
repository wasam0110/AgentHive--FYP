# Chapter 4 — System Planning and Requirements

Status: Requirements draft. Shizza consolidates; all module owners review.

## 4.1 Non-functional requirements

### Performance

Measure response and processing time separately from human waiting. PRD targets are goals, not observed results.

### Availability and reliability

Stored conversations remain viewable during provider failures. Persist waiting state and prevent repeated side effects after retries. Verify a basic restart scenario during FYP-I.

### Capacity and scalability

One configured business at a time is the baseline. Record tested concurrency and hardware; do not claim production scale.

### Maintainability and manageability

Use typed interfaces, focused modules, reproducible setup, meaningful tests and clear operational errors.

### Security

Enforce authentication, ownership, role checks, proposal versioning, consent and approval in backend code. Do not expose credentials or unnecessary personal data in traces.

## 4.2 Functional requirements

| ID | Requirement | FYP-I evidence needed |
|---|---|---|
| F1 | Identify complaint and service request in one message | Intake test and real integrated trace |
| F2 | Retrieve support evidence | Source IDs and reviewed response |
| F3 | Produce deterministic quote and available slots | Calculation and query tests |
| F4 | Collect separate consent and approval | Accepted/rejected/stale tests |
| F5 | Execute once with valid booking | Receipt, duplicate and contention tests |
| F6 | Display connected chat, approval and inspector | Real backend UI journey |

Use the detailed PRD requirements for full-release traceability; add actual test paths when implemented.

### 4.2.1 Interface journey contract (Asad W01 design)

The proposed chat screen separates persisted conversation/task state from an
unsent local message draft. The approval screen presents one exact proposal
version and keeps customer confirmation distinct from administrator approval.
The trace screen displays task status and source-labelled evidence; it does not
expose hidden model reasoning or infer success from a missing result. Configured
business terminology and currency affect display only, while identity, role and
action authorization remain server-side. The contract is a design draft based
on the committed shared samples, not evidence that these screens or APIs run;
see [the screen/API contract](../API.md). The W05 REST client contract and
synthetic acceptance journeys are documented in
[the frontend API client specification](../frontend-W05-api-client.md); they
remain design/test fixtures, not a connected frontend. The mixed-language
clarification journey is pending a persisted backend clarification contract.

### 4.2.2 Accessibility and Urdu interface review (W06)

The W06 interface review records accessible names and form labels, keyboard
operation and focus behavior, text alternatives to color-coded status, and
responsive layouts as acceptance requirements for the future frontend. Urdu
script requires right-to-left presentation and suitable font coverage; Roman
Urdu remains left-to-right, while mixed-direction messages and embedded values
must preserve readable ordering. These are design checks, not verified
properties of a running interface. The detailed checklist and screen-level
acceptance criteria are in the
[W06 accessibility and Urdu layout review](../frontend-W06-accessibility.md).
The frontend, browser checks, screen-reader review, and numeric contrast target
remain pending.

### 4.2.3 Profile-driven display mocks and overview verification (W08)

The W08 screen fixture maps business name, terminology, currency, timezone,
catalog price, and booking availability to the configured profile and
reference-data responses. Its Profile A/B examples demonstrate different
labels, currencies, timezones, and booking capability without treating hidden
controls as authorization. Appointment times remain sourced from returned
slots; the fixture does not invent an available time. The standalone mock and
its data-source checks are documented in the
[W08 profile-display review](../frontend-W08-config-display.md).

The W08 overview test inserts persisted conversation, proposal, run, and trace
records, then checks the authenticated overview response against those model
values. This is test-database verification only; it does not establish a
connected frontend or production-data integration.

### 4.2.4 API-to-fixture verification and frontend handoff (W09)

The W09 implementation brief maps the planned frontend to current REST
endpoints, request behavior, consent/approval boundaries, and accessibility
requirements. OpenAPI fixture-contract checks and fixture-driven support/quote,
rejection, and expiry tests passed as part of a 40-test focused suite in a
disposable Python 3.12 Docker environment using synthetic SQLite data. This
verifies backend/API behavior only, not a connected frontend, browser journey,
or production integration. The clarification/follow-up flow remains a
documented backend gap. See the
[W09 implementation brief and test plan](../frontend-W09-implementation-brief.md).

## 4.3 Existing system study

### 4.3.1 Overview

Document the selected customer-service process using a supervisor-approved scenario. No real business interview or process observation is claimed yet.

### 4.3.2 Specifications

Record current channels, participants, data, response steps and limitations when verified.

### 4.3.3 Conclusion

Explain which observed requirements justify the proposed modules; distinguish scenario assumptions from field evidence.

## 4.4 Summary

This chapter defines intended behavior. Link implemented requirements to evidence without changing a planned requirement into a claimed result.

## Configuration requirements

Validate business profiles at startup; route only enabled capabilities; load the configured catalog and knowledge sources; retain profile/policy versions on proposals. Run Profile A/B smoke tests with isolated data and unchanged core code. Reject unknown adapters, missing references and disabled booking. The UI displays configured terminology/currency without weakening backend validation.

## Implementation evidence - shared foundation, 4 November 2026

B01 implements validated business-profile inputs, strict request/intake schemas and relational storage with foreign-key and uniqueness constraints. These structures support later account, conversation and controlled-action modules. Schema availability alone does not implement authentication, worker execution, consent or approval. The foundation is checked in isolation from the uncommitted application; see docs/commits/verification.md for observed results. Human review and supervisor acceptance remain pending.

## Persisted approval recovery verification - W09, 25 December 2026

The existing backend stores the completed worker outcome in the run checkpoint and persists proposals, decisions, messages and traces before the workflow waits for a customer or administrator. A new regression test creates a fresh app instance while the proposal awaits customer consent, records consent, then creates a second app instance while it awaits administrator approval. It verifies that approval completes from persisted state, the original worker checkpoint and traces remain available, and replaying the approval returns the same receipt without creating a second service request.

This is verification of an existing database-backed recovery path, not a new production feature or a connected browser demonstration. Using Python 3.12.10 with the repository-pinned dependencies, the focused workflow and approval suites passed (21 tests), the full suite passed (113 tests), and full-repository Ruff passed on 25 December 2026. Tests used deterministic fixtures and synthetic SQLite; live provider, PostgreSQL, browser journey, and remote CI remain unverified.
