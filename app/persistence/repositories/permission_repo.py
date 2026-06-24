"""
权限仓储
"""
from typing import List, Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.persistence.repositories.base_repository import BaseRepository
from app.persistence.models.permission_model import ProjectManagerModel, ProjectMemberModel


class ProjectManagerRepository(BaseRepository[ProjectManagerModel]):
    """
    项目经理关联仓储类
    """
    
    def __init__(self):
        super().__init__(ProjectManagerModel)
    
    async def get_by_project(
        self,
        session: AsyncSession,
        project_id: str
    ) -> List[ProjectManagerModel]:
        """获取项目的所有项目经理"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.is_primary.desc(), self.model.assigned_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get managers for project {project_id}: {str(e)}")
            raise
    
    async def count_by_project(
        self,
        session: AsyncSession,
        project_id: str
    ) -> int:
        """统计项目的项目经理数量"""
        try:
            result = await session.execute(
                select(func.count(self.model.id))
                .where(
                    self.model.project_id == project_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar()
        except Exception as e:
            logger.error(f"Failed to count managers for project {project_id}: {str(e)}")
            raise
    
    async def is_pm_of_project(
        self,
        session: AsyncSession,
        project_id: str,
        user_id: str
    ) -> bool:
        """检查用户是否为该项目经理"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.user_id == user_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none() is not None
        except Exception as e:
            logger.error(f"Failed to check PM status: {str(e)}")
            raise
    
    async def get_primary_pm(
        self,
        session: AsyncSession,
        project_id: str
    ) -> Optional[ProjectManagerModel]:
        """获取项目的主要项目经理"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.is_primary == True,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get primary PM for project {project_id}: {str(e)}")
            raise


class ProjectMemberRepository(BaseRepository[ProjectMemberModel]):
    """
    项目成员关联仓储类
    """
    
    def __init__(self):
        super().__init__(ProjectMemberModel)
    
    async def get_by_project(
        self,
        session: AsyncSession,
        project_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[ProjectMemberModel]:
        """获取项目的所有成员"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.joined_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get members for project {project_id}: {str(e)}")
            raise
    
    async def count_by_project(
        self,
        session: AsyncSession,
        project_id: str
    ) -> int:
        """统计项目的成员数量"""
        try:
            result = await session.execute(
                select(func.count(self.model.id))
                .where(
                    self.model.project_id == project_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar()
        except Exception as e:
            logger.error(f"Failed to count members for project {project_id}: {str(e)}")
            raise
    
    async def is_member_of_project(
        self,
        session: AsyncSession,
        project_id: str,
        user_id: str
    ) -> bool:
        """检查用户是否为项目成员"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.user_id == user_id,
                    self.model.is_active == True,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none() is not None
        except Exception as e:
            logger.error(f"Failed to check member status: {str(e)}")
            raise
    
    async def get_user_projects(
        self,
        session: AsyncSession,
        user_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[ProjectMemberModel]:
        """获取用户参与的所有项目"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.user_id == user_id,
                    self.model.is_active == True,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get user projects: {str(e)}")
            raise
