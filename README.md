# COMP3011 Coursework 2: Search Engine Tool

## Project Overview
This project is a Python command-line search engine built for the website https://quotes.toscrape.com/. It crawls the site, extracts quote text, authors, and tags, builds an inverted index, stores word frequency and position statistics, saves and loads the index as JSON, and supports interactive command-line search.

The tool is designed to demonstrate the full search-engine pipeline in a clear, testable way:
- Crawl web pages from the target site
- Extract searchable text from each quote page
- Build an inverted index over the crawled content
- Store frequency and position data for each word
- Persist the index to disk and reload it later
- Query the index through a simple CLI shell

## Features
- Website crawling for quotes.toscrape.com
- 6-second politeness delay during crawling
- Inverted index construction
- Word frequency statistics
- Word position statistics
- Case-insensitive search
- Single-word search
- Multi-word search
- Ranked results based on query-term frequency
- JSON save and load support
- Command-line interface
- Pytest test suite

## Installation
Clone the repository, move into the project directory, and install the dependencies:

```bash
git clone https://github.com/Barracoda130/COMP3011-CW2.git
cd COMP3011-CW2
pip install -r requirements.txt
```

## Usage
Start the interactive shell with either of the following commands:

```bash
python src/main.py
```

or:

```bash
python -m src.main
```

Available commands inside the shell:
- `build` - crawl the website, build the index, and save it
- `load` - load the saved index from disk
- `print <word>` - display the index entry for a single word
- `find <query terms>` - search for pages containing all query terms
- `help` - display the command list and usage examples
- `exit` - leave the program

## Example Session
```text
search> build
search> load
search> print life
search> find life
search> find good friends
search> find nonexistentword
search> exit
```

## Inverted Index Structure
An example index entry looks like this:

```json
{
	"good": {
		"https://quotes.toscrape.com/page/1/": {
			"frequency": 2,
			"positions": [0, 3]
		}
	}
}
```

In this structure:
- The outer key is the word being indexed
- The next key is the page URL where the word appears
- `frequency` is how many times the word appears on that page
- `positions` stores the token positions within the page text

## Testing
Run the test suite with:

```bash
pytest
```

Run the suite with coverage information with:

```bash
pytest --cov=src
```

The tests cover crawler parsing, index creation, search logic, storage, CLI helper behaviour, and a range of edge cases.

## Project Structure
```text
src/
tests/
data/
requirements.txt
README.md
```

## Design Rationale
The project is split into small modules so each responsibility is isolated and easy to test:
- `crawler.py` handles downloading pages and extracting content from the website
- `indexer.py` tokenises text and builds the inverted index
- `search.py` performs case-insensitive lookups and ranked searches
- `storage.py` saves and loads the index in JSON format
- `main.py` provides the interactive command-line interface and connects the modules together

This separation keeps the code readable, supports focused unit testing, and makes the overall design easier to explain in a coursework submission.

## Dependencies
- `requests`
- `beautifulsoup4`
- `pytest`
- `pytest-cov`

## GenAI Declaration
GenAI tools were used to support planning, debugging, and test design. All AI-generated suggestions were reviewed and modified where necessary. A full critical evaluation is provided in the video demonstration.