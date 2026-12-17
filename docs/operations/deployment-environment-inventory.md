# Deployment environment inventory

**Inventory date:** 2026-12-18
**Reviewed baseline:** `origin/main` at `1e2b08b`
**Purpose:** Record what the repository and current local verification environment establish. This is not a deployment plan or evidence of a hosted deployment.

## Confirmed local and repository state

| Area | Observed state | Deployment implication |
|---|---|---|
| Developer host | Windows; the local project virtual environment runs Python 3.13.0. | This records one tested development interpreter, not the project's declared minimum or a supported-runtime matrix. |
| Python dependencies | `requirements.txt` pins package versions. `pyproject.toml` configures pytest and Ruff but does not declare a Python version or separate runtime/development dependency groups. | Install from the committed requirements in an isolated environment; supported Python versions still need an explicit team decision. |
| API | FastAPI application entry point is `backend.main:app`; Uvicorn is present in the pinned requirements. | No deployment server command, bind address, port policy, reverse proxy, or process manager is committed or validated. |
| Relational database | Default `DATABASE_URL` is `sqlite:///./.local/hive.db`. SQLite connection setup enables foreign keys and WAL. `psycopg` is pinned, and Alembic migrations exist. | Local SQLite is the observed/tested configuration. PostgreSQL URL, service, migration run, backup, restore, and concurrency verification remain unconfirmed. |
| Business profile | `BUSINESS_PROFILE` defaults to `examples/business-profiles/profile-a.json`. The application checks that the database has been migrated and seeded for the selected business. | Use isolated databases for different business profiles; changing profile against another profile's existing database fails startup. |
| Retrieval storage | `CHROMA_PATH` defaults to `.local/chroma`; `EMBEDDING_MODE` defaults to `lexical`. The optional `semantic` mode uses Chroma's default embedding function. | The local lexical mode is deterministic and does not represent a learned semantic embedding. Semantic model download, storage sizing, and deployment persistence are not verified. |
| Model provider | `AGENT_MODE` defaults to `demo`, which uses deterministic local behavior. `hosted` mode requires `MODEL_API_URL`, `MODEL_NAME`, and `MODEL_API_KEY`. | No provider, account, endpoint, credential, rate limit, or paid/live call is confirmed. Supply credentials through the deployment secret manager, never this document or source control. |
| Seed data | `scripts/seed.py` creates synthetic demo records and requires `DEMO_PASSWORD` with at least 12 characters. | Do not use the demo accounts or synthetic seed workflow as a production identity/data plan. |
| Worker lifecycle | The API lifespan starts an in-process worker when `worker_enabled` is true; its current default is true. | No separate worker service, durable external queue, multi-instance coordination, or deployment recovery guarantee is established. |
| Browser/security settings | `FRONTEND_ORIGIN` defaults to `http://localhost:3000`; `SECURE_COOKIE` defaults to `false`. The API restricts CORS to the configured origin. | A hosted HTTPS deployment needs an explicitly configured origin and secure cookies. TLS termination, domain, CSRF/origin policy review, gateway rate limiting, and operations ownership are not configured here. |
| Health endpoint | `GET /api/v1/health` executes `SELECT 1` and reports the Chroma collection count. In hosted mode it reports the provider as `not probed`. | This is a basic process/database/index check, not a hosted-provider, worker, backup, or full readiness check. |
| Containers and frontend | No Dockerfile, Compose file, `.env.example`, or `frontend/` directory is present in the reviewed baseline. | Container topology, frontend hosting, environment template, and end-to-end hosted setup remain future work; do not infer services or ports. |
| CI/deployment | GitHub Actions currently runs starter-file hygiene and patch-whitespace checks only. | It does not install dependencies, run application tests, build images, deploy, or validate secrets in file contents. There is no deployment workflow. |

Docker health-check requirements and the boundary between the existing health endpoint
and a future container probe are documented separately in
[`docker-health-check-requirements.md`](./docker-health-check-requirements.md).

## Environment variables present in the application

| Variable | Current default / requirement |
|---|---|
| `DATABASE_URL` | `sqlite:///./.local/hive.db` |
| `BUSINESS_PROFILE` | Repository Profile A JSON path |
| `CHROMA_PATH` | `.local/chroma` |
| `AGENT_MODE` | `demo`; only `demo` and `hosted` are accepted |
| `MODEL_API_URL`, `MODEL_NAME`, `MODEL_API_KEY` | Required together for `hosted` mode; no values recorded |
| `FRONTEND_ORIGIN` | `http://localhost:3000` |
| `SECURE_COOKIE` | `false` |
| `EMBEDDING_MODE` | `lexical`; retriever accepts `lexical` or `semantic` |
| `DEMO_PASSWORD` | Required by `scripts/seed.py`; at least 12 characters; not stored in `Settings` |

`.env` is ignored by Git. No `.env.example` currently documents these settings.

## Open decisions and evidence needed

Before calling any deployment ready, the team still needs to choose and verify the target host/OS, supported Python runtime, production database and migration procedure, secret manager, model provider and budget, persistent Chroma storage/embedding mode, frontend origin, HTTPS/reverse proxy, worker and recovery topology, logging/monitoring, backup/restore, and deployment owner. Run a fresh setup and service-health check in that selected environment; record real results without copying credentials into Git.

No hosted deployment or production-readiness claim is made by this inventory.
