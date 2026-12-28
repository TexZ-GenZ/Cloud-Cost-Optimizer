# Cloud Cost Optimizer

A Python CLI that uses an LLM to extract a project profile, generate synthetic
cloud billing data, and create cost optimization recommendations.

## Requirements

- Python 3.10 or newer
- [uv](https://docs.astral.sh/uv/)
- A Hugging Face access token with Inference API access

## Setup

```powershell
uv sync
Copy-Item .env.example .env
```

Set `HF_TOKEN` in `.env`. The model can be changed with `HF_MODEL`.

## Run

```powershell
uv run cloud-cost-optimizer
```

## Workflow

1. Choose **Enter a new project description** and provide a description that
   includes a monthly INR budget.
2. Choose **Run complete cost analysis** to generate the project profile,
   synthetic billing, and optimization report using the configured LLM.
3. Choose **View recommendations** to display recommendations from the latest
   report.
4. Choose **Export report** and enter a destination path, or press Enter to
   export to `cost_optimization_report.json` in the current directory.
5. Choose **Exit** to close the CLI.

Generated artifacts are saved under `outputs/`; the input description is saved
to `data/project_description.txt`. LLM inference may incur charges depending on
your Hugging Face account and provider.

LLM-generated profiles, billing records, and reports are validated with
Pydantic models before the pipeline uses or saves them.

## Example

Input (choose option 1 and enter it on one line):

```text
We are building a food delivery app for 10,000 users per month. Budget: ₹50,000 per month. Tech stack: Node.js backend, PostgreSQL database, object storage for images, monitoring, and basic analytics. Non-functional requirements: scalability, cost efficiency, uptime monitoring.
```

Output of option 2 (from the sample run; LLM results vary between runs):

```text
Cost analysis completed.
Project: Food Delivery App
Total monthly cost: INR 50,200.00
Monthly budget: INR 50,000.00
Budget status: over budget
Report saved to outputs/cost_optimization_report.json.
```

Sample files:

- [`data/project_description.txt`](data/project_description.txt)
- [`outputs/project_profile.json`](outputs/project_profile.json)
- [`outputs/mock_billing.json`](outputs/mock_billing.json)
- [`outputs/cost_optimization_report.json`](outputs/cost_optimization_report.json)

## Project layout

- `src/cloud_cost_optimizer/` — CLI, configuration, LLM client, pipeline modules
- `data/` — project description and input data
- `outputs/` — generated profile, billing, and report files

## Tools Used

- GitHub Copilot
