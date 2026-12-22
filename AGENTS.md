# Instructions for AI agents

FlatRadar scrapes Facebook for flats to rent in Bengaluru and sends matches to Telegram. `README.md` has the full setup steps and explains each setting.

## If the user asks you to set it up

It must run on the user's own computer, which needs a screen for the Facebook login and has to stay on. If you're running in the cloud, say so and stop.

1. Tell the user the warnings under "Before you start" in the README, and get their OK before going on.
2. Install it: a virtual environment, `requirements.txt`, then `playwright install chromium`.
3. Ask for their preferred areas, areas to avoid, maximum rent, 1BHK or 2BHK, and any Facebook groups to check.
4. Copy `config.example.json` to `config.json` and fill it in from their answers. Keep `scoring.area_points` and `scoring.price_brackets_per_person` in line with their areas and budget. Remove the example group.
5. Walk them through creating the Telegram bot. Have them put the token and chat ID into `config.json` themselves.
6. Give them `python scraper.py --login` to run in their own terminal, with the virtual environment activated. It waits for them to press Enter, so don't run it for them.
7. Run `python check.py` and fix what it reports.
8. Run `python notifier.py` to send a test message, and ask whether it arrived.
9. Run `python scraper.py --dry-run` and show them what it found. Adjust the config if the matches look wrong.
10. Start `python scheduler.py` so that it keeps running after your session ends. Tell them how to stop it and start it again.

## Rules

- Never ask for the user's Facebook password.
- Never open, print or share `cookies.json`. It gives access to their Facebook account.
- Never print the bot token or ask for it in chat. After they've added it, avoid printing `config.json`.
- Never commit `config.json`, `cookies.json` or `rentals.db`.
- Leave `scraper.auto_join_groups` as `false` unless the user asks for it.
- Don't shorten the delays or the scheduler interval without telling the user it makes a Facebook restriction more likely.
