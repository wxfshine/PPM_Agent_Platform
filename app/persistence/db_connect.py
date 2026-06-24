"""
数据库连接管理
提供数据库连接池、会话管理、异步支持
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.pool import NullPool, QueuePool
from sqlalchemy import event
from typing import AsyncGenerator
from loguru import logger
import asyncio

from app.config import settings


class DatabaseManager:
    """数据库管理器"""
    
    _instance = None
    _engine = None
    _session_factory = None
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化数据库管理器"""
        if not self._engine:
            self._setup_database()
    
    def _setup_database(self):
        """设置数据库连接"""
        try:
            # 生成异步数据库URL
            database_url = settings.database.database_url.replace("mysql+pymysql://", "mysql+aiomysql://")
            
            logger.info(f"Connecting to database: {database_url.split('@')[-1]}")
            
            # 创建异步引擎 (SQLAlchemy 2.0+ 使用 NullPool 或默认 pool)
            self._engine = create_async_engine(
                database_url,
                echo=settings.app.app_debug,
                poolclass=NullPool,  # 异步引擎使用 NullPool
                pool_pre_ping=True,
                pool_recycle=3600,
                connect_args={
                    "charset": "utf8mb4",
                    "connect_timeout": 10
                }
            )
            
            # 创建会话工厂
            self._session_factory = async_sessionmaker(
                bind=self._engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autocommit=False,
                autoflush=False
            )
            
            # 注册连接事件
            event.listen(self._engine.sync_engine, "connect", self._on_connect)
            event.listen(self._engine.sync_engine, "checkout", self._on_checkout)
            
            logger.info("Database connected successfully")
            
        except Exception as e:
            logger.error(f"Failed to connect to database: {str(e)}")
            raise
    
    def _on_connect(self, dbapi_connection, connection_record):
        """连接建立时的回调"""
        logger.debug("Database connection established")
    
    def _on_checkout(self, dbapi_connection, connection_record, connection_proxy):
        """连接检出时的回调"""
        logger.debug("Database connection checked out")
    
    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """
        获取数据库会话
        
        Yields:
            AsyncSession: 数据库会话
        """
        async with self._session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
    
    async def close(self):
        """关闭数据库连接"""
        if self._engine:
            await self._engine.dispose()
            logger.info("Database connection closed")
    
    def get_engine(self):
        """获取数据库引擎"""
        return self._engine
    
    def get_session_factory(self):
        """获取会话工厂"""
        return self._session_factory
    
    async def health_check(self) -> bool:
        """
        健康检查
        
        Returns:
            bool: 数据库是否健康
        """
        try:
            async with self._engine.connect() as conn:
                from sqlalchemy import text
                await conn.execute(text("SELECT 1"))
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {str(e)}")
            return False
    
    async def execute_raw_sql(self, sql: str, params: dict = None) -> list:
        """
        执行原始SQL
        
        Args:
            sql: SQL语句
            params: 参数
            
        Returns:
            list: 查询结果
        """
        try:
            from sqlalchemy import text
            async with self._engine.connect() as conn:
                result = await conn.execute(text(sql), params or {})
                return result.fetchall()
        except Exception as e:
            logger.error(f"Failed to execute raw SQL: {str(e)}")
            raise


# 全局数据库管理器实例
db_manager = DatabaseManager()


# 便捷函数
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """获取数据库会话的便捷函数"""
    async for session in db_manager.get_session():
        yield session


async def init_db():
    """初始化数据库"""
    try:
        # 导入所有模型以确保它们被注册
        from app.persistence.models import (
            Base,
            # 核心业务模型
            ProjectModel,
            MonthlyIterationModel,
            ProcessNodeModel,
            IterationScheduleConfigModel,
            # 扩展业务模型
            NodeStatusHistoryModel,
            TaskProgressModel,
            RiskRecordModel,
            ApprovalRecordModel,
            TFSSyncLogModel,
            SwimlaneNodeInstanceModel,
            TaskModel,
            # 用户权限模型
            UserModel,
            ProjectManagerModel,
            ProjectMemberModel,
            # 泳道图模型
            SwimlaneTemplateModel,
            ProjectSwimlaneModel,
            SwimlaneRoleModel,
            SwimlaneStageModel,
            SwimlaneBranchModel,
            SwimlaneNodeModel,
            SwimlaneEdgeModel,
            SwimlaneArtifactModel,
            # 文件和AI模型
            FileRecordModel,
            AgentSessionModel,
            AgentMessageModel,
            DynamicTaskModel,
            DynamicFuncModel,
        )
        
        # 创建所有表
        async with db_manager.get_engine().begin() as conn:
            await conn.run_sync(lambda connection: Base.metadata.create_all(connection))
        
        logger.info("Database tables created successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        raise


async def close_db():
    """关闭数据库连接"""
    await db_manager.close()