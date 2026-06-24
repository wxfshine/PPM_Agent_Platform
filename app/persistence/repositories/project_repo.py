"""
项目仓储
"""
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.persistence.repositories.base_repository import BaseRepository
from app.persistence.models.core_model import ProjectModel, ProjectStatus


class ProjectRepository(BaseRepository[ProjectModel]):
    """
    项目仓储类
    """
    
    def __init__(self):
        super().__init__(ProjectModel)
    
    async def get_by_project_id(
        self,
        session: AsyncSession,
        project_id: str
    ) -> Optional[ProjectModel]:
        """
        根据项目ID获取项目
        
        Args:
            session: 数据库会话
            project_id: 项目ID
            
        Returns:
            Optional[ProjectModel]: 项目模型
        """
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.project_id == project_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get project by project_id {project_id}: {str(e)}")
            raise
    
    async def get_by_owner(
        self,
        session: AsyncSession,
        owner: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[ProjectModel]:
        """
        根据负责人获取项目列表
        
        Args:
            session: 数据库会话
            owner: 负责人
            skip: 跳过记录数
            limit: 限制记录数
            
        Returns:
            List[ProjectModel]: 项目模型列表
        """
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.owner == owner,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get projects by owner {owner}: {str(e)}")
            raise
    
    async def get_by_status(
        self,
        session: AsyncSession,
        status: ProjectStatus,
        skip: int = 0,
        limit: int = 100
    ) -> List[ProjectModel]:
        """
        根据状态获取项目列表
        
        Args:
            session: 数据库会话
            status: 项目状态
            skip: 跳过记录数
            limit: 限制记录数
            
        Returns:
            List[ProjectModel]: 项目模型列表
        """
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.status == status,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get projects by status {status}: {str(e)}")
            raise
    
    async def search_projects(
        self,
        session: AsyncSession,
        keyword: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[ProjectModel]:
        """
        搜索项目
        
        Args:
            session: 数据库会话
            keyword: 搜索关键词
            skip: 跳过记录数
            limit: 限制记录数
            
        Returns:
            List[ProjectModel]: 项目模型列表
        """
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.is_deleted == False
                )
                .where(
                    (self.model.project_name.like(f"%{keyword}%")) |
                    (self.model.project_desc.like(f"%{keyword}%"))
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to search projects with keyword {keyword}: {str(e)}")
            raise

    async def get_all_with_pagination(
        self,
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> List[ProjectModel]:
        """
        分页获取所有项目
        
        Args:
            session: 数据库会话
            skip: 跳过记录数
            limit: 限制记录数
            
        Returns:
            List[ProjectModel]: 项目模型列表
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
            logger.error(f"Failed to get projects with pagination: {str(e)}")
            raise