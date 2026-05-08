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
SITE_URL = "https://quotes.toscrape.com/"
DEFAULT_CRAWL_DELAY_SECONDS = 6


def _get_loaded_index() -> dict[str, Any] | None:
    """Return the loaded index if available and print the standard error otherwise."""

    if _index is None:
        print("✗ No index loaded. Run 'build' or 'load' first.")
        return None

    return _index


def handle_build() -> None:
    """Crawl the site, build the index, and save it to disk.

    Fetches pages from https://quotes.toscrape.com/ using a 6-second politeness delay,
    builds an inverted index, and saves it to data/index.json. Updates the global
    _index variable with the newly built index. Prints progress messages and success
    or error information.

    Args:
            None.

    Returns:
            None.

    Raises:
            No exceptions are raised; errors are caught and printed as user-friendly messages.
    """

    global _index

    try:
        print(f"Crawling {SITE_URL}...")
        pages = crawler.crawl_site(SITE_URL, delay_seconds=DEFAULT_CRAWL_DELAY_SECONDS)
        print(f"Crawled {len(pages)} pages.")

        print("Building index...")
        _index = indexer.build_index(pages)
        num_words = len(_index)
        print(f"Indexed {num_words} unique words.")

        print(f"Saving index to {INDEX_PATH}...")
        storage.save_index(_index, INDEX_PATH)

        print(
            f"✓ Build complete: {len(pages)} pages, {num_words} words, saved to {INDEX_PATH}"
        )
    except Exception as exc:
        print(f"✗ Build failed: {exc}")


def handle_load() -> None:
    """Load the index from disk.

    Loads the index from data/index.json and updates the global _index variable.
    If the file does not exist, prints a helpful message telling the user to run
    'build' first. Prints success or error messages.

    Args:
            None.

    Returns:
            None.

    Raises:
            No exceptions are raised; errors are caught and printed as user-friendly messages.
    """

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
    """Print the index entry for a word.

    Displays the word, its entry (URLs, frequencies, and positions) from the currently
    loaded index. Lookup is case-insensitive. If no index is loaded or the word is
    not found, prints an appropriate error message.

    Args:
            args: A list containing the word to look up. If empty, prints a usage message.

    Returns:
            None.

    Raises:
            No exceptions are raised; errors are handled gracefully.
    """

    index = _get_loaded_index()
    if index is None:
        return

    if not args:
        print("✗ Usage: print <word>")
        return

    word = args[0]
    entry = search.get_word_entry(index, word)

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
    """Find pages containing all query terms.

    Searches the currently loaded index for pages that contain all provided query terms.
    Ranks results by total frequency and displays them with scores. If no index is loaded,
    the query is empty, or no results are found, prints an appropriate message.

    Args:
            args: A list of query terms to search for.

    Returns:
            None.

    Raises:
            No exceptions are raised; errors are handled gracefully.
    """

    index = _get_loaded_index()
    if index is None:
        return

    if not args:
        print("✗ Usage: find <query terms...>")
        return

    results = search.find_pages(index, args)

    if not results:
        print("No results found.")
        return

    print("Results:")
    for i, result in enumerate(results, 1):
        url = result["url"]
        score = result["score"]
        print(f"  {i}. {url} (score: {score})")


def print_help() -> None:
    """Print help text showing available commands and usage examples.

    Displays a formatted help message listing all supported commands, their descriptions,
    and example usage.

    Args:
            None.

    Returns:
            None.
    """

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
    """Run the interactive command-line loop.

    Prints a welcome message and then repeatedly prompts for user input with the
    "search> " prompt. Parses commands and dispatches them to appropriate handlers.
    Supported commands: build, load, print, find, help, exit, quit. Handles
    KeyboardInterrupt (Ctrl+C) and EOFError (Ctrl+D) gracefully.

    Args:
            None.

    Returns:
            None.

    Raises:
            No exceptions are raised; all errors are caught and printed to the user.
    """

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
    """Entry point for the search engine.

    Starts the interactive command-line interface by calling main_loop().

    Args:
            None.

    Returns:
            None.
    """

    main_loop()


if __name__ == "__main__":
    main()
