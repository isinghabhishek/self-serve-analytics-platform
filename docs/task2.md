# Task 2 — Checkpoint: Environment Boots Cleanly

**Status:** ⚠️ Blocked — Docker Desktop Linux engine not running  
**Requirements covered:** 9.1, 9.3  
**Date attempted:** 2026-04-23

---

## Objective

Run `make setup && make run` and confirm all five services start and pass their healthchecks:

| Service | URL | Expected |
|---|---|---|
| Dagster UI | `http://localhost:3000` | Webserver responds |
| Cube REST API | `http://localhost:4000/cubejs-api/v1/meta` | Returns metadata JSON |
| Cube SQL wire | `localhost:15432` | Postgres-compatible connection |
| Metabase | `http://localhost:3001/api/health` | Returns `{"status":"ok"}` |
| PostgreSQL (optional) | `localhost:5432` | Only with `--profile postgres` |

---

## Fixes Applied During This Checkpoint

Three issues were identified and resolved before attempting the boot:

### Fix 1 — Missing `Dockerfile.dagster`

The `docker-compose.yml` referenced `Dockerfile.dagster` for the `dagster-webserver` and `dagster-daemon` services, but the file did not exist.

**Created:** `Dockerfile.dagster`
- Base image: `python:3.11-slim`
- Installs system deps (`curl`, `git`) and all Python packages from `requirements.txt`
- Copies project files and runs `dbt deps` at build time
- Sets `DAGSTER_HOME=/opt/dagster/dagster_home` and copies `dagster.yaml` instance config

### Fix 2 — Missing `workspace.yaml`

Dagster webserver requires a `workspace.yaml` to know which Python package to load definitions from.

**Created:** `workspace.yaml`
```yaml
load_from:
  - python_package:
      package_name: dagster_project
      working_directory: /opt/dagster/app
```

### Fix 3 — Missing `dagster_project/dagster.yaml`

Dagster needs an instance config file at `$DAGSTER_HOME/dagster.yaml`.

**Created:** `dagster_project/dagster.yaml`
- SQLite storage at `/opt/dagster/dagster_home`
- Default run launcher and coordinator
- Local compute log manager

### Fix 4 — Deprecated `version` field in `docker-compose.yml`

Removed the obsolete `version: "3.9"` top-level key that caused a warning with Docker Compose v2.

### Fix 5 — Created `.env` file

Created `self-serve-analytics-platform/.env` with all 5 required environment variables populated for local development:

```
CUBE_API_SECRET=local_dev_secret_change_in_production
DAGSTER_HOME=/opt/dagster/dagster_home
METABASE_ADMIN_EMAIL=admin@example.com
METABASE_ADMIN_PASSWORD=localdevpassword123
DBT_PROFILES_DIR=/opt/dagster/app/dbt_project
```

> ⚠️ This file is for local dev only. Never commit real secrets. Add `.env` to `.gitignore`.

---

## Blocker — Docker Desktop Linux Engine Not Running

**Error:**
```
unable to get image 'cubejs/cube:latest': failed to connect to the docker API
at npipe:////./pipe/dockerDesktopLinuxEngine; check if the path is correct and
if the daemon is running: open //./pipe/dockerDesktopLinuxEngine: The system
cannot find the file specified.
```

**Root cause:** Docker Desktop is installed (version 29.4.0) but the Linux engine daemon is not running.

**Resolution — start Docker Desktop:**
1. Open Docker Desktop from the Start menu or system tray
2. Wait for the whale icon in the system tray to show "Docker Desktop is running"
3. Verify with: `docker info` — should show `Server Version: ...`

---

## Steps to Complete This Checkpoint

Once Docker Desktop is running, execute these commands from the `self-serve-analytics-platform/` directory:

```bash
# 1. Pull pre-built images (Cube, Metabase)
docker compose pull cube metabase

# 2. Build the Dagster image and start all services
make setup

# 3. Verify all services are healthy
docker compose ps

# 4. Spot-check each endpoint
curl http://localhost:3000/server_info        # Dagster
curl http://localhost:4000/cubejs-api/v1/meta # Cube
curl http://localhost:3001/api/health         # Metabase
```

Expected `docker compose ps` output (all services `healthy` or `running`):

```
NAME                    STATUS          PORTS
dagster-webserver       running (healthy)   0.0.0.0:3000->3000/tcp
dagster-daemon          running (healthy)
cube                    running (healthy)   0.0.0.0:4000->4000/tcp, 0.0.0.0:15432->15432/tcp
metabase                running (healthy)   0.0.0.0:3001->3000/tcp
```

---

## Files Created / Modified in This Task

| File | Action | Notes |
|---|---|---|
| `Dockerfile.dagster` | Created | Dagster image build definition |
| `workspace.yaml` | Created | Dagster workspace — points to `dagster_project` package |
| `dagster_project/dagster.yaml` | Created | Dagster instance config (SQLite storage, local logs) |
| `docker-compose.yml` | Modified | Removed deprecated `version: "3.9"` field |
| `.env` | Created | Local dev environment variables (do not commit) |

---

## Next Step

Once Docker Desktop is running and `make setup` completes successfully, mark this checkpoint as complete and proceed to:

**Task 3 — Bronze layer ingestion assets**
