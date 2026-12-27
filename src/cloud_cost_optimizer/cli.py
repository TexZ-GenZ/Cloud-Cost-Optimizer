"""Menu-driven command-line interface."""

from pathlib import Path

from cloud_cost_optimizer.storage import save_text

PROJECT_DESCRIPTION_PATH = Path("data") / "project_description.txt"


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
    description = input("Enter project description: ").strip()
    if not description:
        print("Project description cannot be empty.")
        return

    try:
        save_text(PROJECT_DESCRIPTION_PATH, description)
    except OSError as error:
        print(f"Could not save project description: {error}")
        return

    print(f"Project description saved to {PROJECT_DESCRIPTION_PATH}.")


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
        elif choice in {"2", "3", "4"}:
            print("This option is not implemented yet.")
        elif choice == "5":
            print("Exiting Cloud Cost Optimizer.")
            return
        else:
            print("Invalid choice. Enter a number from 1 to 5.")
