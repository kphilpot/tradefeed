# Daily Briefing

A Python script that runs every morning and sends a push notification to your phone with:

- **Weather** — today's forecast (Open-Meteo, free, no key)
- **Calendar** — events for today from your Google Calendars
- **News** — top headlines from Google News RSS (free, no key)
- **Quote** — a daily motivational quote (ZenQuotes, free, no key)

Runs automatically via GitHub Actions at **7:00 AM UTC** every day.

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Quick Start — Local](#2-quick-start--local)
3. [Google Calendar Setup](#3-google-calendar-setup)
4. [GitHub Actions Setup](#4-github-actions-setup)
5. [ntfy.sh Mobile App Setup](#5-ntfysh-mobile-app-setup)
6. [Environment Variable Reference](#6-environment-variable-reference)
7. [Adjusting the Schedule](#7-adjusting-the-schedule)
8. [Troubleshooting](#8-troubleshooting)

---

## 1. Prerequisites

- Python 3.10 or later
- A Google account (for Google Calendar)
- An ntfy.sh account is **not** required — just pick a topic name

---

## 2. Quick Start — Local

```bash
# From the repo root
cd daily_briefing

# Install dependencies
pip install -r requirements.txt

# Copy the example env file and fill in your values
cp .env.example .env
# Edit .env with your favourite editor

# Run the briefing
python main.py
```

You should see output printed to the terminal and receive a push notification on your phone (once ntfy is set up — see section 5).

---

## 3. Google Calendar Setup

This is the most involved step. Follow it carefully.

### Step 1 — Create a Google Cloud Project

1. Go to [console.cloud.google.com](https://console.cloud.google.com/)
2. Click the project selector at the top → **New Project**
3. Give it a name (e.g. "Daily Briefing") and click **Create**

### Step 2 — Enable the Google Calendar API

1. In your new project, go to **APIs & Services → Library**
2. Search for "Google Calendar API"
3. Click it and press **Enable**

### Step 3 — Create a Service Account

1. Go to **APIs & Services → Credentials**
2. Click **+ Create Credentials → Service Account**
3. Enter a name (e.g. "daily-briefing-bot") and click **Create and Continue**
4. Skip the optional role and user access steps — click **Done**

### Step 4 — Download the JSON Key

1. In the Credentials list, click on your new service account
2. Go to the **Keys** tab
3. Click **Add Key → Create new key → JSON**
4. The file downloads automatically — **keep this file secure** (it grants access to your calendars)

Note the **service account email address** — it looks like:
```
daily-briefing-bot@your-project-id.iam.gserviceaccount.com
```
You will need this in the next step.

### Step 5 — Share Your Calendar(s) with the Service Account

> **This is the step most people miss.** The service account cannot see your calendar until you explicitly share it.

For **each** calendar you want included:

1. Open [Google Calendar](https://calendar.google.com) on desktop
2. In the left sidebar, hover over the calendar → click the three dots → **Settings and sharing**
3. Scroll to **Share with specific people or groups**
4. Click **+ Add people and groups**
5. Paste the service account email (from Step 4)
6. Set permission to **"See all event details"**
7. Click **Send**

Repeat for every calendar listed in `CALENDAR_IDS`.

### Step 6 — Configure Credentials

**For local development:**

Set `GOOGLE_SERVICE_ACCOUNT_FILE` in your `.env` to the path of the downloaded JSON file:

```env
GOOGLE_SERVICE_ACCOUNT_FILE=/Users/you/Downloads/daily-briefing-bot-abc123.json
```

**For GitHub Actions:**

Copy the **entire contents** of the JSON file and add it as a GitHub Secret named `GOOGLE_SERVICE_ACCOUNT_JSON` (see section 4).

---

## 4. GitHub Actions Setup

### Secrets (sensitive values — hidden from logs)

Go to your repo on GitHub → **Settings → Secrets and variables → Actions → Secrets**

| Secret Name | Value |
|---|---|
| `NTFY_TOPIC` | Your ntfy topic name (keep this private) |
| `GOOGLE_SERVICE_ACCOUNT_JSON` | The entire contents of your service account JSON key file |

### Variables (non-sensitive — visible in the UI)

Go to **Settings → Secrets and variables → Actions → Variables**

| Variable Name | Example Value | Notes |
|---|---|---|
| `LATITUDE` | `40.7128` | Your location's latitude |
| `LONGITUDE` | `-74.0060` | Your location's longitude |
| `TIMEZONE` | `America/New_York` | [IANA timezone string](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones) |
| `CALENDAR_IDS` | `primary,work@group.calendar.google.com` | Comma-separated |
| `NEWS_QUERY` | `top news` | Optional — defaults to "top news" |
| `NTFY_BASE_URL` | `https://ntfy.sh` | Optional — only if self-hosting ntfy |
| `NTFY_PRIORITY` | `3` | Optional — 1–5, default 3 |

### Testing the Workflow

1. Push your changes to the repository
2. Go to **Actions → Daily Briefing**
3. Click **Run workflow → Run workflow**
4. Watch the logs in real time

---

## 5. ntfy.sh Mobile App Setup

[ntfy.sh](https://ntfy.sh) is a free, open-source push notification service. No account is required.

### Install the App

- **Android**: [Google Play](https://play.google.com/store/apps/details?id=io.heckel.ntfy) or [F-Droid](https://f-droid.org/en/packages/io.heckel.ntfy/)
- **iOS**: [App Store](https://apps.apple.com/us/app/ntfy/id1625396347)

### Subscribe to Your Topic

1. Open the ntfy app
2. Tap **+** (Add subscription)
3. Enter your topic name (the value of `NTFY_TOPIC`)
4. Tap **Subscribe**

That's it. Any message posted to `https://ntfy.sh/your-topic` will appear on your phone instantly.

### Choosing a Topic Name

Your topic name is public — anyone who knows it can subscribe. **Choose a long, random name** to keep it private:

```
my-briefing-a3f9k2p7xq
```

A random string of 12+ characters is sufficient. This acts as a shared secret.

### Test From Your Terminal

```bash
curl -d "Hello from Daily Briefing!" ntfy.sh/your-topic-name
```

---

## 6. Environment Variable Reference

| Variable | Required | Default | Description |
|---|---|---|---|
| `LATITUDE` | Yes | — | Latitude for weather (float) |
| `LONGITUDE` | Yes | — | Longitude for weather (float) |
| `TIMEZONE` | Yes | — | IANA timezone e.g. `America/New_York` |
| `CALENDAR_IDS` | Yes | — | Comma-separated Google Calendar IDs |
| `NTFY_TOPIC` | Yes | — | ntfy.sh topic name |
| `GOOGLE_SERVICE_ACCOUNT_JSON` | One of two | — | Service account key JSON as string |
| `GOOGLE_SERVICE_ACCOUNT_FILE` | One of two | — | Path to service account key JSON file |
| `NEWS_QUERY` | No | `top news` | Google News RSS search query |
| `NTFY_BASE_URL` | No | `https://ntfy.sh` | ntfy server URL |
| `NTFY_PRIORITY` | No | `3` | Notification priority (1–5) |

---

## 7. Adjusting the Schedule

The workflow runs at **7:00 AM UTC** by default. Edit `.github/workflows/daily_brief.yml` to change the cron expression:

```yaml
schedule:
  - cron: "0 7 * * *"   # 7:00 AM UTC
```

Common conversions:

| Local Time | UTC Cron |
|---|---|
| 7:00 AM Eastern (ET) | `0 12 * * *` |
| 7:00 AM Central (CT) | `0 13 * * *` |
| 7:00 AM Mountain (MT) | `0 14 * * *` |
| 7:00 AM Pacific (PT) | `0 15 * * *` |

> Note: These assume standard time (EST/CST/etc.). During daylight saving, subtract 1 hour from UTC.

---

## 8. Troubleshooting

### "Calendar: unavailable (403 Forbidden)"
- The Google Calendar API is not enabled. Go to Google Cloud Console → APIs & Services → Library → enable "Google Calendar API".

### "Calendar: unavailable" / no events shown
- You forgot to share the calendar with the service account email (Step 5 in section 3). This is the most common mistake.
- Double-check that the calendar ID in `CALENDAR_IDS` matches exactly what appears in Google Calendar settings.

### "Calendar: unavailable (invalid_grant)"
- The service account JSON key is malformed or expired. Re-download a fresh key from the Google Cloud Console.

### ntfy notification not received
1. Confirm your topic name is spelled identically in the app and in `NTFY_TOPIC`.
2. Test from the terminal: `curl -d "test" ntfy.sh/your-topic-name`
3. Check the ntfy app notification permissions in your phone's system settings.

### GitHub Actions workflow not running at 7 AM
- GitHub Actions scheduled workflows can be delayed by up to 15–30 minutes during high load.
- Make sure the workflow file is on the **default branch** of your repository (GitHub only runs scheduled workflows from the default branch). If your default branch is `main` or `master`, merge your changes there.

### "Weather: unavailable"
- Open-Meteo is occasionally rate-limited. The script will still send the notification with the other sections. Try again manually.

### Script runs locally but fails in Actions
- Verify all GitHub Secrets and Variables are set (Settings → Secrets and variables → Actions).
- Check that `GOOGLE_SERVICE_ACCOUNT_JSON` contains the complete JSON without extra line breaks.

---

## Project Structure

```
daily_briefing/
├── main.py              # Orchestrator — entry point
├── config.py            # Environment variable loading
├── weather.py           # Open-Meteo API
├── calendar_events.py   # Google Calendar API
├── news.py              # Google News RSS via feedparser
├── quote.py             # ZenQuotes API
├── notifier.py          # ntfy.sh delivery
├── requirements.txt     # Python dependencies
├── .env.example         # Template for local config
└── README.md            # This file
```
