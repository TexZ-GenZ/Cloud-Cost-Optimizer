
"""Cost analysis and optimization recommendation generation."""

from typing import Any
import json

from cloud_cost_optimizer.llm_client import generate_json
from cloud_cost_optimizer.models import (
    CostOptimizationReport,
    Recommendation,
    ProjectProfile,
    BillingRecord,
)


def analyze_costs(
    project_profile: dict[str, Any],
    billing_records: list[dict[str, Any]],
) -> dict[str, Any]:
    """Analyze billing and produce a cost optimization report."""

    profile = ProjectProfile.model_validate(project_profile)
    billing_records = [
        BillingRecord.model_validate(record) for record in billing_records
    ]
    if not billing_records:
        raise ValueError("Billing records cannot be empty.")
    if len({record.month for record in billing_records}) != 1:
        raise ValueError("All billing records must belong to the same month.")

    budget = profile.budget_inr_per_month

    # 1. Calculate costs deterministically in Python

    costs_by_service = {}

    for record in billing_records:
        service = record.service
        costs_by_service[service] = (
            costs_by_service.get(service, 0) + record.cost_inr
        )

    total_cost = sum(costs_by_service.values())
    budget_variance = total_cost - budget
    is_over_budget = budget_variance > 0

    # 2. Generate optimization recommendations using the LLM

    cost_summary = {
        "monthly_budget_inr": budget,
        "total_monthly_cost_inr": total_cost,
        "costs_by_service_inr": costs_by_service,
        "budget_variance_inr": budget_variance,
        "is_over_budget": is_over_budget,
    }

    prompt = f"""
        Analyze the following project and its cloud billing.

        Project profile:
        {json.dumps(profile.model_dump(), indent=4)}

        Calculated billing summary:
        {json.dumps(cost_summary, indent=4)}

        Generate 6-10 practical cost optimization recommendations.

        Each recommendation must contain exactly these fields:
        - title: Short recommendation title.
        - service: Exact service name from the billing records being optimized.
        - current_cost_inr_per_month: Current monthly cost of that service.
        - problem: What cost issue this addresses.
        - actionable_steps: List of specific implementation steps.
        - potential_savings_inr_per_month: Estimated monthly savings in INR.
        - effort: Estimated implementation effort (Low, Medium, High).
        - risk_level: Potential implementation risk (Low, Medium, High).
        - cloud_providers: List of relevant cloud providers or services
        that offer alternatives, such as AWS, Azure, GCP, or open-source options.

        Instructions:
        - Base recommendations on the actual project profile and billing.
        - The service must exactly match a service in the billing records.
        - current_cost_inr_per_month must match the calculated cost
        of that service.
        - Prioritize services with high costs.
        - Prefer solutions compatible with the existing tech stack.
        - Suggest relevant multi-cloud or open-source alternatives.
        - Avoid unnecessary infrastructure.
        - Savings estimates must be realistic and non-negative.
        - Do not invent services unrelated to the project.
        - Return a JSON array containing 6-10 recommendations.
        - Return valid JSON only.
        """

    recommendations = generate_json(prompt)
    if not isinstance(recommendations, list) or not 6 <= len(recommendations) <= 10:
        raise ValueError("LLM must return 6-10 recommendations.")

    recommendations = [
        Recommendation.model_validate(recommendation)
        for recommendation in recommendations
    ]

    for recommendation in recommendations:
        if any(not step.strip() for step in recommendation.actionable_steps):
            raise ValueError("Recommendation steps cannot be empty.")
        if any(not provider.strip() for provider in recommendation.cloud_providers):
            raise ValueError("Recommendation providers cannot be empty.")
        if recommendation.service not in costs_by_service:
            raise ValueError("Recommendation references an unknown service.")
        if (
            recommendation.current_cost_inr_per_month
            != costs_by_service[recommendation.service]
        ):
            raise ValueError("Recommendation current cost does not match billing.")

    report = {
        "project_name": profile.name,
        "month": billing_records[0].month,
        "monthly_budget_inr": budget,
        "total_monthly_cost_inr": total_cost,
        "costs_by_service_inr": costs_by_service,
        "budget_variance_inr": budget_variance,
        "is_over_budget": is_over_budget,
        "recommendations": [
            recommendation.model_dump() for recommendation in recommendations
        ],
    }

    return CostOptimizationReport.model_validate(report).model_dump()
