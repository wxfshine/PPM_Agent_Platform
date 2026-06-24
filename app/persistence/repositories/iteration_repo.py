"""
迭代仓储
"""
from typing import List, Optional
from datetime import datetime
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from loguru import logger

from app.persistence.repositories.base_repository import BaseRepository
from app.persistence.models.core_model import MonthlyIterationModel, IterationStatus


class IterationRepository(BaseRepository[MonthlyIterationModel]):
    """
    迭代仓储类
    """
    
    def __init__(self):
        super().__init__(MonthlyIterationModel)
    
    async def get_by_iteration_id(
        self,
        session: AsyncSession,
        iteration_id: str
    ) -> Optional[MonthlyIterationModel]:
        """根据迭代ID获取迭代"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.iteration_id == iteration_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get iteration by iteration_id {iteration_id}: {str(e)}")
            raise
    
    async def get_by_project_id(
        self,
        session: AsyncSession,
        project_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[MonthlyIterationModel]:
        """根据项目ID获取迭代列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.start_date.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get iterations by project_id {project_id}: {str(e)}")
            raise
    
    async def get_by_status(
        self,
        session: AsyncSession,
        status: IterationStatus,
        skip: int = 0,
        limit: int = 100
    ) -> List[MonthlyIterationModel]:
        """根据状态获取迭代列表"""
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
            logger.error(f"Failed to get iterations by status {status}: {str(e)}")
            raise
    
    async def get_current_iteration(
        self,
        session: AsyncSession,
        project_id: str
    ) -> Optional[MonthlyIterationModel]:
        """获取当前进行中的迭代"""
        try:
            now = datetime.now()
            result = await session.execute(
                select(self.model).where(
                    self.model.project_id == project_id,
                    self.model.status == IterationStatus.IN_PROGRESS,
                    self.model.start_date <= now,
                    self.model.end_date >= now,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get current iteration for project {project_id}: {str(e)}")
            raise
    
    async def get_upcoming_iterations(
        self,
        session: AsyncSession,
        project_id: str,
        skip: int = 0,
        limit: int = 10
    ) -> List[MonthlyIterationModel]:
        """获取即将开始的迭代"""
        try:
            now = datetime.now()
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.status == IterationStatus.NOT_STARTED,
                    self.model.start_date > now,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.start_date.asc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get upcoming iterations for project {project_id}: {str(e)}")
            raise
    
    async def get_with_details(
        self,
        session: AsyncSession,
        iteration_id: str
    ) -> Optional[MonthlyIterationModel]:
        """获取迭代详情（包含关联数据）"""
        try:
            result = await session.execute(
                select(self.model)
                .options(
                    selectinload(self.model.nodes),
                    selectinload(self.model.node_instances),
                    selectinload(self.model.tasks)
                )
                .where(
                    self.model.iteration_id == iteration_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get iteration with details {iteration_id}: {str(e)}")
            raise
