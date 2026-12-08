from __future__ import annotations

from aiogram import Bot, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import get_settings
from bot.keyboards.worker import worker_idle_kb
from bot.services.live_timer import live_timer
from bot.services.mesta import cancel_open_sessions

router = Router(name="common")


@router.message(CommandStart())
@router.message(Command("start"))
async def cmd_start(message: Message, bot: Bot, db: AsyncSession, state: FSMContext) -> None:
    uid = message.from_user.id if message.from_user else 0
    await live_timer.stop(uid)
    cleared = await cancel_open_sessions(db, uid)
    await state.clear()

    mpp = get_settings().minutes_per_position
    extra = ""
    if cleared:
        extra = (
            f"\n\n🔄 Старая открытая смена отменена (<b>{cleared}</b>). "
            "Можно начать новую работу."
        )

    await message.answer(
        "👋 <b>Бот мест хранения</b>\n\n"
        f"Расстановка мест — норма: <b>1 позиция = {mpp:g} мин</b>.\n\n"
        "<b>Как работать:</b>\n"
        "▶️ Начать → идёт онлайн-секундомер\n"
        "⏸ Пауза → время останавливается\n"
        "🏁 Завершить → введите, сколько позиций сделали\n\n"
        "Бот считает, уложились ли вы в норму или сэкономили время."
        f"{extra}\n\n"
        "Админ: /stat_today · /stat_week · /stat_month",
        reply_markup=worker_idle_kb(),
    )
