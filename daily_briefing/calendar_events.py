"""
Fetches today's events from Google Calendar using a Service Account.
Supports two credential modes:
  1. GOOGLE_SERVICE_ACCOUNT_FILE  - path to a JSON key file (local dev)
  2. GOOGLE_SERVICE_ACCOUNT_JSON  - JSON string (GitHub Actions secret)
"""

import json
import sys
import traceback
from datetime import datetime, timezone as dt_timezone, timedelta
from typing import List, Tuple

from google.oauth2 import service_account
from googleapiclient.discovery import build

from config import Config

SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def build_credentials(config: Config) -> service_account.Credentials:
    """
    Build Google service account credentials.
    Resolution order:
      1. config.service_account_file (path to JSON file)
      2. config.service_account_json (raw JSON string)
    """
    if config.service_account_file:
        return service_account.Credentials.from_service_account_file(
            config.service_account_file, scopes=SCOPES
        )

    if config.service_account_json:
        info = json.loads(config.service_account_json)
        return service_account.Credentials.from_service_account_info(
            info, scopes=SCOPES
        )

    raise ValueError(
        "No Google service account credentials found. "
        "Set GOOGLE_SERVICE_ACCOUNT_FILE or GOOGLE_SERVICE_ACCOUNT_JSON."
    )


def _today_bounds() -> Tuple[str, str]:
    """Return RFC3339 strings for start and end of today in UTC."""
    now = datetime.now(dt_timezone.utc)
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=1)
    return start.isoformat(), end.isoformat()


def _format_time(dt_str: str) -> str:
    """Format an event start time (datetime or date) to HH:MM or 'All day'."""
    if not dt_str:
        return "?"
    # All-day events have only a date string (YYYY-MM-DD)
    if len(dt_str) == 10:
        return "All day"
    try:
        # Parse ISO 8601 with timezone offset
        dt = datetime.fromisoformat(dt_str)
        return dt.strftime("%H:%M")
    except ValueError:
        return dt_str[:5]


def fetch_calendar_events(config: Config) -> str:
    """
    Fetch today's events from all configured Google Calendars.

    Returns a formatted multi-line string:
      "📅 Calendar:\n  09:00 - Standup (Work)\n  14:00 - Client call (Personal)"
    Returns "📅 Calendar: No events today." if nothing found.
    On error, returns "📅 Calendar: unavailable (reason)".
    """
    try:
        creds = build_credentials(config)
        service = build("calendar", "v3", credentials=creds)

        time_min, time_max = _today_bounds()

        all_events: List[Tuple[str, str, str]] = []  # (sort_key, time_str, summary+cal)

        for cal_id in config.calendar_ids:
            try:
                result = (
                    service.events()
                    .list(
                        calendarId=cal_id,
                        timeMin=time_min,
                        timeMax=time_max,
                        singleEvents=True,
                        orderBy="startTime",
                        maxResults=25,
                    )
                    .execute()
                )
                items = result.get("items", [])

                # Derive a short label from the calendar ID
                cal_label = cal_id.split("@")[0] if "@" in cal_id else cal_id
                if cal_id == "primary":
                    cal_label = "Primary"

                for event in items:
                    start = event.get("start", {})
                    dt_str = start.get("dateTime") or start.get("date", "")
                    sort_key = dt_str
                    time_str = _format_time(dt_str)
                    summary = event.get("summary", "(No title)")
                    all_events.append((sort_key, time_str, f"{summary} ({cal_label})"))

            except Exception as cal_exc:
                print(f"[calendar] Error fetching {cal_id}: {cal_exc}", file=sys.stderr)
                all_events.append(("", "?", f"Error fetching {cal_id}: {cal_exc}"))

        if not all_events:
            return "📅 Calendar: No events today."

        # Sort by start time
        all_events.sort(key=lambda x: x[0])

        lines = ["📅 Calendar:"]
        for _, time_str, label in all_events:
            lines.append(f"  {time_str} - {label}")

        return "\n".join(lines)

    except Exception as exc:
        print(f"[calendar] ERROR: {exc}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        return f"📅 Calendar: unavailable ({exc})"
