"""Search logic for querying the indexed quote collection.

This module provides case-insensitive lookup and ranked page matching over the
inverted index built from crawled quote text.
"""

from __future__ import annotations

from typing import Any


def get_word_entry(
    index: dict[str, dict[str, dict[str, Any]]], word: str
) -> dict[str, dict[str, Any]] | None:
    """Return the inverted-index entry for a word, or None if missing.

    Performs a case-insensitive lookup in the index by converting the word to lowercase.

    Args:
            index: The inverted index to search.
            word: The word to look up (case-insensitive).

    Returns:
            A dictionary mapping URLs to {"frequency": int, "positions": list[int]} if the word
            is found, or None if the word is not in the index or if word is empty.
    """

    if not word:
        return None

    return index.get(word.lower())


def find_pages(
    index: dict[str, dict[str, dict[str, Any]]], query_terms: list[str]
) -> list[dict[str, int | str]]:
    """Find and rank pages that contain all query terms.

    Performs a case-insensitive multi-word search by finding the intersection of pages
    that contain each query term. Results are ranked by descending total frequency
    of the query terms on each page, with ties broken by URL alphabetical order.

    Args:
            index: The inverted index to search.
            query_terms: A list of search terms (case-insensitive).

    Returns:
            A list of dictionaries, each with keys "url" and "score", ordered by descending score.
            Returns an empty list if query_terms is empty, contains no valid terms, or if any
            query term is not found in the index.
    """

    if not query_terms:
        return []

    normalized_terms = [term.lower() for term in query_terms if term]
    if not normalized_terms:
        return []

    term_entries: list[dict[str, dict[str, Any]]] = []
    for term in normalized_terms:
        entry = get_word_entry(index, term)
        if entry is None:
            return []
        term_entries.append(entry)

    matching_urls = set(term_entries[0].keys())
    for entry in term_entries[1:]:
        matching_urls &= set(entry.keys())

    results: list[dict[str, int | str]] = []
    for url in matching_urls:
        score = 0
        for entry in term_entries:
            score += int(entry[url]["frequency"])
        results.append({"url": url, "score": score})

    results.sort(key=lambda item: (-int(item["score"]), item["url"]))
    return results
