"""Pydantic models for validating pipeline data."""

from typing import Annotated, Any, TypeVar

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    RootModel,
    StringConstraints,
    ValidationError,
    model_validator,
)

NonEmptyString = Annotated[
    str,
    StringConstraints(strict=True, strip_whitespace=True, min_length=1),
]
PositiveNumber = Annotated[int | float, Field(gt=0)]
NonNegativeNumber = Annotated[int | float, Field(ge=0)]
BillingMonth = Annotated[
    str,
    StringConstraints(strict=True, pattern=r"^\d{4}-(0[1-9]|1[0-2])$"),
]


class StrictModel(BaseModel):
    """Base model that rejects coercion and unexpected fields."""

    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        allow_inf_nan=False,
        str_strip_whitespace=True,
    )


class ProjectProfile(StrictModel):
    """Validated structured project profile."""

    name: NonEmptyString
    budget_inr_per_month: PositiveNumber
    description: NonEmptyString
    tech_stack: dict[NonEmptyString, NonEmptyString]
    non_functional_requirements: list[NonEmptyString]


class BillingRecord(StrictModel):
    """Validated monthly cloud billing line item."""

    month: BillingMonth
    service: NonEmptyString
    usage_quantity: NonNegativeNumber
    unit: NonEmptyString
    cost_inr: NonNegativeNumber
    region: NonEmptyString
    description: NonEmptyString


BillingRecordList = Annotated[
    list[BillingRecord],
    Field(min_length=12, max_length=20),
]


class BillingRecordBatch(RootModel[BillingRecordList]):
    """Validated billing list with shared-month and category requirements."""

    model_config = ConfigDict(strict=True, allow_inf_nan=False)

    @model_validator(mode="after")
    def validate_month_and_categories(self) -> "BillingRecordBatch":
        months = {record.month for record in self.root}
        if len(months) != 1:
            raise ValueError("All billing records must belong to the same month.")

        required_categories = {
            "compute",
            "database",
            "storage",
            "networking",
            "monitoring",
        }
        services = " ".join(record.service.lower() for record in self.root)
        missing_categories = [
            category
            for category in required_categories
            if category not in services
        ]
        if missing_categories:
            raise ValueError(
                "Missing billing categories: " + ", ".join(sorted(missing_categories))
            )

        return self


class OptimizationRecommendation(StrictModel):
    """Validated cost optimization recommendation."""

    title: NonEmptyString
    service: NonEmptyString
    current_cost_inr_per_month: NonNegativeNumber
    problem: NonEmptyString
    actionable_steps: Annotated[list[NonEmptyString], Field(min_length=1)]
    potential_savings_inr_per_month: NonNegativeNumber
    effort: NonEmptyString
    risk_level: NonEmptyString
    cloud_providers: Annotated[list[NonEmptyString], Field(min_length=1)]


RecommendationList = Annotated[
    list[OptimizationRecommendation],
    Field(min_length=6, max_length=10),
]


class CostOptimizationReport(StrictModel):
    """Validated analysis report, including internally consistent cost data."""

    project_name: NonEmptyString
    month: BillingMonth
    monthly_budget_inr: PositiveNumber
    total_monthly_cost_inr: NonNegativeNumber
    costs_by_service_inr: dict[NonEmptyString, NonNegativeNumber]
    budget_variance_inr: int | float
    is_over_budget: bool
    recommendations: RecommendationList

    @model_validator(mode="after")
    def validate_cost_calculations(self) -> "CostOptimizationReport":
        if sum(self.costs_by_service_inr.values()) != self.total_monthly_cost_inr:
            raise ValueError("Service costs must sum to the total monthly cost.")

        expected_variance = self.total_monthly_cost_inr - self.monthly_budget_inr
        if self.budget_variance_inr != expected_variance:
            raise ValueError("Budget variance does not match total cost and budget.")

        if self.is_over_budget != (self.total_monthly_cost_inr > self.monthly_budget_inr):
            raise ValueError("is_over_budget does not match the budget comparison.")

        for recommendation in self.recommendations:
            service_cost = self.costs_by_service_inr.get(recommendation.service)
            if service_cost is None:
                raise ValueError("Recommendation references an unknown service.")
            if recommendation.current_cost_inr_per_month != service_cost:
                raise ValueError(
                    "Recommendation current cost does not match billing."
                )

        return self


ModelT = TypeVar("ModelT", bound=BaseModel)


def validate_model(
    model_type: type[ModelT],
    data: Any,
    *,
    context: str,
) -> ModelT:
    """Validate data with a model and add context to validation errors."""
    try:
        return model_type.model_validate(data)
    except ValidationError as error:
        raise ValueError(f"{context}: {error}") from error
