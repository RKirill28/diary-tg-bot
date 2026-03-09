from enum import Enum, IntEnum


class UserRole(Enum):
    USER = "user"
    WORKER = "worker"
    UNREG = "unreg"


class Month(Enum):
    JANUARY = 1
    FEBRUARY = 2
    MARCH = 3
    APRIL = 4
    MAY = 5
    JUNE = 6
    JULY = 7
    AUGUST = 8
    SEPTEMBER = 9
    OCTOBER = 10
    NOVEMBER = 11
    DECEMBER = 12

    def __init__(self, number: int):
        self._russian_names = {
            1: "❄️ Январь",
            2: "❄️ Февраль",
            3: "🌸 Март",
            4: "🌷 Апрель",
            5: "🌷 Май",
            6: "☀️ Июнь",
            7: "☀️ Июль",
            8: "☀️ Август",
            9: "🍁 Сентябрь",
            10: "🍁 Октябрь",
            11: "❄️ Ноябрь",
            12: "🎄 Декабрь",
        }
        self.number = number

    @property
    def num(self):
        return self.number

    @property
    def rus(self):
        return self._russian_names[self.value]
