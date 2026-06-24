"""
文件检查采集器
监控文件操作、清理过期文件、审计文件访问
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
from loguru import logger

from app.common.base_collector import BaseDataCollector, CollectorConfig, CollectorResult
from app.config import settings


class FileCheckCollector(BaseDataCollector):
    """
    文件检查采集器
    定期检查文件状态、清理过期文件、监控存储使用
    """
    
    def __init__(self, config: CollectorConfig = None):
        if config is None:
            config = CollectorConfig(
                collector_name="file_check_collector",
                enabled=True,
                collect_interval=settings.file_upload.file_cleanup_interval if hasattr(settings, 'file_upload') else 3600,
                max_retries=3,
                timeout=60
            )
        super().__init__(config)
        self.file_config = getattr(settings, 'file_upload', None)
    
    async def collect(self) -> CollectorResult:
        """
        执行文件检查采集
        
        Returns:
            CollectorResult: 采集结果
        """
        try:
            # 检查文件存储使用情况
            storage_usage = await self._check_storage_usage()
            
            # 清理过期文件
            cleaned_files = await self._cleanup_expired_files()
            
            # 统计文件状态
            file_stats = await self._collect_file_stats()
            
            return CollectorResult(
                success=True,
                data=[{
                    "storage_usage": storage_usage,
                    "cleaned_files": cleaned_files,
                    "file_stats": file_stats,
                    "check_time": datetime.now().isoformat()
                }]
            )
            
        except Exception as e:
            logger.error(f"File check collection failed: {str(e)}")
            return CollectorResult(
                success=False,
                data=[],
                error_message=str(e)
            )
    
    async def _check_storage_usage(self) -> Dict[str, Any]:
        """检查存储使用情况"""
        try:
            from app.persistence.db_connect import db_manager
            from sqlalchemy import select, func
            from app.persistence.models.file_and_ai_model import FileRecordModel
            
            async with db_manager.get_session_factory()() as session:
                # 统计文件数量和大小
                result = await session.execute(
                    select(
                        func.count(FileRecordModel.id).label("total_files"),
                        func.sum(FileRecordModel.file_size).label("total_size")
                    ).where(FileRecordModel.is_deleted == False)
                )
                
                row = result.one()
                
                total_files = row.total_files or 0
                total_size = row.total_size or 0
                
                # 计算存储使用率
                max_storage = self.file_config.max_storage_size if self.file_config else 10 * 1024 * 1024 * 1024  # 默认10GB
                usage_rate = (total_size / max_storage) * 100 if max_storage > 0 else 0
                
                return {
                    "total_files": total_files,
                    "total_size_bytes": total_size,
                    "total_size_mb": round(total_size / (1024 * 1024), 2),
                    "max_storage_bytes": max_storage,
                    "usage_rate": round(usage_rate, 2),
                    "warning": usage_rate > 80  # 80%警告阈值
                }
                
        except Exception as e:
            logger.error(f"Failed to check storage usage: {str(e)}")
            return {}
    
    async def _cleanup_expired_files(self) -> Dict[str, Any]:
        """清理过期文件"""
        try:
            from app.persistence.db_connect import db_manager
            from sqlalchemy import select
            from app.persistence.models.file_and_ai_model import FileRecordModel
            
            if not self.file_config:
                return {"cleaned_count": 0, "message": "File config not found"}
            
            max_age_days = self.file_config.max_file_age_days if hasattr(self.file_config, 'max_file_age_days') else 30
            
            async with db_manager.get_session_factory()() as session:
                # 查找过期文件
                cutoff_date = datetime.now() - timedelta(days=max_age_days)
                
                result = await session.execute(
                    select(FileRecordModel)
                    .where(
                        FileRecordModel.created_at < cutoff_date,
                        FileRecordModel.is_deleted == False
                    )
                    .limit(100)  # 每次最多清理100个
                )
                
                expired_files = result.scalars().all()
                cleaned_count = 0
                
                for file in expired_files:
                    # 执行软删除
                    file.is_deleted = True
                    cleaned_count += 1
                
                await session.commit()
                
                logger.info(f"Cleaned {cleaned_count} expired files")
                
                return {
                    "cleaned_count": cleaned_count,
                    "cutoff_date": cutoff_date.isoformat()
                }
                
        except Exception as e:
            logger.error(f"Failed to cleanup expired files: {str(e)}")
            return {"cleaned_count": 0, "error": str(e)}
    
    async def _collect_file_stats(self) -> Dict[str, Any]:
        """收集文件统计"""
        try:
            from app.persistence.db_connect import db_manager
            from sqlalchemy import select, func
            from app.persistence.models.file_and_ai_model import FileRecordModel
            
            async with db_manager.get_session_factory()() as session:
                # 按文件类型统计
                result = await session.execute(
                    select(
                        FileRecordModel.file_type,
                        func.count(FileRecordModel.id).label("count"),
                        func.sum(FileRecordModel.file_size).label("size")
                    )
                    .where(FileRecordModel.is_deleted == False)
                    .group_by(FileRecordModel.file_type)
                )
                
                type_stats = []
                for row in result.all():
                    type_stats.append({
                        "file_type": row.file_type,
                        "count": row.count,
                        "size": row.size or 0
                    })
                
                return {
                    "by_type": type_stats
                }
                
        except Exception as e:
            logger.error(f"Failed to collect file stats: {str(e)}")
            return {}
    
    async def get_config(self) -> CollectorConfig:
        """获取采集器配置"""
        return self.config
    
    async def get_file_access_log(self, file_id: str) -> List[Dict[str, Any]]:
        """获取文件访问日志"""
        # TODO: 实现文件访问日志查询
        return []


# 全局采集器实例
file_check_collector = FileCheckCollector()
