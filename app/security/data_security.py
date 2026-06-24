"""
数据安全中心
数据加密、访问控制、敏感数据保护
"""
from typing import Optional, Dict, Any
from datetime import datetime
from loguru import logger
import hashlib
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from app.config import settings


class DataSecurityCenter:
    """
    数据安全中心
    提供数据加密、脱敏、访问控制等功能
    """
    
    _instance = None
    _fernet = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_encryption()
        return cls._instance
    
    def _init_encryption(self):
        """初始化加密模块"""
        try:
            if settings.security.encryption_key:
                self._fernet = Fernet(settings.security.encryption_key.encode())
            else:
                logger.warning("Encryption key not configured, data encryption disabled")
        except Exception as e:
            logger.error(f"Failed to initialize encryption: {str(e)}")
    
    def encrypt_data(self, data: str) -> Optional[str]:
        """
        加密数据
        
        Args:
            data: 待加密数据
            
        Returns:
            Optional[str]: 加密后的数据
        """
        if not self._fernet or not data:
            return data
        
        try:
            encrypted = self._fernet.encrypt(data.encode())
            return base64.b64encode(encrypted).decode()
        except Exception as e:
            logger.error(f"Failed to encrypt data: {str(e)}")
            return None
    
    def decrypt_data(self, encrypted_data: str) -> Optional[str]:
        """
        解密数据
        
        Args:
            encrypted_data: 加密数据
            
        Returns:
            Optional[str]: 解密后的数据
        """
        if not self._fernet or not encrypted_data:
            return encrypted_data
        
        try:
            decoded = base64.b64decode(encrypted_data.encode())
            decrypted = self._fernet.decrypt(decoded)
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Failed to decrypt data: {str(e)}")
            return None
    
    def hash_password(self, password: str) -> str:
        """
        密码哈希
        
        Args:
            password: 明文密码
            
        Returns:
            str: 哈希后的密码
        """
        try:
            salt = settings.security.encryption_key.encode()
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000
            )
            key = kdf.derive(password.encode())
            return base64.b64encode(key).decode()
        except Exception as e:
            logger.error(f"Failed to hash password: {str(e)}")
            raise
    
    def verify_password(self, password: str, hashed: str) -> bool:
        """
        验证密码
        
        Args:
            password: 明文密码
            hashed: 哈希密码
            
        Returns:
            bool: 是否匹配
        """
        try:
            return self.hash_password(password) == hashed
        except Exception:
            return False
    
    def mask_sensitive_data(self, data: Dict[str, Any], fields: list = None) -> Dict[str, Any]:
        """
        脱敏敏感数据
        
        Args:
            data: 原始数据
            fields: 需要脱敏的字段列表
            
        Returns:
            Dict[str, Any]: 脱敏后的数据
        """
        if fields is None:
            fields = ['password', 'token', 'secret', 'key', 'api_key', 'password_hash']
        
        masked = data.copy()
        for key in list(masked.keys()):
            if any(f.lower() in key.lower() for f in fields):
                value = masked[key]
                if isinstance(value, str) and len(value) > 4:
                    masked[key] = value[:2] + "****" + value[-2:]
                else:
                    masked[key] = "****"
        
        return masked
    
    def check_data_access(
        self,
        user_id: str,
        data_owner: str,
        data_sensitivity: str = "normal"
    ) -> bool:
        """
        检查数据访问权限
        
        Args:
            user_id: 用户ID
            data_owner: 数据所有者
            data_sensitivity: 数据敏感度
            
        Returns:
            bool: 是否有权限
        """
        # 所有者可以直接访问
        if user_id == data_owner:
            return True
        
        # 高敏感度数据需要额外验证
        if data_sensitivity == "high":
            # TODO: 实现高敏感度数据访问控制
            logger.warning(f"High sensitivity data access attempt by {user_id}")
            return False
        
        # 普通数据允许访问
        return True


class DataComplianceChecker:
    """
    数据合规检查器
    确保数据操作符合合规要求
    """
    
    @staticmethod
    def check_data_retention(record_time: datetime, max_days: int = 365) -> bool:
        """
        检查数据保留期限
        
        Args:
            record_time: 记录时间
            max_days: 最大保留天数
            
        Returns:
            bool: 是否在保留期限内
        """
        from datetime import timedelta
        retention_boundary = datetime.now() - timedelta(days=max_days)
        return record_time > retention_boundary
    
    @staticmethod
    def check_data_locality(data_location: str, allowed_locations: list = None) -> bool:
        """
        检查数据地理位置合规
        
        Args:
            data_location: 数据存储位置
            allowed_locations: 允许的位置列表
            
        Returns:
            bool: 是否合规
        """
        if allowed_locations is None:
            allowed_locations = settings.security.allowed_data_locations
        
        return data_location in allowed_locations
    
    @staticmethod
    def audit_data_export(
        user_id: str,
        data_type: str,
        record_count: int
    ) -> bool:
        """
        记录数据导出审计
        
        Args:
            user_id: 用户ID
            data_type: 数据类型
            record_count: 记录数量
            
        Returns:
            bool: 是否允许导出
        """
        # 大量数据导出需要额外审计
        if record_count > 1000:
            logger.warning(
                f"Large data export audit: user={user_id}, type={data_type}, count={record_count}"
            )
            # TODO: 发送告警通知
        
        return True


# 全局数据安全中心实例
data_security_center = DataSecurityCenter()
