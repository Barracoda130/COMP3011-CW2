"""Indexing logic for organizing crawled quote data for search.

This module provides tokenization and inverted-index construction for page text.
"""

from __future__ import annotations

import re

_TOKEN_PATTERN = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)*")


def tokenize(text: str) -> list[str]:
    """Return lowercase word tokens extracted from text.

    Converts text to lowercase, removes punctuation (except apostrophes within words),
    and extracts tokens using a regular expression. Preserves apostrophes in words
    such as "don't" or "it's".

    Args:
            text: The text to tokenize.

    Returns:
            A list of lowercase word tokens. Returns an empty list if text is empty.
    """

    if not text:
        return []

    return _TOKEN_PATTERN.findall(text.lower())


def build_index(pages: dict[str, str]) -> dict[str, dict[str, dict[str, object]]]:
    """Build an inverted index from page URLs to their text content.

    Tokenizes the text of each page and creates a mapping from each token to the
    pages where it appears, storing frequency and position information for each token
    on each page.

    Args:
            pages: A dictionary mapping page URLs to their text content.

    Returns:
            An inverted index with structure:
            {
                "word": {
                    "url": {"frequency": int, "positions": list[int]},
                    ...
                },
                ...
            }
            Returns an empty dictionary if pages is empty.
    """

    index: dict[str, dict[str, dict[str, object]]] = {}

    if not pages:
        return index

    for url, text in pages.items():
        tokens = tokenize(text)
        for position, token in enumerate(tokens):
            token_pages = index.setdefault(token, {})
            page_entry = token_pages.setdefault(url, {"frequency": 0, "positions": []})
            page_entry["frequency"] = int(page_entry["frequency"]) + 1
            positions = page_entry["positions"]
            assert isinstance(positions, list)
            positions.append(position)

    return index
