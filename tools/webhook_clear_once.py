import asyncio
import os
import sys
from aiogram import Bot

async def main() -> None:
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        print("BOT_TOKEN missing")
        sys.exit(1)
    bot = Bot(token=token)
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        wh = await bot.get_webhook_info()
        me = await bot.get_me()
        print("webhook=", wh.url or "(empty)", "bot=", me.username)
    finally:
        await bot.session.close()

asyncio.run(main())