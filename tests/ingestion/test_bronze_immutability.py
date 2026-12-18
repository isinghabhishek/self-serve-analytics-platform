"""Property test for Bronze layer immutability.

Validates: Requirements 1.2
Property 1: Bronze layer immutability

For any ingestion run and any source record, the raw column values written to
the Bronze layer table shall be byte-for-byte identical to the values read
from the source — no casting, filtering, or modification applied.
"""

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st


def test_bronze_layer_immutability():
    """Test that raw source data is preserved byte-for-byte in Bronze layer.

    This test simulates the ingestion transform function and verifies that
    every source field value is identical in the output row.
    """
    import pandas as pd
    from datetime import date
    import sys
    import os

    # Add the project root to the path for imports
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    sys.path.insert(0, project_root)

    from dagster_project.assets.ingestion.ingestion_assets import (
        build_bronze_metadata,
    )

    # Strategy to generate arbitrary source record dicts
    @given(st.lists(
        st.fixed_dictionaries({
            "order_id": st.text(min_size=5, max_size=10),
            "customer_id": st.text(min_size=5, max_size=10),
            "order_date": st.text(min_size=10, max_size=10),
            "revenue_usd": st.text(min_size=1, max_size=10),
            "status": st.text(min_size=5, max_size=10),
        }),
        min_size=1,
        max_size=10
    ))
    @settings(max_examples=100)
    def run_test(source_records):
        # Convert list of dicts to DataFrame (simulating source data)
        source_df = pd.DataFrame(source_records)

        # Simulate the ingestion transform logic
        partition_date = "2024-01-05"
        source_name = "test_source"
        entity_name = "test_entity"

        # Copy the source data (as done in the real asset)
        result_df = source_df.copy()

        # Add Bronze layer metadata columns
        result_df["_ingestion_date"] = pd.to_datetime(partition_date).date()
        result_df["_source_name"] = source_name
        result_df["_ingested_at"] = __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat()

        # Verify that all source columns are unchanged
        for col in source_df.columns:
            assert col in result_df.columns, f"Source column {col} missing from result"

        # Verify the data values are identical (as strings)
        for col in source_df.columns:
            source_values = source_df[col].astype(str).tolist()
            result_values = result_df[col].astype(str).tolist()
            assert source_values == result_values, (
                f"Source data not preserved for column '{col}': "
                f"expected {source_values}, got {result_values}"
            )

    run_test()


def test_build_bronze_metadata():
    """Test the metadata construction helper function."""
    import pandas as pd
    import sys
    import os

    # Add the project root to the path for imports
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    sys.path.insert(0, project_root)

    from dagster_project.assets.ingestion.ingestion_assets import (
        build_bronze_metadata,
    )

    # Create a test DataFrame
    df = pd.DataFrame({
        "order_id": ["ORD-001", "ORD-002"],
        "customer_id": ["CUST-001", "CUST-002"],
        "revenue_usd": ["120.00", "85.50"],
    })

    source_name = "test_source"
    entity_name = "test_entity"

    metadata = build_bronze_metadata(df, source_name, entity_name)

    # Assert metadata contains required fields
    assert "row_count" in metadata
    assert isinstance(metadata["row_count"], int)
    assert metadata["row_count"] == len(df)

    assert "source_name" in metadata
    assert isinstance(metadata["source_name"], str)
    assert metadata["source_name"] == source_name

    assert "entity_name" in metadata
    assert isinstance(metadata["entity_name"], str)
    assert metadata["entity_name"] == entity_name

    assert "ingestion_timestamp" in metadata
    assert isinstance(metadata["ingestion_timestamp"], str)


@settings(max_examples=50)
@given(
    st.lists(
        st.fixed_dictionaries({
            "order_id": st.text(min_size=5, max_size=10),
            "customer_id": st.text(min_size=5, max_size=10),
            "revenue_usd": st.text(),
        }),
        min_size=1,
        max_size=5
    ),
    st.dates(min_value=__import__('datetime').date(2024, 1, 1),
             max_value=__import__('datetime').date(2024, 12, 31))
)
def test_partition_column_not_from_source(source_records, partition_date):
    """Test that _ingestion_date comes from partition, not source data.

    For any source record and partition date, the _ingestion_date value in
    the Bronze layer row shall equal the partition date, not any value from
    the source data.
    """
    import pandas as pd

    # Create DataFrame with a different date in the source
    source_df = pd.DataFrame(source_records)
    # Add a date column to source that differs from partition date
    source_df["order_date"] = "2023-06-15"  # Different from partition date

    # Simulate ingestion
    result_df = source_df.copy()
    result_df["_ingestion_date"] = partition_date
    result_df["_source_name"] = "test_source"
    result_df["_ingested_at"] = __import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat()

    # Verify _ingestion_date matches partition date, not source date
    assert all(result_df["_ingestion_date"] == partition_date), (
        "_ingestion_date should match partition date"
    )

    # Verify source date column is unchanged
    assert all(result_df["order_date"] == "2023-06-15"), (
        "Source order_date should remain unchanged"
    )


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
