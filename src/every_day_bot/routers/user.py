import logging

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from every_day_bot.enums import UserRole
from every_day_bot.filters import RoleFilter
from every_day_bot.middlewares import RoleMiddleware
from every_day_bot.services import MenuService

logger = logging.getLogger(__name__)

router = Router()
router.message.outer_middleware(RoleMiddleware())
router.callback_query.outer_middleware(RoleMiddleware())
router.message.filter(RoleFilter(UserRole.USER))
router.callback_query.filter(RoleFilter(UserRole.USER))


@router.message(CommandStart())
async def some_message(
    message: Message, state: FSMContext, menu_service: MenuService, user_role: UserRole
) -> None:
    await menu_service.show_menu_by_role(message, state, user_role)
