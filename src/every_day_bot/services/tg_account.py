from db import TelegramAccount
from db.schemas import TelegramAccountModel

from every_day_bot.enums import UserRole
from every_day_bot.repositories import ITelegramAccountRepository
from every_day_bot.exceptions import RepositoryError


class TelegramAccountService:
    def __init__(self, repo: ITelegramAccountRepository):
        self.repo = repo

    async def get_role(self, id: int) -> UserRole | None:
        tg_acc_with_roles = await self.repo.get_by_id_with_roles(id)
        if tg_acc_with_roles:
            return tg_acc_with_roles.get_current_role
        return UserRole.UNREG

    async def if_exist(self, id: int) -> bool:
        tg_acc = await self.repo.get_by_id(id=id)
        if not tg_acc:
            return False
        return True
