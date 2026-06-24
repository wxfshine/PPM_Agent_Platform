"""
迭代服务
迭代创建、周期管理、节点管理
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from calendar import monthrange
from loguru import logger

from app.persistence.db_connect import db_manager
from app.persistence.repositories.iteration_repo import IterationRepository
from app.persistence.repositories.process_node_repo import ProcessNodeRepository
from app.persistence.repositories.schedule_config_repo import IterationScheduleConfigRepository
from app.persistence.models.core_model import IterationStatus, ProcessNodeModel
from app.persistence.models.extension_model import ScheduleType


class IterationService:
    """
    迭代服务
    提供迭代相关的业务逻辑
    """
    
    def __init__(self):
        self.iteration_repo = IterationRepository()
        self.node_repo = ProcessNodeRepository()
        self.schedule_config_repo = IterationScheduleConfigRepository()
    
    async def create_iteration(
        self,
        iteration_id: str,
        project_id: str,
        iteration_name: str,
        owner: str,
        start_date: datetime,
        end_date: datetime,
        description: str = None,
        template_id: str = None,
        created_by: str = None
    ) -> Dict[str, Any]:
        """
        创建迭代
        
        Args:
            iteration_id: 迭代ID
            project_id: 项目ID
            iteration_name: 迭代名称
            owner: 负责人
            start_date: 开始日期
            end_date: 结束日期
            description: 描述
            template_id: 泳道图模板ID
            created_by: 创建人
            
        Returns:
            Dict: 创建的迭代及其节点实例
        """
        async with db_manager.get_session_factory()() as session:
            # 检查是否已存在
            existing = await self.iteration_repo.get_by_iteration_id(session, iteration_id)
            if existing:
                raise ValueError(f"Iteration {iteration_id} already exists")
            
            # 创建迭代
            iteration = await self.iteration_repo.create(
                session,
                iteration_id=iteration_id,
                project_id=project_id,
                iteration_name=iteration_name,
                iteration_desc=description,
                owner=owner,
                status=IterationStatus.NOT_STARTED,
                start_date=start_date,
                end_date=end_date,
                created_by=created_by
            )
            
            # 如果有模板，从模板生成节点实例
            instance_ids = []
            if template_id:
                from app.core_business.services.swimlane_service import swimlane_service
                try:
                    instance_ids = await swimlane_service.generate_instances_from_template(
                        template_id, 
                        iteration_id
                    )
                except Exception as e:
                    logger.warning(f"Failed to generate instances from template: {str(e)}")
            
            await session.commit()
            logger.info(f"Iteration created: {iteration_id}")
            
            return {
                "iteration": iteration,
                "instance_ids": instance_ids
            }
    
    async def create_natural_month_iteration(
        self,
        project_id: str,
        year: int,
        month: int,
        owner: str,
        template_id: str = None
    ) -> Dict[str, Any]:
        """
        创建自然月度迭代
        
        Args:
            project_id: 项目ID
            year: 年份
            month: 月份
            owner: 负责人
            template_id: 泳道图模板ID
            
        Returns:
            Dict: 创建的迭代
        """
        # 计算自然月日期范围
        start_date = datetime(year, month, 1)
        last_day = monthrange(year, month)[1]
        end_date = datetime(year, month, last_day, 23, 59, 59)
        
        iteration_id = f"{project_id}_{year}{month:02d}"
        iteration_name = f"{year}年{month}月迭代"
        
        return await self.create_iteration(
            iteration_id=iteration_id,
            project_id=project_id,
            iteration_name=iteration_name,
            owner=owner,
            start_date=start_date,
            end_date=end_date,
            template_id=template_id
        )
    
    async def start_iteration(self, iteration_id: str) -> bool:
        """开始迭代"""
        async with db_manager.get_session_factory()() as session:
            iteration = await self.iteration_repo.get_by_iteration_id(session, iteration_id)
            if not iteration:
                raise ValueError(f"Iteration {iteration_id} not found")
            
            if iteration.status != IterationStatus.NOT_STARTED:
                raise ValueError(f"Iteration {iteration_id} cannot be started (status: {iteration.status})")
            
            iteration.status = IterationStatus.IN_PROGRESS
            await session.commit()
            
            logger.info(f"Iteration started: {iteration_id}")
            return True
    
    async def complete_iteration(self, iteration_id: str) -> bool:
        """完成迭代"""
        async with db_manager.get_session_factory()() as session:
            iteration = await self.iteration_repo.get_by_iteration_id(session, iteration_id)
            if not iteration:
                raise ValueError(f"Iteration {iteration_id} not found")
            
            iteration.status = IterationStatus.COMPLETED
            iteration.end_date = datetime.now()
            
            # 完成所有节点
            nodes = await self.node_repo.get_by_iteration_id(session, iteration_id)
            from app.persistence.models.core_model import NodeStatus
            for node in nodes:
                if node.status not in [NodeStatus.COMPLETED, NodeStatus.ERROR]:
                    node.status = NodeStatus.BLOCKED
            
            await session.commit()
            logger.info(f"Iteration completed: {iteration_id}")
            return True
    
    async def get_iteration_progress(self, iteration_id: str) -> Dict[str, Any]:
        """获取迭代进度"""
        async with db_manager.get_session_factory()() as session:
            iteration = await self.iteration_repo.get_by_iteration_id(session, iteration_id)
            if not iteration:
                return None
            
            nodes = await self.node_repo.get_by_iteration_id(session, iteration_id)
            
            total = len(nodes)
            completed = sum(1 for n in nodes if n.status.value == "completed")
            in_progress = sum(1 for n in nodes if n.status.value == "in_progress")
            blocked = sum(1 for n in nodes if n.status.value == "blocked")
            not_started = sum(1 for n in nodes if n.status.value == "not_started")
            
            progress = round((completed / total) * 100, 2) if total > 0 else 0
            
            # 计算预计剩余时间
            now = datetime.now()
            remaining_days = (iteration.end_date - now).days if iteration.end_date > now else 0
            
            return {
                "iteration_id": iteration_id,
                "iteration_name": iteration.iteration_name,
                "status": iteration.status.value,
                "progress": progress,
                "total_nodes": total,
                "completed_nodes": completed,
                "in_progress_nodes": in_progress,
                "blocked_nodes": blocked,
                "not_started_nodes": not_started,
                "start_date": iteration.start_date.isoformat() if iteration.start_date else None,
                "end_date": iteration.end_date.isoformat() if iteration.end_date else None,
                "remaining_days": remaining_days
            }
    
    async def generate_next_iterations(
        self,
        project_id: str,
        count: int = 3,
        schedule_type: ScheduleType = ScheduleType.MONTHLY
    ) -> List[Dict[str, Any]]:
        """生成后续迭代"""
        async with db_manager.get_session_factory()() as session:
            config = await self.schedule_config_repo.get_by_project_id(session, project_id)
            
            if not config:
                raise ValueError(f"No schedule config found for project {project_id}")
            
            # 获取最后一个迭代
            iterations = await self.iteration_repo.get_by_project_id(session, project_id)
            last_iteration = iterations[0] if iterations else None
            
            created_iterations = []
            
            if schedule_type == ScheduleType.MONTHLY:
                # 从下个月开始生成
                if last_iteration:
                    last_end = last_iteration.end_date
                else:
                    last_end = datetime.now()
                
                current = last_end + timedelta(days=1)
                
                for i in range(count):
                    year = current.year
                    month = current.month
                    
                    result = await self.create_natural_month_iteration(
                        project_id=project_id,
                        year=year,
                        month=month,
                        owner=last_iteration.owner if last_iteration else "system"
                    )
                    
                    created_iterations.append(result["iteration"])
                    
                    # 下一个月
                    if month == 12:
                        current = datetime(year + 1, 1, 1)
                    else:
                        current = datetime(year, month + 1, 1)
            
            return created_iterations


# 全局服务实例
iteration_service = IterationService()
