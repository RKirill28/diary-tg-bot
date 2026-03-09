from abc import ABC, abstractmethod

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from every_day_bot.repositories.base import BaseRepository, IBaseRepository
from every_day_bot.enums import Month

from typing import Sequence

from db import TelegramAccount, User, Worker, Day


class ITelegramAccountRepository(IBaseRepository[TelegramAccount], ABC):
    @abstractmethod
    async def get_by_id_with_roles(self, id: int) -> TelegramAccount | None:
        pass


class IUserRepository(IBaseRepository[User], ABC):
    pass


class IWorkerRepository(IBaseRepository[Worker], ABC):
    @abstractmethod
    async def get_with_days_by_id(self, id: int) -> Worker:
        pass


class IDayRepository(IBaseRepository[Day], ABC):
    @abstractmethod
    async def get_month_by_wroker_id(
        self, worker_id: int, month: Month
    ) -> Sequence[Day]:
        pass

    @abstractmethod
    async def update_day(
        self, number: int, month: Month, worker_id: int, if_free: bool
    ) -> None:
        pass

    @abstractmethod
    async def get_days_by_worker_id(self, worker_id: int, month: Month) -> list[int]:
        pass

    @abstractmethod
    async def get_days(self, worker_id: int, month: Month) -> list[Day]:
        pass


class TelegramAccountRepository(
    ITelegramAccountRepository, BaseRepository[TelegramAccount]
):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, TelegramAccount)

    async def get_by_id_with_roles(self, id: int) -> TelegramAccount | None:
        stmt = (
            select(TelegramAccount)
            .options(
                selectinload(TelegramAccount.user), selectinload(TelegramAccount.worker)
            )
            .where(TelegramAccount.id == id)
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()


class UserRepository(IUserRepository, BaseRepository[User]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, User)


class WorkerRepository(IWorkerRepository, BaseRepository[Worker]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Worker)

    async def get_with_days_by_id(self, id: int) -> Worker | None:
        stmt = (
            select(Worker)
            .options(selectinload(Worker.free_days))
            .where(Worker.id == id)
        )
        res = await self.session.execute(stmt)
        return res.scalar_one_or_none()


class DayRepository(IDayRepository, BaseRepository[Day]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Day)

    async def get_month_by_wroker_id(
        self, worker_id: int, month: Month
    ) -> Sequence[Day]:
        stmt = select(Day).where(Day.worker_id == worker_id).where(Day.month == month)
        res = await self.session.execute(stmt)
        return res.scalars().all()

    async def get_days_by_worker_id(self, worker_id: int, month: Month) -> list[int]:
        stmt = (
            select(Day.number)
            .where(Day.worker_id == worker_id)
            .where(Day.month == month)
        )
        res = await self.session.execute(stmt)
        return list(res.scalars().all())

    async def update_day(self, number: int, worker_id: int, is_free: bool) -> None:
        stmt = (
            update(Day)
            .where(Day.worker_id == worker_id)
            .where(Day.number == number)
            .values(is_free=is_free)
        )
        await self.session.execute(stmt)

    async def get_by_number(self, number: int) -> Day | None:
        return await self.session.get(Day, number)

    async def get_days(self, worker_id: int, month: Month) -> list[Day]:
        stmt = select(Day).where(Day.worker_id == worker_id).where(Day.month == month)
        res = await self.session.execute(stmt)
        return list(res.scalars().all())
