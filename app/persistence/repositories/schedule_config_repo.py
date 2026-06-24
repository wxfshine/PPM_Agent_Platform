"""
迭代周期配置仓储
"""
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.persistence.repositories.base_repository import BaseRepository
from app.persistence.models.core_model import IterationScheduleConfigModel, ScheduleType


class IterationScheduleConfigRepository(BaseRepository[IterationScheduleConfigModel]):
    """
    迭代周期配置仓储类
    """
    
    def __init__(self):
        super().__init__(IterationScheduleConfigModel)
    
    async def get_by_project_id(
        self,
        session: AsyncSession,
        project_id: str
    ) -> Optional[IterationScheduleConfigModel]:
        """根据项目ID获取周期配置"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.project_id == project_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get schedule config for project {project_id}: {str(e)}")
            raise
    
    async def get_by_schedule_type(
        self,
        session: AsyncSession,
        schedule_type: ScheduleType,
        skip: int = 0,
        limit: int = 100
    ) -> List[IterationScheduleConfigModel]:
        """根据周期类型获取配置列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.schedule_type == schedule_type,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get configs by schedule type: {str(e)}")
            raise
    
    async def get_monthly_configs(
        self,
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> List[IterationScheduleConfigModel]:
        """获取自然月配置列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.schedule_type == ScheduleType.MONTHLY,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get monthly configs: {str(e)}")
            raise
