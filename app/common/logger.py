"""
日志工具类
统一日志配置和管理
"""
from loguru import logger
import sys
from pathlib import Path
from typing import Optional

from app.config import settings


class Logger:
    """日志管理类"""
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化日志配置"""
        if not self._initialized:
            self._setup_logger()
            self._initialized = True
    
    def _setup_logger(self):
        """设置日志配置"""
        # 移除默认handler
        logger.remove()
        
        # 确保日志目录存在
        log_dir = Path(settings.log.log_file).parent
        log_dir.mkdir(parents=True, exist_ok=True)
        
        # 控制台输出
        logger.add(
            sys.stdout,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
                   "<level>{level: <8}</level> | "
                   "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
                   "<level>{message}</level>",
            level=settings.log.log_level,
            colorize=True
        )
        
        # 文件输出
        logger.add(
            settings.log.log_file,
            rotation=settings.log.log_rotation,
            retention=settings.log.log_retention,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level=settings.log.log_level,
            encoding="utf-8",
            enqueue=True  # 异步写入
        )
        
        # 错误日志单独文件
        error_log_file = settings.log.log_file.replace(".log", "_error.log")
        logger.add(
            error_log_file,
            rotation=settings.log.log_rotation,
            retention=settings.log.log_retention,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            level="ERROR",
            encoding="utf-8",
            enqueue=True
        )
        
        logger.info("Logger initialized successfully")
    
    @staticmethod
    def get_logger(name: Optional[str] = None):
        """获取logger实例"""
        if name:
            return logger.bind(name=name)
        return logger


# 全局logger实例
system_logger = Logger()


def get_logger(name: Optional[str] = None):
    """获取logger的便捷函数"""
    return system_logger.get_logger(name)