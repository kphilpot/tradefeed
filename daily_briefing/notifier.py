"""
Sends push notifications via ntfy.sh.
https://ntfy.sh/docs/publish/

Subscribe on mobile:
  - Install the ntfy app (iOS / Android) — free
  - Subscribe to your topic by name
  - Your topic acts as a shared secret: keep it long and random
"""

import requests


def send_notification(
    topic: str,
    title: str,
    body: str,
    base_url: str = "https://ntfy.sh",
    priority: int = 3,
) -> None:
    """
    POST a push notification to ntfy.sh.

    Args:
        topic:    ntfy topic name (acts as a secret channel)
        title:    Short notification title shown in OS notification tray
        body:     Plain-text body of the notification
        base_url: ntfy server base URL (default: https://ntfy.sh)
        priority: 1 (min) to 5 (urgent), 3 = default

    Raises:
        RuntimeError: if the HTTP response status is not 2xx
    """
    url = f"{base_url.rstrip('/')}/{topic}"
    headers = {
        "X-Title": title,
        "X-Priority": str(priority),
        "Content-Type": "text/plain; charset=utf-8",
    }

    resp = requests.post(url, data=body.encode("utf-8"), headers=headers, timeout=15)

    if not resp.ok:
        raise RuntimeError(
            f"ntfy.sh returned {resp.status_code}: {resp.text[:200]}"
        )
