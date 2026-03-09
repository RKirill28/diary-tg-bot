from db import Worker
from db.schemas import DayModel
from db import Day

from typing import Sequence, NamedTuple

from every_day_bot.repositories import IDayRepository
from every_day_bot.enums import Month


class Days(NamedTuple):
    free_days: list[int]
    calendar_days: list[int]


class DayService:
    def __init__(self, repo: IDayRepository):
        self.repo = repo

    def create(self, day_model: DayModel) -> Day:
        return self.repo.create(Day(**day_model.model_dump()))

    async def if_exist(self, id: int) -> bool:
        day = await self.repo.get_by_id(id)
        return day is True

    async def get_month_by_wroker_id(
        self, worker_id: int, month: Month
    ) -> Sequence[Day]:
        return await self.repo.get_month_by_wroker_id(worker_id, month)

    async def get_days_by_worker_id(self, worker_id: int, month: Month) -> list[int]:
        return await self.repo.get_days_by_worker_id(worker_id, month)

    async def save_calendar(self, worker_id: int, free_days: dict[int, Days]) -> None:
        for month_num, day in free_days.items():
            days_from_db = await self.repo.get_days(worker_id, Month(month_num))
            for day_from_db in days_from_db:
                if not day_from_db.number in day.free_days:
                    await self.repo.remove(day_from_db.id)

            days_from_db = await self.repo.get_days_by_worker_id(
                worker_id, Month(month_num)
            )
            for day_num in day.free_days:
                if not day_num in days_from_db:
                    self.create(
                        DayModel(
                            month=Month(month_num), number=day_num, worker_id=worker_id
                        )
                    )
