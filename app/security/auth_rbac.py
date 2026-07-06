"""
统一身份权限中心
实现RBAC权限模型
"""
from typing import List, Optional, Set
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from loguru import logger
import jwt
from datetime import datetime, timedelta

from app.config import settings


class Role(str):
    """角色枚举"""
    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    PM = "pm"
    MEMBER = "member"
    TEST_LEAD = "test_lead"
    TESTER = "tester"
    DEVELOPER = "developer"
    RELEASE = "release"
    
    @classmethod
    def all_roles(cls) -> Set[str]:
        """获取所有角色"""
        return {
            cls.SUPER_ADMIN,
            cls.ADMIN,
            cls.PM,
            cls.MEMBER,
            cls.TEST_LEAD,
            cls.TESTER,
            cls.DEVELOPER,
            cls.RELEASE
        }


ROLE_MAPPING = {
    "admin": Role.SUPER_ADMIN,
    "pm": Role.PM,
    "member": Role.DEVELOPER,
}


class Permission(str):
    """权限枚举"""
    # 项目管理权限
    PROJECT_CREATE = "project:create"
    PROJECT_READ = "project:read"
    PROJECT_UPDATE = "project:update"
    PROJECT_DELETE = "project:delete"
    
    # 迭代管理权限
    ITERATION_CREATE = "iteration:create"
    ITERATION_READ = "iteration:read"
    ITERATION_UPDATE = "iteration:update"
    ITERATION_DELETE = "iteration:delete"
    
    # 节点管理权限
    NODE_CREATE = "node:create"
    NODE_READ = "node:read"
    NODE_UPDATE = "node:update"
    NODE_DELETE = "node:delete"
    NODE_CHANGE_STATUS = "node:change_status"
    
    # 文件管理权限
    FILE_UPLOAD = "file:upload"
    FILE_READ = "file:read"
    FILE_DOWNLOAD = "file:download"
    FILE_DELETE = "file:delete"
    
    # 审批管理权限
    APPROVAL_CREATE = "approval:create"
    APPROVAL_READ = "approval:read"
    APPROVAL_APPROVE = "approval:approve"
    APPROVAL_REJECT = "approval:reject"
    
    # 风险管理权限
    RISK_CREATE = "risk:create"
    RISK_READ = "risk:read"
    RISK_UPDATE = "risk:update"
    RISK_CLOSE = "risk:close"
    
    # 系统配置权限
    CONFIG_READ = "config:read"
    CONFIG_UPDATE = "config:update"
    
    # 采集器管理权限
    COLLECTOR_READ = "collector:read"
    COLLECTOR_CONTROL = "collector:control"
    
    # 用户管理权限
    USER_READ = "user:read"
    USER_CREATE = "user:create"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"


