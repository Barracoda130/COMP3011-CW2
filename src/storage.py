"""Storage logic for saving and loading crawl and index data.

This module persists the inverted index as JSON on disk.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def save_index(index: dict[str, Any], path: str | Path = "data/index.json") -> None:
	"""Save an inverted index to a JSON file."""

	file_path = Path(path)
	file_path.parent.mkdir(parents=True, exist_ok=True)

	with file_path.open("w", encoding="utf-8") as file_handle:
		json.dump(index, file_handle, indent=2)


def load_index(path: str | Path = "data/index.json") -> dict[str, Any]:
	"""Load an inverted index from a JSON file."""

	file_path = Path(path)
	if not file_path.exists():
		raise FileNotFoundError(f"Index file not found: {file_path}")

	with file_path.open("r", encoding="utf-8") as file_handle:
		return json.load(file_handle)