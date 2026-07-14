from app.persistence.db_connect import db_manager
from sqlalchemy import text
import asyncio

async def check_user():
    async with db_manager.get_session_factory()() as session:
        result = await session.execute(text("SELECT user_id, email, password_hash FROM user WHERE email='wangxf@example.com'"))
        rows = result.all()
        for row in rows:
            print(f'user_id: {row[0]}, email: {row[1]}')
            print(f'password_hash prefix: {row[2][:80] if row[2] else None}')
            print(f'password_hash length: {len(row[2]) if row[2] else 0}')

asyncio.run(check_user())
