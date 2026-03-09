class RepositoryError(Exception):
    """Ошибка при работе репозитория"""


class CantCreateUserByRole(Exception):
    """Ошибка при регитсрации юзера с ролью"""


class CantGetItemRepository(Exception):
    """Ошибка при получении данных из бд"""


class CantRegistration(Exception):
    """Не могу зарегестрировать юзера"""
