"""Command-line entry point for the search engine tool.

This module provides an interactive shell for crawling, indexing, and searching
the quotes.toscrape.com website.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src import crawler, indexer, search, storage

# Global state: the loaded index
_index: dict[str, Any] | None = None
INDEX_PATH = Path("data/index.json")


def handle_build() -> None:
	"""Crawl the site, build the index, and save it."""

	global _index

	try:
		print("Crawling https://quotes.toscrape.com/...")
		pages = crawler.crawl_site(delay_seconds=6)
		print(f"Crawled {len(pages)} pages.")

		print("Building index...")
		_index = indexer.build_index(pages)
		num_words = len(_index)
		print(f"Indexed {num_words} unique words.")

		print(f"Saving index to {INDEX_PATH}...")
		storage.save_index(_index, INDEX_PATH)

		print(f"✓ Build complete: {len(pages)} pages, {num_words} words, saved to {INDEX_PATH}")
	except Exception as exc:
		print(f"✗ Build failed: {exc}")


def handle_load() -> None:
	"""Load the index from disk."""

	global _index

	try:
		_index = storage.load_index(INDEX_PATH)
		num_words = len(_index)
		print(f"✓ Loaded index: {num_words} words from {INDEX_PATH}")
	except FileNotFoundError:
		print(f"✗ Index file not found: {INDEX_PATH}")
		print("  Run 'build' first to create the index.")
	except Exception as exc:
		print(f"✗ Load failed: {exc}")


def handle_print(args: list[str]) -> None:
	"""Print the index entry for a word."""

	if _index is None:
		print("✗ No index loaded. Run 'build' or 'load' first.")
		return

	if not args:
		print("✗ Usage: print <word>")
		return

	word = args[0]
	entry = search.get_word_entry(_index, word)

	if entry is None:
		print(f"✗ Word not found: {word}")
		return

	print(f"Index entry for '{word}':")
	for url, data in entry.items():
		freq = data["frequency"]
		positions = data["positions"]
		print(f"  {url}")
		print(f"    Frequency: {freq}")
		print(f"    Positions: {positions}")


def handle_find(args: list[str]) -> None:
	"""Find pages containing all query terms."""

	if _index is None:
		print("✗ No index loaded. Run 'build' or 'load' first.")
		return

	if not args:
		print("✗ Usage: find <query terms...>")
		return

	results = search.find_pages(_index, args)

	if not results:
		print("No results found.")
		return

	print("Results:")
	for i, result in enumerate(results, 1):
		url = result["url"]
		score = result["score"]
		print(f"  {i}. {url} (score: {score})")


def print_help() -> None:
	"""Print help text."""

	help_text = """
search> Available commands:

  build          Crawl the site, build the index, and save it
  load           Load the index from data/index.json
  print <word>   Print the index entry for a word
  find <words>   Find pages containing all words (ranked by frequency)
  help           Show this help text
  exit, quit     Exit the search engine

Examples:
  search> build
  search> load
  search> print good
  search> find good friends
  search> exit
"""
	print(help_text)


def main_loop() -> None:
	"""Run the interactive command-line loop."""

	print("Search Engine Tool - Type 'help' for available commands")
	while True:
		try:
			user_input = input("search> ").strip()
		except KeyboardInterrupt:
			print("\nGoodbye!")
			break
		except EOFError:
			print("\nGoodbye!")
			break

		if not user_input:
			continue

		parts = user_input.split()
		command = parts[0].lower()
		args = parts[1:]

		if command in ("exit", "quit"):
			print("Goodbye!")
			break
		elif command == "build":
			handle_build()
		elif command == "load":
			handle_load()
		elif command == "print":
			handle_print(args)
		elif command == "find":
			handle_find(args)
		elif command == "help":
			print_help()
		else:
			print(f"✗ Unknown command: {command}")
			print("  Type 'help' for available commands.")


def main() -> None:
	"""Entry point for the search engine."""

	main_loop()


if __name__ == "__main__":
	main()