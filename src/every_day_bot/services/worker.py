from db import Worker
from db.schemas import WorkerModel

from every_day_bot.repositories import IWorkerRepository


class WorkerService:
    def __init__(self, worker_repo: IWorkerRepository):
        self.repo = worker_repo

    async def if_exist(self, tg_id: int) -> bool:
        worker = await self.repo.get_by_id(id=tg_id)
        if not worker:
            return False
        return True

    def create(self, worker: WorkerModel) -> Worker:
        return self.repo.create(Worker(**worker.model_dump()))

    async def get_worker_with_days_by_id(self, id: int) -> Worker | None:
        res = await self.repo.get_with_days_by_id(id)
        if res:
            return res
