# Self-Serve Analytics Platform — Build Progress

Track the completion status of all implementation tasks for this portfolio project.

---

## Summary

| Phase | Status |
|---|---|
| 1. Bootstrap local development environment | ✅ Complete |
| 2. Checkpoint — environment boots cleanly | ⚠️ Blocked — start Docker Desktop |
| 3. Bronze layer ingestion assets | ⬜ Pending |
| 4. Checkpoint — Bronze assets materialize with correct metadata | ⬜ Pending |
| 5. dbt Core transformation pipeline | ⬜ Pending |
| 6. Checkpoint — dbt models compile and all schema tests pass | ⬜ Pending |
| 7. dagster-dbt integration | ⬜ Pending |
| 8. Cube.js semantic layer | ⬜ Pending |
| 9. Checkpoint — Cube API returns correct results for all roles | ⬜ Pending |
| 10. Metabase BI layer configuration | ⬜ Pending |
| 11. Governance Catalog | ⬜ Pending |
| 12. SLA sensor and observability | ⬜ Pending |
| 13. Checkpoint — full pipeline run succeeds end-to-end | ⬜ Pending |
| 14. Audit log and access denial infrastructure | ⬜ Pending |
| 15. CI checks and documentation enforcement | ⬜ Pending |
| 16. Final checkpoint — all tests pass and CI is green | ⬜ Pending |

---

## Phase 1 — Bootstrap local development environment ✅

> Goal: Get a single-command local environment running with all services wired up.

| Sub-task | Status | Notes |
|---|---|---|
| 1.1 `docker-compose.yml` (postgres, dagster-webserver, dagster-daemon, cube, metabase) | ✅ Done | DuckDB default; PostgreSQL via `--profile postgres` |
| 1.2 `Makefile` (setup, run, test, teardown) | ✅ Done | |
| 1.3 `scripts/validate_env.py` startup validation | ✅ Done | Validates 5 required env vars; exits 1 on missing |
| 1.4 Property test — startup env var validation (Property 15) | ✅ Done | Hypothesis, 100 examples |
| 1.5 `dbt_project/profiles.yml` targeting DuckDB | ✅ Done | Zero config for first-time setup |
| 1.6 Seed CSV files (marketing + finance domains) | ✅ Done | orders, customers, invoices, campaigns |

**Files created:**
- `docker-compose.yml`
- `Makefile`
- `scripts/validate_env.py`
- `scripts/__init__.py`
- `tests/test_validate_env.py`
- `dbt_project/profiles.yml`
- `dbt_project/dbt_project.yml`
- `dbt_project/seeds/marketing/orders.csv`
- `dbt_project/seeds/marketing/customers.csv`
- `dbt_project/seeds/finance/invoices.csv`
- `dbt_project/seeds/finance/campaigns.csv`
- `cube/cube.js` (skeleton)
- `dagster_project/__init__.py`
- `dagster_project/definitions.py` (skeleton)
- `requirements.txt`
- `.env.example`
- `README.md`

---

## Phase 2 — Checkpoint: environment boots cleanly ⚠️

> Run `make setup && make run` and confirm all services are healthy.

| Check | Status | Notes |
|---|---|---|
| All Docker services start without errors | ⚠️ Blocked | Docker Desktop Linux engine not running |
| Dagster UI accessible at `http://localhost:3000` | ⬜ | Pending Docker start |
| Cube REST API accessible at `http://localhost:4000` | ⬜ | Pending Docker start |
| Metabase accessible at `http://localhost:3001` | ⬜ | Pending Docker start |

**Fixes applied during this checkpoint:**
- ✅ Created `Dockerfile.dagster` (was missing, referenced by docker-compose)
- ✅ Created `workspace.yaml` (Dagster workspace config)
- ✅ Created `dagster_project/dagster.yaml` (Dagster instance config)
- ✅ Removed deprecated `version: "3.9"` from `docker-compose.yml`
- ✅ Created `.env` with all 5 required environment variables

**To unblock:** Start Docker Desktop, then run `make setup` from `self-serve-analytics-platform/`.

