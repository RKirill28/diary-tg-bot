from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from every_day_bot.enums import Month
from every_day_bot.services.calendar_service import Days


def reply_user_menu() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="📨 Сделать заявку", callback_data="make_request")],
        [InlineKeyboardButton(text="📩 Ответы на заявки", callback_data="answers")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def reply_worker_menu() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="🗓 Мое расписание", callback_data="my_shedule")],
        [InlineKeyboardButton(text="📥 Заявки", callback_data="requests")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def reply_reg_menu() -> InlineKeyboardMarkup:
    btns = [
        [
            InlineKeyboardButton(
                text="👨‍💻 Я работник", callback_data="register_as_worker"
            )
        ],
        [
            InlineKeyboardButton(
                text="👤 Я обычный пользователь", callback_data="register_as_user"
            )
        ],
    ]
    return InlineKeyboardMarkup(inline_keyboard=btns)


def _build_weeks_to_calendar(builder: InlineKeyboardBuilder) -> None:
    week_names = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
    for week in week_names:
        builder.add(InlineKeyboardButton(text=week, callback_data="ignore"))


def _build_calendar_on_month(
    builder: InlineKeyboardBuilder, month: Month, calendar: dict[int, Days]
) -> None:
    for day in calendar[month.value].calendar_days:
        if day == 0:
            builder.add(InlineKeyboardButton(text=" ", callback_data="ignore"))
        elif day in calendar[month.value].free_days:
            builder.add(
                InlineKeyboardButton(
                    text="◆" + str(day), callback_data=f"select_day_{day}"
                )
            )
        else:
            builder.add(
                InlineKeyboardButton(
                    text="◇" + str(day), callback_data=f"select_day_{day}"
                )
            )


def _build_calendar_controller(builder: InlineKeyboardBuilder, month: Month) -> None:
    builder.row(
        InlineKeyboardButton(text="⬅️", callback_data="back_month"),
        InlineKeyboardButton(text=f"{month.rus}", callback_data="ignore"),
        InlineKeyboardButton(text="➡️", callback_data="next_month"),
    )
    builder.row(
        InlineKeyboardButton(text="🆗 Сохранить", callback_data="save_calendar")
    )


def reply_calendar(month: Month, calendar: dict[int, Days]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    _build_weeks_to_calendar(builder)
    _build_calendar_on_month(builder, month, calendar)

    builder.adjust(7)
    _build_calendar_controller(builder, month)

    return builder.as_markup()
