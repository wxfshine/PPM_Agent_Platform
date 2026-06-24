"""
SLA监控采集器
监控节点SLA达成情况、发送预警
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from loguru import logger

from app.common.base_collector import BaseDataCollector, CollectorConfig, CollectorResult
from app.config import settings


class SLAMonitoringCollector(BaseDataCollector):
    """
    SLA监控采集器
    定期检查节点SLA阈值、计算SLA达成率、发送预警
    """
    
    def __init__(self, config: CollectorConfig = None):
        if config is None:
            config = CollectorConfig(
                collector_name="sla_monitoring_collector",
                enabled=True,
                collect_interval=settings.collectors.sla_check_interval,
                max_retries=3,
                timeout=30
            )
        super().__init__(config)
        self.sla_thresholds = settings.sla.thresholds if hasattr(settings, 'sla') else {}
    
    async def collect(self) -> CollectorResult:
        """
        执行SLA监控采集
        
        Returns:
            CollectorResult: 采集结果
        """
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.iteration_repo import IterationRepository
            from app.persistence.repositories.process_node_repo import ProcessNodeRepository
            
            async with db_manager.get_session_factory()() as session:
                iteration_repo = IterationRepository()
                node_repo = ProcessNodeRepository()
                
                # 获取所有进行中的迭代
                iterations = await iteration_repo.get_by_status(
                    session, 
                    "in_progress"
                )
                
                sla_data = []
                
                for iteration in iterations:
                    nodes = await node_repo.get_by_iteration_id(
                        session, 
                        iteration.iteration_id
                    )
                    
                    for node in nodes:
                        sla_info = self._check_node_sla(node)
                        if sla_info:
                            sla_data.append(sla_info)
                
                return CollectorResult(
                    success=True,
                    data=sla_data
                )
                
        except Exception as e:
            logger.error(f"SLA monitoring collection failed: {str(e)}")
            return CollectorResult(
                success=False,
                data=[],
                error_message=str(e)
            )
    
    def _check_node_sla(self, node) -> Optional[Dict[str, Any]]:
        """检查节点SLA"""
        try:
            now = datetime.now()
            plan_end = node.plan_end_time
            
            if not plan_end:
                return None
            
            remaining_hours = (plan_end - now).total_seconds() / 3600
            
            # SLA预警状态
            sla_status = "normal"
            warning_level = None
            
            if node.status.value == "completed":
                sla_status = "completed"
            elif remaining_hours < 0:
                sla_status = "overdue"
                warning_level = "critical"
            elif remaining_hours < 24:  # 24小时内
                sla_status = "at_risk"
                warning_level = "high"
            elif remaining_hours < 48:  # 48小时内
                sla_status = "warning"
                warning_level = "medium"
            
            # 计算SLA达成率
            sla_percentage = self._calculate_sla_percentage(node, remaining_hours)
            
            return {
                "node_id": node.node_id,
                "iteration_id": node.iteration_id,
                "node_name": node.node_name,
                "sla_threshold_hours": node.sla_threshold,
                "remaining_hours": round(remaining_hours, 2),
                "sla_status": sla_status,
                "warning_level": warning_level,
                "sla_percentage": sla_percentage,
                "plan_end_time": plan_end.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to check node SLA: {str(e)}")
            return None
    
    def _calculate_sla_percentage(self, node, remaining_hours: float) -> float:
        """计算SLA达成率"""
        try:
            if node.status.value == "completed":
                # 已完成的节点，计算实际耗时与计划的比率
                if node.actual_end_time and node.plan_start_time:
                    actual_hours = (node.actual_end_time - node.actual_start_time).total_seconds() / 3600 if node.actual_start_time else 0
                    plan_hours = (node.plan_end_time - node.plan_start_time).total_seconds() / 3600
                    if plan_hours > 0:
                        return min(100.0, (plan_hours / actual_hours) * 100) if actual_hours > 0 else 100.0
                return 100.0
            else:
                # 未完成的节点，按剩余时间计算
                if node.sla_threshold:
                    return min(100.0, (remaining_hours / node.sla_threshold) * 100) if remaining_hours > 0 else 0.0
                return 50.0  # 默认50%
        except Exception:
            return 50.0
    
    async def get_config(self) -> CollectorConfig:
        """获取采集器配置"""
        return self.config
    
    async def get_at_risk_nodes(self) -> List[Dict[str, Any]]:
        """获取高风险节点"""
        try:
            result = await self.collect()
            if result.success:
                return [
                    node for node in result.data 
                    if node.get("warning_level") in ["high", "critical"]
                ]
            return []
        except Exception as e:
            logger.error(f"Failed to get at-risk nodes: {str(e)}")
            return []
    
    async def send_sla_alerts(self, nodes: List[Dict[str, Any]]) -> bool:
        """发送SLA预警"""
        try:
            if not nodes:
                return True
            
            critical_nodes = [n for n in nodes if n.get("warning_level") == "critical"]
            high_nodes = [n for n in nodes if n.get("warning_level") == "high"]
            
            if critical_nodes:
                logger.warning(
                    f"SLA CRITICAL ALERT: {len(critical_nodes)} nodes are overdue. "
                    f"Nodes: {[n['node_id'] for n in critical_nodes]}"
                )
                # TODO: 发送邮件/钉钉通知
            
            if high_nodes:
                logger.warning(
                    f"SLA HIGH ALERT: {len(high_nodes)} nodes at risk. "
                    f"Nodes: {[n['node_id'] for n in high_nodes]}"
                )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to send SLA alerts: {str(e)}")
            return False


# 全局采集器实例
sla_monitoring_collector = SLAMonitoringCollector()
