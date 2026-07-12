"""
扩展模型仓储 - 节点任务配置和任务实例
"""
from typing import List, Optional
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.persistence.repositories.base_repository import BaseRepository
from app.persistence.models.extension_model import (
    NodeTaskConfigModel,
    TaskInstanceModel,
    TaskImportance,
    CompletionSystem,
    TaskInstanceStatus
)


class NodeTaskConfigRepository(BaseRepository[NodeTaskConfigModel]):
    """
    节点任务配置仓储类
    """
    
    def __init__(self):
        super().__init__(NodeTaskConfigModel)
    
    async def get_by_config_id(
        self,
        session: AsyncSession,
        config_id: str
    ) -> Optional[NodeTaskConfigModel]:
        """根据配置ID获取任务配置"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.config_id == config_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get task config by config_id {config_id}: {str(e)}")
            raise
    
    async def get_by_project_id(
        self,
        session: AsyncSession,
        project_id: str
    ) -> List[NodeTaskConfigModel]:
        """根据项目ID获取所有任务配置"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get task configs by project_id {project_id}: {str(e)}")
            raise
    
    async def get_by_template_id(
        self,
        session: AsyncSession,
        template_id: str
    ) -> List[NodeTaskConfigModel]:
        """根据模板ID获取所有任务配置"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.template_id == template_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get task configs by template_id {template_id}: {str(e)}")
            raise
    
    async def get_by_node_id(
        self,
        session: AsyncSession,
        node_id: str
    ) -> List[NodeTaskConfigModel]:
        """根据节点ID获取所有任务配置"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.node_id == node_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get task configs by node_id {node_id}: {str(e)}")
            raise
    
    async def get_by_project_and_node(
        self,
        session: AsyncSession,
        project_id: str,
        node_id: str
    ) -> List[NodeTaskConfigModel]:
        """根据项目ID和节点ID获取任务配置"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.node_id == node_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get task configs by project and node: {str(e)}")
            raise
    
    async def get_required_tasks(
        self,
        session: AsyncSession,
        project_id: str
    ) -> List[NodeTaskConfigModel]:
        """获取项目的所有必须完成的任务配置"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.is_required == True,
                    self.model.is_deleted == False
                )
                .order_by(self.model.importance.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get required tasks for project {project_id}: {str(e)}")
            raise


class TaskInstanceRepository(BaseRepository[TaskInstanceModel]):
    """
    任务实例仓储类 - 数据采集层写入
    """
    
    def __init__(self):
        super().__init__(TaskInstanceModel)
    
    async def get_by_instance_id(
        self,
        session: AsyncSession,
        instance_id: str
    ) -> Optional[TaskInstanceModel]:
        """根据实例ID获取任务实例"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.instance_id == instance_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get task instance by instance_id {instance_id}: {str(e)}")
            raise
    
    async def get_by_project_id(
        self,
        session: AsyncSession,
        project_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[TaskInstanceModel]:
        """根据项目ID获取任务实例列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get task instances by project_id {project_id}: {str(e)}")
            raise
    
    async def get_by_iteration_id(
        self,
        session: AsyncSession,
        iteration_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[TaskInstanceModel]:
        """根据迭代ID获取任务实例列表"""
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
            logger.error(f"Failed to get task instances by iteration_id {iteration_id}: {str(e)}")
            raise
    
    async def get_by_config_id(
        self,
        session: AsyncSession,
        config_id: str
    ) -> List[TaskInstanceModel]:
        """根据配置ID获取任务实例列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.config_id == config_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get task instances by config_id {config_id}: {str(e)}")
            raise
    
    async def get_by_status(
        self,
        session: AsyncSession,
        project_id: str,
        status: TaskInstanceStatus
    ) -> List[TaskInstanceModel]:
        """根据状态获取任务实例"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.status == status,
                    self.model.is_deleted == False
                )
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get task instances by status {status}: {str(e)}")
            raise
    
    async def get_by_iteration_and_node(
        self,
        session: AsyncSession,
        iteration_id: str,
        node_id: str
    ) -> List[TaskInstanceModel]:
        """根据迭代ID和节点ID获取任务实例"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.iteration_id == iteration_id,
                    self.model.node_id == node_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get task instances by iteration {iteration_id} and node {node_id}: {str(e)}")
            raise
    
    async def get_by_iteration_and_template(
        self,
        session: AsyncSession,
        iteration_id: str,
        template_id: str
    ) -> List[TaskInstanceModel]:
        """根据迭代ID和模板ID获取所有任务实例"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.iteration_id == iteration_id,
                    self.model.template_id == template_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.node_id, self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get task instances by iteration {iteration_id} and template {template_id}: {str(e)}")
            raise
    
    async def get_pending_tasks(
        self,
        session: AsyncSession,
        project_id: str
    ) -> List[TaskInstanceModel]:
        """获取项目的待处理任务"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.status == TaskInstanceStatus.PENDING,
                    self.model.is_deleted == False
                )
                .order_by(self.model.planned_end_date.asc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get pending tasks for project {project_id}: {str(e)}")
            raise
    
    async def get_overdue_tasks(
        self,
        session: AsyncSession,
        project_id: str
    ) -> List[TaskInstanceModel]:
        """获取项目的逾期任务"""
        from datetime import datetime
        
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.project_id == project_id,
                    self.model.planned_end_date < datetime.now(),
                    self.model.status.in_([TaskInstanceStatus.PENDING, TaskInstanceStatus.IN_PROGRESS]),
                    self.model.is_deleted == False
                )
                .order_by(self.model.planned_end_date.asc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get overdue tasks for project {project_id}: {str(e)}")
            raise
