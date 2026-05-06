"""Storage logic for saving and loading crawl and index data.

This module persists the inverted index as JSON on disk.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def save_index(index: dict[str, Any], path: str | Path = "data/index.json") -> None:
    """Save an inverted index to a JSON file.

    Creates the parent directory if it does not exist, then writes the index as
    formatted JSON (indent=2) with UTF-8 encoding.

    Args:
            index: The inverted index to save.
            path: The file path where the index will be saved. Defaults to "data/index.json".

    Returns:
            None.

    Raises:
            OSError: If the file cannot be created or written.
            TypeError: If the index contains non-JSON-serializable objects.
    """

    file_path = Path(path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    with file_path.open("w", encoding="utf-8") as file_handle:
        json.dump(index, file_handle, indent=2)


def load_index(path: str | Path = "data/index.json") -> dict[str, Any]:
    """Load an inverted index from a JSON file.

    Reads and parses the JSON file with UTF-8 encoding.

    Args:
            path: The file path where the index is stored. Defaults to "data/index.json".

    Returns:
            The inverted index as a dictionary.

    Raises:
            FileNotFoundError: If the file does not exist.
            JSONDecodeError: If the file is not valid JSON.
            OSError: If the file cannot be read.
    """

    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Index file not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as file_handle:
        return json.load(file_handle)
