
"""Cost analysis and optimization recommendation generation."""

from typing import Any
import json

from cloud_cost_optimizer.llm_client import generate_json

def analyze_costs(
    project_profile: dict[str, Any],
    billing_records: list[dict[str, Any]],
) -> dict[str, Any]:
    """Analyze billing and produce a cost optimization report."""

    if not billing_records:
        raise ValueError("Billing records cannot be empty.")

    budget = project_profile.get("budget_inr_per_month")

    if isinstance(budget, bool) or not isinstance(budget, (int, float)) or budget <= 0:
        raise ValueError("Invalid monthly project budget.")

    # 1. Calculate costs deterministically in Python

    total_cost = sum(record["cost_inr"] for record in billing_records)

    costs_by_service = {}

    for record in billing_records:
        service = record["service"]
        costs_by_service[service] = (
            costs_by_service.get(service, 0) + record["cost_inr"]
        )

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
        {json.dumps(project_profile, indent=4)}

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

    # 3. Validate recommendations

    if not isinstance(recommendations, list) or not 6 <= len(recommendations) <= 10:
        raise ValueError("LLM must return 6-10 recommendations.")

    required_fields = {
        "title",
        "service",
        "current_cost_inr_per_month",
        "problem",
        "actionable_steps",
        "potential_savings_inr_per_month",
        "effort",
        "risk_level",
        "cloud_providers",
    }

    for recommendation in recommendations:
        if not isinstance(recommendation, dict) or not required_fields.issubset(recommendation):
            raise ValueError("Invalid recommendation: Missing required fields.")

        for field in ["title", "service", "problem", "effort", "risk_level"]:
            if not isinstance(recommendation[field], str) or not recommendation[field].strip():
                raise ValueError(f"Invalid recommendation field: {field}")

        # Ensure the recommended service exists in the billing records
        if recommendation["service"] not in costs_by_service:
            raise ValueError("Recommendation references an unknown service.")

        # Validate list fields
        for field in ["actionable_steps", "cloud_providers"]:
            if not isinstance(recommendation[field], list) or not all(
                isinstance(item, str) and item.strip()
                for item in recommendation[field]
            ):
                raise ValueError(f"Invalid recommendation field: {field}")

        # Validate numeric fields
        for field in [
            "current_cost_inr_per_month",
            "potential_savings_inr_per_month",
        ]:
            value = recommendation[field]

            if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
                raise ValueError(f"Invalid recommendation field: {field}")

        # Ensure current cost matches Python's calculated value
        if recommendation["current_cost_inr_per_month"] != costs_by_service[recommendation["service"]]:
            raise ValueError("Recommendation current cost does not match billing.")

    # 4. Assemble report

    report = {
        "project_name": project_profile["name"],
        "month": billing_records[0]["month"],
        "monthly_budget_inr": budget,
        "total_monthly_cost_inr": total_cost,
        "costs_by_service_inr": costs_by_service,
        "budget_variance_inr": budget_variance,
        "is_over_budget": is_over_budget,
        "recommendations": recommendations,
    }

    return report
