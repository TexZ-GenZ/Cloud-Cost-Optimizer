"""Synthetic cloud billing generation."""

import json
from typing import Any

from cloud_cost_optimizer.llm_client import generate_json
from cloud_cost_optimizer.models import BillingRecord, ProjectProfile


def generate_mock_billing(project_profile: dict[str, Any]) -> list[dict[str, Any]]:
    """Generate budget-aware synthetic billing records for a project profile."""

    profile = ProjectProfile.model_validate(project_profile)

    prompt = f"""
        Generate synthetic cloud billing records for the following project.

        Project profile:
        {json.dumps(profile.model_dump(), indent=2)}

        Return a JSON array containing 12-20 billing records.

        Each record must contain exactly these fields:
        {{
            "month": "2026-01",
            "service": "Compute - AWS EC2",
            "usage_quantity": 100,
            "unit": "hours",
            "cost_inr": 5000,
            "region": "ap-south-1",
            "description": "Compute instance usage"
        }}

        Instructions:
        - Generate between 12 and 20 records.
        - All records must belong to the same billing month.
        - Cover compute, database, storage, networking, and monitoring.
        - Use the project's tech stack to determine appropriate cloud services.
        - Generate realistic cloud usage and costs for the project's scale.
        - The total billing should generally be close to the monthly budget.
    """

    result = generate_json(prompt)

    if not isinstance(result, list) or not 12 <= len(result) <= 20:
        raise ValueError("Billing response must contain 12-20 records.")

    records = [BillingRecord.model_validate(record) for record in result]

    months = {record.month for record in records}
    if len(months) != 1:
        raise ValueError("All billing records must belong to the same month.")

    categories = ["compute", "database", "storage", "networking", "monitoring"]
    services = " ".join(record.service.lower() for record in records)
    for category in categories:
        if category not in services:
            raise ValueError(f"Missing billing category: {category}")

    return [record.model_dump() for record in records]
