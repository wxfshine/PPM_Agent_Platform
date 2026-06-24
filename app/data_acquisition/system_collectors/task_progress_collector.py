"""
任务进度采集器
跟踪任务完成进度、计算KPI
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from loguru import logger

from app.common.base_collector import BaseDataCollector, CollectorConfig, CollectorResult
from app.persistence.models.extension_model import ExtensionTaskStatus


class TaskProgressCollector(BaseDataCollector):
    """
    任务进度采集器
    定期采集任务进度、更新节点进度、计算KPI
    """
    
    def __init__(self, config: CollectorConfig = None):
        if config is None:
            config = CollectorConfig(
                collector_name="task_progress_collector",
                enabled=True,
                collect_interval=180,  # 3分钟
                max_retries=3,
                timeout=30
            )
        super().__init__(config)
    
    async def collect(self) -> CollectorResult:
        """
        执行任务进度采集
        
        Returns:
            CollectorResult: 采集结果
        """
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.iteration_repo import IterationRepository
            from app.persistence.repositories.task_repo import TaskRepository
            from app.persistence.repositories.node_instance_repo import NodeInstanceRepository
            from app.persistence.models.core_model import IterationStatus
            
            async with db_manager.get_session_factory()() as session:
                iteration_repo = IterationRepository()
                task_repo = TaskRepository()
                instance_repo = NodeInstanceRepository()
                
                # 获取进行中的迭代
                iterations = await iteration_repo.get_by_status(
                    session, 
                    IterationStatus.IN_PROGRESS
                )
                
                progress_data = []
                
                for iteration in iterations:
                    # 获取该迭代的所有节点实例
                    instances = await instance_repo.get_by_iteration_id(
                        session, 
                        iteration.iteration_id
                    )
                    
                    for instance in instances:
                        # 获取关联的任务
                        tasks = await task_repo.get_by_node_instance_id(
                            session, 
                            instance.instance_id
                        )
                        
                        # 统计任务状态
                        status_counts = self._count_task_statuses(tasks)
                        
                        # 更新实例进度
                        await self._update_instance_progress(
                            session, 
                            instance, 
                            status_counts,
                            len(tasks)
                        )
                        
                        progress_data.append({
                            "instance_id": instance.instance_id,
                            "iteration_id": iteration.iteration_id,
                            "total_tasks": len(tasks),
                            "status_counts": status_counts,
                            "progress_percentage": self._calculate_progress(status_counts, len(tasks))
                        })
                
                return CollectorResult(
                    success=True,
                    data=progress_data
                )
                
        except Exception as e:
            logger.error(f"Task progress collection failed: {str(e)}")
            return CollectorResult(
                success=False,
                data=[],
                error_message=str(e)
            )
    
    def _count_task_statuses(self, tasks: List) -> Dict[str, int]:
        """统计任务状态"""
        counts = {
            "pending": 0,
            "in_progress": 0,
            "completed": 0,
            "failed": 0,
            "cancelled": 0
        }
        
        for task in tasks:
            status = task.status.value if task.status else "pending"
            if status in counts:
                counts[status] += 1
        
        return counts
    
    def _calculate_progress(self, status_counts: Dict[str, int], total: int) -> float:
        """计算进度百分比"""
        if total == 0:
            return 0.0
        
        completed = status_counts.get("completed", 0)
        return round((completed / total) * 100, 2)
    
    async def _update_instance_progress(
        self, 
        session, 
        instance, 
        status_counts: Dict[str, int],
        total: int
    ) -> None:
        """更新实例进度"""
        try:
            instance.completed_count = status_counts.get("completed", 0)
            instance.total_count = total
            
            # 更新状态
            if total > 0 and instance.completed_count >= total:
                instance.status = ExtensionTaskStatus.COMPLETED
            elif status_counts.get("in_progress", 0) > 0:
                instance.status = ExtensionTaskStatus.IN_PROGRESS
            
            await session.flush()
            
        except Exception as e:
            logger.error(f"Failed to update instance progress: {str(e)}")
    
    async def get_config(self) -> CollectorConfig:
        """获取采集器配置"""
        return self.config
    
    async def get_iteration_kpi(self, iteration_id: str) -> Dict[str, Any]:
        """获取迭代KPI"""
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.task_repo import TaskRepository
            from app.persistence.repositories.node_instance_repo import NodeInstanceRepository
            
            async with db_manager.get_session_factory()() as session:
                task_repo = TaskRepository()
                instance_repo = NodeInstanceRepository()
                
                # 获取所有任务
                tasks = await task_repo.get_by_iteration_id(session, iteration_id)
                
                # 获取所有实例
                instances = await instance_repo.get_by_iteration_id(session, iteration_id)
                
                # 计算KPI
                total_tasks = len(tasks)
                completed_tasks = sum(1 for t in tasks if t.status == ExtensionTaskStatus.COMPLETED)
                total_instances = len(instances)
                completed_instances = sum(1 for i in instances if i.completed_count >= i.total_count and i.total_count > 0)
                
                # 计算速率
                started_tasks = sum(1 for t in tasks if t.start_time is not None)
                velocity = completed_tasks / max(1, started_tasks) * 100 if started_tasks > 0 else 0
                
                return {
                    "iteration_id": iteration_id,
                    "total_tasks": total_tasks,
                    "completed_tasks": completed_tasks,
                    "task_completion_rate": round((completed_tasks / total_tasks) * 100, 2) if total_tasks > 0 else 0,
                    "total_instances": total_instances,
                    "completed_instances": completed_instances,
                    "instance_completion_rate": round((completed_instances / total_instances) * 100, 2) if total_instances > 0 else 0,
                    "velocity": round(velocity, 2),
                    "remaining_tasks": total_tasks - completed_tasks
                }
                
        except Exception as e:
            logger.error(f"Failed to get iteration KPI: {str(e)}")
            return {}


# 全局采集器实例
task_progress_collector = TaskProgressCollector()
