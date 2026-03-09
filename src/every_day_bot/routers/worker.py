import datetime
import logging

from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from every_day_bot.enums import UserRole, Month
from every_day_bot.filters import RoleFilter
from every_day_bot.keyboards import reply_calendar
from every_day_bot.middlewares import RoleMiddleware
from every_day_bot.services import (
    MenuService,
    CalendarService,
    DayService,
)
from every_day_bot.services.day import Days
from every_day_bot.states import StateMenu

from sqlalchemy.ext.asyncio import AsyncSession


logger = logging.getLogger(__name__)

router = Router()
router.message.outer_middleware(RoleMiddleware())
router.callback_query.outer_middleware(RoleMiddleware())
router.message.filter(RoleFilter(UserRole.WORKER))
router.callback_query.filter(RoleFilter(UserRole.WORKER))


@router.message(CommandStart())
async def start(
    message: Message, state: FSMContext, menu_service: MenuService, user_role: UserRole
) -> None:
    await menu_service.show_menu_by_role(message, state, user_role)


@router.callback_query(F.data == "my_shedule")
async def show_calendar(
    cb: CallbackQuery,
    state: FSMContext,
    calendar_service: CalendarService,
) -> None:
    await cb.answer()

    curr_month = Month(datetime.datetime.now().month)
    await state.update_data({"curr_month": curr_month})

    worker_calendar = await calendar_service.get_calendar(
        worker_id=cb.from_user.id, month=curr_month
    )
    state_data = await state.update_data(
        {"worker_calendar": {curr_month.value: worker_calendar}}
    )
    await cb.message.answer(
        "Calendar",
        reply_markup=reply_calendar(curr_month, state_data["worker_calendar"]),
    )
    await state.set_state(StateMenu.choose_days_calendar)


@router.callback_query(
    StateMenu.choose_days_calendar,
    F.data.startswith("select_day"),
    F.data.split("_")[-1].as_("selected_day"),
)
async def select_day(
    cb: CallbackQuery,
    state: FSMContext,
    selected_day: str,
) -> None:
    worker_calendar: dict[int, Days] | None = await state.get_value("worker_calendar")
    curr_month: Month | None = await state.get_value("curr_month")

    if curr_month is None or not worker_calendar:
        logger.error("Не получил из состояния либо calendar_days, либо curr_month")
        return

    selected_day_int = int(selected_day)
    if selected_day_int not in worker_calendar[curr_month.value].free_days:
        worker_calendar[curr_month.value].free_days.append(selected_day_int)
    else:
        worker_calendar[curr_month.value].free_days.remove(selected_day_int)

    state_data = await state.update_data({"worker_calendar": worker_calendar})
    await cb.message.edit_reply_markup(
        reply_markup=reply_calendar(curr_month, state_data["worker_calendar"])
    )


@router.callback_query(StateMenu.choose_days_calendar, F.data == "next_month")
async def calendar_next_month(
    cb: CallbackQuery, state: FSMContext, calendar_service: CalendarService
):
    try:
        if not cb.message:
            return

        worker_calendar: dict[int, Days] | None = await state.get_value(
            "worker_calendar"
        )
        curr_month: Month | None = await state.get_value("curr_month")

        if curr_month is None or not worker_calendar:
            logger.error("Не получил из состояния либо calendar_days, либо curr_month")
            return

        if curr_month.value < 12:
            new_curr_month = Month(curr_month.value + 1)

            calendar_days_month = worker_calendar.get(new_curr_month.value)
            if calendar_days_month is None:
                calendar = await calendar_service.get_calendar(
                    cb.from_user.id, month=new_curr_month
                )
                worker_calendar[new_curr_month.value] = calendar

            state_data = await state.update_data(
                {"curr_month": new_curr_month, "worker_calendar": worker_calendar}
            )
            await cb.message.edit_reply_markup(
                reply_markup=reply_calendar(
                    new_curr_month, state_data["worker_calendar"]
                )
            )
    finally:
        await cb.answer()


@router.callback_query(StateMenu.choose_days_calendar, F.data == "back_month")
async def back_month(
    cb: CallbackQuery, state: FSMContext, calendar_service: CalendarService
):
    worker_calendar: dict[int, Days] | None = await state.get_value("worker_calendar")
    curr_month: Month | None = await state.get_value("curr_month")

    if curr_month is None or not worker_calendar:
        logger.error("Не получил из состояния либо calendar_days, либо curr_month")
        return

    new_curr_month = Month(curr_month.value - 1)
    if new_curr_month.value < datetime.datetime.now().month:
        await cb.answer("Это не машина времени :)", show_alert=True)
        return

    if curr_month.value > 1:
        calendar_days_month = worker_calendar.get(new_curr_month.value)
        if calendar_days_month is None:
            calendar = await calendar_service.get_calendar(
                cb.from_user.id, month=new_curr_month
            )
            worker_calendar[new_curr_month.value] = calendar

        state_data = await state.update_data(
            {"curr_month": new_curr_month, "worker_calendar": worker_calendar}
        )
        await cb.message.edit_reply_markup(
            reply_markup=reply_calendar(new_curr_month, state_data["worker_calendar"])
        )


@router.callback_query(StateMenu.choose_days_calendar, F.data == "save_calendar")
async def save_calendar(
    cb: CallbackQuery,
    menu_service: MenuService,
    state: FSMContext,
    day_service: DayService,
    session: AsyncSession,
):
    await cb.answer()

    calendar = await state.get_value("worker_calendar")
    if not calendar:
        return

    await day_service.save_calendar(cb.from_user.id, calendar)
    await session.commit()

    await menu_service.show_menu_by_role(role=UserRole.WORKER, event=cb, state=state)
