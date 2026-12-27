"""Project profile extraction."""

from typing import Any

from cloud_cost_optimizer.llm_client import generate_json
from cloud_cost_optimizer.models import ProjectProfile, validate_model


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

    if isinstance(result, dict) and result.get("budget_inr_per_month") is None:
        raise ValueError("Please provide a monthly project budget.")

    profile = validate_model(
        ProjectProfile,
        result,
        context="Invalid project profile returned by LLM",
    )
    return profile.model_dump()
