from __future__ import annotations

import asyncio

import discord

from app.agent.office_agent import OfficeEnergyAgent
from app.alert_watcher import watch_alerts
from app.backend_client import BackendClient
from app.commands import help_text, resolve_room_id
from app.config import settings


intents = discord.Intents.default()
intents.message_content = True
bot = discord.Client(intents=intents)
backend = BackendClient(settings.backend_base_url)
agent = OfficeEnergyAgent(settings)


@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} | backend={settings.backend_base_url}')
    if settings.alert_channel_id:
        bot.loop.create_task(
            watch_alerts(bot, backend, settings.alert_channel_id, settings.alert_watch_interval_seconds)
        )


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return
    content = message.content.strip()
    prefix = settings.command_prefix
    if not content.startswith(prefix):
        return

    parts = content[len(prefix):].strip().split(maxsplit=1)
    if not parts:
        return
    command = parts[0].lower()
    arg = parts[1] if len(parts) > 1 else ''

    try:
        if command == 'help':
            await message.reply(help_text(prefix), mention_author=False)
            return

        if command == 'status':
            data = await backend.get_rooms()
            await message.reply(await agent.respond('status', data), mention_author=False)
            return

        if command == 'room':
            if not arg:
                await message.reply('Please give a room name: `drawing`, `work1`, or `work2`.', mention_author=False)
                return
            room_id = resolve_room_id(arg)
            if not room_id:
                await message.reply('I do not know that room. Try `drawing`, `work1`, or `work2`.', mention_author=False)
                return
            data = await backend.get_room(room_id)
            await message.reply(await agent.respond('room', data), mention_author=False)
            return

        if command == 'usage':
            data = await backend.get_usage()
            await message.reply(await agent.respond('usage', data), mention_author=False)
            return

        if command == 'alerts':
            data = await backend.get_alerts()
            await message.reply(await agent.respond('alerts', data), mention_author=False)
            return

        await message.reply(f'Unknown command. Try `{prefix}help`.', mention_author=False)
    except Exception as exc:
        await message.reply(f'I could not reach the office backend right now: `{exc}`', mention_author=False)


async def main():
    if not settings.token:
        raise RuntimeError('DISCORD_BOT_TOKEN is missing. Add it to .env or environment variables.')
    try:
        await bot.start(settings.token)
    finally:
        await backend.close()


if __name__ == '__main__':
    asyncio.run(main())
