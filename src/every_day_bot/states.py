from aiogram.fsm.state import State, StatesGroup


class StateRegistration(StatesGroup):
    choose_role_user = State()


class StateMenu(StatesGroup):
    choose_item = State()
    choose_days_calendar = State()


class StateWorker(StatesGroup):
    choose_free_day = State()
