import asyncio
import datetime
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import settings
from every_day_bot.middlewares import DIMiddleware
from every_day_bot.routers.main import router


async def main():
    dp = Dispatcher()
    bot = Bot(
        token=settings.bot_config.token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    await bot.delete_webhook(drop_pending_updates=True)

    dp.message.outer_middleware(DIMiddleware())
    dp.callback_query.outer_middleware(DIMiddleware())

    dp.include_router(router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    logger_format = "%(levelname)s:%(name)s:%(funcName)s() - %(message)s"
    logging.basicConfig(level=logging.INFO, format=logger_format)

    logger = logging.getLogger()
    foramtter = logging.Formatter(logger_format)

    file_handler = logging.FileHandler(
        f"./logs/{datetime.datetime.now().strftime('%Y:%m:%d - %H:%M:%S')}_bot.log",
        encoding="utf-8",
        mode="a",
    )
    file_handler.setFormatter(foramtter)
    file_handler.setLevel(logging.DEBUG)

    # logger.addHandler(file_handler)

    asyncio.run(main())