---

## Phase 3 — Bronze layer ingestion assets ⬜

> Goal: Ingest raw source data into partitioned Bronze layer tables via Dagster assets.

| Sub-task | Status |
|---|---|
| 3.1 Dagster `SourceAsset` definitions (relational DB + CSV) | ⬜ |
| 3.2 Ingestion asset functions (partitioned, immutable, metadata output) | ⬜ |
| 3.3 Property test — Bronze layer immutability (Property 1) | ⬜ |
| 3.4 Property test — partitioned ingestion completeness (Property 2) | ⬜ |
| 3.5 Property test — asset metadata recorded on materialization (Property 3) | ⬜ |
| 3.6 `DailyPartitionsDefinition` + `TimeWindowPartitionMapping` | ⬜ |

---

## Phase 4 — Checkpoint: Bronze assets materialize with correct metadata ⬜

> Trigger a Dagster run for Bronze assets and verify row counts and source names appear in the asset catalog.

---

## Phase 5 — dbt Core transformation pipeline ⬜

> Goal: Clean, deduplicate, and aggregate raw data into Silver and Gold layer tables.

| Sub-task | Status |
|---|---|
| 5.1 Scaffold `dbt_project/` directory structure with domain tags | ⬜ |
| 5.2 Silver staging models — marketing (orders, customers) | ⬜ |
| 5.3 Silver staging models — finance (invoices, campaigns) | ⬜ |
| 5.4 Property test — Silver layer deduplication (Property 4) | ⬜ |
| 5.5 Gold mart models — marketing (`fct_orders`, `dim_customers`) | ⬜ |
| 5.6 Gold mart models — finance (`fct_invoices`, `dim_campaigns`) | ⬜ |
| 5.7 `schema.yml` with dbt tests + column descriptions on all Gold models | ⬜ |
| 5.8 Property test — dbt model domain tagging (Property 11) | ⬜ |
| 5.9 Property test — dbt docs column coverage (Property 14) | ⬜ |

---

## Phase 6 — Checkpoint: dbt models compile and all schema tests pass ⬜

> Run `dbt compile && dbt test --select tag:marketing tag:finance` — zero failures.

---

## Phase 7 — dagster-dbt integration ⬜

> Goal: Wire dbt models as Dagster assets for unified lineage, scheduling, and alerting.

| Sub-task | Status |
|---|---|
| 7.1 `@dbt_assets` decorator loading `manifest.json` | ⬜ |
| 7.2 Bronze `SourceAsset` wired as upstream of dbt asset graph | ⬜ |
| 7.3 `ScheduleDefinition` (default `0 */4 * * *`) | ⬜ |
| 7.4 `SensorDefinition` for failure alerts (Slack/email) | ⬜ |
| 7.5 `ConcurrencyLimit` resource (1 per asset group) | ⬜ |

---

## Phase 8 — Cube.js semantic layer ⬜

> Goal: Define versioned metrics, enforce RBAC, and serve pre-aggregated results.

| Sub-task | Status |
|---|---|
| 8.1 `cube/cube.js` main config (DB connection, JWT, CORS, queryRewrite skeleton) | ⬜ |
| 8.2 `queryRewrite` RBAC hook (analyst / senior_analyst / admin) | ⬜ |
| 8.3 Property test — RBAC denial and audit log (Property 6) | ⬜ |
| 8.4 Property test — role restriction propagation (Property 8) | ⬜ |
| 8.5 Property test — public domain metric accessibility (Property 12) | ⬜ |
| 8.6 Cube schema — marketing (`Orders.js`, `Revenue.js`) | ⬜ |
| 8.7 Cube schema — finance (`Invoices.js` with PII flags) | ⬜ |
| 8.8 Pre-aggregations for `total_revenue` and `invoice_count` | ⬜ |
| 8.9 Property test — pre-aggregation cache hit (Property 7) | ⬜ |
| 8.10 Property test — metric query consistency (Property 5) | ⬜ |

---

## Phase 9 — Checkpoint: Cube API returns correct results for all roles ⬜

