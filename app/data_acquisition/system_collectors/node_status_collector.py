"""
节点状态采集器
监控节点状态变化、进度更新
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from loguru import logger

from app.common.base_collector import BaseDataCollector, CollectorConfig, CollectorResult
from app.config import settings


class NodeStatusCollector(BaseDataCollector):
    """
    节点状态采集器
    定期采集节点状态、处理状态变化、记录状态历史
    """
    
    def __init__(self, config: CollectorConfig = None):
        if config is None:
            config = CollectorConfig(
                collector_name="node_status_collector",
                enabled=True,
                collect_interval=settings.collectors.node_status_interval,
                max_retries=3,
                timeout=30
            )
        super().__init__(config)
        self.project_id = settings.tfs.default_project_id
    
    async def collect(self) -> CollectorResult:
        """
        执行节点状态采集
        
        Returns:
            CollectorResult: 采集结果
        """
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.process_node_repo import ProcessNodeRepository
            
            async with db_manager.get_session_factory()() as session:
                repo = ProcessNodeRepository()
                
                # 获取进行中的迭代
                from app.persistence.repositories.iteration_repo import IterationRepository
                iteration_repo = IterationRepository()
                iteration = await iteration_repo.get_current_iteration(session, self.project_id)
                
                if not iteration:
                    return CollectorResult(
                        success=True,
                        data=[],
                        error_message="No active iteration found"
                    )
                
                # 获取所有节点
                nodes = await repo.get_by_iteration_id(session, iteration.iteration_id)
                
                node_data = []
                for node in nodes:
                    node_data.append({
                        "node_id": node.node_id,
                        "node_name": node.node_name,
                        "status": node.status.value if node.status else None,
                        "plan_start_time": node.plan_start_time.isoformat() if node.plan_start_time else None,
                        "plan_end_time": node.plan_end_time.isoformat() if node.plan_end_time else None,
                        "actual_start_time": node.actual_start_time.isoformat() if node.actual_start_time else None,
                        "actual_end_time": node.actual_end_time.isoformat() if node.actual_end_time else None,
                        "progress": self._calculate_progress(node)
                    })
                
                return CollectorResult(
                    success=True,
                    data=node_data
                )
                
        except Exception as e:
            logger.error(f"Node status collection failed: {str(e)}")
            return CollectorResult(
                success=False,
                data=[],
                error_message=str(e)
            )
    
    def _calculate_progress(self, node) -> float:
        """计算节点进度"""
        try:
            if node.progress:
                return node.progress.progress_percentage
            return 0.0
        except Exception:
            return 0.0
    
    async def get_config(self) -> CollectorConfig:
        """获取采集器配置"""
        return self.config
    
    async def check_overdue_nodes(self, iteration_id: str) -> List[Dict[str, Any]]:
        """检查超期节点"""
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.process_node_repo import ProcessNodeRepository
            
            async with db_manager.get_session_factory()() as session:
                repo = ProcessNodeRepository()
                overdue_nodes = await repo.get_overdue_nodes(session, iteration_id)
                
                return [
                    {
                        "node_id": node.node_id,
                        "node_name": node.node_name,
                        "status": node.status.value if node.status else None,
                        "plan_end_time": node.plan_end_time.isoformat() if node.plan_end_time else None,
                        "days_overdue": (datetime.now() - node.plan_end_time).days if node.plan_end_time else 0
                    }
                    for node in overdue_nodes
                ]
                
        except Exception as e:
            logger.error(f"Failed to check overdue nodes: {str(e)}")
            return []


# 全局采集器实例
node_status_collector = NodeStatusCollector()
