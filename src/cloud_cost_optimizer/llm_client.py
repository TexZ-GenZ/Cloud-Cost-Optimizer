"""Shared client interface for JSON-generating LLM requests."""

from typing import Any


def generate_json(prompt: str) -> Any:
    """Send a prompt to the configured LLM and return its parsed JSON response."""
    raise NotImplementedError("LLM integration is not implemented yet.")
