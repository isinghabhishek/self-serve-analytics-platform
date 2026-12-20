"""Dagster sensors for the self-serve analytics platform.

Implements SensorDefinition for asset materialization failure alerts.
"""

from typing import Optional
from dagster import SensorEvaluationContext, SensorResult, sensor


@sensor(job_name="dbt_analytics_job")
def dbt_failure_sensor(context: SensorEvaluationContext):
    """Sensor that emits alerts on dbt asset materialization failure."""
    # In a real implementation, this would:
    # 1. Query for failed runs from the last tick
    # 2. Build an alert message with asset name, run ID, failure timestamp, error summary
    # 3. Send to Slack/email webhook
    
    # For now, return an empty result (sensor will be fleshed out in task 12)
    return SensorResult()


@sensor(job_name="bronze_ingestion_job")
def bronze_failure_sensor(context: SensorEvaluationContext):
    """Sensor that emits alerts on Bronze asset materialization failure."""
    # In a real implementation, this would:
    # 1. Query for failed runs from the last tick
    # 2. Build an alert message with asset name, run ID, failure timestamp, error summary
    # 3. Send to Slack/email webhook
    
    # For now, return an empty result (sensor will be fleshed out in task 12)
    return SensorResult()
