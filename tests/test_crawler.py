"""Tests for the crawler module."""

from __future__ import annotations

import src.crawler as crawler

START_URL = "https://quotes.toscrape.com/"

SAMPLE_HTML = """
<html>
	<body>
		<div class="quote">
			<span class="text">"Good friends are good"</span>
			<small class="author">Jane Doe</small>
			<div class="tags">
				<a class="tag">friendship</a>
				<a class="tag">life</a>
			</div>
		</div>
		<li class="next"><a href="/page/2/">Next</a></li>
	</body>
</html>
"""

SECOND_PAGE_HTML = """
<html>
	<body>
		<div class="quote">
			<span class="text">"Life is good"</span>
			<small class="author">John Smith</small>
			<div class="tags">
				<a class="tag">life</a>
			</div>
		</div>
	</body>
</html>
"""

ROBOTS_TXT_WITH_DELAY = """User-agent: *
Crawl-delay: 3
"""

ROBOTS_TXT_NO_DELAY = """User-agent: *
Disallow: /admin
"""


def test_parse_quotes_page_extracts_quote_text() -> None:
    text = crawler.parse_quotes_page(SAMPLE_HTML)

    assert "Good friends are good" in text


def test_parse_quotes_page_extracts_author_names() -> None:
    text = crawler.parse_quotes_page(SAMPLE_HTML)

    assert "Jane Doe" in text


def test_parse_quotes_page_extracts_tags() -> None:
    text = crawler.parse_quotes_page(SAMPLE_HTML)

    assert "friendship" in text
    assert "life" in text


def test_extract_next_url_returns_absolute_url() -> None:
    next_url = crawler.extract_next_url(SAMPLE_HTML, "https://quotes.toscrape.com/")

    assert next_url == "https://quotes.toscrape.com/page/2/"


def test_extract_next_url_returns_none_when_missing_next_link() -> None:
    html = "<html><body><p>No next link here</p></body></html>"

    assert crawler.extract_next_url(html, "https://quotes.toscrape.com/") is None


def test_get_robots_delay_returns_crawl_delay_from_robots_txt(monkeypatch) -> None:
    pages_by_url = {
        "https://quotes.toscrape.com/robots.txt": ROBOTS_TXT_WITH_DELAY,
    }

    def fake_fetch_page(url: str) -> str:
        if url in pages_by_url:
            return pages_by_url[url]
        raise RuntimeError(f"URL not found: {url}")

    monkeypatch.setattr(crawler, "fetch_page", fake_fetch_page)

    assert crawler.get_robots_delay("https://quotes.toscrape.com/") == 3


def test_get_robots_delay_returns_default_when_no_robots_txt(monkeypatch) -> None:
    def fake_fetch_page(url: str) -> str:
        raise RuntimeError(f"404: {url}")

    monkeypatch.setattr(crawler, "fetch_page", fake_fetch_page)

    assert crawler.get_robots_delay("https://quotes.toscrape.com/") is None


def test_get_robots_delay_returns_default_when_no_crawl_delay(monkeypatch) -> None:
    pages_by_url = {
        "https://quotes.toscrape.com/robots.txt": ROBOTS_TXT_NO_DELAY,
    }

    def fake_fetch_page(url: str) -> str:
        if url in pages_by_url:
            return pages_by_url[url]
        raise RuntimeError(f"URL not found: {url}")

    monkeypatch.setattr(crawler, "fetch_page", fake_fetch_page)

    assert crawler.get_robots_delay("https://quotes.toscrape.com/") is None


def test_crawl_site_crawls_multiple_pages_without_sleeping_for_zero_delay(
    monkeypatch,
) -> None:
    pages_by_url = {
        "https://quotes.toscrape.com/robots.txt": ROBOTS_TXT_NO_DELAY,
        "https://quotes.toscrape.com/": SAMPLE_HTML,
        "https://quotes.toscrape.com/page/2/": SECOND_PAGE_HTML,
    }
    sleep_calls: list[int] = []

    def fake_fetch_page(url: str) -> str:
        if url in pages_by_url:
            return pages_by_url[url]
        raise RuntimeError(f"URL not found: {url}")

    def fake_sleep(seconds: int) -> None:
        sleep_calls.append(seconds)

    monkeypatch.setattr(crawler, "fetch_page", fake_fetch_page)
    monkeypatch.setattr(crawler.time, "sleep", fake_sleep)

    result = crawler.crawl_site(start_url=START_URL, delay_seconds=0)

    assert result == {
        "https://quotes.toscrape.com/": crawler.parse_quotes_page(SAMPLE_HTML),
        "https://quotes.toscrape.com/page/2/": crawler.parse_quotes_page(
            SECOND_PAGE_HTML
        ),
    }
    assert sleep_calls == []


def test_crawl_site_uses_default_delay_when_robots_txt_missing(monkeypatch) -> None:
    pages_by_url = {
        "https://quotes.toscrape.com/": SAMPLE_HTML,
        "https://quotes.toscrape.com/page/2/": SECOND_PAGE_HTML,
    }
    sleep_calls: list[int] = []

    def fake_fetch_page(url: str) -> str:
        if "robots.txt" in url:
            raise RuntimeError("robots.txt not found")
        return pages_by_url[url]

    def fake_sleep(seconds: int) -> None:
        sleep_calls.append(seconds)

    monkeypatch.setattr(crawler, "fetch_page", fake_fetch_page)
    monkeypatch.setattr(crawler.time, "sleep", fake_sleep)

    result = crawler.crawl_site(start_url=START_URL, delay_seconds=6)

    assert len(result) == 2
    assert sleep_calls == [6]


def test_crawl_site_uses_robots_txt_delay_when_available(monkeypatch) -> None:
    pages_by_url = {
        "https://quotes.toscrape.com/robots.txt": ROBOTS_TXT_WITH_DELAY,
        "https://quotes.toscrape.com/": SAMPLE_HTML,
        "https://quotes.toscrape.com/page/2/": SECOND_PAGE_HTML,
    }
    sleep_calls: list[int] = []

    def fake_fetch_page(url: str) -> str:
        return pages_by_url[url]

    def fake_sleep(seconds: int) -> None:
        sleep_calls.append(seconds)

    monkeypatch.setattr(crawler, "fetch_page", fake_fetch_page)
    monkeypatch.setattr(crawler.time, "sleep", fake_sleep)

    result = crawler.crawl_site(start_url=START_URL, delay_seconds=6)

    assert len(result) == 2
    assert sleep_calls == [6]


def test_crawl_site_calls_delay_between_pages_and_not_after_final_page(
    monkeypatch,
) -> None:
    pages_by_url = {
        "https://quotes.toscrape.com/robots.txt": ROBOTS_TXT_NO_DELAY,
        "https://quotes.toscrape.com/": SAMPLE_HTML,
        "https://quotes.toscrape.com/page/2/": SECOND_PAGE_HTML,
    }
    sleep_calls: list[int] = []

    def fake_fetch_page(url: str) -> str:
        return pages_by_url[url]

    def fake_sleep(seconds: int) -> None:
        sleep_calls.append(seconds)

    monkeypatch.setattr(crawler, "fetch_page", fake_fetch_page)
    monkeypatch.setattr(crawler.time, "sleep", fake_sleep)

    result = crawler.crawl_site(start_url=START_URL, delay_seconds=6)

    assert len(result) == 2
    assert sleep_calls == [6]
