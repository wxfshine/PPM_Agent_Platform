from app.persistence.db_connect import db_manager
from argon2 import PasswordHasher
from sqlalchemy import text
import asyncio

async def update_password():
    ph = PasswordHasher()
    new_hash = ph.hash('wxf123')
    print(f'New hash: {new_hash}')

    async with db_manager.get_session_factory()() as session:
        await session.execute(
            text("UPDATE user SET password_hash=:h WHERE email='wangxf@example.com'"),
            {'h': new_hash}
        )
        await session.commit()
        print('Password updated successfully')

        # 验证
        result = await session.execute(text("SELECT password_hash FROM user WHERE email='wangxf@example.com'"))
        row = result.first()
        stored = row[0]
        ph2 = PasswordHasher()
        try:
            ph2.verify(stored, 'wxf123')
            print('Verification OK')
        except Exception as e:
            print(f'Verification FAILED: {e}')

asyncio.run(update_password())
