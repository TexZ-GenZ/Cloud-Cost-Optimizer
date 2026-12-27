# Cloud Cost Optimizer

A Python CLI that will use an LLM to extract a project profile, generate synthetic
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

The CLI and analysis pipeline are scaffolds at this stage; their implementation
will be added incrementally.

## Project layout

- `src/cloud_cost_optimizer/` — CLI, configuration, LLM client, pipeline modules
- `data/` — project description and input data
- `outputs/` — generated profile, billing, and report files
- `tests/` — automated tests

## Tools Used

- GitHub Copilot (AI-assisted project scaffolding)