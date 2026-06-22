from datetime import datetime
from typing import Callable, Awaitable, Any, Dict

from aiogram import BaseMiddleware
from aiogram.types import Message

from src.config import MSK, UI

SECONDS = 60  # кол-во секунд, в течение которых можно переделать какое-то кол-во ссылок
MAX_URL = 10  # кол-во ссылок, которые можно переделать за указанное время


class ThrottlingMiddleware(BaseMiddleware):  # мидлварь от спама
    def __init__(self):
        self.storage = {}

    async def __call__(self,
                       handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
                       event: Message,
                       data: Dict[str, Any],
                       ) -> Any:

        user_id = event.from_user.id
        now = datetime.now(MSK)

        if user_id not in self.storage:
            self.storage[user_id] = []

        self.storage[user_id] = [
            req_time for req_time in self.storage[user_id] if (now - req_time).total_seconds() < SECONDS
        ]

        if len(self.storage[user_id]) >= MAX_URL:
            return await event.answer(f"{UI.EVIL} Притормози, Керфус устал! Попробуй снова через несколько секунд!")

        self.storage[user_id].append(now)

        return await handler(event, data)