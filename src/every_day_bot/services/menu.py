from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup
from aiogram.fsm.context import FSMContext

from typing import Callable

from every_day_bot.enums import UserRole
from every_day_bot.states import StateMenu
from every_day_bot.keyboards import reply_user_menu, reply_worker_menu
from every_day_bot.messages import HELLO
from every_day_bot.services.tg_account import TelegramAccountService

import logging


logger = logging.getLogger(__name__)


class MenuService:
    def __init__(self, tg_account_service: TelegramAccountService) -> None:
        self.tg_acc_service = tg_account_service

    async def _answer_message_by_event(
        self, event: CallbackQuery | Message, text: str, markup_func: Callable
    ) -> None:
        if isinstance(event, Message):
            await event.answer(text, reply_markup=markup_func())
        elif isinstance(event, CallbackQuery) and event.message:
            await event.message.answer(text, reply_markup=markup_func())
        else:
            logger.error(
                f"Произошла ошибка при возврате меню, незивестный тип события: {type(event)}!"
            )

    async def show_menu_by_role(
        self, event: CallbackQuery | Message, state: FSMContext, role: UserRole | None
    ) -> None:
        """
        Эта функция отправляет меню в зависимости от роли пользователя
        Меняет состояние на MenuState.choose_item

        :param event: CallbackQuery | Message - Telegram событие, для отправки сообщения
        :param state: FSMContext - Класс состояния
        :param role: UserRole - user role
        """
        if event.from_user:
            await state.set_state(StateMenu.choose_item)

            if role == UserRole.USER:
                await self._answer_message_by_event(
                    event, HELLO.format(event.from_user.first_name), reply_user_menu
                )
            elif role == UserRole.WORKER:
                await self._answer_message_by_event(
                    event, HELLO.format(event.from_user.first_name), reply_worker_menu
                )
            else:
                print("Значит роли нету")
            logger.debug(f"Показал меню пользователю {event.from_user.id}")
        else:
            logger.info("Не показал меню, так как не известна роль или нету from_user!")
