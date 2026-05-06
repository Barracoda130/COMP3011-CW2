"""Tests for the search module."""

from src.search import find_pages, get_word_entry


def sample_index() -> dict[str, dict[str, dict[str, int | list[int]]]]:
    return {
        "good": {
            "https://quotes.toscrape.com/page/1/": {
                "frequency": 2,
                "positions": [0, 3],
            },
            "https://quotes.toscrape.com/page/2/": {"frequency": 1, "positions": [2]},
        },
        "friends": {
            "https://quotes.toscrape.com/page/1/": {"frequency": 1, "positions": [1]},
        },
        "life": {
            "https://quotes.toscrape.com/page/2/": {
                "frequency": 2,
                "positions": [0, 2],
            },
        },
    }


def test_get_word_entry_returns_entry() -> None:
    entry = get_word_entry(sample_index(), "good")

    assert entry == {
        "https://quotes.toscrape.com/page/1/": {"frequency": 2, "positions": [0, 3]},
        "https://quotes.toscrape.com/page/2/": {"frequency": 1, "positions": [2]},
    }


def test_get_word_entry_is_case_insensitive() -> None:
    entry = get_word_entry(sample_index(), "GoOd")

    assert entry == sample_index()["good"]


def test_get_word_entry_returns_none_for_missing_word() -> None:
    assert get_word_entry(sample_index(), "missing") is None


def test_find_pages_single_word_search() -> None:
    assert find_pages(sample_index(), ["good"]) == [
        {"url": "https://quotes.toscrape.com/page/1/", "score": 2},
        {"url": "https://quotes.toscrape.com/page/2/", "score": 1},
    ]


def test_find_pages_multi_word_search_uses_intersection() -> None:
    assert find_pages(sample_index(), ["good", "friends"]) == [
        {"url": "https://quotes.toscrape.com/page/1/", "score": 3},
    ]


def test_find_pages_missing_query_term_returns_no_results() -> None:
    assert find_pages(sample_index(), ["good", "missing"]) == []


def test_find_pages_empty_query_returns_no_results() -> None:
    assert find_pages(sample_index(), []) == []


def test_find_pages_ranks_by_total_frequency() -> None:
    index = {
        "good": {
            "https://quotes.toscrape.com/page/1/": {"frequency": 1, "positions": [0]},
            "https://quotes.toscrape.com/page/2/": {
                "frequency": 2,
                "positions": [0, 1],
            },
        },
        "friends": {
            "https://quotes.toscrape.com/page/1/": {"frequency": 1, "positions": [1]},
            "https://quotes.toscrape.com/page/2/": {"frequency": 1, "positions": [2]},
        },
    }

    assert find_pages(index, ["good", "friends"]) == [
        {"url": "https://quotes.toscrape.com/page/2/", "score": 3},
        {"url": "https://quotes.toscrape.com/page/1/", "score": 2},
    ]


def test_find_pages_is_case_insensitive() -> None:
    assert find_pages(sample_index(), ["GoOd", "FRIENDS"]) == [
        {"url": "https://quotes.toscrape.com/page/1/", "score": 3},
    ]
