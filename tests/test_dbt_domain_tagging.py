"""Property test for dbt model domain tagging.

Validates that all dbt models have a non-null, non-empty domain tag in their meta configuration.
"""

import json
from pathlib import Path
from typing import Dict, Any

import pytest
from hypothesis import given, strategies as st


def get_manifest() -> Dict[str, Any]:
    """Load the dbt manifest.json file."""
    manifest_path = Path('d:/Projects/DataEngineering/self-serve-analytics-platform/dbt_project/target/manifest.json')
    if not manifest_path.exists():
        raise FileNotFoundError(f"manifest.json not found at {manifest_path}")
    
    with open(manifest_path, 'r') as f:
        return json.load(f)


def get_gold_models(manifest: Dict[str, Any]) -> Dict[str, Any]:
    """Extract Gold layer models from the manifest."""
    models = {}
    for node_id, node in manifest.get('nodes', {}).items():
        if node.get('resource_type') == 'model':
            # Check if this is a Gold layer model (in marts/)
            if '/marts/' in node.get('original_file_path', ''):
                models[node_id] = node
    return models


# Feature: self-serve-analytics-platform, Property 11: dbt model domain tagging
@given(st.just('target/manifest.json'))
def test_dbt_model_domain_tagging(manifest_path: str):
    """
    Property 11: dbt model domain tagging
    
    For each model node in the manifest, assert node["config"]["meta"]["domain"] 
    is a non-null non-empty string.
    """
    # Load manifest
    manifest = get_manifest()
    
    # Get all models
    models = get_gold_models(manifest)
    
    # For each model, assert domain tag exists and is non-empty
    for node_id, node in models.items():
        config = node.get('config', {})
        meta = config.get('meta', {})
        domain = meta.get('domain')
        
        assert domain is not None, (
            f"Model {node_id} is missing 'domain' in meta configuration"
        )
        assert isinstance(domain, str), (
            f"Model {node_id} domain should be a string, got {type(domain)}"
        )
        assert len(domain.strip()) > 0, (
            f"Model {node_id} domain should be non-empty, got '{domain}'"
        )
        assert domain in ['marketing', 'finance'], (
            f"Model {node_id} domain should be 'marketing' or 'finance', got '{domain}'"
        )


# Feature: self-serve-analytics-platform, Property 11: dbt model domain tagging
def test_dbt_model_domain_tagging_all_models():
    """
    Property 11: dbt model domain tagging - verify all models including staging
    
    For each model in the project, assert it has a domain tag.
    """
    manifest = get_manifest()
    
    # Get all models (not just Gold layer)
    all_models = {}
    for node_id, node in manifest.get('nodes', {}).items():
        if node.get('resource_type') == 'model':
            all_models[node_id] = node
    
    # Verify each model has a domain
    for node_id, node in all_models.items():
        config = node.get('config', {})
        meta = config.get('meta', {})
        domain = meta.get('domain')
        
        assert domain is not None, (
            f"Model {node_id} is missing 'domain' in meta configuration"
        )
        assert isinstance(domain, str), (
            f"Model {node_id} domain should be a string, got {type(domain)}"
        )
        assert len(domain.strip()) > 0, (
            f"Model {node_id} domain should be non-empty, got '{domain}'"
        )
        assert domain in ['marketing', 'finance'], (
            f"Model {node_id} domain should be 'marketing' or 'finance', got '{domain}'"
        )