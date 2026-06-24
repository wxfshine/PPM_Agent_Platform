"""
泳道图实例采集器
管理泳道图节点实例的生命周期
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from loguru import logger

from app.common.base_collector import BaseDataCollector, CollectorConfig, CollectorResult
from app.persistence.models.extension_model import NodeInstanceStatus


class SwimlaneInstanceCollector(BaseDataCollector):
    """
    泳道图实例采集器
    定期检查泳道图节点实例状态、自动更新状态、同步进度
    """
    
    def __init__(self, config: CollectorConfig = None):
        if config is None:
            config = CollectorConfig(
                collector_name="swimlane_instance_collector",
                enabled=True,
                collect_interval=300,  # 5分钟
                max_retries=3,
                timeout=30
            )
        super().__init__(config)
    
    async def collect(self) -> CollectorResult:
        """
        执行泳道图实例采集
        
        Returns:
            CollectorResult: 采集结果
        """
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.iteration_repo import IterationRepository
            from app.persistence.repositories.node_instance_repo import NodeInstanceRepository
            
            async with db_manager.get_session_factory()() as session:
                iteration_repo = IterationRepository()
                instance_repo = NodeInstanceRepository()
                
                # 获取所有进行中的迭代
                from app.persistence.models.core_model import IterationStatus
                iterations = await iteration_repo.get_by_status(
                    session, 
                    IterationStatus.IN_PROGRESS
                )
                
                instance_data = []
                
                for iteration in iterations:
                    # 获取该迭代的所有实例
                    instances = await instance_repo.get_by_iteration_id(
                        session, 
                        iteration.iteration_id
                    )
                    
                    for instance in instances:
                        # 自动更新状态
                        await self._update_instance_status(instance)
                        
                        instance_data.append({
                            "instance_id": instance.instance_id,
                            "iteration_id": instance.iteration_id,
                            "template_node_id": instance.template_node_id,
                            "status": instance.status.value if instance.status else None,
                            "completed_count": instance.completed_count,
                            "total_count": instance.total_count,
                            "progress": self._calculate_progress(instance),
                            "actual_start_time": instance.actual_start_time.isoformat() if instance.actual_start_time else None,
                            "actual_end_time": instance.actual_end_time.isoformat() if instance.actual_end_time else None,
                        })
                
                return CollectorResult(
                    success=True,
                    data=instance_data
                )
                
        except Exception as e:
            logger.error(f"Swimlane instance collection failed: {str(e)}")
            return CollectorResult(
                success=False,
                data=[],
                error_message=str(e)
            )
    
    async def _update_instance_status(self, instance) -> None:
        """自动更新实例状态"""
        try:
            now = datetime.now()
            
            # 如果是第一次开始，设置实际开始时间
            if instance.actual_start_time is None and instance.status == NodeInstanceStatus.ACTIVE:
                instance.actual_start_time = now
            
            # 如果任务完成率达到100%，自动标记为完成
            if instance.total_count > 0 and instance.completed_count >= instance.total_count:
                if instance.status not in [NodeInstanceStatus.COMPLETED, NodeInstanceStatus.BLOCKED]:
                    instance.status = NodeInstanceStatus.COMPLETED
                    instance.actual_end_time = now
            
            # 如果有阻塞的任务
            from app.persistence.repositories.task_repo import TaskRepository
            # TODO: 检查关联的任务是否有阻塞状态
            
        except Exception as e:
            logger.error(f"Failed to update instance status: {str(e)}")
    
    def _calculate_progress(self, instance) -> float:
        """计算实例进度"""
        try:
            if instance.total_count > 0:
                return round((instance.completed_count / instance.total_count) * 100, 2)
            return 0.0
        except Exception:
            return 0.0
    
    async def get_config(self) -> CollectorConfig:
        """获取采集器配置"""
        return self.config
    
    async def get_instance_summary(self, iteration_id: str) -> Dict[str, Any]:
        """获取实例汇总信息"""
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.node_instance_repo import NodeInstanceRepository
            
            async with db_manager.get_session_factory()() as session:
                repo = NodeInstanceRepository()
                instances = await repo.get_by_iteration_id(session, iteration_id)
                
                status_counts = {}
                total_progress = 0
                
                for instance in instances:
                    status = instance.status.value if instance.status else "unknown"
                    status_counts[status] = status_counts.get(status, 0) + 1
                    total_progress += self._calculate_progress(instance)
                
                return {
                    "iteration_id": iteration_id,
                    "total_instances": len(instances),
                    "status_counts": status_counts,
                    "average_progress": round(total_progress / len(instances), 2) if instances else 0,
                    "active_count": status_counts.get("active", 0),
                    "completed_count": status_counts.get("completed", 0),
                    "blocked_count": status_counts.get("blocked", 0),
                    "planned_count": status_counts.get("planned", 0),
                }
                
        except Exception as e:
            logger.error(f"Failed to get instance summary: {str(e)}")
            return {}


# 全局采集器实例
swimlane_instance_collector = SwimlaneInstanceCollector()
