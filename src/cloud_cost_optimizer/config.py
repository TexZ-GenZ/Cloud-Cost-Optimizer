"""Application configuration loaded from the environment."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Runtime settings required by the application."""

    hf_token: str
    hf_model: str


def load_settings() -> Settings:
    """Load and validate application settings."""
    raise NotImplementedError("Configuration loading is not implemented yet.")
