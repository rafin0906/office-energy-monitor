from __future__ import annotations

import asyncio


def format_alert(alert: dict) -> str:
    return f"⚠️ Energy alert: {alert.get('message', 'An office alert was triggered.')}"


async def watch_alerts(bot, backend, channel_id: int, interval_seconds: int):
    await bot.wait_until_ready()
    channel = bot.get_channel(channel_id)
    if channel is None:
        try:
            channel = await bot.fetch_channel(channel_id)
        except Exception:
            channel = None
    if channel is None:
        print('Alert watcher disabled: channel not found')
        return

    while not bot.is_closed():
        try:
            payload = await backend.get_alerts(unnotified=True)
            for alert in payload.get('alerts', []):
                await channel.send(format_alert(alert))
                await backend.mark_alert_notified(alert['id'])
        except Exception as exc:
            print(f'Alert watcher error: {exc}')
        await asyncio.sleep(max(5, interval_seconds))
