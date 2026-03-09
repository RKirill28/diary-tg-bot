from db import User

from every_day_bot.repositories import IUserRepository
from db.schemas import UserModel


class UserService:
    def __init__(self, user_repo: IUserRepository):
        self.repo = user_repo

    async def if_exist(self, tg_id: int) -> bool:
        user = await self.repo.get_by_id(id=tg_id)
        if not user:
            return False
        return True

    def create(self, user: UserModel) -> User:
        return self.repo.create(User(**user.model_dump()))