# 角色权限映射
ROLE_PERMISSIONS = {
    Role.SUPER_ADMIN: {
        # 超级管理员拥有所有权限
        Permission.PROJECT_CREATE, Permission.PROJECT_READ, Permission.PROJECT_UPDATE, Permission.PROJECT_DELETE,
        Permission.ITERATION_CREATE, Permission.ITERATION_READ, Permission.ITERATION_UPDATE, Permission.ITERATION_DELETE,
        Permission.NODE_CREATE, Permission.NODE_READ, Permission.NODE_UPDATE, Permission.NODE_DELETE, Permission.NODE_CHANGE_STATUS,
        Permission.FILE_UPLOAD, Permission.FILE_READ, Permission.FILE_DOWNLOAD, Permission.FILE_DELETE,
        Permission.APPROVAL_CREATE, Permission.APPROVAL_READ, Permission.APPROVAL_APPROVE, Permission.APPROVAL_REJECT,
        Permission.RISK_CREATE, Permission.RISK_READ, Permission.RISK_UPDATE, Permission.RISK_CLOSE,
        Permission.CONFIG_READ, Permission.CONFIG_UPDATE,
        Permission.COLLECTOR_READ, Permission.COLLECTOR_CONTROL,
        Permission.USER_READ, Permission.USER_CREATE, Permission.USER_UPDATE, Permission.USER_DELETE
    },
    Role.PM: {
        # 项目经理权限
        Permission.PROJECT_READ, Permission.PROJECT_UPDATE,
        Permission.ITERATION_CREATE, Permission.ITERATION_READ, Permission.ITERATION_UPDATE,
        Permission.NODE_CREATE, Permission.NODE_READ, Permission.NODE_UPDATE, Permission.NODE_CHANGE_STATUS,
        Permission.FILE_UPLOAD, Permission.FILE_READ, Permission.FILE_DOWNLOAD,
        Permission.APPROVAL_CREATE, Permission.APPROVAL_READ,
        Permission.RISK_CREATE, Permission.RISK_READ, Permission.RISK_UPDATE, Permission.RISK_CLOSE,
        Permission.COLLECTOR_READ
    },
    Role.TEST_LEAD: {
        # 测试负责人权限
        Permission.PROJECT_READ,
        Permission.ITERATION_READ, Permission.ITERATION_UPDATE,
        Permission.NODE_READ, Permission.NODE_UPDATE, Permission.NODE_CHANGE_STATUS,
        Permission.FILE_UPLOAD, Permission.FILE_READ, Permission.FILE_DOWNLOAD,
        Permission.APPROVAL_READ, Permission.APPROVAL_APPROVE, Permission.APPROVAL_REJECT,
        Permission.RISK_CREATE, Permission.RISK_READ, Permission.RISK_UPDATE, Permission.RISK_CLOSE,
        Permission.COLLECTOR_READ
    },
    Role.TESTER: {
        # 测试执行权限
        Permission.PROJECT_READ,
        Permission.ITERATION_READ,
        Permission.NODE_READ, Permission.NODE_UPDATE,
        Permission.FILE_UPLOAD, Permission.FILE_READ, Permission.FILE_DOWNLOAD,
        Permission.RISK_CREATE, Permission.RISK_READ
    },
    Role.DEVELOPER: {
        # 开发人员权限
        Permission.PROJECT_READ,
        Permission.ITERATION_READ,
        Permission.NODE_READ, Permission.NODE_UPDATE, Permission.NODE_CHANGE_STATUS,
        Permission.FILE_UPLOAD, Permission.FILE_READ, Permission.FILE_DOWNLOAD,
        Permission.RISK_CREATE, Permission.RISK_READ
    },
    Role.RELEASE: {
        # 发布人员权限
        Permission.PROJECT_READ,
        Permission.ITERATION_READ,
        Permission.NODE_READ, Permission.NODE_UPDATE, Permission.NODE_CHANGE_STATUS,
        Permission.FILE_UPLOAD, Permission.FILE_READ, Permission.FILE_DOWNLOAD,
        Permission.APPROVAL_READ, Permission.APPROVAL_APPROVE, Permission.APPROVAL_REJECT
    }
}


