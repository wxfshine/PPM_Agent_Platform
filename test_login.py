import asyncio
import sys
sys.path.insert(0, '.')

from app.persistence.db_connect import db_manager
from app.core_business.services.user_management_service import user_management_service

async def test_login():
    print("Testing login...")
    result = await user_management_service.authenticate('wangxf@example.com', 'wxf123')
    print(f"Login result: {result}")
    if result:
        print(f"User: {result['user'].user_id}, Role: {result['role']}")
        print(f"Token: {result['token'][:50]}...")
    else:
        print("Login failed!")

asyncio.run(test_login())
