"""
Central configuration loader for the Daily Briefing system.
All modules import from here rather than reading os.environ directly.
"""

import os
from dataclasses import dataclass, field
from typing import List, Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


@dataclass
class Config:
    # Weather (Open-Meteo)
    latitude: float
    longitude: float
    timezone: str  # IANA timezone e.g. "America/New_York"

    # Google Calendar
    calendar_ids: List[str]
    service_account_json: Optional[str]  # Raw JSON string (GitHub Actions)
    service_account_file: Optional[str]  # Path to .json file (local dev)

    # News
    news_query: str

    # ntfy.sh delivery
    ntfy_topic: str
    ntfy_base_url: str
    ntfy_priority: int


def load_config() -> Config:
    """
    Load and validate all environment variables.
    Raises ValueError with a descriptive message if required vars are missing.
    """
    errors = []

    def require(name: str) -> str:
        val = os.environ.get(name, "").strip()
        if not val:
            errors.append(f"  - {name} is required but not set")
        return val

    def optional(name: str, default: str = "") -> str:
        return os.environ.get(name, default).strip()

    lat_str = require("LATITUDE")
    lon_str = require("LONGITUDE")
    timezone = require("TIMEZONE")
    calendar_ids_str = require("CALENDAR_IDS")
    ntfy_topic = require("NTFY_TOPIC")

    # Credential: at least one of these must be set
    sa_json = optional("GOOGLE_SERVICE_ACCOUNT_JSON")
    sa_file = optional("GOOGLE_SERVICE_ACCOUNT_FILE")
    if not sa_json and not sa_file:
        errors.append(
            "  - At least one of GOOGLE_SERVICE_ACCOUNT_JSON or "
            "GOOGLE_SERVICE_ACCOUNT_FILE must be set"
        )

    if errors:
        raise ValueError(
            "Daily Briefing configuration errors:\n" + "\n".join(errors)
        )

    try:
        latitude = float(lat_str)
    except ValueError:
        raise ValueError(f"LATITUDE must be a float, got: {lat_str!r}")

    try:
        longitude = float(lon_str)
    except ValueError:
        raise ValueError(f"LONGITUDE must be a float, got: {lon_str!r}")

    calendar_ids = [
        cid.strip() for cid in calendar_ids_str.split(",") if cid.strip()
    ]

    try:
        ntfy_priority = int(optional("NTFY_PRIORITY", "3"))
    except ValueError:
        ntfy_priority = 3

    return Config(
        latitude=latitude,
        longitude=longitude,
        timezone=timezone,
        calendar_ids=calendar_ids,
        service_account_json=sa_json or None,
        service_account_file=sa_file or None,
        news_query=optional("NEWS_QUERY", "top news"),
        ntfy_topic=ntfy_topic,
        ntfy_base_url=optional("NTFY_BASE_URL", "https://ntfy.sh"),
        ntfy_priority=ntfy_priority,
    )
