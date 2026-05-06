"""Crawling logic for retrieving pages from https://quotes.toscrape.com/.

This module fetches quote pages, extracts searchable text, follows pagination,
and returns a mapping from page URL to page text.
"""

from __future__ import annotations

import time
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

DEFAULT_TIMEOUT_SECONDS = 10


def fetch_page(url: str) -> str:
    """Fetch a page and return its HTML text.

    Uses requests.get with a timeout to retrieve the page. Raises the HTTP status
    code on any client or server error.

    Args:
            url: The URL to fetch.

    Returns:
            The HTML content of the page as a string.

    Raises:
            RuntimeError: If the HTTP request fails or returns an error status code.
    """

    try:
        response = requests.get(url, timeout=DEFAULT_TIMEOUT_SECONDS)
        response.raise_for_status()
        return response.text
    except requests.RequestException as exc:
        raise RuntimeError(f"Failed to fetch {url}: {exc}") from exc


def parse_quotes_page(html: str) -> str:
    """Extract searchable text from quote blocks on a page.

    Parses the HTML using BeautifulSoup and extracts text from quote elements,
    author names, and tags. Joins all extracted text into a single searchable string.

    Args:
            html: The HTML content of the page as a string.

    Returns:
            A space-separated string of all extracted quote text, author names, and tags.
            Returns an empty string if no quote blocks are found.
    """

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
    """Return the absolute URL for the next page, if one exists.

    Parses the HTML to find the next pagination link and converts the relative
    URL to an absolute URL using urljoin.

    Args:
            html: The HTML content of the current page.
            current_url: The URL of the current page, used as the base for resolving relative URLs.

    Returns:
            The absolute URL of the next page, or None if no next link exists.
    """

    soup = BeautifulSoup(html, "html.parser")
    next_link = soup.select_one("li.next a")
    if next_link is None or not next_link.get("href"):
        return None

    return urljoin(current_url, next_link["href"])


def get_robots_delay(start_url: str) -> int | None:
    """Fetch robots.txt from the site and extract Crawl-delay directive.

    Fetches robots.txt from the same host as the given URL and searches for a
    Crawl-delay line to determine the politeness delay. Returns None if robots.txt
    does not exist or contains no Crawl-delay directive.

    Args:
            start_url: The URL of the site to check (used to extract the host).

    Returns:
            The Crawl-delay value in seconds (as an integer) if found, or None otherwise.

    Raises:
            No exceptions are raised; failures to fetch or parse robots.txt return None.
    """

    parsed = urlparse(start_url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

    try:
        robots_text = fetch_page(robots_url)
        for line in robots_text.split("\n"):
            line = line.strip()
            if line.lower().startswith("crawl-delay:"):
                delay_str = line.split(":", 1)[1].strip()
                try:
                    return int(float(delay_str))
                except ValueError:
                    continue
    except RuntimeError:
        pass

    return None


def crawl_site(
    start_url: str = "https://quotes.toscrape.com/", delay_seconds: int = 6
) -> dict[str, str]:
    """Crawl the quote site and return page URLs mapped to searchable text.

    Starts at the given URL, extracts text from each page, follows pagination
    links, and applies a politeness delay between requests. The delay is the
    maximum of the robots.txt Crawl-delay (if found) and the provided
    delay_seconds. If delay_seconds is 0, no delay is applied.

    Args:
            start_url: The URL to start crawling from.
            delay_seconds: The minimum delay in seconds between requests. Defaults to 6.

    Returns:
            A dictionary mapping page URLs to their extracted searchable text.
            Returns an empty dictionary if the initial fetch fails.

    Raises:
            No exceptions are raised; network errors are logged and crawling stops gracefully.
    """
    robot_delay = get_robots_delay(start_url)
    if robot_delay is not None:
        actual_delay = max(robot_delay, delay_seconds)
    else:
        actual_delay = delay_seconds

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

        if actual_delay > 0:
            time.sleep(actual_delay)

        current_url = next_url

    return pages
