"""BOT-MARKET / bot-konstruktor hijack prevention — polling-only lockdown.

See sklad-nazorat-bot for full documentation. Boot: delete_webhook + assert empty URL.
HTTP 409 on polling = leaked/duplicate token — revoke in BotFather.
"""
from __future__ import annotations

import asyncio
import logging

log = logging.getLogger(__name__)

WEBHOOK_WATCH_INTERVAL_SEC = 300


class WebhookLockdownError(RuntimeError):
    pass


async def ensure_polling_mode(bot, *, drop_pending: bool = True) -> None:
    me = await bot.get_me()
    wh = await bot.get_webhook_info()
    foreign = (wh.url or "").strip()
    log.info(
        "Telegram bot: @%s (id=%s) webhook=%s pending=%s",
        me.username,
        me.id,
        foreign or "(yoq)",
        wh.pending_update_count,
    )
    if foreign:
        log.critical("FOREIGN WEBHOOK on @%s: %s — deleting", me.username, foreign)
    await bot.delete_webhook(drop_pending_updates=drop_pending)
    wh2 = await bot.get_webhook_info()
    after = (wh2.url or "").strip()
    if after:
        log.critical("WEBHOOK STILL SET: %s", after)
        raise WebhookLockdownError(f"webhook not cleared: {after}")


async def webhook_watchdog(bot, *, interval_sec: int = WEBHOOK_WATCH_INTERVAL_SEC) -> None:
    while True:
        await asyncio.sleep(interval_sec)
        try:
            wh = await bot.get_webhook_info()
            if (wh.url or "").strip():
                log.critical("WEBHOOK REAPPEARED: %s", wh.url)
                await ensure_polling_mode(bot, drop_pending=False)
        except WebhookLockdownError:
            log.critical("webhook_watchdog: could not clear webhook")
        except Exception:
            log.exception("webhook_watchdog xato")