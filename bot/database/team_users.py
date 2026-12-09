from __future__ import annotations

import logging

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from bot.employee_registry import (
    LEGACY_TG_ID_MAP,
    TG_EMPLOYEE,
    canonical_tg_id,
    operator_display_name,
    tg_id_lookup_variants,
)

log = logging.getLogger(__name__)


async def find_user_by_telegram_variants(session: AsyncSession, telegram_id: int):
    from bot.database.models import User

    for tid in sorted(tg_id_lookup_variants(telegram_id)):
        user = await session.scalar(select(User).where(User.telegram_id == tid))
        if user:
            return user
    return None


async def ensure_canonical_team_users(session: AsyncSession) -> int:
    from bot.database.models import User

    touched = 0
    for raw_tid in TG_EMPLOYEE.keys():
        tid = int(canonical_tg_id(raw_tid) or raw_tid)
        name = TG_EMPLOYEE.get(tid) or operator_display_name(tid)
        user = await find_user_by_telegram_variants(session, tid)
        if user:
            if int(user.telegram_id) != tid:
                user.telegram_id = tid
                touched += 1
            if name and user.full_name != name:
                user.full_name = name
                touched += 1
        else:
            session.add(User(telegram_id=tid, full_name=name, is_active=True))
            touched += 1
    if touched:
        log.info("ensure_canonical_team_users: %s", touched)
    return touched