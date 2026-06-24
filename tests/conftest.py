"""
pytest配置文件
"""
import pytest
import asyncio
from typing import Generator


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """创建事件循环fixture"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_session():
    """模拟数据库会话"""
    class MockSession:
        def __init__(self):
            self.added = []
            self.flushed = False
            self.committed = False
        
        def add(self, obj):
            self.added.append(obj)
        
        async def flush(self):
            self.flushed = True
        
        async def commit(self):
            self.committed = True
        
        async def refresh(self, obj):
            pass
    
    return MockSession()
