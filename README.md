# Payment Reminder Bot

A Telegram bot and web app that reminds me about recurring payments and tracks
whether each one was paid.

## Features
- Add, view and delete recurring payment reminders
- Bot sends a reminder with Paid / Not paid buttons at the chosen day and time
- Duplicate reminders prevented by a database UNIQUE rule
- Monthly summary: expected, received, still owed
- Light and dark mode
- Pause and resume reminders

## Tech stack
Python, Flask, SQLite, Telegram Bot API (long polling), HTML/CSS (Jinja templates)

## Run locally
1. `python3 -m venv .venv` then `source .venv/bin/activate`
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill in `BOT_TOKEN` (from @BotFather)
4. Terminal 1: `flask --app app run --debug`
5. Terminal 2: `python bot.py`
6. Send `/start` to your bot, put the chat ID in `.env` as `OWNER_CHAT_ID`, restart the bot

## Screenshots

![Home page](screenshots/home.png)
![Telegram reminder](screenshots/telegram.png)

## What I learned
I have learned: SQL constraints, HTTP/Telegram API, Git

## Status and next steps
Local version works. Planned: tests, deployment, Telegram Mini App, payer invites.

## Run tests
`python -m pytest`