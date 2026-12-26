# TapIn: one-tap attendance on Telegram

> No registers, no forms. Send `/start`, tap once, done.

![Illustration of the TapIn chat](sample-screenshot.png)

*Sample illustration with demo names, not a real screenshot.*

## How it works
`/start` -> tap button -> saved in SQLite -> admin sends `/report`

## Features
- One mark per person per day (IST)
- Old buttons expire the next day
- Admin-only daily report

## Setup
1. In Telegram, message **@BotFather**, send `/newbot`, and copy the token.
2. Install: `pip install -r requirements.txt`
3. Set the token:
   - macOS/Linux: `export BOT_TOKEN="your-token"`
   - Windows PowerShell: `$env:BOT_TOKEN="your-token"`
4. Run: `python bot.py`
5. Send `/myid` to your bot, stop it (Ctrl+C), set `ADMIN_ID` the same way as the token, and run it again.

## Commands
| Command | What it does |
|---|---|
| `/start` | Shows the attendance button |
| `/myid` | Shows your Telegram ID |
| `/report` | Lists today's attendance (admin only) |

## Coming next
- Classroom mode
- CSV export

## Limitations
This is a learning project. It does not verify location, and it runs only while your computer runs the script.
