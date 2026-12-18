"""Dagster Definitions object for the self-serve analytics platform.

Assets, schedules, sensors, and resources are added incrementally in
subsequent tasks (Bronze ingestion → dbt integration → Cube refresh →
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

# Define definitions with Bronze layer ingestion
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
    ],
    schedules=[],
    sensors=[],
    resources={},
)