> Issue REST API calls with `analyst`, `senior_analyst`, and `admin` JWTs — verify 403 for restricted metrics and correct numeric results for permitted ones.

---

## Phase 10 — Metabase BI layer configuration ⬜

> Goal: Configure Metabase connected to Cube, with domain collections and permission groups.

| Sub-task | Status |
|---|---|
| 10.1 Metabase service config + Cube SQL API connection | ⬜ |
| 10.2 `scripts/provision_metabase.py` (groups, collections, permissions) | ⬜ |
| 10.3 Cube Semantic Layer Sync → Metabase field metadata | ⬜ |

---

## Phase 11 — Governance Catalog ⬜

> Goal: Build a queryable registry of all data products, owners, SLAs, and lineage links.

| Sub-task | Status |
|---|---|
| 11.1 `governance.data_products` dbt Gold layer model | ⬜ |
| 11.2 `scripts/build_catalog.py` Dagster asset | ⬜ |
| 11.3 Property test — Governance Catalog completeness (Property 9) | ⬜ |
| 11.4 Property test — Catalog metric-to-model linkage (Property 13) | ⬜ |
| 11.5 `DataProducts` public Cube cube | ⬜ |

---

## Phase 12 — SLA sensor and observability ⬜

> Goal: Alert on SLA breaches and record asset metadata on every pipeline run.

| Sub-task | Status |
|---|---|
| 12.1 `SLASensor` (15-min tick, per-domain SLA threshold) | ⬜ |
| 12.2 Property test — SLA breach detection (Property 10) | ⬜ |
| 12.3 Cube pre-aggregation refresh Dagster asset | ⬜ |
| 12.4 Asset metadata recording (row count, duration, freshness, source) | ⬜ |

---

## Phase 13 — Checkpoint: full pipeline run succeeds end-to-end ⬜

> Run `make test` — Bronze → Silver/Gold → Cube pre-agg → Governance Catalog all complete with zero failures.

---

## Phase 14 — Audit log and access denial infrastructure ⬜

> Goal: Persist every RBAC denial with full context for auditability.

| Sub-task | Status |
|---|---|
| 14.1 `audit.access_denials` table migration/seed | ⬜ |
| 14.2 Audit log writes wired into `queryRewrite` hook | ⬜ |

---

## Phase 15 — CI checks and documentation enforcement ⬜

> Goal: Automate quality gates on every PR.

| Sub-task | Status |
|---|---|
| 15.1 `.github/workflows/ci.yml` (dbt compile, docs diff, pytest, smoke test) | ⬜ |
| 15.2 `scripts/check_docs.py` Gold layer description diff | ⬜ |

---

## Phase 16 — Final checkpoint: all tests pass and CI is green ⬜

> Run `pytest --hypothesis-seed=0` and `make setup && make test` — all 15 property tests pass, all dbt schema tests pass.

---

## Property-Based Tests Tracker

| Property | Description | Task | Status |
|---|---|---|---|
| P1 | Bronze layer immutability | 3.3 | ⬜ |
| P2 | Partitioned ingestion completeness | 3.4 | ⬜ |
| P3 | Asset metadata recorded on materialization | 3.5 | ⬜ |
| P4 | Silver layer deduplication | 5.4 | ⬜ |
| P5 | Metric query consistency | 8.10 | ⬜ |
| P6 | RBAC denial and audit log | 8.3 | ⬜ |
| P7 | Pre-aggregation cache hit | 8.9 | ⬜ |
| P8 | Role restriction propagation | 8.4 | ⬜ |
| P9 | Governance Catalog completeness | 11.3 | ⬜ |
| P10 | SLA breach detection | 12.2 | ⬜ |
| P11 | dbt model domain tagging | 5.8 | ⬜ |
| P12 | Public domain metric accessibility | 8.5 | ⬜ |
| P13 | Governance Catalog metric-to-model linkage | 11.4 | ⬜ |
| P14 | dbt docs column coverage | 5.9 | ⬜ |
| P15 | Startup environment variable validation | 1.4 | ✅ |
