"""
Repository仓储层基础类
提供通用的CRUD操作
"""
from typing import List, Optional, Type, TypeVar, Generic, Dict, Any
from sqlalchemy import select, update, delete, func
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.persistence.models.base_model import BaseModel

ModelType = TypeVar("ModelType", bound=BaseModel)


class BaseRepository(Generic[ModelType]):
    """
    基础仓储类
    提供通用的CRUD操作
    """
    
    def __init__(self, model: Type[ModelType]):
        """
        初始化仓储
        
        Args:
            model: 模型类
        """
        self.model = model
    
    async def create(
        self,
        session: AsyncSession,
        **kwargs
    ) -> ModelType:
        """
        创建记录
        
        Args:
            session: 数据库会话
            **kwargs: 模型字段
            
        Returns:
            ModelType: 创建的模型实例
        """
        try:
            db_obj = self.model(**kwargs)
            session.add(db_obj)
            await session.flush()
            await session.refresh(db_obj)
            
            logger.debug(f"Created {self.model.__name__}: {db_obj}")
            return db_obj
            
        except Exception as e:
            logger.error(f"Failed to create {self.model.__name__}: {str(e)}")
            raise
    
    async def get_by_id(
        self,
        session: AsyncSession,
        id: int
    ) -> Optional[ModelType]:
        """
        根据ID获取记录
        
        Args:
            session: 数据库会话
            id: 主键ID
            
        Returns:
            Optional[ModelType]: 模型实例
        """
        try:
            result = await session.execute(
                select(self.model).where(self.model.id == id, self.model.is_deleted == False)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get {self.model.__name__} by id {id}: {str(e)}")
            raise
    
    async def get_all(
        self,
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> List[ModelType]:
        """
        获取所有记录
        
        Args:
            session: 数据库会话
            skip: 跳过记录数
            limit: 限制记录数
            
        Returns:
            List[ModelType]: 模型实例列表
        """
        try:
            result = await session.execute(
                select(self.model)
                .where(self.model.is_deleted == False)
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get all {self.model.__name__}: {str(e)}")
            raise
    
    async def update(
        self,
        session: AsyncSession,
        db_obj: ModelType,
        **kwargs
    ) -> ModelType:
        """
        更新记录
        
        Args:
            session: 数据库会话
            db_obj: 数据库对象
            **kwargs: 更新的字段
            
        Returns:
            ModelType: 更新后的模型实例
        """
        try:
            for key, value in kwargs.items():
                if hasattr(db_obj, key):
                    setattr(db_obj, key, value)
            
            await session.flush()
            await session.refresh(db_obj)
            
            logger.debug(f"Updated {self.model.__name__}: {db_obj}")
            return db_obj
            
        except Exception as e:
            logger.error(f"Failed to update {self.model.__name__}: {str(e)}")
            raise
    
    async def delete(
        self,
        session: AsyncSession,
        db_obj: ModelType
    ) -> bool:
        """
        删除记录（软删除）
        
        Args:
            session: 数据库会话
            db_obj: 数据库对象
            
        Returns:
            bool: 是否删除成功
        """
        try:
            db_obj.is_deleted = True
            await session.flush()
            
            logger.debug(f"Deleted {self.model.__name__}: {db_obj}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to delete {self.model.__name__}: {str(e)}")
            raise
    
    async def count(
        self,
        session: AsyncSession,
        filters: Dict[str, Any] = None
    ) -> int:
        """
        统计记录数量
        
        Args:
            session: 数据库会话
            filters: 过滤条件
            
        Returns:
            int: 记录数量
        """
        try:
            query = select(func.count(self.model.id)).where(self.model.is_deleted == False)
            
            if filters:
                for key, value in filters.items():
                    if hasattr(self.model, key):
                        query = query.where(getattr(self.model, key) == value)
            
            result = await session.execute(query)
            return result.scalar()
            
        except Exception as e:
            logger.error(f"Failed to count {self.model.__name__}: {str(e)}")
            raise
    
    async def exists(
        self,
        session: AsyncSession,
        **filters
    ) -> bool:
        """
        检查记录是否存在
        
        Args:
            session: 数据库会话
            **filters: 过滤条件
            
        Returns:
            bool: 是否存在
        """
        try:
            query = select(self.model).where(self.model.is_deleted == False)
            
            for key, value in filters.items():
                if hasattr(self.model, key):
                    query = query.where(getattr(self.model, key) == value)
            
            result = await session.execute(query)
            return result.scalar_one_or_none() is not None
            
        except Exception as e:
            logger.error(f"Failed to check existence of {self.model.__name__}: {str(e)}")
            raise
    
    async def get_by_filters(
        self,
        session: AsyncSession,
        filters: Dict[str, Any],
        skip: int = 0,
        limit: int = 100
    ) -> List[ModelType]:
        """
        根据过滤条件获取记录
        
        Args:
            session: 数据库会话
            filters: 过滤条件
            skip: 跳过记录数
            limit: 限制记录数
            
        Returns:
            List[ModelType]: 模型实例列表
        """
        try:
            query = select(self.model).where(self.model.is_deleted == False)
            
            for key, value in filters.items():
                if hasattr(self.model, key):
                    query = query.where(getattr(self.model, key) == value)
            
            query = query.offset(skip).limit(limit).order_by(self.model.created_at.desc())
            
            result = await session.execute(query)
            return result.scalars().all()
            
        except Exception as e:
            logger.error(f"Failed to get {self.model.__name__} by filters: {str(e)}")
            raise
    
    async def get_one_by_filters(
        self,
        session: AsyncSession,
        **filters
    ) -> Optional[ModelType]:
        """
        根据过滤条件获取单条记录
        
        Args:
            session: 数据库会话
            **filters: 过滤条件
            
        Returns:
            Optional[ModelType]: 模型实例
        """
        try:
            query = select(self.model).where(self.model.is_deleted == False)
            
            for key, value in filters.items():
                if hasattr(self.model, key):
                    query = query.where(getattr(self.model, key) == value)
            
            result = await session.execute(query)
            return result.scalar_one_or_none()
            
        except Exception as e:
            logger.error(f"Failed to get one {self.model.__name__} by filters: {str(e)}")
            raise