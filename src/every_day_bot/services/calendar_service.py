from every_day_bot.repositories import DayRepository, WorkerRepository
from every_day_bot.services.worker import WorkerService
from every_day_bot.services.day import DayService
from every_day_bot.enums import Month

from every_day_bot.services.day import Days

from db import Day

from typing import TypedDict, TypeAlias, NewType, Sequence, NamedTuple
from dataclasses import dataclass

import datetime
import calendar


@dataclass
class DayType:
    id: int | None
    number: int
    is_free: bool


class CalendarService:
    def __init__(
        self,
        worker_service: WorkerService,
        day_repo: DayRepository,
        day_service: DayService,
    ) -> None:
        self.day_repo = day_repo
        self.worker_service = worker_service
        self.day_service = day_service

    async def get_calendar(self, worker_id: int, month: Month) -> Days:
        today = datetime.datetime.now()
        calendar_obj = calendar.Calendar(firstweekday=0)

        #         ПН                        ВТ                          СР ....
        # [[0, 1, 2, 3, 4, 5, 6], [7, 8, 9, 10, 11, 12, 13], [14, 15, 16, 17, 18, 19, 20], ....
        weeks = calendar_obj.monthdayscalendar(today.year, month.num)
        worker_free_days = await self.day_service.get_days_by_worker_id(
            worker_id=worker_id, month=month
        )  # Даст список свободных дней(их номера от 1 до 29/30/31) на указанный месяц

        calendar_days = []
        for week in weeks:
            for day in week:
                calendar_days.append(day)

        return Days(free_days=worker_free_days, calendar_days=calendar_days)

        # Как помечать свободные дни, вариант как возвращать значение из функции
        # Надо с начала вообще календарь сделать
        # result = {
        # 	'Пн': [1, 2, 3, 4 ,5, 6, 7, ...],
        # 	'Вт': [6, 7, ...],
        # 	...
        # }
