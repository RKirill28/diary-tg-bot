from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import CallbackQuery, Message, TelegramObject

from every_day_bot.services import MenuService, TelegramAccountService


class RoleMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if isinstance(event, (Message, CallbackQuery)):
            tg_account_service: TelegramAccountService = data["tg_account_service"]
            if event.from_user:
                role = await tg_account_service.get_role(event.from_user.id)
                if role:
                    data["user_role"] = role
                else:
                    return
            else:
                return

            data["menu_service"] = MenuService(tg_account_service)

            result = await handler(event, data)
            return result
        else:
            return
