import math

from aiogram import Router
from aiogram.filters import Command
from aiogram.filters.callback_data import CallbackData
from aiogram.types import Message, InlineKeyboardMarkup, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import UI
from src.db.models import Links, Users

router = Router()

LINKS_PER_PAGE = 20  # кол-во ссылок на страницу


class StatsPagination(CallbackData, prefix='stats_page'):
    page: int


def get_stats_kb(page: int, total_pages: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    if page > 1:
        builder.button(text='◀️ Назад', callback_data=StatsPagination(page=page - 1))

    builder.button(text=f'{page}/{total_pages}', callback_data='ignore')

    if page < total_pages:
        builder.button(text='▶️ Вперёд', callback_data=StatsPagination(page=page + 1))

    builder.adjust(3 if (1 < page < total_pages) else 2)

    return builder.as_markup()


async def get_stats_text(current_page: int, session: AsyncSession, user: Users) -> str:
    start_offset = (current_page - 1) * LINKS_PER_PAGE

    links = (await session.scalars(select(Links)
                                   .where(Links.user_id == user.id)
                                   .order_by(Links.created_at.desc())
                                   .offset(start_offset)
                                   .limit(LINKS_PER_PAGE))).all()

    text = f'{UI.KERFUS} <b>Статистика ваших ссылок:</b>'

    for index, link in enumerate(links, start=start_offset + 1):
        url_text = link.long_url[:30] + '...' if len(link.long_url) > 30 else link.long_url
        text += (f'\n\n{index}. {url_text} | kerfus.ru/{link.short_id}'
                 f'\nКоличество кликов: {link.clicks_count}'
                 f'\nСоздана: {link.created_at.strftime("%d.%m.%Y в %H:%M")}')

    return text


@router.message(Command('stats'))
async def stats(message: Message, session: AsyncSession, user: Users):
    total_links = (await session.execute(select(func.count(Links.id)).where(Links.user_id == user.id))).scalar() or 0

    if total_links == 0:
        return await message.answer(f'{UI.EVIL} У вас ещё нет ссылок... Как насчёт того, чтобы сократить одну?')

    total_pages = math.ceil(total_links / LINKS_PER_PAGE)
    current_page = 1

    text = await get_stats_text(current_page, session, user)

    await message.answer(text, reply_markup=get_stats_kb(page=current_page, total_pages=total_pages),
                         disable_web_page_preview=True)


@router.callback_query(StatsPagination.filter())
async def state_pagination(cq: CallbackQuery, cdata: StatsPagination, session: AsyncSession, user: Users):
    current_page = cdata.page

    total_links = (await session.execute(select(func.count(Links.id)).where(Links.user_id == user.id))).scalar() or 0
    total_pages = math.ceil(total_links / LINKS_PER_PAGE)

    text = await get_stats_text(current_page, session, user)

    await cq.message.edit_text(text=text, reply_markup=get_stats_kb(page=current_page, total_pages=total_pages),
                               disable_web_page_preview=True)
    await cq.answer()