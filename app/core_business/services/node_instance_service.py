"""
节点实例管理服务
节点实例操作、状态转换、任务管理
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from loguru import logger

from app.persistence.db_connect import db_manager
from app.persistence.repositories.node_instance_repo import NodeInstanceRepository
from app.persistence.repositories.task_repo import TaskRepository
from app.persistence.repositories.iteration_repo import IterationRepository
from app.persistence.models.extension_model import (
    SwimlaneNodeInstanceModel,
    TaskModel,
    NodeInstanceStatus,
    ExtensionTaskStatus
)
from app.persistence.models.core_model import IterationStatus


class NodeInstanceService:
    """
    节点实例服务
    提供节点实例相关的业务逻辑
    """
    
    def __init__(self):
        self.instance_repo = NodeInstanceRepository()
        self.task_repo = TaskRepository()
        self.iteration_repo = IterationRepository()
    
    async def get_instance(
        self,
        instance_id: str
    ) -> Optional[SwimlaneNodeInstanceModel]:
        """
        获取节点实例
        
        Args:
            instance_id: 实例ID
            
        Returns:
            Optional[SwimlaneNodeInstanceModel]: 节点实例
        """
        async with db_manager.get_session_factory()() as session:
            return await self.instance_repo.get_by_instance_id(session, instance_id)
    
    async def get_iteration_instances(
        self,
        iteration_id: str,
        status: NodeInstanceStatus = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[SwimlaneNodeInstanceModel]:
        """
        获取迭代的所有节点实例
        
        Args:
            iteration_id: 迭代ID
            status: 状态筛选
            skip: 跳过数量
            limit: 返回数量
            
        Returns:
            List[SwimlaneNodeInstanceModel]: 节点实例列表
        """
        async with db_manager.get_session_factory()() as session:
            if status:
                return await self.instance_repo.get_by_status(session, iteration_id, status, skip, limit)
            return await self.instance_repo.get_by_iteration_id(session, iteration_id, skip, limit)
    
    async def start_instance(
        self,
        instance_id: str,
        assignee: str = None
    ) -> SwimlaneNodeInstanceModel:
        """
        开始节点实例
        
        Args:
            instance_id: 实例ID
            assignee: 负责人
            
        Returns:
            SwimlaneNodeInstanceModel: 更新后的实例
        """
        async with db_manager.get_session_factory()() as session:
            instance = await self.instance_repo.get_by_instance_id(session, instance_id)
            if not instance:
                raise ValueError(f"Instance {instance_id} not found")
            
            if instance.status not in [NodeInstanceStatus.PLANNED, NodeInstanceStatus.BLOCKED]:
                raise ValueError(f"Cannot start instance in status {instance.status}")
            
            instance.status = NodeInstanceStatus.ACTIVE
            instance.actual_start_time = datetime.now()
            
            if assignee:
                instance.assignee = assignee
            
            await session.commit()
            logger.info(f"Instance started: {instance_id}")
            
            return instance
    
    async def complete_instance(
        self,
        instance_id: str
    ) -> SwimlaneNodeInstanceModel:
        """
        完成节点实例
        
        Args:
            instance_id: 实例ID
            
        Returns:
            SwimlaneNodeInstanceModel: 更新后的实例
        """
        async with db_manager.get_session_factory()() as session:
            instance = await self.instance_repo.get_by_instance_id(session, instance_id)
            if not instance:
                raise ValueError(f"Instance {instance_id} not found")
            
            if instance.status not in [NodeInstanceStatus.ACTIVE, NodeInstanceStatus.BLOCKED]:
                raise ValueError(f"Cannot complete instance in status {instance.status}")
            
            instance.status = NodeInstanceStatus.COMPLETED
            instance.actual_end_time = datetime.now()
            
            # 更新进度
            if instance.total_count > 0:
                instance.completed_count = instance.total_count
            
            await session.commit()
            logger.info(f"Instance completed: {instance_id}")
            
            return instance
    
    async def block_instance(
        self,
        instance_id: str,
        reason: str = None
    ) -> SwimlaneNodeInstanceModel:
        """
        阻塞节点实例
        
        Args:
            instance_id: 实例ID
            reason: 阻塞原因
            
        Returns:
            SwimlaneNodeInstanceModel: 更新后的实例
        """
        async with db_manager.get_session_factory()() as session:
            instance = await self.instance_repo.get_by_instance_id(session, instance_id)
            if not instance:
                raise ValueError(f"Instance {instance_id} not found")
            
            if instance.status != NodeInstanceStatus.ACTIVE:
                raise ValueError(f"Cannot block instance in status {instance.status}")
            
            instance.status = NodeInstanceStatus.BLOCKED
            
            await session.commit()
            logger.warning(f"Instance blocked: {instance_id}, reason: {reason}")
            
            return instance
    
    async def unblock_instance(
        self,
        instance_id: str
    ) -> SwimlaneNodeInstanceModel:
        """
        解除阻塞节点实例
        
        Args:
            instance_id: 实例ID
            
        Returns:
            SwimlaneNodeInstanceModel: 更新后的实例
        """
        async with db_manager.get_session_factory()() as session:
            instance = await self.instance_repo.get_by_instance_id(session, instance_id)
            if not instance:
                raise ValueError(f"Instance {instance_id} not found")
            
            if instance.status != NodeInstanceStatus.BLOCKED:
                raise ValueError(f"Cannot unblock instance in status {instance.status}")
            
            instance.status = NodeInstanceStatus.ACTIVE
            
            await session.commit()
            logger.info(f"Instance unblocked: {instance_id}")
            
            return instance
    
    async def update_instance_progress(
        self,
        instance_id: str,
        completed_count: int,
        total_count: int = None
    ) -> SwimlaneNodeInstanceModel:
        """
        更新节点实例进度
        
        Args:
            instance_id: 实例ID
            completed_count: 完成数量
            total_count: 总数量（可选）
            
        Returns:
            SwimlaneNodeInstanceModel: 更新后的实例
        """
        async with db_manager.get_session_factory()() as session:
            instance = await self.instance_repo.get_by_instance_id(session, instance_id)
            if not instance:
                raise ValueError(f"Instance {instance_id} not found")
            
            instance.completed_count = completed_count
            if total_count is not None:
                instance.total_count = total_count
            
            # 自动完成
            if instance.total_count > 0 and instance.completed_count >= instance.total_count:
                instance.status = NodeInstanceStatus.COMPLETED
                instance.actual_end_time = datetime.now()
            
            await session.commit()
            logger.info(f"Instance progress updated: {instance_id}, {completed_count}/{instance.total_count}")
            
            return instance
    
    async def assign_instance(
        self,
        instance_id: str,
        assignee: str
    ) -> SwimlaneNodeInstanceModel:
        """
        分配节点实例
        
        Args:
            instance_id: 实例ID
            assignee: 负责人
            
        Returns:
            SwimlaneNodeInstanceModel: 更新后的实例
        """
        async with db_manager.get_session_factory()() as session:
            instance = await self.instance_repo.get_by_instance_id(session, instance_id)
            if not instance:
                raise ValueError(f"Instance {instance_id} not found")
            
            instance.assignee = assignee
            
            # 如果是计划状态，自动开始
            if instance.status == NodeInstanceStatus.PLANNED:
                instance.status = NodeInstanceStatus.ACTIVE
                instance.actual_start_time = datetime.now()
            
            await session.commit()
            logger.info(f"Instance assigned: {instance_id} to {assignee}")
            
            return instance
    
    async def get_instance_with_tasks(
        self,
        instance_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        获取节点实例及其任务
        
        Args:
            instance_id: 实例ID
            
        Returns:
            Optional[Dict]: 实例和任务信息
        """
        async with db_manager.get_session_factory()() as session:
            instance = await self.instance_repo.get_by_instance_id(session, instance_id)
            if not instance:
                return None
            
            tasks = await self.task_repo.get_by_node_instance_id(session, instance_id)
            
            return {
                "instance": instance,
                "tasks": tasks,
                "progress": self._calculate_progress(instance, tasks)
            }
    
    def _calculate_progress(
        self,
        instance: SwimlaneNodeInstanceModel,
        tasks: List[TaskModel]
    ) -> Dict[str, Any]:
        """计算进度"""
        total = len(tasks)
        completed = sum(1 for t in tasks if t.status == ExtensionTaskStatus.COMPLETED)
        in_progress = sum(1 for t in tasks if t.status == ExtensionTaskStatus.IN_PROGRESS)
        pending = sum(1 for t in tasks if t.status == ExtensionTaskStatus.PENDING)
        
        return {
            "total_tasks": total,
            "completed_tasks": completed,
            "in_progress_tasks": in_progress,
            "pending_tasks": pending,
            "progress_percentage": round((completed / total) * 100, 2) if total > 0 else 0
        }
    
    # ========== 任务管理 ==========
    
    async def create_task(
        self,
        task_id: str,
        node_instance_id: str,
        task_name: str,
        task_type: str = None,
        assignee: str = None,
        description: str = None,
        iteration_id: str = None
    ) -> TaskModel:
        """
        创建任务
        
        Args:
            task_id: 任务ID
            node_instance_id: 节点实例ID
            task_name: 任务名称
            task_type: 任务类型
            assignee: 执行人
            description: 描述
            iteration_id: 迭代ID
            
        Returns:
            TaskModel: 创建的任务
        """
        async with db_manager.get_session_factory()() as session:
            # 检查节点实例
            instance = await self.instance_repo.get_by_instance_id(session, node_instance_id)
            if not instance:
                raise ValueError(f"Node instance {node_instance_id} not found")
            
            # 获取迭代ID
            if not iteration_id:
                iteration_id = instance.iteration_id
            
            # 检查任务ID是否已存在
            existing = await self.task_repo.get_by_task_id(session, task_id)
            if existing:
                raise ValueError(f"Task {task_id} already exists")
            
            task = await self.task_repo.create(
                session,
                task_id=task_id,
                node_instance_id=node_instance_id,
                iteration_id=iteration_id,
                task_name=task_name,
                task_type=task_type,
                status=ExtensionTaskStatus.PENDING,
                assignee=assignee,
                description=description
            )
            
            # 更新节点实例总数
            instance.total_count = instance.total_count + 1
            
            await session.commit()
            logger.info(f"Task created: {task_id}")
            
            return task
    
    async def get_task(self, task_id: str) -> Optional[TaskModel]:
        """
        获取任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            Optional[TaskModel]: 任务
        """
        async with db_manager.get_session_factory()() as session:
            return await self.task_repo.get_by_task_id(session, task_id)
    
    async def start_task(
        self,
        task_id: str,
        assignee: str = None
    ) -> TaskModel:
        """
        开始任务
        
        Args:
            task_id: 任务ID
            assignee: 执行人
            
        Returns:
            TaskModel: 更新后的任务
        """
        async with db_manager.get_session_factory()() as session:
            task = await self.task_repo.get_by_task_id(session, task_id)
            if not task:
                raise ValueError(f"Task {task_id} not found")
            
            if task.status not in [ExtensionTaskStatus.PENDING, ExtensionTaskStatus.IN_PROGRESS]:
                raise ValueError(f"Cannot start task in status {task.status}")
            
            task.status = ExtensionTaskStatus.IN_PROGRESS
            task.start_time = datetime.now()
            
            if assignee:
                task.assignee = assignee
            
            # 更新节点实例
            instance = await self.instance_repo.get_by_instance_id(session, task.node_instance_id)
            if instance and instance.status == NodeInstanceStatus.PLANNED:
                instance.status = NodeInstanceStatus.ACTIVE
                instance.actual_start_time = datetime.now()
            
            await session.commit()
            logger.info(f"Task started: {task_id}")
            
            return task
    
    async def complete_task(self, task_id: str) -> TaskModel:
        """
        完成任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            TaskModel: 更新后的任务
        """
        async with db_manager.get_session_factory()() as session:
            task = await self.task_repo.get_by_task_id(session, task_id)
            if not task:
                raise ValueError(f"Task {task_id} not found")
            
            if task.status != ExtensionTaskStatus.IN_PROGRESS:
                raise ValueError(f"Cannot complete task in status {task.status}")
            
            task.status = ExtensionTaskStatus.COMPLETED
            task.end_time = datetime.now()
            
            # 更新节点实例进度
            instance = await self.instance_repo.get_by_instance_id(session, task.node_instance_id)
            if instance:
                instance.completed_count = instance.completed_count + 1
                
                # 检查是否需要自动完成节点实例
                if instance.total_count > 0 and instance.completed_count >= instance.total_count:
                    instance.status = NodeInstanceStatus.COMPLETED
                    instance.actual_end_time = datetime.now()
            
            await session.commit()
            logger.info(f"Task completed: {task_id}")
            
            return task
    
    async def fail_task(
        self,
        task_id: str,
        reason: str = None
    ) -> TaskModel:
        """
        标记任务失败
        
        Args:
            task_id: 任务ID
            reason: 失败原因
            
        Returns:
            TaskModel: 更新后的任务
        """
        async with db_manager.get_session_factory()() as session:
            task = await self.task_repo.get_by_task_id(session, task_id)
            if not task:
                raise ValueError(f"Task {task_id} not found")
            
            task.status = ExtensionTaskStatus.FAILED
            task.end_time = datetime.now()
            
            # 更新节点实例
            instance = await self.instance_repo.get_by_instance_id(session, task.node_instance_id)
            if instance:
                instance.status = NodeInstanceStatus.ERROR
            
            await session.commit()
            logger.error(f"Task failed: {task_id}, reason: {reason}")
            
            return task
    
    async def cancel_task(self, task_id: str) -> TaskModel:
        """
        取消任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            TaskModel: 更新后的任务
        """
        async with db_manager.get_session_factory()() as session:
            task = await self.task_repo.get_by_task_id(session, task_id)
            if not task:
                raise ValueError(f"Task {task_id} not found")
            
            task.status = ExtensionTaskStatus.CANCELLED
            task.end_time = datetime.now()
            
            # 更新节点实例
            instance = await self.instance_repo.get_by_instance_id(session, task.node_instance_id)
            if instance:
                instance.total_count = instance.total_count - 1
            
            await session.commit()
            logger.info(f"Task cancelled: {task_id}")
            
            return task
    
    async def assign_task(
        self,
        task_id: str,
        assignee: str
    ) -> TaskModel:
        """
        分配任务
        
        Args:
            task_id: 任务ID
            assignee: 执行人
            
        Returns:
            TaskModel: 更新后的任务
        """
        async with db_manager.get_session_factory()() as session:
            task = await self.task_repo.get_by_task_id(session, task_id)
            if not task:
                raise ValueError(f"Task {task_id} not found")
            
            task.assignee = assignee
            
            # 如果是待处理状态，自动开始
            if task.status == ExtensionTaskStatus.PENDING:
                task.status = ExtensionTaskStatus.IN_PROGRESS
                task.start_time = datetime.now()
            
            await session.commit()
            logger.info(f"Task assigned: {task_id} to {assignee}")
            
            return task
    
    async def update_task(
        self,
        task_id: str,
        task_name: str = None,
        task_type: str = None,
        description: str = None,
        tfs_task_id: str = None,
        tfs_status: str = None
    ) -> TaskModel:
        """
        更新任务
        
        Args:
            task_id: 任务ID
            task_name: 任务名称
            task_type: 任务类型
            description: 描述
            tfs_task_id: TFS任务ID
            tfs_status: TFS状态
            
        Returns:
            TaskModel: 更新后的任务
        """
        async with db_manager.get_session_factory()() as session:
            task = await self.task_repo.get_by_task_id(session, task_id)
            if not task:
                raise ValueError(f"Task {task_id} not found")
            
            if task_name is not None:
                task.task_name = task_name
            if task_type is not None:
                task.task_type = task_type
            if description is not None:
                task.description = description
            if tfs_task_id is not None:
                task.tfs_task_id = tfs_task_id
            if tfs_status is not None:
                task.tfs_status = tfs_status
            
            await session.commit()
            logger.info(f"Task updated: {task_id}")
            
            return task
    
    async def get_tasks_by_iteration(
        self,
        iteration_id: str,
        status: ExtensionTaskStatus = None,
        assignee: str = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[TaskModel]:
        """
        获取迭代的任务列表
        
        Args:
            iteration_id: 迭代ID
            status: 状态筛选
            assignee: 执行人筛选
            skip: 跳过数量
            limit: 返回数量
            
        Returns:
            List[TaskModel]: 任务列表
        """
        async with db_manager.get_session_factory()() as session:
            tasks = await self.task_repo.get_by_iteration_id(session, iteration_id, skip, limit)
            
            if status:
                tasks = [t for t in tasks if t.status == status]
            if assignee:
                tasks = [t for t in tasks if t.assignee == assignee]
            
            return tasks
    
    async def get_my_tasks(
        self,
        user_id: str,
        iteration_id: str = None,
        status: ExtensionTaskStatus = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[TaskModel]:
        """
        获取我的任务
        
        Args:
            user_id: 用户ID
            iteration_id: 迭代ID筛选
            status: 状态筛选
            skip: 跳过数量
            limit: 返回数量
            
        Returns:
            List[TaskModel]: 任务列表
        """
        async with db_manager.get_session_factory()() as session:
            tasks = await self.task_repo.get_by_assignee(session, user_id, skip, limit)
            
            if iteration_id:
                tasks = [t for t in tasks if t.iteration_id == iteration_id]
            if status:
                tasks = [t for t in tasks if t.status == status]
            
            return tasks
    
    async def get_iteration_board(
        self,
        iteration_id: str
    ) -> Dict[str, Any]:
        """
        获取迭代看板数据
        
        Args:
            iteration_id: 迭代ID
            
        Returns:
            Dict: 看板数据
        """
        async with db_manager.get_session_factory()() as session:
            iteration = await self.iteration_repo.get_by_iteration_id(session, iteration_id)
            if not iteration:
                raise ValueError(f"Iteration {iteration_id} not found")
            
            # 获取所有节点实例
            instances = await self.instance_repo.get_by_iteration_id(session, iteration_id)
            
            # 按状态分组
            board_data = {
                "iteration": iteration,
                "columns": {
                    "planned": [],
                    "active": [],
                    "completed": [],
                    "blocked": [],
                    "error": []
                },
                "summary": {
                    "total": len(instances),
                    "planned": 0,
                    "active": 0,
                    "completed": 0,
                    "blocked": 0,
                    "error": 0
                }
            }
            
            for instance in instances:
                status_key = instance.status.value
                if status_key in board_data["columns"]:
                    board_data["columns"][status_key].append({
                        "instance_id": instance.instance_id,
                        "template_node_id": instance.template_node_id,
                        "assignee": instance.assignee,
                        "completed_count": instance.completed_count,
                        "total_count": instance.total_count,
                        "progress": round((instance.completed_count / instance.total_count) * 100, 2) if instance.total_count > 0 else 0,
                        "actual_start_time": instance.actual_start_time.isoformat() if instance.actual_start_time else None,
                        "actual_end_time": instance.actual_end_time.isoformat() if instance.actual_end_time else None
                    })
                    board_data["summary"][status_key] += 1
            
            return board_data


# 全局服务实例
node_instance_service = NodeInstanceService()
