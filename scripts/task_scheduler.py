"""
定时任务调度器
支持采集任务、SLA监控、风险检查、迭代自动创建等定时任务
"""
from typing import Dict, List, Optional, Callable, Any
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, field
from loguru import logger
import asyncio
import threading
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.date import DateTrigger


class TaskType(str, Enum):
    """任务类型枚举"""
    COLLECTION = "collection"           # 数据采集
    SLA_MONITOR = "sla_monitor"         # SLA监控
    RISK_CHECK = "risk_check"          # 风险检查
    ITERATION_AUTO_CREATE = "iteration_auto_create"  # 迭代自动创建
    TFS_SYNC = "tfs_sync"              # TFS同步
    REPORT_GENERATION = "report_generation"  # 报告生成
    CLEANUP = "cleanup"                # 清理任务
    CUSTOM = "custom"                  # 自定义任务


class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"      # 待执行
    RUNNING = "running"     # 执行中
    COMPLETED = "completed" # 已完成
    FAILED = "failed"       # 失败
    CANCELLED = "cancelled" # 已取消


@dataclass
class ScheduledTask:
    """
    定时任务
    """
    task_id: str
    task_name: str
    task_type: TaskType
    
    # 执行配置
    trigger_type: str = "interval"  # interval, cron, date
    interval_seconds: int = 3600     # 间隔秒数
    cron_expr: str = None            # Cron表达式
    run_date: datetime = None        # 一次性执行时间
    
    # 任务函数
    func: Callable = None
    func_args: tuple = ()
    func_kwargs: Dict[str, Any] = field(default_factory=dict)
    
    # 配置
    enabled: bool = True
    max_retries: int = 3
    retry_delay: int = 60  # 重试延迟（秒）
    timeout: int = 3600    # 超时时间（秒）
    
    # 状态
    status: TaskStatus = TaskStatus.PENDING
    last_run_at: Optional[datetime] = None
    last_result: Any = None
    last_error: Optional[str] = None
    run_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    
    # 元数据
    description: str = ""
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)


