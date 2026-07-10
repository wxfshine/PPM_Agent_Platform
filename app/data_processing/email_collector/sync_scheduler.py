"""
邮箱同步调度器

使用 APScheduler 实现定时自动同步邮箱功能
"""
from typing import Dict, Optional
from loguru import logger
from datetime import datetime
import asyncio

try:
    from apscheduler.schedulers.asyncio import AsyncIOScheduler
    from apscheduler.triggers.interval import IntervalTrigger
    APSCHEDULER_AVAILABLE = True
except ImportError:
    APSCHEDULER_AVAILABLE = False
    logger.warning("[EMAIL_SCHEDULER] APScheduler 未安装，定时同步功能不可用")

from app.persistence.models.extension_model import (
    ProjectEmailConfigModel,
    EmailSyncStatus
)
from app.persistence.db_connect import db_manager
from sqlalchemy import select


class EmailSyncScheduler:
    """
    邮箱同步调度器
    
    管理所有项目邮箱的定时同步任务
    """
    
    _instance: Optional['EmailSyncScheduler'] = None
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """初始化调度器"""
        if self._initialized:
            return
        
        self._initialized = True
        self.scheduler: Optional[AsyncIOScheduler] = None
        self.jobs: Dict[str, str] = {}  # config_id -> job_id
        
        if APSCHEDULER_AVAILABLE:
            self.scheduler = AsyncIOScheduler()
    
    async def start(self):
        """启动调度器"""
        if not self.scheduler:
            logger.warning("[EMAIL_SCHEDULER] 调度器不可用，跳过启动")
            return
        
        if self.scheduler.running:
            logger.warning("[EMAIL_SCHEDULER] 调度器已在运行")
            return
        
        # 加载所有需要自动同步的邮箱配置
        await self._load_auto_sync_configs()
        
        # 启动调度器
        self.scheduler.start()
        logger.info("[EMAIL_SCHEDULER] 调度器已启动")
    
    async def stop(self):
        """停止调度器"""
        if self.scheduler and self.scheduler.running:
            self.scheduler.shutdown(wait=False)
            logger.info("[EMAIL_SCHEDULER] 调度器已停止")
    
    async def _load_auto_sync_configs(self):
        """加载所有需要自动同步的邮箱配置"""
        async with db_manager.get_session_factory()() as session:
            result = await session.execute(
                select(ProjectEmailConfigModel).where(
                    ProjectEmailConfigModel.is_auto_sync == True,
                    ProjectEmailConfigModel.is_active == True,
                    ProjectEmailConfigModel.is_deleted == False
                )
            )
            configs = result.scalars().all()
            
            for config in configs:
                await self.add_sync_job(config)
            
            logger.info(f"[EMAIL_SCHEDULER] 已加载 {len(configs)} 个自动同步任务")
    
    async def add_sync_job(self, config: ProjectEmailConfigModel) -> bool:
        """
        添加同步任务
        
        Args:
            config: 邮箱配置模型
            
        Returns:
            bool: 是否添加成功
        """
        if not self.scheduler:
            logger.warning("[EMAIL_SCHEDULER] 调度器不可用，无法添加任务")
            return False
        
        config_id = config.config_id
        
        # 如果任务已存在，先移除
        if config_id in self.jobs:
            await self.remove_sync_job(config_id)
        
        # 创建定时任务
        try:
            job_id = f"email_sync_{config_id}"
            
            self.scheduler.add_job(
                self._sync_job_wrapper,
                trigger=IntervalTrigger(minutes=config.sync_interval_minutes),
                id=job_id,
                args=[config_id],
                name=f"同步邮箱: {config.email_address}",
                replace_existing=True
            )
            
            self.jobs[config_id] = job_id
            logger.info(
                f"[EMAIL_SCHEDULER] 添加同步任务: {config.email_address}, "
                f"间隔={config.sync_interval_minutes}分钟"
            )
            return True
            
        except Exception as e:
            logger.error(f"[EMAIL_SCHEDULER] 添加任务失败: {str(e)}")
            return False
    
    async def remove_sync_job(self, config_id: str) -> bool:
        """
        移除同步任务
        
        Args:
            config_id: 邮箱配置ID
            
        Returns:
            bool: 是否移除成功
        """
        if not self.scheduler:
            return False
        
        job_id = self.jobs.get(config_id)
        if job_id:
            try:
                self.scheduler.remove_job(job_id)
                del self.jobs[config_id]
                logger.info(f"[EMAIL_SCHEDULER] 移除同步任务: config_id={config_id}")
                return True
            except Exception as e:
                logger.error(f"[EMAIL_SCHEDULER] 移除任务失败: {str(e)}")
                return False
        
        return False
    
    async def _sync_job_wrapper(self, config_id: str):
        """
        同步任务包装器（实际执行同步）
        
        Args:
            config_id: 邮箱配置ID
        """
        from app.data_processing.email_collector.email_collector_service import EmailCollectorService
        
        async with db_manager.get_session_factory()() as session:
            try:
                # 获取配置
                result = await session.execute(
                    select(ProjectEmailConfigModel).where(
                        ProjectEmailConfigModel.config_id == config_id
                    )
                )
                config = result.scalar_one_or_none()
                
                if not config or not config.is_active or not config.is_auto_sync:
                    logger.warning(f"[EMAIL_SCHEDULER] 任务已禁用或删除: config_id={config_id}")
                    await self.remove_sync_job(config_id)
                    return
                
                # 更新状态为同步中
                config.last_sync_status = EmailSyncStatus.SYNCING
                await session.commit()
                
                # 执行同步
                collector = EmailCollectorService()
                sync_result = await collector.sync_emails(
                    config=config,
                    folder="INBOX",
                    limit=50,
                    session=session
                )
                
                # 更新同步状态
                config.last_sync_status = EmailSyncStatus.SUCCESS
                config.last_sync_time = datetime.now()
                config.last_sync_error = None
                await session.commit()
                
                logger.info(
                    f"[EMAIL_SCHEDULER] 自动同步完成: {config.email_address}, "
                    f"synced={sync_result.get('synced_count', 0)}"
                )
                
            except Exception as e:
                # 更新状态为失败
                config.last_sync_status = EmailSyncStatus.FAILED
                config.last_sync_time = datetime.now()
                config.last_sync_error = str(e)
                await session.commit()
                
                logger.error(f"[EMAIL_SCHEDULER] 自动同步失败: config_id={config_id}, error={str(e)}")
    
    def get_scheduler_status(self) -> Dict:
        """
        获取调度器状态
        
        Returns:
            Dict: 调度器状态信息
        """
        if not self.scheduler:
            return {
                "available": False,
                "running": False,
                "jobs_count": 0
            }
        
        return {
            "available": True,
            "running": self.scheduler.running,
            "jobs_count": len(self.jobs),
            "jobs": [
                {
                    "config_id": config_id,
                    "job_id": job_id
                }
                for config_id, job_id in self.jobs.items()
            ]
        }


# 全局调度器实例
email_sync_scheduler = EmailSyncScheduler()


async def start_email_sync_scheduler():
    """启动邮箱同步调度器"""
    await email_sync_scheduler.start()


async def stop_email_sync_scheduler():
    """停止邮箱同步调度器"""
    await email_sync_scheduler.stop()