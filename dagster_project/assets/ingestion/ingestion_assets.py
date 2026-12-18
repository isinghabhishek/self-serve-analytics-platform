"""Bronze layer ingestion asset functions.

These assets read raw data from various sources (database tables, CSV files)
and write it to the Bronze layer with partitioning and metadata.
"""

import os
from datetime import datetime, timezone
from typing import Any, Dict

import pandas as pd
from dagster import (
    AssetExecutionContext,
    AssetIn,
    DailyPartitionsDefinition,
    MaterializeResult,
    asset,
)

# Import source assets
from . import CAMPAIGNS_SOURCE, CUSTOMERS_SOURCE, INVOICES_SOURCE, ORDERS_SOURCE

# Define daily partitions for Bronze layer
BRONZE_PARTITIONS = DailyPartitionsDefinition(
    start_date="2024-01-01",
    end_date="2024-12-31",
    fmt="%Y-%m-%d",
    partition_time_zone="UTC",
)


def build_bronze_metadata(
    df: pd.DataFrame,
    source_name: str,
    entity_name: str,
) -> Dict[str, Any]:
    """Build metadata dict for Bronze layer asset materialization.

    Args:
        df: DataFrame containing the ingested data
        source_name: Name of the source system (e.g., 'crm_db', 'marketing_csv')
        entity_name: Name of the entity (e.g., 'orders', 'customers')

    Returns:
        Dictionary containing row_count, source_name, and other metadata
    """
    return {
        "row_count": len(df),
        "source_name": source_name,
        "entity_name": entity_name,
        "ingestion_timestamp": datetime.now(timezone.utc).isoformat(),
    }


def create_ingestion_asset(
    source_asset,
    source_name: str,
    entity_name: str,
    database_table: str = None,
    csv_path: str = None,
) -> asset:
    """Factory function to create Bronze layer ingestion assets.

    Args:
        source_asset: The SourceAsset definition
        source_name: Name of the source system
        entity_name: Name of the entity being ingested
        database_table: (Optional) Database table name for DB sources
        csv_path: (Optional) Path to CSV file for file sources

    Returns:
        A Dagster asset function for Bronze layer ingestion
    """

    @asset(
        name=f"{source_name}_{entity_name}",
        group_name="bronze",
        partitions_def=BRONZE_PARTITIONS,
        ins={
            "source_data": AssetIn(
                key=source_asset.key,
                metadata={"source_name": source_name, "entity_name": entity_name}
            )
        },
        io_manager_key="parquet_io_manager",
        required_resource_keys={"db_resource"},
    )
    def ingestion_asset(
        context: AssetExecutionContext,
        source_data: pd.DataFrame,
    ) -> MaterializeResult:
        """Ingest data from source into Bronze layer table.

        Args:
            context: Asset execution context containing partition information
            source_data: DataFrame containing raw source data

        Returns:
            MaterializeResult containing the DataFrame and metadata

        Raises:
            dagster.Failure: If the source is unavailable
        """
        partition_date = context.partition_key
        timestamp = datetime.now(timezone.utc).isoformat()

        # Validate input
        if source_data is None or len(source_data) == 0:
            raise Exception(
                f"Source '{source_name}' unavailable at {timestamp}. "
                f"No data returned for partition {partition_date}."
            )

        # Add Bronze layer metadata columns
        # Note: _ingestion_date is the partition date, not from source
        df = source_data.copy()
        df["_ingestion_date"] = pd.to_datetime(partition_date).date()
        df["_source_name"] = source_name
        df["_ingested_at"] = timestamp

        # Ensure all source columns are preserved as TEXT
        # Convert all columns to string to preserve raw values
        for col in df.columns:
            if col not in ["_ingestion_date", "_source_name", "_ingested_at"]:
                df[col] = df[col].astype(str)

        # Build metadata for output
        metadata = build_bronze_metadata(df, source_name, entity_name)

        return MaterializeResult(
            metadata=metadata,
        )

    return ingestion_asset


# Create individual ingestion assets
orders_ingestion = create_ingestion_asset(
    source_asset=ORDERS_SOURCE,
    source_name="crm_db",
    entity_name="orders",
)

customers_ingestion = create_ingestion_asset(
    source_asset=CUSTOMERS_SOURCE,
    source_name="marketing_csv",
    entity_name="customers",
)

invoices_ingestion = create_ingestion_asset(
    source_asset=INVOICES_SOURCE,
    source_name="finance_db",
    entity_name="invoices",
)

campaigns_ingestion = create_ingestion_asset(
    source_asset=CAMPAIGNS_SOURCE,
    source_name="finance_csv",
    entity_name="campaigns",
)

__all__ = [
    "bronze_ingestion_assets",
    "orders_ingestion",
    "customers_ingestion",
    "invoices_ingestion",
    "campaigns_ingestion",
]
