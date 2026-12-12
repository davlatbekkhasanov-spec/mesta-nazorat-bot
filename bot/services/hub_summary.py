from __future__ import annotations

from bot.database.models import WorkSession
from bot.utils.norm import NormStatus


def compact_hub_summary(ws: WorkSession, norm: NormStatus) -> str:
    del norm  # reyting faqat pozitsiya soni
    return f"Mesta: poz {ws.total_positions}"
