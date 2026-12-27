"""Menu-driven command-line interface."""

import json
from pathlib import Path

from huggingface_hub.errors import HfHubHTTPError, InferenceTimeoutError

from cloud_cost_optimizer.analysis import analyze_costs
from cloud_cost_optimizer.billing import generate_mock_billing
from cloud_cost_optimizer.profile import extract_project_profile
from cloud_cost_optimizer.storage import load_json, load_text, save_json, save_text

PROJECT_DESCRIPTION_PATH = Path("data/project_description.txt")
PROJECT_PROFILE_PATH = Path("outputs/project_profile.json")
MOCK_BILLING_PATH = Path("outputs/mock_billing.json")
REPORT_PATH = Path("outputs/cost_optimization_report.json")
DEFAULT_EXPORT_PATH = Path("cost_optimization_report.json")


def _show_menu() -> None:
    """Display the available CLI actions."""
    print(
        "\nCloud Cost Optimizer\n"
        "1. Enter a new project description\n"
        "2. Run complete cost analysis\n"
        "3. View recommendations\n"
        "4. Export report\n"
        "5. Exit"
    )


def _enter_project_description() -> None:
    """Read and save a project description."""
    try:
        description = input("Enter project description: ").strip()
    except EOFError:
        print("\nDescription entry cancelled.")
        return

    if not description:
        print("Project description cannot be empty.")
        return

    try:
        save_text(PROJECT_DESCRIPTION_PATH, description)
    except OSError as error:
        print(f"Could not save project description: {error}")
        return

    print(f"Project description saved to {PROJECT_DESCRIPTION_PATH}.")


def _run_complete_cost_analysis() -> None:
    """Run each analysis stage and save its artifact."""
    try:
        description = load_text(PROJECT_DESCRIPTION_PATH)
    except FileNotFoundError:
        print("No project description found. Choose option 1 first.")
        return
    except OSError as error:
        print(f"Could not read the project description: {error}")
        return

    try:
        profile = extract_project_profile(description)
        save_json(PROJECT_PROFILE_PATH, profile)

        billing = generate_mock_billing(profile)
        save_json(MOCK_BILLING_PATH, billing)

        report = analyze_costs(profile, billing)
        save_json(REPORT_PATH, report)
    except (ValueError, HfHubHTTPError, InferenceTimeoutError) as error:
        print(f"Cost analysis failed: {error}")
        return
    except OSError as error:
        print(f"Could not save an analysis artifact: {error}")
        return

    print("Cost analysis completed.")
    print(f"Project: {report['project_name']}")
    print(f"Total monthly cost: INR {report['total_monthly_cost_inr']:,.2f}")
    print(f"Monthly budget: INR {report['monthly_budget_inr']:,.2f}")
    budget_status = "over budget" if report["is_over_budget"] else "within budget"
    print(f"Budget status: {budget_status}")
    print(f"Report saved to {REPORT_PATH}.")


def _load_report() -> dict | None:
    """Load the generated report, showing a useful error when unavailable."""
    try:
        report = load_json(REPORT_PATH)
    except FileNotFoundError:
        print("No cost report found. Run a complete cost analysis first.")
        return None
    except json.JSONDecodeError as error:
        print(f"The saved cost report is not valid JSON: {error}")
        return None
    except OSError as error:
        print(f"Could not read the cost report: {error}")
        return None

    if not isinstance(report, dict):
        print("The saved cost report has an invalid format.")
        return None

    return report


def _view_recommendations() -> None:
    """Display the recommendations from the saved report."""
    report = _load_report()
    if report is None:
        return

    recommendations = report.get("recommendations")
    if not isinstance(recommendations, list):
        print("The saved report does not contain a valid recommendations list.")
        return

    if not recommendations:
        print("The saved report contains no recommendations.")
        return

    for index, recommendation in enumerate(recommendations, start=1):
        if not isinstance(recommendation, dict):
            print(f"{index}. Invalid recommendation entry.")
            continue

        print(f"\n{index}. {recommendation.get('title', 'Untitled recommendation')}")
        print(f"   Service: {recommendation.get('service', 'Not specified')}")
        print(f"   Problem: {recommendation.get('problem', 'Not specified')}")
        print(
            "   Potential monthly savings: INR "
            f"{recommendation.get('potential_savings_inr_per_month', 0):,.2f}"
        )
        print(f"   Effort: {recommendation.get('effort', 'Not specified')}")
        print(f"   Risk: {recommendation.get('risk_level', 'Not specified')}")
        providers = recommendation.get("cloud_providers", [])
        if isinstance(providers, list) and providers:
            print(f"   Alternatives: {', '.join(providers)}")
        print("   Steps:")
        steps = recommendation.get("actionable_steps", [])
        if isinstance(steps, list):
            for step in steps:
                print(f"   - {step}")


def _export_report() -> None:
    """Copy the generated report to a user-selected JSON file."""
    report = _load_report()
    if report is None:
        return

    try:
        destination_text = input(
            f"Export path [{DEFAULT_EXPORT_PATH}]: "
        ).strip()
    except EOFError:
        print("\nReport export cancelled.")
        return

    destination = Path(destination_text) if destination_text else DEFAULT_EXPORT_PATH

    try:
        save_json(destination, report)
    except OSError as error:
        print(f"Could not export the report: {error}")
        return

    print(f"Report exported to {destination}.")


def main() -> None:
    """Start the Cloud Cost Optimizer CLI."""
    while True:
        _show_menu()
        try:
            choice = input("Choose an option (1-5): ").strip()
        except EOFError:
            print("\nExiting Cloud Cost Optimizer.")
            return

        if choice == "1":
            _enter_project_description()
        elif choice == "2":
            _run_complete_cost_analysis()
        elif choice == "3":
            _view_recommendations()
        elif choice == "4":
            _export_report()
        elif choice == "5":
            print("Exiting Cloud Cost Optimizer.")
            return
        else:
            print("Invalid choice. Enter a number from 1 to 5.")
