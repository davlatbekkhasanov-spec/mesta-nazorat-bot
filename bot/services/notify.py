from __future__ import annotations

import html
import logging

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError

from bot.config import get_settings
from bot.utils.norm import NormStatus, kaizen_points, norm_time_minutes, time_saved_minutes, time_waste_minutes
from bot.utils.time_fmt import fmt_datetime, fmt_hm, fmt_minutes
from bot.utils.visual import progress_bar

log = logging.getLogger(__name__)

_SEP = "━━━━━━━━━━━━━━━━━"


def _he(name: str) -> str:
    return html.escape((name or "Неизвестно").strip() or "Неизвестно")


async def send_worker(bot: Bot, telegram_id: int, text: str) -> bool:
    """Shaxsiy chat — eslatmalar va xizmat xabarlari."""
    try:
        await bot.send_message(telegram_id, text)
        return True
    except TelegramAPIError as exc:
        log.warning("Xodimga yuborish xato (%s): %s", telegram_id, exc)
        return False


async def send_group(bot: Bot, text: str) -> bool:
    gid = get_settings().effective_group_chat_id()
    if not gid:
        log.warning("GROUP_CHAT_ID yo'q — guruhga yuborilmadi")
        return False
    try:
        await bot.send_message(gid, text)
        return True
    except TelegramAPIError as exc:
        log.error("Guruhga yuborish xato (%s): %s", gid, exc)
        return False


def group_started_message(*, name: str, tg_id: int | None = None) -> str:
    from bot.employee_registry import is_female_employee

    verb = (
        "начала расставлять места хранения"
        if is_female_employee(tg_id, name)
        else "начал расставлять места хранения"
    )
    return f"🚛  <b>{_he(name)}</b> {verb}"


def group_finished_message(*, name: str, tg_id: int | None = None) -> str:
    from bot.employee_registry import is_female_employee

    verb = (
        "закончила расставлять места хранения"
        if is_female_employee(tg_id, name)
        else "закончил расставлять места хранения"
    )
    return f"🏁  <b>{_he(name)}</b> {verb}"


def start_message(*, name: str, started_at) -> str:
    return group_started_message(name=name)


def pause_message(*, name: str) -> str:
    return f"⏸ <b>Пауза</b>\n\n👤 <b>{name}</b>"


def resume_message(*, name: str, tg_id: int | None = None) -> str:
    from bot.employee_registry import is_female_employee

    verb = "Продолжила" if is_female_employee(tg_id, name) else "Продолжил"
    return f"▶️ <b>{verb}</b>\n\n👤 <b>{name}</b>"


def work_reminder_message(*, name: str, work_minutes: float) -> str:
    return (
        "⏰ <b>Напоминание</b>\n\n"
        f"👤 <b>{name}</b>\n"
        f"⏱ Время работы: <b>{fmt_minutes(work_minutes)}</b>\n\n"
        "Когда готово — нажмите «Завершить» и введите число позиций."
    )


def _finish_banner(*, waste: float, saved: float, mpp: float, pts: int) -> tuple[str, str, str]:
    """banner, verdict, accent bar line."""
    if waste >= 0.5:
        pct = min(100.0, waste / max(waste + 0.01, 1) * 100)
        if waste >= mpp * 2:
            banner = "🚨 <b>ВНИМАНИЕ! СИЛЬНОЕ ОТСТАВАНИЕ</b> 🚨"
        else:
            banner = "⚠️ <b>МЕДЛЕННЕЕ НОРМЫ</b> ⚠️"
        verdict = f"❌ Лишнее время: <b>{fmt_minutes(waste)}</b>"
        bar = progress_bar(pct, positive=False)
        return banner, verdict, bar

    if saved >= mpp:
        pct = min(100.0, saved / max(saved + 0.01, 1) * 100)
        if pts >= 3:
            banner = "🔥🔥 <b>ОТЛИЧНО! ОЧЕНЬ БЫСТРО!</b> 🔥🔥"
        else:
            banner = "🔥 <b>ОТЛИЧНО! СЭКОНОМИЛИ ВРЕМЯ!</b> 🔥"
        verdict = f"⚡ Экономия: <b>{fmt_minutes(saved)}</b>"
        bar = progress_bar(pct, positive=True)
        return banner, verdict, bar

    if saved > 0.5:
        banner = "✨ <b>ХОРОШО! В НОРМЕ</b> ✨"
        verdict = f"⚡ Экономия: <b>{fmt_minutes(saved)}</b>"
        bar = progress_bar(min(100.0, saved / mpp * 100), positive=True)
        return banner, verdict, bar

    banner = "✅ <b>ЗАВЕРШЕНО ПО НОРМЕ</b> ✅"
    return banner, "", progress_bar(100, positive=True)


def finish_message(
    *,
    name: str,
    started_at,
    finished_at,
    norm: NormStatus,
    minutes_per_position: float,
) -> str:
    mpp = minutes_per_position if minutes_per_position > 0 else 3.0
    actual = norm.actual
    norm_time = norm_time_minutes(actual, mpp)
    saved = time_saved_minutes(actual, norm.work_minutes, mpp, pause_minutes=norm.pause_minutes)
    waste = time_waste_minutes(actual, norm.work_minutes, mpp, pause_minutes=norm.pause_minutes)
    pts = kaizen_points(saved, mpp)

    date_str = fmt_datetime(started_at).split(" ", 1)[0]
    work_str = fmt_minutes(norm.work_minutes)
    norm_str = fmt_minutes(norm_time)
    total_min = norm.total_minutes
    total_str = fmt_minutes(total_min)

    banner, verdict, bar = _finish_banner(waste=waste, saved=saved, mpp=mpp, pts=pts)

    kaizen_line = ""
    if pts > 0:
        stars = "⭐" * min(pts, 5)
        kaizen_line = f"🏆 Кайдзен: <b>+{pts}</b> балл {stars}"

    pause_part = ""
    if norm.pause_minutes >= 0.5:
        pause_part = f"\n⏸ Пауза: <b>{fmt_minutes(norm.pause_minutes)}</b> <i>(входит в норму)</i>"

    lines = [
        banner,
        "",
        "📊 <b>MESTA ЗАВЕРШЕНА</b>",
        "",
        f"👤 <b>{name}</b>",
        f"🕐 {date_str}  ·  <b>{fmt_hm(started_at)}</b> → <b>{fmt_hm(finished_at)}</b>",
        "",
        _SEP,
        f"📦 <b>{actual}</b> поз.{pause_part}",
    ]
    if verdict:
        lines.append(verdict)
    if kaizen_line:
        lines.append(kaizen_line)
    lines.extend(
        [
            bar,
            "",
            _SEP,
            f"🕐 Итого: <b>{total_str}</b>  ·  📐 Норма: <b>{norm_str}</b>",
            f"▶️ Работа: <b>{work_str}</b>",
        ]
    )

    return "\n".join(lines)
