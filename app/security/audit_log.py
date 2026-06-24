"""
全局审计合规中心
记录所有写操作审计日志
"""
from typing import Dict, Any, Optional
from datetime import datetime
from loguru import logger
import json

from app.config import settings


class AuditOperationType:
    """审计操作类型"""
    # 数据采集
    COLLECT_SUCCESS = "COLLECT_SUCCESS"
    COLLECT_FAILED = "COLLECT_FAILED"
    
    # 文件操作
    FILE_UPLOAD = "FILE_UPLOAD"
    FILE_DOWNLOAD = "FILE_DOWNLOAD"
    FILE_DELETE = "FILE_DELETE"
    
    # 节点状态
    NODE_STATUS_CHANGE = "NODE_STATUS_CHANGE"
    NODE_CREATE = "NODE_CREATE"
    NODE_UPDATE = "NODE_UPDATE"
    NODE_DELETE = "NODE_DELETE"
    
    # 审批操作
    APPROVAL_CREATE = "APPROVAL_CREATE"
    APPROVAL_APPROVE = "APPROVAL_APPROVE"
    APPROVAL_REJECT = "APPROVAL_REJECT"
    APPROVAL_RESUBMIT = "APPROVAL_RESUBMIT"
    
    # 风险操作
    RISK_CREATE = "RISK_CREATE"
    RISK_UPDATE = "RISK_UPDATE"
    RISK_CLOSE = "RISK_CLOSE"
    
    # TFS同步
    TFS_SYNC_SUCCESS = "TFS_SYNC_SUCCESS"
    TFS_SYNC_FAILED = "TFS_SYNC_FAILED"
    
    # 项目和迭代
    PROJECT_CREATE = "PROJECT_CREATE"
    PROJECT_UPDATE = "PROJECT_UPDATE"
    PROJECT_DELETE = "PROJECT_DELETE"
    ITERATION_CREATE = "ITERATION_CREATE"
    ITERATION_UPDATE = "ITERATION_UPDATE"
    ITERATION_DELETE = "ITERATION_DELETE"
    
    # 配置操作
    CONFIG_UPDATE = "CONFIG_UPDATE"
    COLLECTOR_CONFIG_UPDATE = "COLLECTOR_CONFIG_UPDATE"
    
    # 用户操作
    USER_LOGIN = "USER_LOGIN"
    USER_LOGOUT = "USER_LOGOUT"
    USER_CREATE = "USER_CREATE"
    USER_UPDATE = "USER_UPDATE"
    USER_DELETE = "USER_DELETE"


class AuditLogger:
    """
    审计日志管理类
    """
    
    def __init__(self):
        """初始化审计日志"""
        self.enabled = settings.security.security_audit_enabled
    
    def log_write_operation(
        self,
        operation_type: str,
        operator: str,
        content: Dict[str, Any],
        ip: str = "unknown",
        result: str = "success",
        error_message: Optional[str] = None
    ):
        """
        记录写操作审计日志
        
        Args:
            operation_type: 操作类型
            operator: 操作人
            content: 操作内容
            ip: 操作IP
            result: 操作结果
            error_message: 错误信息
        """
        if not self.enabled:
            return
        
        try:
            audit_log = {
                "timestamp": datetime.now().isoformat(),
                "operation_type": operation_type,
                "operator": operator,
                "ip": ip,
                "result": result,
                "content": self._sanitize_content(content),
                "error_message": error_message
            }
            
            # 记录日志
            if result == "success":
                logger.info(f"AUDIT: {json.dumps(audit_log, ensure_ascii=False)}")
            else:
                logger.error(f"AUDIT: {json.dumps(audit_log, ensure_ascii=False)}")
            
            # TODO: 持久化到数据库
            # await self._persist_to_database(audit_log)
            
        except Exception as e:
            logger.error(f"Failed to log audit: {str(e)}")
    
    def log_read_operation(
        self,
        operation_type: str,
        operator: str,
        content: Dict[str, Any],
        ip: str = "unknown"
    ):
        """
        记录读操作审计日志（可选）
        
        Args:
            operation_type: 操作类型
            operator: 操作人
            content: 操作内容
            ip: 操作IP
        """
        if not self.enabled:
            return
        
        try:
            audit_log = {
                "timestamp": datetime.now().isoformat(),
                "operation_type": f"READ_{operation_type}",
                "operator": operator,
                "ip": ip,
                "result": "success",
                "content": self._sanitize_content(content)
            }
            
            logger.debug(f"AUDIT: {json.dumps(audit_log, ensure_ascii=False)}")
            
        except Exception as e:
            logger.error(f"Failed to log read audit: {str(e)}")
    
    def _sanitize_content(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """
        清理敏感内容
        
        Args:
            content: 原始内容
            
        Returns:
            Dict[str, Any]: 清理后的内容
        """
        # 脱敏处理
        sensitive_fields = [
            'password', 'api_key', 'secret_key', 'token', 
            'authorization', 'access_token', 'refresh_token',
            'db_password', 'ftp_password', 'email_password'
        ]
        
        sanitized = {}
        
        for key, value in content.items():
            if key.lower() in [f.lower() for f in sensitive_fields]:
                # 敏感字段脱敏
                if isinstance(value, str) and len(value) > 4:
                    sanitized[key] = value[:2] + "****" + value[-2:]
                else:
                    sanitized[key] = "****"
            else:
                sanitized[key] = value
        
        return sanitized
    
    async def _persist_to_database(self, audit_log: Dict[str, Any]):
        """
        持久化审计日志到数据库
        
        Args:
            audit_log: 审计日志
        """
        # TODO: 创建审计日志表并持久化
        pass
    
    def query_audit_logs(
        self,
        operation_type: Optional[str] = None,
        operator: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> list:
        """
        查询审计日志
        
        Args:
            operation_type: 操作类型
            operator: 操作人
            start_time: 开始时间
            end_time: 结束时间
            limit: 限制数量
            
        Returns:
            list: 审计日志列表
        """
        # TODO: 从数据库查询审计日志
        return []


# 全局审计日志实例
audit_logger = AuditLogger()