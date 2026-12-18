"""Utility functions for dbt Silver layer deduplication property tests."""

from typing import List, Dict, Any


def deduplicate(rows: List[Dict[str, Any]], partition_key: str) -> List[Dict[str, Any]]:
    """
    Deduplicate rows by partition_key, keeping the most recent record.
    
    This function mimics the dbt deduplication logic using ROW_NUMBER() window function.
    
    Args:
        rows: List of row dictionaries containing the data
        partition_key: The key column to partition by (e.g., 'order_id', 'customer_id')
        
    Returns:
        List of deduplicated rows, one per unique partition_key value
    """
    # Group rows by partition_key
    grouped: Dict[Any, List[Dict[str, Any]]] = {}
    for row in rows:
        key = row.get(partition_key)
        if key not in grouped:
            grouped[key] = []
        grouped[key].append(row)
    
    # For each group, keep the row with the maximum _ingested_at timestamp
    result = []
    for key, group_rows in grouped.items():
        # Sort by _ingested_at descending and take the first
        sorted_rows = sorted(
            group_rows,
            key=lambda r: r.get('_ingested_at', ''),
            reverse=True
        )
        result.append(sorted_rows[0])
    
    return result