class RBACManager:
    """
    RBAC权限管理类
    """
    
    @staticmethod
    def _map_role(role: str) -> str:
        """
        角色映射：将用户模型中的角色映射到RBAC角色
        
        Args:
            role: 用户角色（admin/pm/member）
            
        Returns:
            str: 映射后的RBAC角色
        """
        mapped = ROLE_MAPPING.get(role.lower())
        if mapped:
            logger.debug(f"Role mapping: {role} -> {mapped}")
            return mapped
        logger.warning(f"Unknown role: {role}, using default permissions")
        return role
    
    @staticmethod
    def get_role_permissions(role: str) -> Set[str]:
        """
        获取角色的权限集合
        
        Args:
            role: 角色名称
            
        Returns:
            Set[str]: 权限集合
        """
        mapped_role = RBACManager._map_role(role)
        return ROLE_PERMISSIONS.get(mapped_role, set())
    
    @staticmethod
    def check_permission(user_role: str, required_permission: str) -> bool:
        """
        检查用户是否具有指定权限
        
        Args:
            user_role: 用户角色
            required_permission: 需要的权限
            
        Returns:
            bool: 是否具有权限
        """
        user_permissions = RBACManager.get_role_permissions(user_role)
        return required_permission in user_permissions
    
    @staticmethod
    def check_any_permission(user_role: str, required_permissions: List[str]) -> bool:
        """
        检查用户是否具有任一指定权限
        
        Args:
            user_role: 用户角色
            required_permissions: 需要的权限列表
            
        Returns:
            bool: 是否具有任一权限
        """
        user_permissions = RBACManager.get_role_permissions(user_role)
        return any(perm in user_permissions for perm in required_permissions)
    
    @staticmethod
    def check_all_permissions(user_role: str, required_permissions: List[str]) -> bool:
        """
        检查用户是否具有所有指定权限
        
        Args:
            user_role: 用户角色
            required_permissions: 需要的权限列表
            
        Returns:
            bool: 是否具有所有权限
        """
        user_permissions = RBACManager.get_role_permissions(user_role)
        return all(perm in user_permissions for perm in required_permissions)
    
    @staticmethod
    def get_user_roles(user_id: str) -> List[str]:
        """
        获取用户的角色列表
        
        Args:
            user_id: 用户ID
            
        Returns:
            List[str]: 角色列表
        """
        # TODO: 从数据库或缓存中获取用户角色
        # 这里简化处理，实际应该从数据库查询
        # 示例：返回PM角色
        return [Role.PM]
    
    @staticmethod
    def create_token(user_id: str, user_role: str, expires_delta: Optional[timedelta] = None) -> str:
        """
        创建JWT令牌
        
        Args:
            user_id: 用户ID
            user_role: 用户角色
            expires_delta: 过期时间
            
        Returns:
            str: JWT令牌
        """
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.app.access_token_expire_minutes)
        
        to_encode = {
            "sub": user_id,
            "role": user_role,
            "exp": expire,
            "iat": datetime.utcnow()
        }
        
        encoded_jwt = jwt.encode(to_encode, settings.app.secret_key, algorithm=settings.app.algorithm)
        return encoded_jwt
    
    @staticmethod
    def decode_token(token: str) -> dict:
        """
        解码JWT令牌
        
        Args:
            token: JWT令牌
            
        Returns:
            dict: 令牌内容
            
        Raises:
            HTTPException: 令牌无效
        """
        try:
            payload = jwt.decode(token, settings.app.secret_key, algorithms=[settings.app.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        except jwt.JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token"
            )


# HTTP Bearer认证
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    """
    获取当前用户信息
    
    Args:
        credentials: HTTP认证凭证
        
    Returns:
        dict: 用户信息
        
    Raises:
        HTTPException: 认证失败
    """
    try:
        token = credentials.credentials
        payload = RBACManager.decode_token(token)
        
        user_id = payload.get("sub")
        user_role = payload.get("role")
        
        if user_id is None or user_role is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        
        # 获取用户角色（实际应该从数据库查询）
        user_roles = RBACManager.get_user_roles(user_id)
        
        return {
            "user_id": user_id,
            "role": user_role,
            "roles": user_roles
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Authentication error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication failed"
        )


def require_permission(required_permission: str):
    """
    权限检查装饰器工厂
    
    Args:
        required_permission: 需要的权限
        
    Returns:
        依赖函数
    """
    async def check_permission(current_user: dict = Depends(get_current_user)):
        user_role = current_user.get("role")
        
        if not RBACManager.check_permission(user_role, required_permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {required_permission} required"
            )
        
        return current_user
    
    return check_permission


def require_any_permission(*required_permissions: str):
    """
    检查是否具有任一权限的装饰器工厂
    
    Args:
        required_permissions: 需要的权限列表
        
    Returns:
        依赖函数
    """
    async def check_permission(current_user: dict = Depends(get_current_user)):
        user_role = current_user.get("role")
        
        if not RBACManager.check_any_permission(user_role, list(required_permissions)):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: one of {required_permissions} required"
            )
        
        return current_user
    
    return check_permission