class TaskScheduler:
    """
    定时任务调度器
    
    支持：
    - 间隔执行任务
    - Cron表达式定时任务
    - 一次性定时任务
    - 任务重试机制
    - 任务状态跟踪
    """
    
    def __init__(self):
        self.name = "TaskScheduler"
        self._scheduler = None
        self._tasks: Dict[str, ScheduledTask] = {}
        self._job_ids: Dict[str, str] = {}  # task_id -> job_id
        self._lock = threading.Lock()
        self._running = False
    
    def start(self) -> None:
        """启动调度器"""
        if self._running:
            logger.warning("Scheduler is already running")
            return
        
        self._scheduler = AsyncIOScheduler(
            timezone="Asia/Shanghai",
            job_defaults={
                'coalesce': False,
                'max_instances': 3,
                'misfire_grace_time': 300
            }
        )
        
        # 添加所有启用的任务
        for task in self._tasks.values():
            if task.enabled:
                self._add_job(task)
        
        self._scheduler.start()
        self._running = True
        logger.info("Task scheduler started")
    
    def stop(self) -> None:
        """停止调度器"""
        if not self._running:
            return
        
        if self._scheduler:
            self._scheduler.shutdown(wait=False)
        
        self._running = False
        logger.info("Task scheduler stopped")
    
    def add_task(self, task: ScheduledTask) -> str:
        """
        添加定时任务
        
        Args:
            task: 定时任务
            
        Returns:
            str: 任务ID
        """
        with self._lock:
            self._tasks[task.task_id] = task
            
            # 如果调度器已启动，立即添加任务
            if self._running and task.enabled:
                self._add_job(task)
            
            logger.info(f"Task added: {task.task_id} - {task.task_name}")
            return task.task_id
    
    def remove_task(self, task_id: str) -> bool:
        """
        移除定时任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            bool: 是否成功移除
        """
        with self._lock:
            if task_id not in self._tasks:
                return False
            
            task = self._tasks[task_id]
            
            # 如果调度器已启动，移除任务
            if self._running:
                self._remove_job(task)
            
            del self._tasks[task_id]
            logger.info(f"Task removed: {task_id}")
            return True
    
    def enable_task(self, task_id: str) -> bool:
        """启用任务"""
        with self._lock:
            if task_id not in self._tasks:
                return False
            
            task = self._tasks[task_id]
            task.enabled = True
            
            if self._running:
                self._add_job(task)
            
            logger.info(f"Task enabled: {task_id}")
            return True
    
    def disable_task(self, task_id: str) -> bool:
        """禁用任务"""
        with self._lock:
            if task_id not in self._tasks:
                return False
            
            task = self._tasks[task_id]
            task.enabled = False
            
            if self._running:
                self._remove_job(task)
            
            logger.info(f"Task disabled: {task_id}")
            return True
    
    def get_task(self, task_id: str) -> Optional[ScheduledTask]:
        """获取任务"""
        return self._tasks.get(task_id)
    
    def list_tasks(
        self,
        task_type: TaskType = None,
        enabled_only: bool = False
    ) -> List[ScheduledTask]:
        """列出任务"""
        tasks = list(self._tasks.values())
        
        if task_type:
            tasks = [t for t in tasks if t.task_type == task_type]
        
        if enabled_only:
            tasks = [t for t in tasks if t.enabled]
        
        return tasks
    
    def run_task_now(self, task_id: str) -> bool:
        """
        立即执行任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            bool: 是否成功触发
        """
        if task_id not in self._tasks:
            return False
        
        task = self._tasks[task_id]
        
        if task.func:
            asyncio.create_task(self._execute_task(task))
            return True
        
        return False
    
    def _add_job(self, task: ScheduledTask) -> None:
        """添加任务到调度器"""
        job_id = f"{task.task_id}_{task.task_name}"
        
        # 根据触发类型创建触发器
        if task.trigger_type == "interval":
            trigger = IntervalTrigger(seconds=task.interval_seconds)
        elif task.trigger_type == "cron":
            parts = task.cron_expr.split()
            if len(parts) == 5:
                trigger = CronTrigger(
                    minute=parts[0],
                    hour=parts[1],
                    day=parts[2],
                    month=parts[3],
                    day_of_week=parts[4]
                )
            else:
                trigger = IntervalTrigger(seconds=task.interval_seconds)
        elif task.trigger_type == "date":
            trigger = DateTrigger(run_date=task.run_date)
        else:
            trigger = IntervalTrigger(seconds=task.interval_seconds)
        
        # 添加任务
        self._scheduler.add_job(
            func=self._execute_task,
            trigger=trigger,
            id=job_id,
            args=(task,),
            replace_existing=True,
            max_instances=3
        )
        
        self._job_ids[task.task_id] = job_id
    
    def _remove_job(self, task: ScheduledTask) -> None:
        """从调度器移除任务"""
        if task.task_id in self._job_ids:
            job_id = self._job_ids[task.task_id]
            try:
                self._scheduler.remove_job(job_id)
            except Exception:
                pass
            del self._job_ids[task.task_id]
    
    async def _execute_task(self, task: ScheduledTask) -> None:
        """执行任务"""
        task.status = TaskStatus.RUNNING
        task.last_run_at = datetime.now()
        start_time = datetime.now()
        
        logger.info(f"Executing task: {task.task_id} - {task.task_name}")
        
        try:
            if task.func:
                result = await asyncio.wait_for(
                    asyncio.to_thread(task.func, *task.func_args, **task.func_kwargs),
                    timeout=task.timeout
                )
                task.last_result = result
                task.status = TaskStatus.COMPLETED
                task.success_count += 1
                logger.info(f"Task completed: {task.task_id}, result: {result}")
            else:
                task.status = TaskStatus.COMPLETED
                logger.info(f"Task completed (no handler): {task.task_id}")
        
        except asyncio.TimeoutError:
            task.status = TaskStatus.FAILED
            task.last_error = f"Task timeout after {task.timeout} seconds"
            task.failure_count += 1
            logger.error(f"Task timeout: {task.task_id}")
        
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.last_error = str(e)
            task.failure_count += 1
            logger.exception(f"Task failed: {task.task_id}")
        
        finally:
            task.run_count += 1
        
        # 计算执行时间
        execution_time = (datetime.now() - start_time).total_seconds()
        logger.debug(f"Task execution time: {task.task_id} - {execution_time:.2f}s")
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        total = len(self._tasks)
        enabled = sum(1 for t in self._tasks.values() if t.enabled)
        total_runs = sum(t.run_count for t in self._tasks.values())
        total_success = sum(t.success_count for t in self._tasks.values())
        
        return {
            "total_tasks": total,
            "enabled_tasks": enabled,
            "disabled_tasks": total - enabled,
            "total_runs": total_runs,
            "total_success": total_success,
            "success_rate": round((total_success / total_runs) * 100, 2) if total_runs > 0 else 0,
            "running": self._running
        }


