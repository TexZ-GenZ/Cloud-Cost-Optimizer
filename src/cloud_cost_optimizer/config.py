"""Application configuration loaded from the environment."""
import os
from dotenv import load_dotenv
from dataclasses import dataclass

DEFAULT_HF_MODEL = "meta-llama/Meta-Llama-3-8B-Instruct"

@dataclass(frozen=True)
class Settings:
    """Runtime settings required by the application."""

    hf_token: str
    hf_model: str


def load_settings() -> Settings:
    """Load and validate application settings."""

    load_dotenv()  
    
    hf_token = os.getenv("HF_TOKEN")
    hf_model = os.getenv("HF_MODEL", DEFAULT_HF_MODEL)

    if not hf_token:
        raise ValueError("HF_TOKEN environment variable is required.")
    if not hf_model:
        raise ValueError("HF_MODEL environment variable is required.")

    return Settings(hf_token=hf_token, hf_model=hf_model)
