# Task 1 — Bootstrap Local Development Environment

**Status:** ✅ Complete  
**Requirements covered:** 9.1, 9.2, 9.3, 9.4, 9.5  
**Property tested:** P15 — Startup environment variable validation

---

## Overview

Task 1 established the full local development foundation for the Self-Serve Analytics Platform. All services are containerised via Docker Compose, the dbt project is scaffolded with DuckDB as the default warehouse, seed data covers both domains, and a startup validation script guards against misconfigured environments.

---

## Sub-task Results

### 1.1 — `docker-compose.yml` ✅

**File:** `docker-compose.yml`  
**Requirement:** 9.1

Five services defined:

| Service | Image | Ports | Notes |
|---|---|---|---|
| `postgres` | `postgres:15` | 5432 | Profile-gated — only active with `--profile postgres` |
| `dagster-webserver` | `self-serve-analytics/dagster` (custom build) | 3000 | Runs `validate_env.py` as ENTRYPOINT |
| `dagster-daemon` | `self-serve-analytics/dagster` (custom build) | — | Scheduler + sensors; runs `validate_env.py` as ENTRYPOINT |
| `cube` | `cubejs/cube:latest` | 4000 (REST/GraphQL), 15432 (SQL wire) | DuckDB backend; dev mode enabled |
| `metabase` | `metabase/metabase:latest` | 3001 | Depends on `cube`; H2 embedded DB for local state |

Key design decisions:
- DuckDB is the default warehouse — no separate DB service needed, zero-config for first-time setup
- PostgreSQL is available as an opt-in via `docker compose --profile postgres up`
- Both Dagster services use `validate_env.py` as their Docker `ENTRYPOINT` wrapper, so the environment is validated before any service process starts
- A shared `x-dagster-env` YAML anchor keeps `DAGSTER_HOME` and `DBT_PROFILES_DIR` consistent across both Dagster services
- Named volumes: `postgres_data`, `dagster_home`, `duckdb_data`, `metabase_data`
- All services have `healthcheck` definitions

---

### 1.2 — `Makefile` ✅

**File:** `Makefile`  
**Requirement:** 9.3

Four targets implemented:

| Target | Command(s) | Purpose |
|---|---|---|
| `make setup` | `docker compose pull` → `build` → `up -d` → `dbt seed` | Pull images, build containers, seed the warehouse |
| `make run` | `docker compose up -d` | Start all services in the background |
| `make test` | `dbt test` + `dagster asset check --all` | Run dbt schema tests and Dagster asset checks |
| `make teardown` | `docker compose down -v` | Stop all containers and remove volumes |

`dbt seed` in `make setup` runs inside the `dagster-webserver` container against the `dbt_project/` directory, loading all four seed CSV files into the local DuckDB warehouse.

---

### 1.3 — `scripts/validate_env.py` ✅

**File:** `scripts/validate_env.py`  
**Requirement:** 9.5

Validates five required environment variables at container startup:

| Variable | Purpose |
|---|---|
| `CUBE_API_SECRET` | Signs JWT tokens for Cube API authentication |
| `DAGSTER_HOME` | Directory for Dagster run history, logs, and instance config |
| `METABASE_ADMIN_EMAIL` | Email for the initial Metabase admin account |
| `METABASE_ADMIN_PASSWORD` | Password for the initial Metabase admin account |
| `DBT_PROFILES_DIR` | Directory containing `profiles.yml` for dbt warehouse connection |

Behaviour:
- For each missing variable, prints:
  ```
  ERROR: Missing required environment variable '<VAR>'
    Purpose: <purpose description>
  ```
- Exits with code `1` if any variable is missing
- Exits with code `0` if all variables are present
- Acts as a transparent ENTRYPOINT wrapper — passes remaining `argv` to `subprocess.run()` so the real service command executes after validation passes

Two exported functions for testability:
- `validate() -> list[str]` — returns list of missing variable names
- `main(argv) -> int` — full entry point, returns exit code

---

### 1.4 — Property test: startup environment variable validation ✅

