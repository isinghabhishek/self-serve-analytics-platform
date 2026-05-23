# Self-Serve Analytics Platform

A layered analytics platform built on Dagster, dbt Core, Cube.js, and Metabase.

## Quick Start

### 1. Copy and configure environment variables

```bash
cp .env.example .env
# Edit .env and fill in the required values
```

### 2. Bootstrap the environment

```bash
make setup
```

This pulls Docker images, builds containers, and seeds the local DuckDB warehouse with sample data.

### 3. Start all services

```bash
make run
```

| Service | URL |
|---|---|
| Dagster UI | http://localhost:3000 |
| Cube REST API | http://localhost:4000 |
| Metabase | http://localhost:3001 |

### 4. Run tests

```bash
make test
```

### 5. Tear down

```bash
make teardown
```

## Using PostgreSQL instead of DuckDB

```bash
docker compose --profile postgres up -d
```

## Project Structure

```
self-serve-analytics-platform/
├── docker-compose.yml       # Service definitions
├── Makefile                 # Developer shortcuts
├── requirements.txt         # Python dependencies
├── .env.example             # Required environment variables
├── cube/                    # Cube.js semantic layer config
├── dagster_project/         # Dagster assets and definitions
├── dbt_project/             # dbt models, seeds, tests
│   ├── models/
│   │   ├── staging/         # Silver layer (marketing, finance)
│   │   └── marts/           # Gold layer (marketing, finance)
│   ├── seeds/               # Sample CSV data
│   ├── profiles.yml         # DuckDB local target (no env vars needed)
│   └── dbt_project.yml
├── scripts/                 # Utility scripts
│   └── validate_env.py      # Startup env var validation
└── tests/                   # Property-based tests (Hypothesis)
```
