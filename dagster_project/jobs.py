"""Dagster concurrency limits for the self-serve analytics platform.

Implements ConcurrencyLimit resource to queue concurrent runs per asset group.
"""

from dagster import AssetSelection, define_asset_job

# Define jobs with concurrency limits
DBT_ASSET_JOB = define_asset_job(
    name="dbt_analytics_job",
    selection=AssetSelection.groups("dbt"),
    tags={"dagster/concurrency_limit": "1"},
)

BRONZE_ASSET_JOB = define_asset_job(
    name="bronze_ingestion_job",
    selection=AssetSelection.groups("bronze"),
    tags={"dagster/concurrency_limit": "1"},
)
