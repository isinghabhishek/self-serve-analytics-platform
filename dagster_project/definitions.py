"""Dagster Definitions object for the self-serve analytics platform.

Assets, schedules, sensors, and resources are added incrementally in
subsequent tasks (Bronze ingestion → dbt integration → Cube refresh →
observability).
"""

from dagster import Definitions

# Empty definitions skeleton — populated in tasks 3, 7, 8, and 12.
defs = Definitions(
    assets=[],
    schedules=[],
    sensors=[],
    resources={},
)
