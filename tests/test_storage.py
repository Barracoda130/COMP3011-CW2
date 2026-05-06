"""Tests for the storage module."""

from pathlib import Path

import pytest

from src.storage import load_index, save_index


def test_save_index_creates_json_file(tmp_path: Path) -> None:
    index = {
        "good": {
            "https://quotes.toscrape.com/page/1/": {"frequency": 2, "positions": [0, 3]}
        }
    }
    path = tmp_path / "index.json"

    save_index(index, path)

    assert path.exists()


def test_load_index_returns_same_dictionary_that_was_saved(tmp_path: Path) -> None:
    index = {
        "good": {
            "https://quotes.toscrape.com/page/1/": {"frequency": 2, "positions": [0, 3]}
        }
    }
    path = tmp_path / "index.json"

    save_index(index, path)

    assert load_index(path) == index


def test_save_index_creates_parent_directory_if_needed(tmp_path: Path) -> None:
    index = {
        "good": {
            "https://quotes.toscrape.com/page/1/": {"frequency": 1, "positions": [0]}
        }
    }
    path = tmp_path / "nested" / "directory" / "index.json"

    save_index(index, path)

    assert path.exists()
    assert path.parent.exists()


def test_load_index_raises_file_not_found_error_for_missing_file(
    tmp_path: Path,
) -> None:
    path = tmp_path / "missing.json"

    with pytest.raises(FileNotFoundError, match="Index file not found"):
        load_index(path)
