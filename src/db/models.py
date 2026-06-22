from datetime import datetime

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from sqlalchemy import BigInteger, String, DateTime, func, ForeignKey, select
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker, AsyncAttrs
from sqlalchemy.orm import Mapped, DeclarativeBase, mapped_column, relationship

from src.config import DATABASE_URL, MSK

engine = create_async_engine(DATABASE_URL, echo=False)

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class Base(AsyncAttrs, DeclarativeBase):
    pass

class DatabaseMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: TelegramObject, data: dict):
        if isinstance(event, (Message, CallbackQuery)):
            user_obj = event.from_user
        else:
            return handler(event, data)

        if not user_obj:
            return await handler(event, data)

        async with async_session() as session:
            data["session"] = session

            user = (await session.execute(select(Users).where(Users.user_id == user_obj.id))).scalar_one_or_none()
            if not user:
                user = Users(
                    user_id=user_obj.id,
                    created_at=datetime.now(MSK)
                )
                session.add(user)
                await session.commit()

            data["user"] = user
            return await handler(event, data)


class Users(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    links: Mapped[list["Links"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class Links(Base):
    __tablename__ = "links"

    id: Mapped[int] = mapped_column(primary_key=True)
    long_url: Mapped[str] = mapped_column(String(2048))
    short_id: Mapped[str] = mapped_column(String(10), unique=True, index=True)
    clicks_count: Mapped[int] = mapped_column(server_default='0')
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    user: Mapped["Users"] = relationship(back_populates="links")


async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(lambda sync_conn: Base.metadata.create_all(sync_conn))
