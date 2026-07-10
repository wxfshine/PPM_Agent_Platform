"""
迭代实例仓储
"""
from typing import List, Optional
from datetime import datetime
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.persistence.repositories.base_repository import BaseRepository
from app.persistence.models.extension_model import IterationInstanceModel


class IterationInstanceRepository(BaseRepository[IterationInstanceModel]):
    """
    迭代实例仓储类
    """

    def __init__(self):
        super().__init__(IterationInstanceModel)

    async def get_by_instance_id(
        self,
        session: AsyncSession,
        instance_id: str
    ) -> Optional[IterationInstanceModel]:
        """根据实例ID获取迭代实例"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.instance_id == instance_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get iteration instance by id {instance_id}: {str(e)}")
            raise

    async def get_by_project_id(
        self,
        session: AsyncSession,
        project_id: str,
        schedule_type: str = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[IterationInstanceModel]:
        """根据项目ID获取迭代实例列表"""
        try:
            query = select(self.model).where(
                self.model.project_id == project_id,
                self.model.is_deleted == False
            )
            if schedule_type:
                query = query.where(self.model.schedule_type == schedule_type)

            result = await session.execute(
                query.offset(skip).limit(limit).order_by(self.model.start_date.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get iteration instances by project_id {project_id}: {str(e)}")
            raise

    async def get_by_template_id(
        self,
        session: AsyncSession,
        template_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[IterationInstanceModel]:
        """根据模板ID获取迭代实例列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.template_id == template_id,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.start_date.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get iteration instances by template_id {template_id}: {str(e)}")
            raise

    async def get_by_date_range(
        self,
        session: AsyncSession,
        project_id: str,
        template_id: str,
        start_date: datetime,
        end_date: datetime
    ) -> Optional[IterationInstanceModel]:
        """根据日期范围获取迭代实例（用于邮件关联）"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.project_id == project_id,
                    self.model.template_id == template_id,
                    self.model.start_date <= end_date,
                    self.model.end_date >= start_date,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get iteration instance by date range: {str(e)}")
            raise

    async def exists_by_period(
        self,
        session: AsyncSession,
        project_id: str,
        template_id: str,
        period_label: str
    ) -> bool:
        """检查指定周期是否已存在"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.project_id == project_id,
                    self.model.template_id == template_id,
                    self.model.period_label == period_label,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none() is not None
        except Exception as e:
            logger.error(f"Failed to check iteration instance existence: {str(e)}")
            raise
