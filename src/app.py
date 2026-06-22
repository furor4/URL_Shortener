import asyncio
import logging

from src.config import bot, dp
from src.db.models import create_tables, DatabaseMiddleware
from src.handlers import start, stats
from src.middlewares.throttling import ThrottlingMiddleware

logging.getLogger('aiogram').setLevel(logging.DEBUG)

PINK = "\033[38;5;219m"  # розовый текст для красоты
RESET = "\033[0m"

async def main():
    await create_tables()
    dp.message.middleware(ThrottlingMiddleware())
    dp.message.middleware(DatabaseMiddleware())
    dp.callback_query.middleware(DatabaseMiddleware())
    dp.include_routers(start.router, stats.router)

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        print(f'{PINK}Запущено!{RESET}')
        await dp.start_polling(bot)

    except Exception as e:
        logging.exception(f"Ошибка при запуске бота: {e}")


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, RuntimeError) as main_error:
        print('Бот выключен.')
