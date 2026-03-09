import logging

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession

from every_day_bot.enums import UserRole
from every_day_bot.filters import RoleFilter
from every_day_bot.keyboards import reply_reg_menu
from every_day_bot.messages import FIRST_MESSAGE
from every_day_bot.middlewares import RoleMiddleware
from every_day_bot.services import (
    MenuService,
    RegistrationService,
)
from every_day_bot.states import StateRegistration
from db.schemas import TelegramAccountModel

logger = logging.getLogger(__name__)

router = Router()
router.message.outer_middleware(RoleMiddleware())
router.callback_query.outer_middleware(RoleMiddleware())
router.message.filter(RoleFilter(UserRole.UNREG))
router.callback_query.filter(RoleFilter(UserRole.UNREG))


@router.message(CommandStart())
async def start(
    message: Message,
    register_service: RegistrationService,
    session: AsyncSession,
    state: FSMContext,
) -> None:
    tg_account = await register_service.first_registration(
        TelegramAccountModel(
            id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
        )
    )
    if not tg_account:
        await message.answer("😣 Извините, произошла ошибка при первичной регистрации.")
        logger.error("Неизвестная ошибка при первичной регистарции пользователя!")
        return

    await session.commit()

    exist_role = await register_service.check_exist_role(message.from_user.id)
    if not exist_role:
        await message.answer(FIRST_MESSAGE, reply_markup=reply_reg_menu())
        await state.set_state(StateRegistration.choose_role_user)


@router.callback_query(StateRegistration.choose_role_user)
async def complete_registration(
    cb: CallbackQuery,
    state: FSMContext,
    register_service: RegistrationService,
    menu_service: MenuService,
    session: AsyncSession,
):
    role: UserRole | None = None
    if cb.data == "register_as_user":
        register_service.complete_registartion(cb.from_user.id, role=UserRole.USER)
        role = UserRole.WORKER
    elif cb.data == "register_as_worker":
        register_service.complete_registartion(cb.from_user.id, role=UserRole.WORKER)
        role = UserRole.WORKER
    else:
        role = None
        return

    logger.info(
        f"Пользователь {cb.from_user.username} был зарегестрирован как {role.value}."
    )
    await session.commit()

    await cb.answer("☺️ Спасибо за регестрацию!")
    await menu_service.show_menu_by_role(cb, state, role)
