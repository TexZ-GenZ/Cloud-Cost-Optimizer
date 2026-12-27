"""Shared client interface for JSON-generating LLM requests."""

from typing import Any

from huggingface_hub import InferenceClient
import json
from cloud_cost_optimizer.config import load_settings


def generate_json(prompt: str) -> Any:
    """Send a prompt to the configured LLM and return its parsed JSON response."""
    settings = load_settings()
    hf_client = InferenceClient(model=settings.hf_model, token=settings.hf_token)

    response = hf_client.chat_completion(
        messages=[
            {
                "role": "system",
                "content": (
                    "Respond with valid JSON only. "
                    "Do not include explanations, prose, or markdown code fences."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
        max_tokens=2048,
    )

    response_text = response.choices[0].message.content
    if not response_text:
        raise ValueError("LLM response is empty.")

    try:
        response_json = json.loads(response_text)
        return response_json
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse JSON from LLM response") from e

