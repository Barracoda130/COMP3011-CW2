"""Crawling logic for retrieving pages from https://quotes.toscrape.com/.

This module fetches quote pages, extracts searchable text, follows pagination,
and returns a mapping from page URL to page text.
"""

from __future__ import annotations

import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


DEFAULT_TIMEOUT_SECONDS = 10


def fetch_page(url: str) -> str:
	"""Fetch a page and return its HTML text."""

	try:
		response = requests.get(url, timeout=DEFAULT_TIMEOUT_SECONDS)
		response.raise_for_status()
		return response.text
	except requests.RequestException as exc:
		raise RuntimeError(f"Failed to fetch {url}: {exc}") from exc


def parse_quotes_page(html: str) -> str:
	"""Extract searchable text from quote blocks on a page."""

	soup = BeautifulSoup(html, "html.parser")
	searchable_parts: list[str] = []

	for quote_block in soup.select("div.quote"):
		quote_text = quote_block.select_one("span.text")
		author = quote_block.select_one("small.author")
		tags = quote_block.select("div.tags a.tag")

		if quote_text is not None:
			searchable_parts.append(quote_text.get_text(" ", strip=True))
		if author is not None:
			searchable_parts.append(author.get_text(" ", strip=True))
		for tag in tags:
			searchable_parts.append(tag.get_text(" ", strip=True))

	return " ".join(searchable_parts)


def extract_next_url(html: str, current_url: str) -> str | None:
	"""Return the absolute URL for the next page, if one exists."""

	soup = BeautifulSoup(html, "html.parser")
	next_link = soup.select_one("li.next a")
	if next_link is None or not next_link.get("href"):
		return None

	return urljoin(current_url, next_link["href"])


def crawl_site(start_url: str = "https://quotes.toscrape.com/", delay_seconds: int = 6) -> dict[str, str]:
	"""Crawl the quote site and return page URLs mapped to searchable text."""

	pages: dict[str, str] = {}
	current_url = start_url

	while True:
		try:
			html = fetch_page(current_url)
		except RuntimeError:
			break

		pages[current_url] = parse_quotes_page(html)
		next_url = extract_next_url(html, current_url)
		if next_url is None:
			break

		if delay_seconds > 0:
			time.sleep(delay_seconds)

		current_url = next_url

	return pages