"""
泳道图节点实例仓储
"""
from typing import List, Optional
from datetime import datetime
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from loguru import logger

from app.persistence.repositories.base_repository import BaseRepository
from app.persistence.models.extension_model import (
    SwimlaneNodeInstanceModel,
    NodeInstanceStatus
)


class NodeInstanceRepository(BaseRepository[SwimlaneNodeInstanceModel]):
    """
    泳道图节点实例仓储类
    """
    
    def __init__(self):
        super().__init__(SwimlaneNodeInstanceModel)
    
    async def get_by_instance_id(
        self,
        session: AsyncSession,
        instance_id: str
    ) -> Optional[SwimlaneNodeInstanceModel]:
        """根据实例ID获取节点实例"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.instance_id == instance_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get node instance by instance_id {instance_id}: {str(e)}")
            raise
    
    async def get_by_iteration_id(
        self,
        session: AsyncSession,
        iteration_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[SwimlaneNodeInstanceModel]:
        """根据迭代ID获取所有节点实例"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.iteration_id == iteration_id,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.instance_id)
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get node instances by iteration_id {iteration_id}: {str(e)}")
            raise
    
    async def get_by_status(
        self,
        session: AsyncSession,
        iteration_id: str,
        status: NodeInstanceStatus,
        skip: int = 0,
        limit: int = 100
    ) -> List[SwimlaneNodeInstanceModel]:
        """根据状态获取节点实例"""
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
                .order_by(self.model.instance_id)
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get node instances by status {status}: {str(e)}")
            raise
    
    async def get_by_template_node(
        self,
        session: AsyncSession,
        iteration_id: str,
        template_node_id: str
    ) -> Optional[SwimlaneNodeInstanceModel]:
        """根据模板节点ID获取实例"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.iteration_id == iteration_id,
                    self.model.template_node_id == template_node_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get node instance by template_node_id: {str(e)}")
            raise
    
    async def update_status(
        self,
        session: AsyncSession,
        instance_id: str,
        new_status: NodeInstanceStatus
    ) -> bool:
        """更新节点实例状态"""
        try:
            await session.execute(
                update(self.model)
                .where(
                    self.model.instance_id == instance_id,
                    self.model.is_deleted == False
                )
                .values(status=new_status)
            )
            await session.flush()
            return True
        except Exception as e:
            logger.error(f"Failed to update node instance status: {str(e)}")
            raise
    
    async def bulk_create_from_template(
        self,
        session: AsyncSession,
        iteration_id: str,
        template_nodes: List[dict]
    ) -> List[SwimlaneNodeInstanceModel]:
        """从模板批量创建节点实例"""
        try:
            instances = []
            for node_data in template_nodes:
                instance = self.model(
                    instance_id=node_data["instance_id"],
                    iteration_id=iteration_id,
                    template_node_id=node_data["template_node_id"],
                    swimlane_node_id=node_data["swimlane_node_id"],
                    status=NodeInstanceStatus.PLANNED
                )
                session.add(instance)
                instances.append(instance)
            
            await session.flush()
            return instances
        except Exception as e:
            logger.error(f"Failed to bulk create node instances: {str(e)}")
            raise
    
    async def get_active_instances(
        self,
        session: AsyncSession,
        iteration_id: str
    ) -> List[SwimlaneNodeInstanceModel]:
        """获取进行中的节点实例"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.iteration_id == iteration_id,
                    self.model.status == NodeInstanceStatus.ACTIVE,
                    self.model.is_deleted == False
                )
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get active node instances: {str(e)}")
            raise
    
    async def get_blocked_instances(
        self,
        session: AsyncSession,
        iteration_id: str
    ) -> List[SwimlaneNodeInstanceModel]:
        """获取阻塞的节点实例"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.iteration_id == iteration_id,
                    self.model.status == NodeInstanceStatus.BLOCKED,
                    self.model.is_deleted == False
                )
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get blocked node instances: {str(e)}")
            raise