# 全局调度器实例
scheduler = TaskScheduler()


# ========== 预定义任务工厂 ==========

def create_collection_task(
    task_id: str,
    task_name: str,
    collector_name: str,
    interval_seconds: int = 3600
) -> ScheduledTask:
    """创建采集任务"""
    async def collection_func():
        from app.data_acquisition.system_collectors import (
            SharePointCollector,
            TFSCollector,
            OutlookCollector
        )
        from app.persistence.db_connect import db_manager
        
        collectors = {
            "sharepoint": SharePointCollector,
            "tfs": TFSCollector,
            "outlook": OutlookCollector
        }
        
        collector_class = collectors.get(collector_name.lower())
        if collector_class:
            collector = collector_class()
            await collector.collect()
    
    return ScheduledTask(
        task_id=task_id,
        task_name=task_name,
        task_type=TaskType.COLLECTION,
        trigger_type="interval",
        interval_seconds=interval_seconds,
        func=collection_func,
        description=f"定时采集 {collector_name} 数据"
    )


def create_sla_monitor_task(
    task_id: str = "sla_monitor",
    task_name: str = "SLA监控",
    interval_seconds: int = 1800
) -> ScheduledTask:
    """创建SLA监控任务"""
    async def sla_func():
        from app.data_acquisition.system_collectors.sla_monitoring_collector import SLAMonitoringCollector
        
        collector = SLAMonitoringCollector()
        await collector.collect()
    
    return ScheduledTask(
        task_id=task_id,
        task_name=task_name,
        task_type=TaskType.SLA_MONITOR,
        trigger_type="interval",
        interval_seconds=interval_seconds,
        func=sla_func,
        description="监控节点SLA状态"
    )


def create_risk_check_task(
    task_id: str = "risk_check",
    task_name: str = "风险检查",
    interval_seconds: int = 3600
) -> ScheduledTask:
    """创建风险检查任务"""
    async def risk_func():
        from app.persistence.db_connect import db_manager
        from app.persistence.repositories.process_node_repo import ProcessNodeRepository
        from app.persistence.models.core_model import NodeStatus, RiskLevel
        
        repo = ProcessNodeRepository()
        
        async with db_manager.get_session_factory()() as session:
            # 检查阻塞节点
            blocked_nodes = await repo.get_by_status(session, NodeStatus.BLOCKED)
            
            if blocked_nodes:
                logger.warning(f"Found {len(blocked_nodes)} blocked nodes")
                # TODO: 发送告警通知
        
        # TODO: 检查风险节点
    
    return ScheduledTask(
        task_id=task_id,
        task_name=task_name,
        task_type=TaskType.RISK_CHECK,
        trigger_type="interval",
        interval_seconds=interval_seconds,
        func=risk_func,
        description="检查并预警项目风险"
    )


