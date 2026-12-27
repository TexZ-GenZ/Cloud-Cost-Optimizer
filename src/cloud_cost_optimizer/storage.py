"""Artifact file input and output."""

import json
from pathlib import Path
from typing import Any


def save_json(path: Path, data: Any) -> None:
    """Write structured data to a JSON artifact."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def load_json(path: Path) -> Any:
    """Read structured data from a JSON artifact."""
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_text(path: Path, text: str) -> None:
    """Write text to an artifact file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def load_text(path: Path) -> str:
    """Read text from an artifact file."""
    return path.read_text(encoding="utf-8")
