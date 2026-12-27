"""Synthetic cloud billing generation."""

from typing import Any
import json
from datetime import datetime
from cloud_cost_optimizer.llm_client import generate_json


def generate_mock_billing(project_profile: dict[str, Any]) -> list[dict[str, Any]]:
    """Generate budget-aware synthetic billing records for a project profile."""

    prompt = f"""
        Generate synthetic cloud billing records for the following project.

        Project profile:
        {json.dumps(project_profile, indent=2)}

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

    required_fields = {
        "month",
        "service",
        "usage_quantity",
        "unit",
        "cost_inr",
        "region",
        "description",
    }

    for record in result:
        if not isinstance(record, dict) or not required_fields.issubset(record):
            raise ValueError("Invalid billing record: Missing required fields.")

        for field in ["month", "service", "unit", "region", "description"]:
            if not isinstance(record[field], str) or not record[field].strip():
                raise ValueError(f"Invalid billing field: {field}")

        for field in ["usage_quantity", "cost_inr"]:
            value = record[field]
            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or value < 0
            ):
                raise ValueError(
                    f"Invalid billing field: {field} must be a non-negative number."
                )

    # Ensure all records belong to the same billing month
    months = {record["month"] for record in result}

    if len(months) != 1:
        raise ValueError("All billing records must belong to the same month.")

    try:
        datetime.strptime(record["month"], "%Y-%m")
    except ValueError:
        raise ValueError("Invalid month format. Expected YYYY-MM.")

    categories = ["compute", "database", "storage", "networking", "monitoring"]

    services = " ".join(record["service"].lower() for record in result)

    for category in categories:
        if category not in services:
            raise ValueError(f"Missing billing category: {category}")

    return result