def create_iteration_auto_create_task(
    task_id: str = "iteration_auto_create",
    task_name: str = "迭代自动创建",
    cron_expr: str = "0 0 1 * *"  # 每月1号凌晨执行
) -> ScheduledTask:
    """创建迭代自动创建任务"""
    async def iteration_func():
        from app.persistence.db_connect import db_manager
        from app.persistence.repositories import (
            ProjectRepository,
            IterationRepository,
            IterationScheduleConfigRepository
        )
        from app.persistence.models.extension_model import ScheduleType
        
        project_repo = ProjectRepository()
        iteration_repo = IterationRepository()
        schedule_repo = IterationScheduleConfigRepository()
        
        async with db_manager.get_session_factory()() as session:
            # 获取所有月度迭代配置的项目
            configs = await schedule_repo.get_all(session)
            
            for config in configs:
                if config.schedule_type != ScheduleType.MONTHLY:
                    continue
                
                # 获取最后一个迭代
                iterations = await iteration_repo.get_by_project_id(session, config.project_id)
                
                # 计算下个月
                now = datetime.now()
                if now.month == 12:
                    next_year = now.year + 1
                    next_month = 1
                else:
                    next_year = now.year
                    next_month = now.month + 1
                
                # 检查是否已存在
                iteration_id = f"{config.project_id}_{next_year}{next_month:02d}"
                exists = await iteration_repo.get_by_iteration_id(session, iteration_id)
                
                if not exists:
                    from calendar import monthrange
                    from app.core_business.services.iteration_service import iteration_service
                    
                    start_date = datetime(next_year, next_month, 1)
                    last_day = monthrange(next_year, next_month)[1]
                    end_date = datetime(next_year, next_month, last_day, 23, 59, 59)
                    
                    try:
                        await iteration_service.create_iteration(
                            iteration_id=iteration_id,
                            project_id=config.project_id,
                            iteration_name=f"{next_year}年{next_month}月迭代",
                            owner="system",
                            start_date=start_date,
                            end_date=end_date
                        )
                        logger.info(f"Auto created iteration: {iteration_id}")
                    except Exception as e:
                        logger.error(f"Failed to create iteration {iteration_id}: {str(e)}")
    
    return ScheduledTask(
        task_id=task_id,
        task_name=task_name,
        task_type=TaskType.ITERATION_AUTO_CREATE,
        trigger_type="cron",
        cron_expr=cron_expr,
        func=iteration_func,
        description="自动创建下月迭代"
    )


def create_tfs_sync_task(
    task_id: str = "tfs_sync",
    task_name: str = "TFS同步",
    interval_seconds: int = 900
) -> ScheduledTask:
    """创建TFS同步任务"""
    async def tfs_sync_func():
        from app.data_acquisition.system_collectors.tfs_sync_collector import TFSSyncCollector
        
        collector = TFSSyncCollector()
        await collector.sync_all()
    
    return ScheduledTask(
        task_id=task_id,
        task_name=task_name,
        task_type=TaskType.TFS_SYNC,
        trigger_type="interval",
        interval_seconds=interval_seconds,
        func=tfs_sync_func,
        description="同步TFS任务状态"
    )


# ========== 调度器管理函数 ==========

def initialize_default_tasks() -> None:
    """初始化默认任务"""
    # SLA监控
    scheduler.add_task(create_sla_monitor_task())
    
    # 风险检查
    scheduler.add_task(create_risk_check_task())
    
    # TFS同步
    scheduler.add_task(create_tfs_sync_task())
    
    # 迭代自动创建（每月1号）
    scheduler.add_task(create_iteration_auto_create_task())
    
    logger.info("Default tasks initialized")


def start_scheduler() -> None:
    """启动调度器"""
    initialize_default_tasks()
    scheduler.start()


def shutdown_scheduler() -> None:
    """关闭调度器"""
    scheduler.stop()


# ========== 主函数 ==========

if __name__ == "__main__":
    # 配置日志
    logger.add(
        "logs/scheduler_{time}.log",
        rotation="00:00",
        retention="7 days",
        level="INFO"
    )
    
    # 启动调度器
    start_scheduler()
    
    # 保持运行
    try:
        import time
        while True:
            time.sleep(60)
            stats = scheduler.get_statistics()
            logger.info(f"Scheduler stats: {stats}")
    except KeyboardInterrupt:
        logger.info("Shutting down scheduler...")
        shutdown_scheduler()
