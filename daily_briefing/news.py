"""
Fetches top news headlines via Google News RSS feed.
Uses feedparser — no API key required.
"""

import sys
import traceback
from urllib.parse import quote_plus

import feedparser

GOOGLE_NEWS_RSS = "https://news.google.com/rss/search?q={query}&hl=en-US&gl=US&ceid=US:en"


def fetch_news(query: str, max_items: int = 5) -> str:
    """
    Fetch top headlines from Google News RSS for the given query.

    Returns a formatted string:
      "📰 News:\n  1. Headline one\n  2. Headline two\n  ..."
    On error or empty feed, returns:
      "📰 News: unavailable (reason)"
    """
    try:
        url = GOOGLE_NEWS_RSS.format(query=quote_plus(query))
        feed = feedparser.parse(url)

        entries = feed.entries[:max_items]

        if not entries:
            # Fallback: try the top news feed without a search query
            fallback_url = "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en"
            feed = feedparser.parse(fallback_url)
            entries = feed.entries[:max_items]

        if not entries:
            return "📰 News: No headlines found."

        lines = ["📰 News:"]
        for i, entry in enumerate(entries, start=1):
            title = entry.get("title", "(No title)")
            # Google News titles often include "- Source Name" at the end; keep as-is
            lines.append(f"  {i}. {title}")

        return "\n".join(lines)

    except Exception as exc:
        print(f"[news] ERROR: {exc}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        return f"📰 News: unavailable ({exc})"
