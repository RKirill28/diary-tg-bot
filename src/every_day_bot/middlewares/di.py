from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from sqlalchemy.exc import SQLAlchemyError

from db.worker import session_maker
from every_day_bot.repositories import (
    TelegramAccountRepository,
    UserRepository,
    WorkerRepository,
    DayRepository,
)
from every_day_bot.services import (
    RegistrationService,
    TelegramAccountService,
    UserService,
    WorkerService,
    DayService,
    MenuService,
    CalendarService,
)


class DIMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        async with session_maker() as session:
            data["session"] = session

            data["user_repo"] = UserRepository(session)
            data["user_service"] = UserService(data["user_repo"])

            data["worker_repo"] = WorkerRepository(session)
            data["worker_service"] = WorkerService(data["worker_repo"])

            data["tg_account_repo"] = TelegramAccountRepository(session)
            data["tg_account_service"] = TelegramAccountService(data["tg_account_repo"])

            data["register_service"] = RegistrationService(
                data["user_service"], data["worker_service"], data["tg_account_service"]
            )

            data["day_repo"] = DayRepository(session)
            data["day_service"] = DayService(data["day_repo"])

            data["menu_service"] = MenuService(
                tg_account_service=data["tg_account_service"]
            )

            data["calendar_service"] = CalendarService(
                data["worker_service"], data["day_repo"], data["day_service"]
            )

            # В  конце, после handler - комитим
            try:
                result = await handler(event, data)
                return result
            except SQLAlchemyError as e:
                await session.rollback()  # в случае чего ролбэчим
                raise e
