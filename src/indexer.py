"""Indexing logic for organizing crawled quote data for search.

This module provides tokenization and inverted-index construction for page text.
"""

from __future__ import annotations

import re


_TOKEN_PATTERN = re.compile(r"[a-z0-9]+(?:'[a-z0-9]+)*")


def tokenize(text: str) -> list[str]:
	"""Return lowercase word tokens extracted from text.

	Apostrophes are preserved when they appear inside a word, such as in
	"don't" or "quotes.toscrape.com's" style text fragments.
	"""

	if not text:
		return []

	return _TOKEN_PATTERN.findall(text.lower())


def build_index(pages: dict[str, str]) -> dict[str, dict[str, dict[str, object]]]:
	"""Build an inverted index from page URLs to their text content.

	The returned index maps each token to the pages where it appears, along with
	frequency counts and token positions within each page.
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