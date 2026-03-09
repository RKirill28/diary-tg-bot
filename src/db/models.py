from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from every_day_bot.enums import UserRole, Month

from datetime import datetime


class Base(DeclarativeBase):
    pass


class TelegramAccount(Base):
    __tablename__ = "tg_account"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str | None]
    first_name: Mapped[str | None] = mapped_column(String(20))
    last_name: Mapped[str | None] = mapped_column(String(20))

    user: Mapped["User"] = relationship(
        back_populates="tg_account", uselist=False, cascade="all, delete"
    )
    worker: Mapped["Worker"] = relationship(
        back_populates="tg_account", uselist=False, cascade="all, delete"
    )

    @property
    def get_current_role(self) -> UserRole:
        if self.user:
            return UserRole.USER
        elif self.worker:
            return UserRole.WORKER
        else:
            return UserRole.UNREG


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)

    tg_account_id: Mapped[int] = mapped_column(
        ForeignKey("tg_account.id", ondelete="CASCADE")
    )
    tg_account: Mapped["TelegramAccount"] = relationship(back_populates="user")


class Worker(Base):
    __tablename__ = "worker"

    id: Mapped[int] = mapped_column(primary_key=True)
    free_days: Mapped[list["Day"]] = relationship(back_populates="worker")

    tg_account_id: Mapped[int] = mapped_column(
        ForeignKey("tg_account.id", ondelete="CASCADE")
    )
    tg_account: Mapped["TelegramAccount"] = relationship(back_populates="worker")


# class Month(Base):
# 	__tablename__ = 'month'

# 	id: Mapped[int] = mapped_column(primary_key=True)
# 	number: Mapped[int]
# 	days: Mapped[list['Day']] = relationship(back_populates='month')

# 	worker_id: Mapped[int] = mapped_column(ForeignKey('worker.id'), nullable=True)
# 	worker: Mapped['Worker'] = relationship(back_populates='months')


class Day(Base):
    __tablename__ = "free_day"

    id: Mapped[int] = mapped_column(primary_key=True)
    month: Mapped[Month]
    number: Mapped[int]

    worker_id: Mapped[int] = mapped_column(ForeignKey("worker.id"), nullable=True)
    worker: Mapped["Worker"] = relationship(back_populates="free_days")
