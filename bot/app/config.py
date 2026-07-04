from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()
load_dotenv('../.env')
load_dotenv('../../.env')


def _bool_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {'1', 'true', 'yes', 'on'}


def _int_env(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


@dataclass(frozen=True)
class BotSettings:
    token: str = os.getenv('DISCORD_BOT_TOKEN', '')
    backend_base_url: str = os.getenv('BACKEND_BASE_URL', 'http://localhost:8000').rstrip('/')
    command_prefix: str = os.getenv('BOT_COMMAND_PREFIX', '!')
    alert_channel_id: int = _int_env('DISCORD_ALERT_CHANNEL_ID', 0)
    alert_watch_interval_seconds: int = _int_env('ALERT_WATCH_INTERVAL_SECONDS', 15)
    llm_enabled: bool = _bool_env('LLM_ENABLED', False)
    groq_api_key: str = os.getenv('GROQ_API_KEY', '')
    groq_model: str = os.getenv('GROQ_MODEL', 'llama-3.3-70b-versatile')


settings = BotSettings()
