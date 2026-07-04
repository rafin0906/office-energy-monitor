from __future__ import annotations

ROOM_ALIASES = {
    'drawing': 'drawing',
    'drawingroom': 'drawing',
    'drawing-room': 'drawing',
    'drawing room': 'drawing',
    'work1': 'work1',
    'work-1': 'work1',
    'work room 1': 'work1',
    'workroom1': 'work1',
    'room1': 'work1',
    'work2': 'work2',
    'work-2': 'work2',
    'work room 2': 'work2',
    'workroom2': 'work2',
    'room2': 'work2',
}


def resolve_room_id(raw: str) -> str | None:
    normalized = ' '.join(raw.lower().strip().replace('_', ' ').split())
    compact = normalized.replace(' ', '')
    return ROOM_ALIASES.get(normalized) or ROOM_ALIASES.get(compact)


def help_text(prefix: str = '!') -> str:
    return (
        '**Office Energy Bot Commands**\n'
        f'`{prefix}status` - office-wide live status\n'
        f'`{prefix}room drawing` - one room status\n'
        f'`{prefix}room work1` - one room status\n'
        f'`{prefix}room work2` - one room status\n'
        f'`{prefix}usage` - total power and today kWh\n'
        f'`{prefix}alerts` - active alerts'
    )
