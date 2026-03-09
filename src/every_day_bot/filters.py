from aiogram.filters import BaseFilter
from aiogram.types import CallbackQuery, Message

from every_day_bot.enums import UserRole


class RoleFilter(BaseFilter):
    def __init__(self, required_role: UserRole):
        self.required_role = required_role

    async def __call__(
        self, event: Message | CallbackQuery, user_role: UserRole | None
    ) -> bool:
        return user_role == self.required_role
