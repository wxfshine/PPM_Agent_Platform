"""
系统采集器模块
导出所有采集器
"""
from app.data_acquisition.system_collectors.node_status_collector import (
    NodeStatusCollector,
    node_status_collector
)

from app.data_acquisition.system_collectors.sla_monitoring_collector import (
    SLAMonitoringCollector,
    sla_monitoring_collector
)

from app.data_acquisition.system_collectors.swimlane_instance_collector import (
    SwimlaneInstanceCollector,
    swimlane_instance_collector
)

from app.data_acquisition.system_collectors.tfs_sync_collector import (
    TFSSyncCollector,
    tfs_sync_collector
)

from app.data_acquisition.system_collectors.task_progress_collector import (
    TaskProgressCollector,
    task_progress_collector
)

from app.data_acquisition.system_collectors.file_check_collector import (
    FileCheckCollector,
    file_check_collector
)

__all__ = [
    # 节点状态采集器
    "NodeStatusCollector",
    "node_status_collector",
    
    # SLA监控采集器
    "SLAMonitoringCollector",
    "sla_monitoring_collector",
    
    # 泳道图实例采集器
    "SwimlaneInstanceCollector",
    "swimlane_instance_collector",
    
    # TFS同步采集器
    "TFSSyncCollector",
    "tfs_sync_collector",
    
    # 任务进度采集器
    "TaskProgressCollector",
    "task_progress_collector",
    
    # 文件检查采集器
    "FileCheckCollector",
    "file_check_collector",
]


# 所有采集器实例映射
COLLECTORS = {
    "node_status": node_status_collector,
    "sla_monitoring": sla_monitoring_collector,
    "swimlane_instance": swimlane_instance_collector,
    "tfs_sync": tfs_sync_collector,
    "task_progress": task_progress_collector,
    "file_check": file_check_collector,
}


def get_collector(name: str):
    """获取指定采集器"""
    return COLLECTORS.get(name)


def get_all_collectors():
    """获取所有采集器"""
    return COLLECTORS


async def start_all_collectors():
    """启动所有采集器"""
    import asyncio
    from loguru import logger
    
    tasks = []
    for name, collector in COLLECTORS.items():
        if collector.config.enabled and collector.config.collect_interval:
            task = asyncio.create_task(collector.schedule())
            tasks.append(task)
            logger.info(f"Started collector: {name}")
    
    return tasks


async def stop_all_collectors():
    """停止所有采集器"""
    for name, collector in COLLECTORS.items():
        await collector.stop()
