# Docker and health-check requirements

**Draft date:** 2026-12-18
**Reviewed baseline:** `origin/main` at `1e2b08b`

This is a requirements note, not a Dockerfile, Compose configuration, hosting decision,
or claim that a container was built or run. The reviewed repository has no Dockerfile,
Compose file, `.dockerignore`, or `.env.example`. Do not infer extra services, ports, or
infrastructure from these requirements.

## Current application facts

- The FastAPI entry point is `backend.main:app`; Uvicorn is a pinned dependency, but no
  canonical server command or bind/port configuration is committed.
- Startup requires an already-migrated and seeded database whose business ID matches
  the selected profile. Each business profile needs isolated relational data.
- SQLite is the default database and Chroma's persistent index is stored at
  `CHROMA_PATH`. Both contain state that must not be lost in a persistent demo setup.
- The API starts an in-process worker by default. A deployment must not silently run
  multiple independent worker loops without validating duplicate-claim/recovery behavior
  for the selected database and process topology.
- `GET /api/v1/health` performs `SELECT 1`, reads the current Chroma collection count,
  and returns application mode plus a provider label. In hosted mode the provider is
  explicitly reported as `not probed`; the endpoint does not test provider credentials
  or a model request.
- The endpoint is not a pure process liveness check: database or Chroma unavailability
  can prevent a healthy response. If the eventual platform requires separate liveness
  and readiness probes, define their semantics and implementation before wiring them.

## Requirements for a future container implementation

1. Build the backend from reviewed, pinned repository dependencies and document the
   exact application startup command only after it has been run and checked.
2. Inject configuration at runtime. Never bake `.env`, passwords, session secrets,
   provider keys, database URLs containing credentials, or customer data into an image
   or source-controlled Compose file.
3. Keep the selected business profile explicit and its SQLite/Chroma state persistent
   for a local demo. Isolate profiles; do not attach one profile's database to another.
4. Make migrations and synthetic seeding explicit operator steps with a clearly chosen
   target database. Startup must continue to fail clearly when the selected business
   has not been seeded.
5. Configure `FRONTEND_ORIGIN` and secure cookies for the actual deployment context.
   The current localhost/default demo settings are not hosted HTTPS configuration.
6. Choose one supported worker/process topology and verify startup, graceful shutdown,
   in-flight jobs, and restart/recovery behavior against that topology.
7. Keep HTTP health responses bounded and free of credentials, customer records, and
   hidden model reasoning. A health response must not imply that a hosted provider,
   worker, or backup is healthy unless that dependency is actually checked.
8. Select health-check intervals, timeouts, retries, container user, image base, exposed
   ports, and any proxy or database services only after the target runtime and security
   requirements are agreed. They are intentionally unspecified here.

## Acceptance evidence before calling it container-ready

- Container configuration parses and image builds from a clean checkout.
- A fresh isolated demo database can be migrated and seeded with a temporary test-only
  password supplied outside source control.
- Persistent data and the knowledge index survive the documented container restart.
- The documented health probe succeeds after required dependencies are initialized and
  fails clearly when its checked dependencies are unavailable.
- A missing hosted-provider credential fails hosted-mode startup; health must not claim
  that provider access was tested if no model call was made.
- Approval, duplicate-execution, competing-booking, and restart-recovery tests pass on
  the actual selected database/process topology.
- The runbook records the real commands, environment requirements, cleanup and results.

Until that evidence exists, the project remains a locally verified synthetic backend
prototype; no container or production deployment is claimed.
