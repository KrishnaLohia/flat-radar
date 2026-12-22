# FlatRadar

FlatRadar checks Facebook Marketplace and Facebook groups for flats to rent in Bengaluru, scores each listing against your budget and preferred areas, and sends the good ones to you on Telegram.

It runs on your own computer, with your own Facebook account and your own Telegram bot.

## Before you start

- **Your Facebook account could be restricted.** Facebook limits automated scraping, and this tool automates a browser signed in as you. Don't use an account you can't afford to lose.
- **Never share `cookies.json` or `config.json`.** The first gives access to your Facebook account, and the second holds your Telegram bot token. Git ignores both files.

## Set it up with an AI agent

If you use a coding agent that runs on your own computer, such as Claude Code, give it this repo's link and say "set this up for me". [AGENTS.md](AGENTS.md) tells it what to do. You'll still create the Telegram bot and log in to Facebook yourself.

To do it by hand, follow the steps below.

## What you need

- Python 3.10 or newer
- A computer with a screen, for the one-time Facebook login
- A Facebook account and a Telegram account

## Setup

### 1. Install

```bash
git clone https://github.com/KrishnaLohia/flat-radar.git
cd flat-radar
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

On Windows, use `python -m venv .venv` and then `.venv\Scripts\activate` for the two `venv` lines.

On Linux, if the browser won't start, run `playwright install --with-deps chromium`.

### 2. Create a Telegram bot

1. In Telegram, message [@BotFather](https://t.me/BotFather), send `/newbot`, and copy the token it gives you.
2. Open your new bot and send it any message. It can't message you until you do.
3. Open `https://api.telegram.org/bot<YOUR_TOKEN>/getUpdates` in a browser and copy the number after `"chat":{"id":`. That is your chat ID.

### 3. Create your config

```bash
cp config.example.json config.json
```

Edit `config.json`:

| Setting | What to put |
| --- | --- |
| `telegram` | Your bot token and chat ID |
| `search.search_keywords` | What to search for on Marketplace |
| `search.primary_area_aliases` | Your first-choice area, with its different spellings |
| `search.secondary_areas` | Other areas you'd accept. These need a higher score. |
| `search.reject_areas` | Areas you never want alerts for |
| `search.max_price_1bhk`, `search.max_price_2bhk` | Highest total monthly rent for each type |
| `scoring.area_points` | Points for each area. Use the same areas as above, in lowercase. |
| `scoring.price_brackets_per_person` | Points by monthly rent. A 2BHK is assumed to be split between two people. |
| `groups` | Facebook groups to check. Replace the example, or use `[]` for none. Groups you aren't in are skipped. |
| `scraper.auto_join_groups` | Leave as `false`, or use `true` to have it ask to join groups you aren't in |

Then check that Telegram works. You should get a message from your bot:

```bash
python notifier.py
```

### 4. Log in to Facebook

```bash
python scraper.py --login
```

A browser opens. Log in, open Marketplace, wait for it to load, then press Enter in the terminal. Your session is saved to `cookies.json`.

### 5. Check everything

```bash
python check.py
```

This checks your config, Telegram and Facebook login, and tells you how to fix anything that's wrong.

## Run it

Try it once without sending alerts:

```bash
python scraper.py --dry-run
```

A dry run saves nothing, so the same listings can still alert you later.

Then leave it running. It checks every 3 hours, for as long as your computer is on and awake:

```bash
python scheduler.py
```

It messages you on Telegram if your Facebook login expires or a run finds nothing at all. If an alert can't be sent, it tries again on later runs for up to 3 days.

| Command | What it does |
| --- | --- |
| `python scheduler.py --interval 6` | Checks every 6 hours instead |
| `python scheduler.py --once` | Checks once and stops |
| `python find_groups.py` | Finds Bengaluru rental groups you could add |
| `python check_my_groups.py` | Lists the groups you're in and whether they're in your config |

## How alerts are chosen

Each listing gets points for price, 1BHK or 2BHK, area and features such as parking or a lift. It loses points for phrases such as "no bachelors" or "flatmate required". You get an alert when a listing:

- scores at least `scoring.alert_threshold`, or `search.secondary_min_score` if it's only in a secondary area
- mentions one of your areas
- doesn't mention an area you've rejected
- isn't over your maximum rent

## If something goes wrong

Run `python check.py` first.

| Problem | Try this |
| --- | --- |
| `config.json` not found | Do step 3 |
| "Cannot proceed without cookies" | Do step 4 |
| It finds 0 listings | Your login may have expired, so do step 4 again. Facebook may also have changed its pages, in which case the scraper needs updating. |
| No Telegram messages | Run `python notifier.py`. Check the token and chat ID, and that you've messaged your bot. |
| Listings found but no alerts | Lower `scoring.alert_threshold`, or add more areas |

It's built for Bengaluru. Another city would need code changes as well as a new config.

## Licence

[MIT](LICENSE)
