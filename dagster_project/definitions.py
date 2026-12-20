"""Dagster Definitions object for the self-serve analytics platform.

Assets, schedules, sensors, and resources are added incrementally in
subsequent tasks (Bronze ingestion ? dbt integration ? Cube refresh ?
observability).
"""

from dagster import Definitions

# Import Bronze ingestion assets
from .assets.ingestion import (
    CAMPAIGNS_SOURCE,
    CUSTOMERS_SOURCE,
    INVOICES_SOURCE,
    ORDERS_SOURCE,
)
from .assets.ingestion.ingestion_assets import (
    orders_ingestion,
    customers_ingestion,
    invoices_ingestion,
    campaigns_ingestion,
)

# Import dbt assets
from .assets.dbt.dbt_assets import dbt_analytics_assets

# Import schedules, sensors, and jobs
from .schedules import dbt_refresh_schedule
from .sensors import dbt_failure_sensor, bronze_failure_sensor
from .jobs import DBT_ASSET_JOB, BRONZE_ASSET_JOB

# Define definitions with Bronze layer ingestion and dbt integration
defs = Definitions(
    assets=[
        # Bronze layer SourceAssets
        ORDERS_SOURCE,
        CUSTOMERS_SOURCE,
        INVOICES_SOURCE,
        CAMPAIGNS_SOURCE,
        # Bronze layer ingestion assets
        orders_ingestion,
        customers_ingestion,
        invoices_ingestion,
        campaigns_ingestion,
        # dbt analytics assets
        dbt_analytics_assets,
    ],
    schedules=[dbt_refresh_schedule],
    sensors=[dbt_failure_sensor, bronze_failure_sensor],
    jobs=[DBT_ASSET_JOB, BRONZE_ASSET_JOB],
    resources={},
)
