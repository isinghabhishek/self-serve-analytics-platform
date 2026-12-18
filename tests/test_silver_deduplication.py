"""Property test for Silver layer deduplication.

Validates that Silver layer staging models correctly deduplicate records by their natural keys.
"""

import pytest
from hypothesis import given, strategies as st

from .utils.dbt_deduplication import deduplicate


# Strategy to generate source rows with a natural key and ingestion timestamp
@st.composite
def source_row_strategy(draw):
    """Generate a source row with a natural key and _ingested_at timestamp."""
    natural_key = draw(st.text(min_size=1, max_size=50))
    timestamp = draw(st.datetimes())
    return {
        'order_id': natural_key,
        'customer_id': draw(st.text(min_size=1, max_size=50)),
        'order_date': draw(st.dates()),
        'revenue_usd': str(draw(st.decimals(min_value=0, max_value=10000))),
        'status': draw(st.sampled_from(['completed', 'pending', 'refunded', 'cancelled', 'unknown'])),
        '_ingestion_date': draw(st.dates()),
        '_source_name': draw(st.text(min_size=1, max_size=50)),
        '_ingested_at': timestamp.isoformat()
    }


# Feature: self-serve-analytics-platform, Property 4: Silver layer deduplication
@given(st.lists(source_row_strategy(), min_size=1))
def test_silver_deduplication(rows):
    """
    Property 4: Silver layer deduplication
    
    For any set of source rows sharing the same natural key, 
    the deduplicate() function SHALL contain exactly one row for that key.
    """
    # Run deduplication on order_id
    deduped = deduplicate(rows, partition_key='order_id')
    
    # Assert exactly one row per unique order_id
    order_ids = [row['order_id'] for row in deduped]
    assert len(order_ids) == len(set(order_ids)), (
        f"Expected unique order_ids, but got duplicates: "
        f"{[oid for oid in order_ids if order_ids.count(oid) > 1]}"
    )
    
    # Assert we have at least one row
    assert len(deduped) >= 1, "Expected at least one row after deduplication"


# Feature: self-serve-analytics-platform, Property 4: Silver layer deduplication
@given(st.lists(source_row_strategy(), min_size=1))
def test_silver_deduplication_customer_id(rows):
    """
    Property 4: Silver layer deduplication - customer_id partition
    
    For any set of source rows sharing the same customer_id, 
    the deduplicate() function SHALL contain exactly one row for that key.
    """
    # Modify rows to have customer_id as the key
    modified_rows = []
    for row in rows:
        modified_row = row.copy()
        modified_row['customer_id'] = row['order_id']  # Reuse order_id as customer_id
        modified_rows.append(modified_row)
    
    # Run deduplication on customer_id
    deduped = deduplicate(modified_rows, partition_key='customer_id')
    
    # Assert exactly one row per unique customer_id
    customer_ids = [row['customer_id'] for row in deduped]
    assert len(customer_ids) == len(set(customer_ids)), (
        f"Expected unique customer_ids, but got duplicates: "
        f"{[cid for cid in customer_ids if customer_ids.count(cid) > 1]}"
    )


# Feature: self-serve-analytics-platform, Property 4: Silver layer deduplication
@given(st.lists(source_row_strategy(), min_size=1))
def test_silver_deduplication_keeps_latest(rows):
    """
    Property 4: Silver layer deduplication - keeps most recent record
    
    When multiple rows share the same natural key, 
    the deduplicate() function SHALL keep the row with the most recent _ingested_at timestamp.
    """
    # Create two rows with the same order_id but different timestamps
    rows_with_duplicate = [
        {
            'order_id': 'ORD-001',
            'customer_id': 'CUST-001',
            'order_date': '2024-01-05',
            'revenue_usd': '100.00',
            'status': 'completed',
            '_ingestion_date': '2024-01-05',
            '_source_name': 'crm_db',
            '_ingested_at': '2024-01-06T10:00:00'
        },
        {
            'order_id': 'ORD-001',
            'customer_id': 'CUST-002',  # Different customer_id
            'order_date': '2024-01-05',
            'revenue_usd': '100.00',
            'status': 'completed',
            '_ingestion_date': '2024-01-05',
            '_source_name': 'crm_db',
            '_ingested_at': '2024-01-06T11:00:00'  # Later timestamp
        }
    ]
    
    deduped = deduplicate(rows_with_duplicate, partition_key='order_id')
    
    # Assert we have exactly one row
    assert len(deduped) == 1, f"Expected 1 row, got {len(deduped)}"
    
    # Assert it's the latest one (customer_id = CUST-002)
    assert deduped[0]['customer_id'] == 'CUST-002', (
        f"Expected to keep latest record with customer_id CUST-002, "
        f"but got {deduped[0]['customer_id']}"
    )