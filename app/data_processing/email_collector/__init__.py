"""
邮箱数据采集模块

提供企业邮箱（IMAP）的连接、同步、解析功能
"""
from app.data_processing.email_collector.email_collector_service import EmailCollectorService
from app.data_processing.email_collector.sync_scheduler import EmailSyncScheduler

__all__ = [
    "EmailCollectorService",
    "EmailSyncScheduler"
]