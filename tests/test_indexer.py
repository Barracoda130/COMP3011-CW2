"""Tests for the indexer module."""

from src.indexer import build_index, tokenize


def test_tokenize_lowercases_text() -> None:
    assert tokenize("Good friends, GOOD life!") == ["good", "friends", "good", "life"]


def test_tokenize_removes_punctuation() -> None:
    assert tokenize("Hello, world!!!") == ["hello", "world"]


def test_tokenize_keeps_apostrophes_inside_words() -> None:
    assert tokenize("Don't stop believing") == ["don't", "stop", "believing"]


def test_build_index_counts_frequency() -> None:
    pages = {"https://quotes.toscrape.com/page/1/": "Good friends are good"}

    index = build_index(pages)

    assert index["good"]["https://quotes.toscrape.com/page/1/"]["frequency"] == 2


def test_build_index_tracks_positions() -> None:
    pages = {"https://quotes.toscrape.com/page/1/": "Good friends are good"}

    index = build_index(pages)

    assert index["good"]["https://quotes.toscrape.com/page/1/"]["positions"] == [0, 3]


def test_build_index_indexes_multiple_pages() -> None:
    pages = {
        "https://quotes.toscrape.com/page/1/": "Good friends are good",
        "https://quotes.toscrape.com/page/2/": "Life is good",
    }

    index = build_index(pages)

    assert index["good"]["https://quotes.toscrape.com/page/1/"]["frequency"] == 2
    assert index["good"]["https://quotes.toscrape.com/page/2/"]["frequency"] == 1
    assert index["good"]["https://quotes.toscrape.com/page/2/"]["positions"] == [2]


def test_build_index_handles_empty_string_input() -> None:
    pages = {"https://quotes.toscrape.com/page/1/": ""}

    index = build_index(pages)

    assert index == {}


def test_build_index_handles_empty_pages_dictionary() -> None:
    assert build_index({}) == {}
