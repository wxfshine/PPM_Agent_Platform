"""
任务仓储
"""
from typing import List, Optional
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.persistence.repositories.base_repository import BaseRepository
from app.persistence.models.extension_model import TaskModel, ExtensionTaskStatus


class TaskRepository(BaseRepository[TaskModel]):
    """
    任务仓储类
    """
    
    def __init__(self):
        super().__init__(TaskModel)
    
    async def get_by_task_id(
        self,
        session: AsyncSession,
        task_id: str
    ) -> Optional[TaskModel]:
        """根据任务ID获取任务"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.task_id == task_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get task by task_id {task_id}: {str(e)}")
            raise
    
    async def get_by_node_instance_id(
        self,
        session: AsyncSession,
        node_instance_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[TaskModel]:
        """根据节点实例ID获取任务列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.node_instance_id == node_instance_id,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get tasks by node_instance_id: {str(e)}")
            raise
    
    async def get_by_iteration_id(
        self,
        session: AsyncSession,
        iteration_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[TaskModel]:
        """根据迭代ID获取任务列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.iteration_id == iteration_id,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get tasks by iteration_id: {str(e)}")
            raise
    
    async def get_by_status(
        self,
        session: AsyncSession,
        iteration_id: str,
        status: ExtensionTaskStatus,
        skip: int = 0,
        limit: int = 100
    ) -> List[TaskModel]:
        """根据状态获取任务列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.iteration_id == iteration_id,
                    self.model.status == status,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get tasks by status: {str(e)}")
            raise
    
    async def get_by_assignee(
        self,
        session: AsyncSession,
        assignee: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[TaskModel]:
        """根据执行人获取任务列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.assignee == assignee,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get tasks by assignee: {str(e)}")
            raise
    
    async def count_by_status(
        self,
        session: AsyncSession,
        node_instance_id: str
    ) -> dict:
        """统计各状态的任务数量"""
        try:
            result = await session.execute(
                select(
                    self.model.status,
                    select(self.model.id).where(
                        self.model.node_instance_id == node_instance_id,
                        self.model.is_deleted == False
                    ).count()
                )
                .where(
                    self.model.node_instance_id == node_instance_id,
                    self.model.is_deleted == False
                )
                .group_by(self.model.status)
            )
            counts = {row[0]: row[1] for row in result.all()}
            return counts
        except Exception as e:
            logger.error(f"Failed to count tasks by status: {str(e)}")
            raise
