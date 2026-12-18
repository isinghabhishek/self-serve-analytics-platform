"""Property test for dbt docs column coverage.

Validates that all Gold layer models have non-empty description fields for all columns.
"""

import json
from pathlib import Path
from typing import Dict, Any, List

import pytest
from hypothesis import given, strategies as st


def get_catalog() -> Dict[str, Any]:
    """Load the dbt catalog.json file."""
    catalog_path = Path('d:/Projects/DataEngineering/self-serve-analytics-platform/dbt_project/target/catalog.json')
    if not catalog_path.exists():
        raise FileNotFoundError(f"catalog.json not found at {catalog_path}")
    
    with open(catalog_path, 'r') as f:
        return json.load(f)


def get_gold_models_from_manifest() -> List[str]:
    """Get list of Gold layer model names from manifest.json."""
    manifest_path = Path('d:/Projects/DataEngineering/self-serve-analytics-platform/dbt_project/target/manifest.json')
    with open(manifest_path, 'r') as f:
        manifest = json.load(f)
    
    gold_models = []
    for node_id, node in manifest.get('nodes', {}).items():
        if node.get('resource_type') == 'model':
            if '/marts/' in node.get('original_file_path', ''):
                # Extract model name from node_id
                model_name = node.get('name', '')
                if model_name:
                    gold_models.append(model_name)
    return gold_models


def get_gold_models_from_catalog(catalog: Dict[str, Any]) -> List[str]:
    """Get list of Gold layer model names from catalog.json."""
    gold_models = []
    for key, node in catalog.get('nodes', {}).items():
        # Extract model name from the key (format: "model.{project}.{model_name}")
        parts = key.split('.')
        if len(parts) >= 3:
            model_name = parts[2]
            # Check if it's a Gold layer model by looking at the original file path
            original_file_path = node.get('metadata', {}).get('schema', '')
            if '/marts/' in original_file_path or model_name.startswith(('fct_', 'dim_')):
                gold_models.append(model_name)
    return gold_models


# Feature: self-serve-analytics-platform, Property 14: dbt docs column coverage
@given(st.just('target/catalog.json'))
def test_dbt_docs_column_coverage(catalog_path: str):
    """
    Property 14: dbt docs column coverage
    
    After dbt docs generate, for each Gold layer model node assert 
    every column entry has a non-empty description field.
    """
    catalog = get_catalog()
    
    # Get Gold layer models
    gold_models = get_gold_models_from_manifest()
    
    # For each Gold layer model, check all columns have descriptions
    for model_name in gold_models:
        # Find the model in catalog
        model_key = None
        for key in catalog.get('nodes', {}).keys():
            if model_name in key:
                model_key = key
                break
        
        if model_key is None:
            # Skip if model not in catalog (might not be compiled yet)
            continue
        
        model_node = catalog['nodes'][model_key]
        columns = model_node.get('columns', {})
        
        for col_name, col_info in columns.items():
            description = col_info.get('description', '')
            assert description is not None, (
                f"Model {model_name} column '{col_name}' has null description"
            )
            assert isinstance(description, str), (
                f"Model {model_name} column '{col_name}' description should be a string, "
                f"got {type(description)}"
            )
            assert len(description.strip()) > 0, (
                f"Model {model_name} column '{col_name}' has empty description"
            )


# Feature: self-serve-analytics-platform, Property 14: dbt docs column coverage
def test_dbt_docs_column_coverage_all_gold_models():
    """
    Property 14: dbt docs column coverage - verify all Gold models have column descriptions.
    """
    catalog = get_catalog()
    
    # Get Gold layer models
    gold_models = get_gold_models_from_manifest()
    
    missing_descriptions = []
    
    for model_name in gold_models:
        # Find the model in catalog
        model_key = None
        for key in catalog.get('nodes', {}).keys():
            if model_name in key:
                model_key = key
                break
        
        if model_key is None:
            missing_descriptions.append((model_name, "model not found in catalog"))
            continue
        
        model_node = catalog['nodes'][model_key]
        columns = model_node.get('columns', {})
        
        for col_name, col_info in columns.items():
            description = col_info.get('description', '')
            if description is None or not isinstance(description, str) or len(description.strip()) == 0:
                missing_descriptions.append((model_name, col_name))
    
    # Assert no columns are missing descriptions
    assert len(missing_descriptions) == 0, (
        f"Found {len(missing_descriptions)} columns missing descriptions: "
        f"{missing_descriptions[:5]}{'...' if len(missing_descriptions) > 5 else ''}"
    )