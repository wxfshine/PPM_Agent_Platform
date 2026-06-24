"""
流程节点仓储
"""
from typing import List, Optional
from datetime import datetime
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from loguru import logger

from app.persistence.repositories.base_repository import BaseRepository
from app.persistence.models.core_model import ProcessNodeModel, NodeStatus


class ProcessNodeRepository(BaseRepository[ProcessNodeModel]):
    """
    流程节点仓储类
    """
    
    def __init__(self):
        super().__init__(ProcessNodeModel)
    
    async def get_by_node_id(
        self,
        session: AsyncSession,
        node_id: str
    ) -> Optional[ProcessNodeModel]:
        """根据节点ID获取节点"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.node_id == node_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get process node by node_id {node_id}: {str(e)}")
            raise
    
    async def get_by_iteration_id(
        self,
        session: AsyncSession,
        iteration_id: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[ProcessNodeModel]:
        """根据迭代ID获取节点列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.iteration_id == iteration_id,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.sequence.asc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get nodes by iteration_id {iteration_id}: {str(e)}")
            raise
    
    async def get_by_status(
        self,
        session: AsyncSession,
        iteration_id: str,
        status: NodeStatus,
        skip: int = 0,
        limit: int = 100
    ) -> List[ProcessNodeModel]:
        """根据状态获取节点列表"""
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
                .order_by(self.model.sequence.asc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get nodes by status {status}: {str(e)}")
            raise
    
    async def get_overdue_nodes(
        self,
        session: AsyncSession,
        iteration_id: str,
        current_time: datetime = None
    ) -> List[ProcessNodeModel]:
        """获取超期节点"""
        try:
            if current_time is None:
                current_time = datetime.now()
                
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.iteration_id == iteration_id,
                    self.model.status != NodeStatus.COMPLETED,
                    self.model.plan_end_time < current_time,
                    self.model.is_deleted == False
                )
                .order_by(self.model.plan_end_time.asc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get overdue nodes: {str(e)}")
            raise
    
    async def get_with_relations(
        self,
        session: AsyncSession,
        node_id: str
    ) -> Optional[ProcessNodeModel]:
        """获取节点详情（包含关联数据）"""
        try:
            result = await session.execute(
                select(self.model)
                .options(
                    selectinload(self.model.status_history),
                    selectinload(self.model.progress),
                    selectinload(self.model.risks),
                    selectinload(self.model.approvals)
                )
                .where(
                    self.model.node_id == node_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get node with relations: {str(e)}")
            raise
    
    async def update_status(
        self,
        session: AsyncSession,
        node_id: str,
        new_status: NodeStatus,
        changed_by: str = None,
        change_reason: str = None
    ) -> bool:
        """更新节点状态"""
        try:
            # 先获取当前节点
            node = await self.get_by_node_id(session, node_id)
            if not node:
                return False
            
            old_status = node.status
            
            # 更新节点状态
            node.status = new_status
            await session.flush()
            
            # 记录状态历史
            from app.persistence.models.core_model import NodeStatusHistoryModel
            history = NodeStatusHistoryModel(
                node_id=node_id,
                old_status=old_status.value if old_status else None,
                new_status=new_status.value if new_status else None,
                changed_by=changed_by,
                change_reason=change_reason
            )
            session.add(history)
            await session.flush()
            
            return True
        except Exception as e:
            logger.error(f"Failed to update node status: {str(e)}")
            raise
