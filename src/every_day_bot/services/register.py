import logging

from db import TelegramAccount, User, Worker
from db.schemas import TelegramAccountModel, UserModel, WorkerModel

from every_day_bot.services.tg_account import TelegramAccountService
from every_day_bot.enums import UserRole
from every_day_bot.repositories import ITelegramAccountRepository
from every_day_bot.services.user import UserService
from every_day_bot.services.worker import WorkerService
from every_day_bot.exceptions import (
    CantCreateUserByRole,
    CantGetItemRepository,
    CantRegistration,
)


logger = logging.getLogger(__name__)


class RegistrationService:
    def __init__(
        self,
        user_service: UserService,
        worker_service: WorkerService,
        tg_acc_repo: ITelegramAccountRepository,
    ):
        self.user_service = user_service
        self.worker_service = worker_service
        self.tg_acc_repo = tg_acc_repo

    async def first_registration(self, tg_acc: TelegramAccountModel) -> TelegramAccount:
        account = await self.tg_acc_repo.get_by_id(tg_acc.id)
        if not account:
            account = await self.tg_acc_repo.create(
                TelegramAccount(**tg_acc.model_dump())
            )
            logger.info(f"Получил Telegram Account, id: {id}")

        return account

    def _complete_resgistartion_by_user(self, user: UserModel) -> User:
        new_user = self.user_service.create(user)
        logger.info(f"Создал нового обычного пользователя {user.tg_account_id}")

        return new_user

    def _complete_registration_by_worker(self, worker: WorkerModel) -> Worker:
        new_worker = self.worker_service.create(worker)
        logger.info(f"Создал нового обычного пользователя {worker.tg_account_id}")

        return new_worker

    def complete_registartion(self, tg_id: int, role: UserRole) -> User | Worker:
        if role == UserRole.USER:
            return self._complete_resgistartion_by_user(UserModel(tg_account_id=tg_id))
        elif role == UserRole.WORKER:
            return self._complete_registration_by_worker(
                WorkerModel(tg_account_id=tg_id, free_days=[])
            )
        raise CantCreateUserByRole

    async def check_exist_role(self, id: int) -> bool:
        """Проверяет, сущетсвует ли роль у пользователя"""
        user = await self.user_service.if_exist(id)
        worker = await self.worker_service.if_exist(id)
        if not user and not worker:
            return False
        return True
