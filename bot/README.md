# Discord Bot

A `discord.py` bot that reads real data from the FastAPI backend.

## Setup

1. Create a Discord application and bot.
2. Enable **Message Content Intent** in the Discord Developer Portal.
3. Invite the bot to your server.
4. Copy `.env.example` to `.env` and set:

```env
DISCORD_BOT_TOKEN=...
DISCORD_ALERT_CHANNEL_ID=...
BACKEND_BASE_URL=http://localhost:8000
```

## Run

```bash
pip install -r requirements.txt
python -m app.main
```

## Commands

- `!status`
- `!room drawing`
- `!room work1`
- `!room work2`
- `!usage`
- `!alerts`
- `!help`
