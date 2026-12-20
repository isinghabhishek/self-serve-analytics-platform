"""Dagster schedules for the self-serve analytics platform.

Implements ScheduleDefinition for periodic dbt model refresh.
"""

from dagster import ScheduleDefinition

# Default cron expression: every 4 hours
DBT_REFRESH_CRON_EXPRESSION = "0 */4 * * *"

dbt_refresh_schedule = ScheduleDefinition(
    job_name="dbt_analytics_assets",
    cron_schedule=DBT_REFRESH_CRON_EXPRESSION,
    execution_timezone="UTC",
)
