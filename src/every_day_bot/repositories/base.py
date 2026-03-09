from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from typing import Type, Sequence

from db import Base

from abc import ABC, abstractmethod


class IBaseRepository[T: Base](ABC):
    @abstractmethod
    def __init__(self, session: AsyncSession, model: Type[T]) -> None:
        pass

    @abstractmethod
    def create(self, obj: T) -> T:
        pass

    @abstractmethod
    async def get_by_id(self, id: int) -> T | None:
        pass

    @abstractmethod
    async def remove(self, id: int) -> None:
        pass


class BaseRepository[T: Base](IBaseRepository[T]):
    def __init__(self, session: AsyncSession, model: Type[T]):
        self.session = session
        self.model = model

    def create(self, obj: T) -> T:
        self.session.add(obj)
        return obj

    async def get_by_id(self, id: int) -> T | None:
        return await self.session.get(self.model, id)

    async def get_all(self) -> Sequence[T]:
        res = await self.session.execute(select(self.model))
        return res.scalars().all()

    async def remove(self, id: int) -> None:
        obj = await self.session.get(self.model, id)
        if obj:
            await self.session.delete(obj)
