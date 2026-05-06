"""Tests for the CLI helpers and end-to-end search flow."""

from __future__ import annotations

from pathlib import Path

import pytest

from src import main


def sample_pages() -> dict[str, str]:
    return {
        "https://quotes.toscrape.com/": "Good friends are good",
        "https://quotes.toscrape.com/page/2/": "Life is good",
    }


def test_handle_build_calls_crawler_indexer_and_storage(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    pages = sample_pages()
    saved_index: dict[str, object] = {}

    def fake_crawl_site(start_url: str, delay_seconds: int = 6) -> dict[str, str]:
        assert start_url == main.SITE_URL
        assert delay_seconds == 6
        return pages

    def fake_save_index(index: dict[str, object], path: str | Path) -> None:
        saved_index["index"] = index
        saved_index["path"] = path

    monkeypatch.setattr(main.crawler, "crawl_site", fake_crawl_site)
    monkeypatch.setattr(main.storage, "save_index", fake_save_index)
    monkeypatch.setattr(main, "INDEX_PATH", tmp_path / "index.json")
    monkeypatch.setattr(main, "_index", None)

    main.handle_build()

    output = capsys.readouterr().out
    assert "Crawling" in output
    assert "Building index..." in output
    assert "Build complete" in output
    assert main._index == {
        "good": {
            "https://quotes.toscrape.com/": {
                "frequency": 2,
                "positions": [0, 3],
            },
            "https://quotes.toscrape.com/page/2/": {
                "frequency": 1,
                "positions": [2],
            }
        },
        "friends": {
            "https://quotes.toscrape.com/": {
                "frequency": 1,
                "positions": [1],
            }
        },
        "are": {
            "https://quotes.toscrape.com/": {"frequency": 1, "positions": [2]},
        },
        "life": {
            "https://quotes.toscrape.com/page/2/": {
                "frequency": 1,
                "positions": [0],
            }
        },
        "is": {
            "https://quotes.toscrape.com/page/2/": {"frequency": 1, "positions": [1]},
        },
    }
    assert saved_index["index"] == main._index
    assert saved_index["path"] == tmp_path / "index.json"


def test_handle_load_handles_missing_file(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(main, "INDEX_PATH", tmp_path / "missing.json")
    monkeypatch.setattr(main, "_index", None)

    main.handle_load()

    output = capsys.readouterr().out
    assert "Index file not found" in output
    assert "Run 'build' first" in output
    assert main._index is None


def test_handle_print_handles_missing_index(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(main, "_index", None)

    main.handle_print(["good"])

    assert "No index loaded" in capsys.readouterr().out


def test_handle_find_handles_empty_query(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        main,
        "_index",
        {"good": {"https://quotes.toscrape.com/": {"frequency": 1, "positions": [0]}}},
    )

    main.handle_find([])

    assert "Usage: find" in capsys.readouterr().out


def test_handle_print_shows_entry_for_loaded_index(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        main,
        "_index",
        {
            "good": {
                "https://quotes.toscrape.com/": {"frequency": 2, "positions": [0, 3]}
            }
        },
    )

    main.handle_print(["good"])

    output = capsys.readouterr().out
    assert "Index entry for 'good':" in output
    assert "Frequency: 2" in output
    assert "Positions: [0, 3]" in output


def test_handle_find_prints_ranked_results(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        main,
        "_index",
        {
            "good": {
                "https://quotes.toscrape.com/page/1/": {"frequency": 2, "positions": [0, 3]},
                "https://quotes.toscrape.com/page/2/": {"frequency": 1, "positions": [2]},
            },
            "friends": {
                "https://quotes.toscrape.com/page/1/": {"frequency": 1, "positions": [1]}
            },
        },
    )

    main.handle_find(["good", "friends"])

    output = capsys.readouterr().out
    assert "Results:" in output
    assert "score: 3" in output


def test_build_and_load_round_trip_integration(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(main, "INDEX_PATH", tmp_path / "index.json")
    monkeypatch.setattr(main, "_index", None)
    monkeypatch.setattr(main.crawler, "crawl_site", lambda start_url, delay_seconds=6: sample_pages())

    main.handle_build()
    build_output = capsys.readouterr().out
    assert "Build complete" in build_output
    assert (tmp_path / "index.json").exists()

    monkeypatch.setattr(main, "_index", None)

    main.handle_load()
    load_output = capsys.readouterr().out
    assert "Loaded index" in load_output
    assert main._index is not None
    assert main._index["good"]["https://quotes.toscrape.com/"]["frequency"] == 2


def test_main_loop_reports_unknown_command_and_exits(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    inputs = iter(["invalid-command", "quit"])

    def fake_input(prompt: str) -> str:
        return next(inputs)

    monkeypatch.setattr("builtins.input", fake_input)

    main.main_loop()

    output = capsys.readouterr().out
    assert "Unknown command: invalid-command" in output
    assert "Goodbye!" in output