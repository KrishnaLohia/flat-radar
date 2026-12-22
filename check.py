"""
check.py - Checks your config, Telegram bot and Facebook login

Usage:
    python check.py

Sends no messages and changes nothing. Exits with 1 if anything needs fixing.
"""

import json
import os
import sys

import requests

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def check_config() -> tuple[dict | None, list[str]]:
    """Return the config (None if unreadable) and a list of problems."""
    if not os.path.exists(CONFIG_PATH):
        return None, ["config.json is missing. Copy config.example.json to config.json and edit it."]
    try:
        with open(CONFIG_PATH) as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        return None, [f"config.json isn't valid JSON: {e.msg} on line {e.lineno}."]

    missing = [
        k for k in ("search", "scoring", "telegram", "scraper", "scheduler") if k not in config
    ]
    if missing:
        return None, [f"config.json is missing: {', '.join(missing)}. See config.example.json."]

    problems = []
    search = config["search"]
    if not search.get("search_keywords"):
        problems.append("search.search_keywords is empty, so Marketplace won't be searched.")

    points = config["scoring"].get("area_points", {})
    if any(a != a.lower() for a in points):
        problems.append("scoring.area_points must be in lowercase to match.")
    wanted = search.get("primary_area_aliases", []) + search.get("secondary_areas", [])
    if not wanted:
        problems.append("No areas set. Fill in search.primary_area_aliases.")
    unscored = [a for a in wanted if not any(p in a.lower() for p in points)]
    if unscored:
        problems.append(f"These areas get no points in scoring.area_points: {', '.join(unscored)}.")

    if any("/groups/example/" in g.get("url", "") for g in config.get("groups", [])):
        problems.append("groups still has the example group. Replace it, or use [] for none.")
    return config, problems


def _telegram(token: str, method: str, **params) -> int | None:
    """Return the HTTP status, or None if Telegram couldn't be reached."""
    try:
        url = f"https://api.telegram.org/bot{token}/{method}"
        return requests.get(url, params=params, timeout=15).status_code
    except requests.RequestException:
        return None  # not printed, because the error text contains the token


def check_telegram(config: dict) -> list[str]:
    token = str(config["telegram"].get("bot_token", ""))
    chat_id = str(config["telegram"].get("chat_id", ""))
    if not token or token.startswith("YOUR_"):
        return ["telegram.bot_token isn't set. Get one from @BotFather."]

    status = _telegram(token, "getMe")
    if status is None:
        return ["Couldn't reach Telegram. Check your internet connection."]
    if status != 200:
        return [f"Telegram rejected the bot token (HTTP {status}). Copy it again from @BotFather."]

    if not chat_id or chat_id.startswith("YOUR_"):
        return ["telegram.chat_id isn't set. See step 2 in the README."]
    if _telegram(token, "getChat", chat_id=chat_id) != 200:
        return ["The bot can't reach your chat. Send your bot a message, then check telegram.chat_id."]
    return []


def check_facebook() -> list[str]:
    # Imported here because these modules need a valid config.json to load
    from playwright.sync_api import Error as PlaywrightError, sync_playwright

    from scraper import COOKIES_PATH, is_logged_in, load_cookies

    login = "Run: python scraper.py --login"
    if not os.path.exists(COOKIES_PATH):
        return [f"You haven't logged in to Facebook yet. {login}"]
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(locale="en-IN", timezone_id="Asia/Kolkata")
            load_cookies(context)
            logged_in = is_logged_in(context, context.new_page())
            browser.close()
    except PlaywrightError as e:
        if "Executable doesn't exist" in str(e):
            return ["The browser isn't installed. Run: playwright install chromium"]
        return [f"Couldn't open Facebook: {str(e).splitlines()[0]}"]
    return [] if logged_in else [f"Your Facebook login has expired. {login}"]


def report(name: str, problems: list[str]) -> bool:
    print(f"[{'FIX' if problems else 'OK'}] {name}")
    for problem in problems:
        print(f"      {problem}")
    return not problems


def main() -> int:
    config, problems = check_config()
    ok = report("Config", problems)
    if config is None:
        print("\nFix the config first, then run this again.")
        return 1
    ok = report("Telegram", check_telegram(config)) and ok
    ok = report("Facebook login", check_facebook()) and ok
    print("\nAll good." if ok else "\nFix the items above, then run this again.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
