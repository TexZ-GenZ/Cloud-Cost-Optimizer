"""Pydantic models for the data used by the pipeline."""

from pydantic import BaseModel, ConfigDict, Field


class DataModel(BaseModel):
    """Shared rules for data returned by the LLM."""

    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        allow_inf_nan=False,
        str_strip_whitespace=True,
    )


class ProjectProfile(DataModel):
    """Structured description of a project."""

    name: str = Field(min_length=1)
    budget_inr_per_month: int | float = Field(gt=0)
    description: str = Field(min_length=1)
    tech_stack: dict[str, str]
    non_functional_requirements: list[str]


class BillingRecord(DataModel):
    """One synthetic cloud billing line item."""

    month: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    service: str = Field(min_length=1)
    usage_quantity: int | float = Field(ge=0)
    unit: str = Field(min_length=1)
    cost_inr: int | float = Field(ge=0)
    region: str = Field(min_length=1)
    description: str = Field(min_length=1)


class Recommendation(DataModel):
    """One cost optimization recommendation."""

    title: str = Field(min_length=1)
    service: str = Field(min_length=1)
    current_cost_inr_per_month: int | float = Field(ge=0)
    problem: str = Field(min_length=1)
    actionable_steps: list[str] = Field(min_length=1)
    potential_savings_inr_per_month: int | float = Field(ge=0)
    effort: str = Field(min_length=1)
    risk_level: str = Field(min_length=1)
    cloud_providers: list[str] = Field(min_length=1)


class CostOptimizationReport(DataModel):
    """Cost analysis results and recommendations."""

    project_name: str = Field(min_length=1)
    month: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    monthly_budget_inr: int | float = Field(gt=0)
    total_monthly_cost_inr: int | float = Field(ge=0)
    costs_by_service_inr: dict[str, int | float]
    budget_variance_inr: int | float
    is_over_budget: bool
    recommendations: list[Recommendation] = Field(min_length=6, max_length=10)
