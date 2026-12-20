"""Dagster dbt assets for the self-serve analytics platform.

Implements @dbt_assets decorator that loads target/manifest.json at definition time.
Asset keys follow {database}/{schema}/{model_name} pattern.
"""

import os
from pathlib import Path
from dagster import AssetExecutionContext
from dagster_dbt import dbt_assets

# Get the workspace root directory
WORKSPACE_ROOT = Path(__file__).parent.parent.parent.parent

# Path to dbt project
DBT_PROJECT_PATH = WORKSPACE_ROOT / "dbt_project"

# Path to dbt manifest
DBT_MANIFEST_PATH = DBT_PROJECT_PATH / "target" / "manifest.json"


@dbt_assets(
    manifest=DBT_MANIFEST_PATH,
    select="fct_orders dim_customers fct_invoices dim_campaigns",
)
def dbt_analytics_assets(context: AssetExecutionContext):
    """Dagster assets for dbt analytics models.
    
    These assets depend on Bronze layer SourceAssets via explicit dependencies
    in dagster_project/definitions.py.
    """
    yield from dbt_assets(context)
