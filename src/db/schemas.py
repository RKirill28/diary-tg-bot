from pydantic import BaseModel

from every_day_bot.enums import Month


class DayModel(BaseModel):
    month: Month
    number: int
    worker_id: int


class UserModel(BaseModel):
    tg_account_id: int


class WorkerModel(BaseModel):
    tg_account_id: int
    free_days: list[DayModel] = []


class TelegramAccountModel(BaseModel):
    id: int
    username: str | None
    first_name: str | None
    last_name: str | None
