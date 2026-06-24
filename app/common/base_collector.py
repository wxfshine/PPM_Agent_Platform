"""
采集器抽象基类
所有采集器必须继承此基类并实现标准方法
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from datetime import datetime
from dataclasses import dataclass
from loguru import logger
import asyncio


@dataclass
class CollectorConfig:
    """采集器配置"""
    collector_name: str
    enabled: bool = True
    collect_interval: Optional[int] = None  # 采集间隔（秒）
    max_retries: int = 3
    retry_delay: float = 1.0
    batch_size: int = 100
    timeout: int = 30


@dataclass
class CollectorResult:
    """采集结果"""
    success: bool
    data: List[Dict[str, Any]]
    error_message: Optional[str] = None
    collect_time: datetime = None
    records_count: int = 0
    
    def __post_init__(self):
        if self.collect_time is None:
            self.collect_time = datetime.now()
        self.records_count = len(self.data)


class BaseDataCollector(ABC):
    """采集器抽象基类"""
    
    def __init__(self, config: CollectorConfig):
        """
        初始化采集器
        
        Args:
            config: 采集器配置
        """
        self.config = config
        self.last_collect_time: Optional[datetime] = None
        self.last_error: Optional[str] = None
        self.total_records: int = 0
        self.total_errors: int = 0
        
        logger.info(f"Collector initialized: {self.config.collector_name}")
    
    @abstractmethod
    async def collect(self) -> CollectorResult:
        """
        标准采集方法，必须由子类实现
        
        Returns:
            CollectorResult: 采集结果
        """
        pass
    
    @abstractmethod
    async def get_config(self) -> CollectorConfig:
        """
        获取采集器配置，必须由子类实现
        
        Returns:
            CollectorConfig: 采集器配置
        """
        pass
    
    async def schedule(self) -> None:
        """
        定时调度封装
        
        如果配置了采集间隔，则循环执行采集任务
        """
        if not self.config.enabled:
            logger.warning(f"Collector {self.config.collector_name} is disabled")
            return
        
        if self.config.collect_interval is None:
            logger.warning(f"Collector {self.config.collector_name} has no collect interval")
            return
        
        logger.info(f"Starting scheduled collection for {self.config.collector_name} (interval: {self.config.collect_interval}s)")
        
        while self.config.enabled:
            try:
                await self.collect_with_retry()
                
                # 等待下一次采集
                await asyncio.sleep(self.config.collect_interval)
                
            except asyncio.CancelledError:
                logger.info(f"Collection cancelled for {self.config.collector_name}")
                break
            except Exception as e:
                logger.error(f"Error in scheduled collection: {str(e)}")
                await asyncio.sleep(self.config.collect_interval)
    
    async def collect_with_retry(self) -> CollectorResult:
        """
        采集并自动重试
        
        Returns:
            CollectorResult: 采集结果
        """
        last_error = None
        
        for attempt in range(self.config.max_retries):
            try:
                logger.info(f"Collecting {self.config.collector_name} (Attempt {attempt + 1}/{self.config.max_retries})")
                
                result = await self.collect()
                
                if result.success:
                    self.last_collect_time = result.collect_time
                    self.last_error = None
                    self.total_records += result.records_count
                    
                    logger.info(
                        f"Collection successful: {self.config.collector_name} - "
                        f"{result.records_count} records"
                    )
                    
                    # 记录审计日志
                    await self.log_audit(result)
                    
                    return result
                else:
                    last_error = result.error_message
                    logger.warning(f"Collection failed: {self.config.collector_name} - {last_error}")
                    
            except Exception as e:
                last_error = str(e)
                logger.error(f"Collection exception: {self.config.collector_name} - {last_error}")
            
            # 重试延迟
            if attempt < self.config.max_retries - 1:
                await asyncio.sleep(self.config.retry_delay * (2 ** attempt))
        
        # 所有重试都失败
        self.last_error = last_error
        self.total_errors += 1
        
        error_result = CollectorResult(
            success=False,
            data=[],
            error_message=last_error,
            records_count=0
        )
        
        # 记录审计日志
        await self.log_audit(error_result)
        
        logger.error(f"Collection failed after {self.config.max_retries} attempts: {self.config.collector_name}")
        return error_result
    
    async def log_audit(self, result: CollectorResult) -> None:
        """
        记录审计日志
        
        Args:
            result: 采集结果
        """
        try:
            from app.security.audit_log import AuditLogger
            
            audit_logger = AuditLogger()
            
            audit_data = {
                "collector_name": self.config.collector_name,
                "success": result.success,
                "records_count": result.records_count,
                "error_message": result.error_message,
                "collect_time": result.collect_time.isoformat() if result.collect_time else None,
                "total_records": self.total_records,
                "total_errors": self.total_errors
            }
            
            if result.success:
                audit_logger.log_write_operation(
                    operation_type="COLLECT_SUCCESS",
                    operator="system",
                    content=audit_data,
                    ip="system"
                )
            else:
                audit_logger.log_write_operation(
                    operation_type="COLLECT_FAILED",
                    operator="system",
                    content=audit_data,
                    ip="system"
                )
                
        except Exception as e:
            logger.error(f"Failed to log audit: {str(e)}")
    
    async def collect_batch(self, batch_size: Optional[int] = None) -> List[CollectorResult]:
        """
        批量采集
        
        Args:
            batch_size: 批次大小
            
        Returns:
            List[CollectorResult]: 采集结果列表
        """
        if batch_size is None:
            batch_size = self.config.batch_size
        
        logger.info(f"Starting batch collection for {self.config.collector_name} (batch_size: {batch_size})")
        
        results = []
        
        for i in range(batch_size):
            try:
                result = await self.collect_with_retry()
                results.append(result)
                
                if not result.success:
                    logger.warning(f"Batch collection stopped due to failure at item {i+1}")
                    break
                    
            except Exception as e:
                logger.error(f"Error in batch collection at item {i+1}: {str(e)}")
                break
        
        logger.info(f"Batch collection completed: {len(results)} items")
        return results
    
    def get_status(self) -> Dict[str, Any]:
        """
        获取采集器状态
        
        Returns:
            Dict[str, Any]: 状态信息
        """
        return {
            "collector_name": self.config.collector_name,
            "enabled": self.config.enabled,
            "last_collect_time": self.last_collect_time.isoformat() if self.last_collect_time else None,
            "last_error": self.last_error,
            "total_records": self.total_records,
            "total_errors": self.total_errors,
            "config": {
                "collect_interval": self.config.collect_interval,
                "max_retries": self.config.max_retries,
                "retry_delay": self.config.retry_delay,
                "batch_size": self.config.batch_size,
                "timeout": self.config.timeout
            }
        }
    
    async def stop(self) -> None:
        """
        停止采集器
        """
        self.config.enabled = False
        logger.info(f"Collector stopped: {self.config.collector_name}")
    
    async def start(self) -> None:
        """
        启动采集器
        """
        self.config.enabled = True
        logger.info(f"Collector started: {self.config.collector_name}")


def create_collector_config(
    collector_name: str,
    enabled: bool = True,
    collect_interval: Optional[int] = None,
    max_retries: int = 3,
    retry_delay: float = 1.0,
    batch_size: int = 100,
    timeout: int = 30
) -> CollectorConfig:
    """
    创建采集器配置的便捷函数
    
    Args:
        collector_name: 采集器名称
        enabled: 是否启用
        collect_interval: 采集间隔
        max_retries: 最大重试次数
        retry_delay: 重试延迟
        batch_size: 批次大小
        timeout: 超时时间
        
    Returns:
        CollectorConfig: 采集器配置
    """
    return CollectorConfig(
        collector_name=collector_name,
        enabled=enabled,
        collect_interval=collect_interval,
        max_retries=max_retries,
        retry_delay=retry_delay,
        batch_size=batch_size,
        timeout=timeout
    )