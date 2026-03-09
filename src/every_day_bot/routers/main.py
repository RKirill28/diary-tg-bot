import logging

from aiogram import F, Router
from aiogram.types import CallbackQuery

from . import UnregRouter, UserRouter, WorkerRouter


logger = logging.getLogger(__name__)

router = Router()
router.include_routers(UserRouter, WorkerRouter, UnregRouter)


@router.callback_query(F.data == "ignore")
async def ignore_cb(cb: CallbackQuery) -> None:
    await cb.answer("")
