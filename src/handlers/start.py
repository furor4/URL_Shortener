import random
import string
from datetime import datetime

from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import UI, MSK, BASE_URL
from src.db.models import Links, Users

router = Router()

URL_REGEX = r'(?:https?://)?(?:www\.)?[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+[^ \t\n\r"<>]*'


@router.message(CommandStart())
async def start(message: Message):
    await message.answer(f'{UI.KERFUS} <b>Привет! Я Kerfus URL Shortener!</b>\n'
                         f'Я здесь, чтобы превратить твои километровые ссылки в маленькие и удобные.\n\n'
                         f'{UI.URL} <i>Просто пришли мне ссылку, а я мгновенно её сокращу!</i>')


@router.message(F.text.regexp(URL_REGEX))
async def handle_link(message: Message, session: AsyncSession, user: Users):
    url = message.text.strip()

    if url.startswith(BASE_URL):
        return await message.reply(f"{UI.EVIL} <b>Это же моя собственная короткая ссылка!</b>"
                                   f"\nЗачем сокращать то, что уже сокращено?")

    if not url.startswith('https://'):
        long_url = f'https://{url}'
    else:
        long_url = url

    chars = string.ascii_letters + string.digits

    while True:
        short_id = ''.join(random.choices(chars, k=5))

        short_id_db = (await session.execute(select(Links).where(Links.short_id == short_id))).scalar_one_or_none()

        if not short_id_db:
            break

    link = Links(
        long_url=long_url,
        short_id=short_id,
        created_at=datetime.now(MSK),
        user_id=user.id
    )

    session.add(link)
    await session.commit()

    full_short_url = f'{BASE_URL}/{short_id}'

    await message.reply(f'{UI.SUCCESS} <b>Ссылка успешно сокращена Керфусом!</b>\n'
                        f'{UI.URL} Твоя короткая ссылка: <code>{full_short_url}</code>\n\n'
                        f'<i>Можешь отправлять её друзьям, она сама будет перенаправлять куда надо!</i>')