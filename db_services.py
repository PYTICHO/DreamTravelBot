import os, logging, asyncpg
from dotenv import load_dotenv
from typing import Optional
from db import get_db
load_dotenv()


async def get_user(telegram_id) -> Optional[dict]:
    db = await get_db()
    
    async with db.acquire() as conn:
        result = await conn.fetchrow(
            "SELECT telegram_id, username FROM users WHERE telegram_id = $1;",
            telegram_id
        )
        if result:
            result = dict(result)
            return result   # {'telegram_id': int, 'username': str}
    #Если нет пользователя - возвращаем None
    return None

async def add_user(telegram_id, username):
    db = await get_db()

    async with db.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO users (telegram_id, username)
            VALUES ($1, $2)
            ON CONFLICT (telegram_id) DO NOTHING;
            """,
            telegram_id,
            username
        )