**File:** `tests/test_validate_env.py`  
**Property:** P15 — Startup environment variable validation  
**Requirement:** 9.5  
**Library:** [Hypothesis](https://hypothesis.readthedocs.io/) — `max_examples=100`

Two tests:

**`test_missing_vars_exit_1_and_names_in_output`** (property-based)
- Strategy: `st.sets(st.sampled_from(REQUIRED_VARS), min_size=1)` — generates all non-empty subsets of the 5 required variables as the "missing" set
- For each generated missing set: runs `main()` with only the complement vars present
- Asserts:
  - Exit code is `1`
  - Every missing variable name appears in stdout output
- Ran 100 examples — all passed ✅

**`test_all_vars_present_exit_0`** (example-based)
- Sets all 5 required variables to `"dummy_value"`
- Asserts exit code is `0`
- Passed ✅

Test uses `importlib` to import `validate_env.py` without triggering `__main__`, and captures stdout via `contextlib.redirect_stdout` to avoid side effects.

---

### 1.5 — `dbt_project/profiles.yml` ✅

**File:** `dbt_project/profiles.yml`  
**Requirement:** 9.4

```yaml
self_serve_analytics:
  target: local
  outputs:
    local:
      type: duckdb
      path: ./dev.duckdb
      threads: 4
```

- Profile name matches `dbt_project.yml` (`self_serve_analytics`)
- Targets DuckDB at `./dev.duckdb` — file-based, no server required
- No environment variables needed for first-time setup
- 4 threads for parallel model execution

---

### 1.6 — Seed CSV files ✅

**Directory:** `dbt_project/seeds/`  
**Requirement:** 9.2

Four seed files covering both domains:

**`seeds/marketing/orders.csv`** — 12 rows

| Column | Type | Sample values |
|---|---|---|
| `order_id` | TEXT | ORD-001 … ORD-012 |
| `customer_id` | TEXT | CUST-001 … CUST-005 |
| `order_date` | DATE | 2024-01-05 … 2024-04-15 |
| `revenue_usd` | NUMERIC | 45.00 … 420.00 |
| `status` | TEXT | completed, pending, refunded, cancelled |

**`seeds/marketing/customers.csv`** — 5 rows

| Column | Type | Sample values |
|---|---|---|
| `customer_id` | TEXT | CUST-001 … CUST-005 |
| `first_seen_date` | DATE | 2023-06-15 … 2024-02-28 |
| `segment` | TEXT | enterprise, smb, startup |

**`seeds/finance/invoices.csv`** — 11 rows

| Column | Type | Sample values |
|---|---|---|
| `invoice_id` | TEXT | INV-001 … INV-011 |
| `customer_id` | TEXT | CUST-001 … CUST-005 |
| `invoice_date` | DATE | 2024-01-31 … 2024-04-30 |
| `amount_usd` | NUMERIC | 450.00 … 3100.00 |
| `status` | TEXT | paid, pending, overdue |

**`seeds/finance/campaigns.csv`** — 5 rows

| Column | Type | Sample values |
|---|---|---|
| `campaign_id` | TEXT | CAMP-001 … CAMP-005 |
| `name` | TEXT | Q1 Email Blast, LinkedIn B2B, etc. |
| `channel` | TEXT | email, paid_search, social, webinar, display |
| `start_date` | DATE | 2024-01-08 … 2024-04-01 |

Customer IDs are consistent across `orders`, `customers`, and `invoices` — enabling foreign key relationships in downstream dbt models.

---

## Additional Files Created

| File | Purpose |
|---|---|
| `dbt_project/dbt_project.yml` | dbt project config; domain meta tags on all 4 model folders |
| `cube/cube.js` | Cube.js config skeleton (DB connection + JWT placeholders) |
| `dagster_project/__init__.py` | Dagster project package init |
| `dagster_project/definitions.py` | Empty `Definitions` object skeleton |
| `scripts/__init__.py` | Scripts package init |
| `requirements.txt` | Python dependencies: dagster, dagster-webserver, dagster-dbt, dbt-core, dbt-duckdb, hypothesis, pytest |
| `.env.example` | Template for all 5 required env vars with purpose comments |
| `README.md` | Quick-start instructions |

---

## `dbt_project.yml` — Domain Tag Configuration

```yaml
models:
  self_serve_analytics:
    staging:
      marketing:
        +meta:
          domain: marketing
      finance:
        +meta:
          domain: finance
    marts:
      marketing:
        +meta:
          domain: marketing
      finance:
        +meta:
          domain: finance
```

This enables domain-scoped execution in later tasks:
```bash
dbt run --select tag:marketing
dbt test --select tag:finance
```

---

## Files Created — Full List

```
self-serve-analytics-platform/
├── docker-compose.yml
├── Makefile
├── requirements.txt
├── README.md
├── .env.example
├── cube/
│   └── cube.js                          # skeleton
├── dagster_project/
│   ├── __init__.py
│   └── definitions.py                   # skeleton
├── dbt_project/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   └── seeds/
│       ├── marketing/
│       │   ├── orders.csv               # 12 rows
│       │   └── customers.csv            # 5 rows
│       └── finance/
│           ├── invoices.csv             # 11 rows
│           └── campaigns.csv            # 5 rows
├── scripts/
│   ├── __init__.py
│   └── validate_env.py
└── tests/
    └── test_validate_env.py             # Property 15 — 100 examples, all passed
```

---

## Test Results

```
tests/test_validate_env.py::test_missing_vars_exit_1_and_names_in_output  PASSED (100 examples)
tests/test_validate_env.py::test_all_vars_present_exit_0                  PASSED
```

---

## Next Step

**Task 2 — Checkpoint:** Run `make setup && make run` and confirm all services are healthy:
- Dagster UI → `http://localhost:3000`
- Cube REST API → `http://localhost:4000`
- Metabase → `http://localhost:3001`
