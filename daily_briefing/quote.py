"""
Fetches a daily motivational quote from ZenQuotes API.
No API key required. Returns the same quote all day (UTC).
https://zenquotes.io/
"""

import sys
import traceback

import requests

ZENQUOTES_URL = "https://zenquotes.io/api/today"


def fetch_quote() -> str:
    """
    Fetch today's quote from ZenQuotes.

    Returns a formatted string:
      '💬 "The only way to do great work is to love what you do." — Steve Jobs'
    On error, returns:
      "💬 Quote: unavailable (reason)"
    """
    try:
        resp = requests.get(ZENQUOTES_URL, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        if not data:
            return "💬 Quote: unavailable (empty response)"

        item = data[0]
        text = item.get("q", "").strip()
        author = item.get("a", "Unknown").strip()

        if not text:
            return "💬 Quote: unavailable (empty quote)"

        return f'💬 "{text}" — {author}'

    except Exception as exc:
        print(f"[quote] ERROR: {exc}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        return f"💬 Quote: unavailable ({exc})"
