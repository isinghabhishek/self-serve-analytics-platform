"""Property test for asset metadata recorded on materialization.

Validates: Requirements 1.5, 7.4
Property 3: Asset metadata recorded on materialization

For any Bronze layer asset materialization, the resulting Dagster asset
metadata shall contain a non-null integer row_count and a non-null non-empty
string source_name.
"""

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st


def test_metadata_construction_with_random_data():
    """Test that build_bronze_metadata always returns required fields.

    Generate arbitrary lists of source rows and run through the metadata
    construction helper; assert the returned dict contains non-null integer
    row_count and non-null non-empty string source_name.
    """
    import pandas as pd
    import sys
    import os

    # Add the project root to the path for imports
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    sys.path.insert(0, project_root)

    from dagster_project.assets.ingestion.ingestion_assets import (
        build_bronze_metadata,
    )

    @settings(max_examples=100)
    @given(
        # Generate arbitrary lists of source rows
        st.lists(
            st.dictionaries(
                keys=st.text(min_size=1, max_size=20),
                values=st.text(min_size=1, max_size=100),
                min_size=1,
                max_size=10
            ),
            min_size=1,
            max_size=100
        ),
        # Generate arbitrary source names
        st.text(min_size=1, max_size=50)
    )
    def run_test(source_rows, source_name):
        # Create DataFrame from source rows
        df = pd.DataFrame(source_rows)

        # Run metadata construction
        metadata = build_bronze_metadata(df, source_name, "test_entity")

        # Assert row_count is non-null integer
        assert "row_count" in metadata, "metadata must contain row_count"
        assert metadata["row_count"] is not None, "row_count must be non-null"
        assert isinstance(metadata["row_count"], int), (
            f"row_count must be integer, got {type(metadata['row_count'])}"
        )
        assert metadata["row_count"] == len(df), (
            f"row_count {metadata['row_count']} must match DataFrame length {len(df)}"
        )

        # Assert source_name is non-null non-empty string
        assert "source_name" in metadata, "metadata must contain source_name"
        assert metadata["source_name"] is not None, "source_name must be non-null"
        assert isinstance(metadata["source_name"], str), (
            f"source_name must be string, got {type(metadata['source_name'])}"
        )
        assert len(metadata["source_name"]) > 0, (
            "source_name must be non-empty"
        )

    run_test()


@settings(max_examples=50)
@given(
    st.integers(min_value=0, max_value=10000),
    st.text(min_size=1, max_size=100)
)
def test_metadata_edge_cases(row_count, source_name):
    """Test metadata construction with edge cases (empty data, unusual names)."""
    import pandas as pd
    import sys
    import os

    # Add the project root to the path for imports
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    sys.path.insert(0, project_root)

    from dagster_project.assets.ingestion.ingestion_assets import (
        build_bronze_metadata,
    )

    # Create empty DataFrame if row_count is 0
    if row_count == 0:
        df = pd.DataFrame()
    else:
        df = pd.DataFrame({
            "col1": list(range(row_count)),
            "col2": [f"value_{i}" for i in range(row_count)],
        })

    metadata = build_bronze_metadata(df, source_name, "test_entity")

    # Assert required fields exist and have correct types
    assert isinstance(metadata["row_count"], int)
    assert metadata["source_name"] == source_name


@settings(max_examples=50)
@given(
    st.dictionaries(
        keys=st.text(min_size=1, max_size=20),
        values=st.text(min_size=1, max_size=100),
        min_size=5,
        max_size=50
    ),
    st.text(min_size=1, max_size=100)
)
def test_metadata_preserves_source_name(source_cols, source_name):
    """Test that source_name is preserved exactly in metadata."""
    import pandas as pd
    import sys
    import os

    # Add the project root to the path for imports
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    sys.path.insert(0, project_root)

    from dagster_project.assets.ingestion.ingestion_assets import (
        build_bronze_metadata,
    )

    df = pd.DataFrame([source_cols])

    metadata = build_bronze_metadata(df, source_name, "test_entity")

    assert metadata["source_name"] == source_name, (
        f"source_name should be '{source_name}', got '{metadata['source_name']}'"
    )


def test_metadata_contains_all_required_fields():
    """Test that all required metadata fields are present."""
    import pandas as pd
    import sys
    import os

    # Add the project root to the path for imports
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    sys.path.insert(0, project_root)

    from dagster_project.assets.ingestion.ingestion_assets import (
        build_bronze_metadata,
    )

    df = pd.DataFrame({
        "order_id": ["ORD-001"],
        "customer_id": ["CUST-001"],
    })

    metadata = build_bronze_metadata(df, "test_source", "test_entity")

    required_fields = {"row_count", "source_name", "entity_name", "ingestion_timestamp"}

    for field in required_fields:
        assert field in metadata, f"metadata must contain '{field}' field"
        assert metadata[field] is not None, f"metadata['{field}'] must not be null"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
