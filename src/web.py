from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.responses import RedirectResponse

from src.db.models import async_session, Links

app = FastAPI(title='Kerfus URL Redirector')

async def get_db():
    async with async_session() as session:
        yield session

@app.api_route('/{short_id}', methods=["GET", "HEAD"])
async def redirect_to_long_url(short_id: str, session: AsyncSession = Depends(get_db)):
    link = (await session.execute(select(Links).where(Links.short_id == short_id))).scalar_one_or_none()

    if not link:
        raise HTTPException(status_code=404, detail='У Керфуса нет такой ссылки :(')

    await session.execute(update(Links).where(Links.id == link.id).values(clicks_count=Links.clicks_count + 1))
    await session.commit()

    long_url = link.long_url

    if not long_url.startswith('https://'):
        long_url = f'https://{long_url}'

    return RedirectResponse(url=long_url)
