"""Project profile extraction."""

from typing import Any
from cloud_cost_optimizer.llm_client import generate_json


def extract_project_profile(description: str) -> dict[str, Any]:
    """Generate a structured project profile from a plain-English description."""

    if not description or not description.strip():
        raise ValueError("Please Provide a Description.")

    prompt = f"""
        Analyze the following project description and extract a structured project profile.

        Return a JSON object with exactly these fields:

        {{
            "name": "A concise project name",
            "budget_inr_per_month": null,
            "description": "A concise summary of the project",
            "tech_stack": {{}},
            "non_functional_requirements": []
        }}

        Instructions:
        - Extract the project name.
        - Extract the monthly budget in INR ONLY if explicitly mentioned.
        - If the budget is not mentioned, use null. Never estimate or invent one.
        - Summarize the project description.
        - Extract ALL technologies, tools, services, and infrastructure components
        mentioned in the description.
        - Group them into appropriate categories using descriptive keys.
        For example: backend, database, storage, monitoring, analytics,
        frontend, infrastructure, authentication, etc.
        - Do not restrict the response to these example categories.
        - Do not omit any explicitly mentioned component, even if it is not
        a programming language or framework.
        - Use string values for tech_stack.
        - Identify non-functional requirements.
        - Return valid JSON only.

        Project description:
        {description}
    """

    result = generate_json(prompt)

    if not isinstance(result, dict):
        raise ValueError("Invalid project profile returned by LLM.")

    if result.get("budget_inr_per_month") is None:
        raise ValueError("Please provide a monthly project budget.")

    if (
        isinstance(result["budget_inr_per_month"], bool)
        or not isinstance(result["budget_inr_per_month"], (int, float))
        or result["budget_inr_per_month"] <= 0
    ):
        raise ValueError("Monthly budget must be a positive number.")

    if not isinstance(result.get("name"), str) or not result["name"].strip():
        raise ValueError("Invalid project name.")

    if (
        not isinstance(result.get("description"), str)
        or not result["description"].strip()
    ):
        raise ValueError("Invalid project description.")

    if not isinstance(result.get("tech_stack"), dict) or not all(
        isinstance(v, str) for v in result["tech_stack"].values()
    ):
        raise ValueError("Invalid tech_stack.")

    if not isinstance(result.get("non_functional_requirements"), list) or not all(
        isinstance(v, str) for v in result["non_functional_requirements"]
    ):
        raise ValueError("Invalid non_functional_requirements.")

    return result
