#!/usr/bin/env python3
"""Startup environment variable validation script.

Checks that all required environment variables are present before any service
starts. Exits with code 1 if any variable is missing, code 0 otherwise.

Usage (standalone):
    python scripts/validate_env.py

Usage (as Docker ENTRYPOINT wrapper):
    ENTRYPOINT ["python", "scripts/validate_env.py"]
    CMD ["dagster-webserver", ...]
"""

import os
import sys

# Manifest of required environment variables with their purpose descriptions.
REQUIRED_VARS: list[dict] = [
    {
        "name": "CUBE_API_SECRET",
        "purpose": "Used to sign JWT tokens for Cube API authentication.",
    },
    {
        "name": "DAGSTER_HOME",
        "purpose": "Directory where Dagster stores run history, logs, and instance configuration.",
    },
    {
        "name": "METABASE_ADMIN_EMAIL",
        "purpose": "Email address for the initial Metabase administrator account.",
    },
    {
        "name": "METABASE_ADMIN_PASSWORD",
        "purpose": "Password for the initial Metabase administrator account.",
    },
    {
        "name": "DBT_PROFILES_DIR",
        "purpose": "Directory containing the dbt profiles.yml used to connect to the data warehouse.",
    },
]


def validate() -> list[str]:
    """Return a list of missing variable names."""
    return [var["name"] for var in REQUIRED_VARS if not os.environ.get(var["name"])]


def main(argv: list[str] | None = None) -> int:
    missing_names = validate()

    if missing_names:
        # Build a lookup for quick access to purpose descriptions.
        purpose_map = {var["name"]: var["purpose"] for var in REQUIRED_VARS}
        for name in missing_names:
            print(f"ERROR: Missing required environment variable '{name}'")
            print(f"  Purpose: {purpose_map[name]}")
        return 1

    # All variables present — optionally exec the remainder of argv as a
    # subprocess so this script can act as a transparent ENTRYPOINT wrapper.
    if argv:
        import subprocess

        result = subprocess.run(argv)
        return result.returncode

    return 0


if __name__ == "__main__":
    # When used as an ENTRYPOINT wrapper the remaining args are the real command.
    sys.exit(main(sys.argv[1:]))
