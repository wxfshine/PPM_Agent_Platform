"""
重新生成用户密码并更新数据库
用法: python scripts/regenerate_passwords.py
"""
import asyncio
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
env_path = project_root / '.env'
load_dotenv(env_path)

from loguru import logger

logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> - <level>{message}</level>",
    level="INFO"
)


async def regenerate_passwords():
    """重新生成所有用户的密码哈希并更新数据库"""
    from app.persistence.db_connect import db_manager
    from argon2 import PasswordHasher
    from sqlalchemy import text

    ph = PasswordHasher(
        time_cost=3,
        memory_cost=65536,
        parallelism=4,
        hash_len=32,
        salt_len=16
    )

    # 用户密码配置
    users_passwords = [
        ("wangxf@example.com", "wxf123"),
        ("wangxf_pm@example.com", "wxf_pm"),
        ("wangxf_member@example.com", "wxf_member"),
    ]

    print("=" * 60)
    print("重新生成用户密码哈希")
    print("=" * 60)

    async with db_manager.get_session_factory()() as session:
        for email, password in users_passwords:
            # 生成新的 Argon2id 哈希
            new_hash = ph.hash(password)

            # 更新数据库
            result = await session.execute(
                text("UPDATE user SET password_hash = :hash WHERE email = :email"),
                {"hash": new_hash, "email": email}
            )

            if result.rowcount > 0:
                print(f"✅ {email}: 密码已更新 (password={password})")
                print(f"   新哈希: {new_hash[:70]}...")
            else:
                print(f"⚠️  {email}: 用户不存在，未更新")

        await session.commit()

    # 验证更新后的密码
    print("\n" + "=" * 60)
    print("验证更新后的密码")
    print("=" * 60)

    async with db_manager.get_session_factory()() as session:
        for email, password in users_passwords:
            result = await session.execute(
                text("SELECT user_id, email, password_hash FROM user WHERE email = :email"),
                {"email": email}
            )
            row = result.fetchone()
            if row:
                try:
                    ph.verify(row[2], password)
                    print(f"✅ {email}: 验证成功")
                except Exception as e:
                    print(f"❌ {email}: 验证失败 - {e}")

    print("\n" + "=" * 60)
    print("密码重置完成！")
    print("=" * 60)
    print("测试账号:")
    print("  管理员:   wangxf@example.com / wxf123")
    print("  PM:      wangxf_pm@example.com / wxf_pm")
    print("  成员:    wangxf_member@example.com / wxf_member")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(regenerate_passwords())
