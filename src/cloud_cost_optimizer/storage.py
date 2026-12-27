"""Artifact file input and output."""

from pathlib import Path
from typing import Any


def save_json(path: Path, data: Any) -> None:
    """Write structured data to a JSON artifact."""
    raise NotImplementedError("Artifact writing is not implemented yet.")


def load_json(path: Path) -> Any:
    """Read structured data from a JSON artifact."""
    raise NotImplementedError("Artifact reading is not implemented yet.")
