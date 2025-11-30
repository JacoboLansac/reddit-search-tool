# Reddit Research

CLI tool for searching and scraping Reddit posts via Google to extract user pain points and insights.


## Features

- **`google-search`**: Search Google for Reddit posts about a keyword
- **`inspect-links`**: Scrape Reddit posts and comments from URLs, save as JSON
- **`research`**: End-to-end workflow that searches, scrapes, and generates a markdown file with pain point analysis template

## Usage

```bash
# Search for Reddit posts
python main.py google-search "keyword" -n 10

# Scrape specific Reddit links
python main.py inspect-links https://reddit.com/... -o output.json

# Full research workflow
python main.py research "keyword" -n 10
```

The `research()` command creates a markdown file in `data/` containing the pain point extraction template and all scraped post content (posts + comment threads) ready for AI analysis.

## Setup

**Install dependencies with uv:**
```bash
uv sync
```

**Configure API keys:**

Create a `.env` file with the following API keys:

```
GOOGLE_API_KEY=your_key_here
GOOGLE_CSE_ID=your_cse_id_here
```

**Getting the API keys:**
- `GOOGLE_API_KEY`: Get from [Google Cloud Console](https://console.cloud.google.com/) → APIs & Services → Credentials → Create API Key
- `GOOGLE_CSE_ID`: Create a Custom Search Engine at [Google CSE](https://programmablesearchengine.google.com/) → Get the Search Engine ID