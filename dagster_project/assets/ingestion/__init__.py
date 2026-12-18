"""Bronze layer ingestion assets for the self-serve analytics platform.

This module defines:
- SourceAsset definitions for each raw source (relational DB table and flat-file CSV)
- Ingestion asset functions that write raw rows to bronze.{source_name}_{entity} tables
- Partitioning and metadata handling for Bronze layer immutability
"""

from dagster import SourceAsset

# Marketing domain raw sources
ORDERS_SOURCE = SourceAsset(
    key=["bronze", "crm_db", "orders"],
    group_name="bronze",
    description="Raw orders data from CRM database table",
)

CUSTOMERS_SOURCE = SourceAsset(
    key=["bronze", "marketing_csv", "customers"],
    group_name="bronze",
    description="Raw customer data from marketing CSV file",
)

# Finance domain raw sources
INVOICES_SOURCE = SourceAsset(
    key=["bronze", "finance_db", "invoices"],
    group_name="bronze",
    description="Raw invoices data from finance database table",
)

CAMPAIGNS_SOURCE = SourceAsset(
    key=["bronze", "finance_csv", "campaigns"],
    group_name="bronze",
    description="Raw campaign data from finance CSV file",
)

__all__ = [
    "ORDERS_SOURCE",
    "CUSTOMERS_SOURCE",
    "INVOICES_SOURCE",
    "CAMPAIGNS_SOURCE",
]
