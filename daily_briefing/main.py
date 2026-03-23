"""
Daily Briefing - Orchestrator
Fetches weather, calendar events, news, and a quote,
then sends them to your phone via ntfy.sh.

Usage:
    python main.py

Required environment variables (see .env.example):
    LATITUDE, LONGITUDE, TIMEZONE, CALENDAR_IDS, NTFY_TOPIC
    GOOGLE_SERVICE_ACCOUNT_JSON or GOOGLE_SERVICE_ACCOUNT_FILE
"""

import sys
from datetime import datetime, timezone

from config import load_config
from weather import fetch_weather
from calendar_events import fetch_calendar_events
from news import fetch_news
from quote import fetch_quote
from notifier import send_notification


def build_message(
    weather: str,
    calendar: str,
    news: str,
    quote: str,
    date_str: str,
) -> tuple:
    """
    Assemble the notification title and body.

    Returns:
        (title, body) tuple — both plain text strings.
    """
    title = f"Daily Briefing — {date_str}"

    sections = [
        f"Good morning! Here's your briefing for {date_str}.",
        "",
        weather,
        "",
        calendar,
        "",
        news,
        "",
        quote,
    ]

    body = "\n".join(sections)
    return title, body


def main() -> None:
    # 1. Load config — fatal if missing required vars
    try:
        config = load_config()
    except ValueError as exc:
        print(f"FATAL: {exc}", file=sys.stderr)
        sys.exit(1)

    today = datetime.now(timezone.utc)
    date_str = today.strftime("%a %b %-d, %Y")  # e.g. "Mon Mar 23, 2026"

    print(f"[main] Running Daily Briefing for {date_str}")

    # 2. Fetch all data — each module handles its own errors
    print("[main] Fetching weather...")
    weather = fetch_weather(config.latitude, config.longitude, config.timezone)
    print(f"[main] {weather[:60]}")

    print("[main] Fetching calendar events...")
    calendar = fetch_calendar_events(config)
    print(f"[main] {calendar[:60]}")

    print("[main] Fetching news...")
    news = fetch_news(config.news_query)
    print(f"[main] {news[:60]}")

    print("[main] Fetching quote...")
    quote = fetch_quote()
    print(f"[main] {quote[:60]}")

    # 3. Assemble message
    title, body = build_message(weather, calendar, news, quote, date_str)

    print(f"\n{'='*60}")
    print(f"TITLE: {title}")
    print(f"{'='*60}")
    print(body)
    print(f"{'='*60}\n")

    # 4. Send notification — fatal if delivery fails
    try:
        print(f"[main] Sending notification to ntfy topic '{config.ntfy_topic}'...")
        send_notification(
            topic=config.ntfy_topic,
            title=title,
            body=body,
            base_url=config.ntfy_base_url,
            priority=config.ntfy_priority,
        )
        print("[main] Notification sent successfully.")
    except RuntimeError as exc:
        print(f"FATAL: Could not send notification: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
