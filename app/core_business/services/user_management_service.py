"""
用户管理服务
用户创建、认证、权限管理
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from loguru import logger
import hashlib
import secrets
from sqlalchemy import select

from app.persistence.db_connect import db_manager
from app.persistence.repositories.user_repo import UserRepository
from app.persistence.repositories.permission_repo import ProjectManagerRepository, ProjectMemberRepository
from app.persistence.models.user_model import UserModel, UserRole
from app.security.auth_rbac import RBACManager, Permission

# 尝试导入Argon2，如果不可用则使用PBKDF2回退
try:
    from argon2 import PasswordHasher
    from argon2.exceptions import VerifyMismatchError
    ph = PasswordHasher(
        time_cost=3,
        memory_cost=65536,
        parallelism=4,
        hash_len=32,
        salt_len=16
    )
    ARGON2_AVAILABLE = True
    logger.info("[AUTH] Argon2-cffi loaded successfully")
except ImportError as e:
    ARGON2_AVAILABLE = False
    ph = None
    logger.warning(f"[AUTH] Argon2-cffi not available (ImportError): {e}")
    logger.warning("[AUTH] Please install: pip install argon2-cffi")
except Exception as e:
    ARGON2_AVAILABLE = False
    ph = None
    logger.warning(f"[AUTH] Argon2-cffi init failed ({type(e).__name__}): {e}")


class UserManagementService:
    """
    用户管理服务
    提供用户相关的业务逻辑
    """
    
    def __init__(self):
        self.user_repo = UserRepository()
        self.pm_repo = ProjectManagerRepository()
        self.member_repo = ProjectMemberRepository()
    
    def _hash_password(self, password: str) -> str:
        """
        密码哈希 - 使用Argon2id (优先) 或 PBKDF2 (回退)
        
        Args:
            password: 明文密码
            
        Returns:
            str: Argon2id哈希值 或 PBKDF2哈希值
        """
        if ARGON2_AVAILABLE and ph:
            # 使用Argon2id哈希
            return ph.hash(password)
        else:
            # 回退到PBKDF2 (兼容旧数据)
            salt = secrets.token_hex(16)
            hash_obj = hashlib.pbkdf2_hmac(
                'sha256',
                password.encode('utf-8'),
                salt.encode('utf-8'),
                100000
            )
            password_hash = hash_obj.hex()
            return f"pbkdf2:{password_hash}:{salt}"
    
    def _verify_password(self, password: str, password_hash: str) -> bool:
        """
        验证密码
        
        Args:
            password: 明文密码
            password_hash: 哈希密码
            
        Returns:
            bool: 是否匹配
        """
        logger.info(f"[DEBUG] _verify_password called")
        logger.info(f"[DEBUG] password len: {len(password)}, hash prefix: {password_hash[:30]}...")
        logger.info(f"[DEBUG] ARGON2_AVAILABLE: {ARGON2_AVAILABLE}")
        
        if password_hash.startswith("pbkdf2:"):
            # 旧格式 PBKDF2 验证
            parts = password_hash.split(":")
            if len(parts) == 3:
                _, stored_hash, salt = parts
                hash_obj = hashlib.pbkdf2_hmac(
                    'sha256',
                    password.encode('utf-8'),
                    salt.encode('utf-8'),
                    100000
                )
                return hash_obj.hex() == stored_hash
            return False
        elif ARGON2_AVAILABLE and ph:
            # Argon2id 验证
            try:
                logger.info(f"[DEBUG] Attempting Argon2 verification...")
                ph.verify(password_hash, password)
                logger.info(f"[DEBUG] Argon2 verification SUCCESS")
                return True
            except VerifyMismatchError as e:
                logger.info(f"[DEBUG] Argon2 VerifyMismatchError: {e}")
                return False
            except Exception as e:
                logger.info(f"[DEBUG] Argon2 other exception: {type(e).__name__}: {e}")
                return False
        else:
            logger.info(f"[DEBUG] Argon2 not available, returning False")
            return False
    
    async def create_user(
        self,
        user_id: str,
        user_name: str,
        email: str,
        password: str,
        role_level: UserRole,
        department: str = None,
        position: str = None,
        phone: str = None,
        created_by: str = None
    ) -> UserModel:
        """
        创建用户
        
        Args:
            user_id: 用户ID
            user_name: 用户名
            email: 邮箱
            password: 密码
            role_level: 角色等级
            department: 部门
            position: 职位
            phone: 电话
            created_by: 创建人
            
        Returns:
            UserModel: 创建的用户
        """
        async with db_manager.get_session_factory()() as session:
            # 检查邮箱是否已存在
            existing_email = await self.user_repo.get_by_email(session, email)
            if existing_email:
                raise ValueError(f"Email {email} already registered")
            
            # 检查用户ID是否已存在
            existing_user = await self.user_repo.get_by_user_id(session, user_id)
            if existing_user:
                raise ValueError(f"User ID {user_id} already exists")
            
            # 密码哈希 (Argon2id)
            password_hash = self._hash_password(password)
            
            # 创建用户
            user = await self.user_repo.create(
                session,
                user_id=user_id,
                user_name=user_name,
                email=email,
                password_hash=password_hash,
                role_level=role_level,
                department=department,
                position=position,
                phone=phone,
                is_active=True
            )
            
            await session.commit()
            logger.info(f"User created: {user_id}")
            
            return user
    
    async def authenticate(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        """
        用户认证
        
        Args:
            email: 邮箱
            password: 密码
            
        Returns:
            Optional[Dict]: 认证成功返回用户信息和令牌
        """
        logger.info(f"[AUTH] 开始认证: email={email}")
        
        async with db_manager.get_session_factory()() as session:
            user = await self.user_repo.get_by_email(session, email)
            
            if not user:
                logger.warning(f"[AUTH] 认证失败: 用户不存在, email={email}")
                return None
            
            logger.info(f"[AUTH] 找到用户: user_id={user.user_id}, user_name={user.user_name}, role={user.role_level}, is_active={user.is_active}")
            
            if not user.is_active:
                logger.warning(f"[AUTH] 认证失败: 用户已停用, user_id={user.user_id}")
                raise ValueError("User account is deactivated")
            
            # 验证密码 (支持Argon2id和旧PBKDF2格式)
            logger.info(f"[AUTH] 开始验证密码, user_id={user.user_id}")
            if not self._verify_password(password, user.password_hash):
                logger.warning(f"[AUTH] 认证失败: 密码错误, user_id={user.user_id}, email={email}")
                return None
            
            logger.info(f"[AUTH] 密码验证成功, user_id={user.user_id}")
            
            # 更新最后登录时间
            user.last_login_time = datetime.now()
            
            # 生成 refresh_token（随机32字节，Base64编码）
            refresh_token = secrets.token_urlsafe(32)
            user.refresh_token = refresh_token
            user.refresh_token_expire_time = datetime.now() + timedelta(days=7)
            
            await session.commit()
            
            # 创建JWT令牌
            token = RBACManager.create_token(
                user_id=user.user_id,
                user_role=user.role_level.value
            )
            
            logger.info(f"[AUTH] 认证成功: user_id={user.user_id}, role={user.role_level.value}")
            
            return {
                "user": user,
                "token": token,
                "refresh_token": refresh_token,
                "role": user.role_level.value
            }
    
    async def update_user(
        self,
        user_id: str,
        user_name: str = None,
        email: str = None,
        department: str = None,
        position: str = None,
        phone: str = None
    ) -> UserModel:
        """
        更新用户信息
        
        Args:
            user_id: 用户ID
            user_name: 用户名
            email: 邮箱
            department: 部门
            position: 职位
            phone: 电话
            
        Returns:
            UserModel: 更新后的用户
        """
        async with db_manager.get_session_factory()() as session:
            user = await self.user_repo.get_by_user_id(session, user_id)
            if not user:
                raise ValueError(f"User {user_id} not found")
            
            if user_name is not None:
                user.user_name = user_name
            if email is not None:
                # 检查邮箱是否被其他用户使用
                existing = await self.user_repo.get_by_email(session, email)
                if existing and existing.user_id != user_id:
                    raise ValueError(f"Email {email} already in use")
                user.email = email
            if department is not None:
                user.department = department
            if position is not None:
                user.position = position
            if phone is not None:
                user.phone = phone
            
            await session.commit()
            logger.info(f"User updated: {user_id}")
            
            return user
    
    async def change_password(
        self,
        user_id: str,
        old_password: str,
        new_password: str
    ) -> bool:
        """
        修改密码
        
        Args:
            user_id: 用户ID
            old_password: 旧密码
            new_password: 新密码
            
        Returns:
            bool: 是否成功
        """
        async with db_manager.get_session_factory()() as session:
            user = await self.user_repo.get_by_user_id(session, user_id)
            if not user:
                raise ValueError(f"User {user_id} not found")
            
            # 验证旧密码
            if not self._verify_password(old_password, user.password_hash):
                raise ValueError("Old password is incorrect")
            
            # 设置新密码 (Argon2id)
            user.password_hash = self._hash_password(new_password)
            
            await session.commit()
            logger.info(f"Password changed for user: {user_id}")
            
            return True
    
    async def reset_password(
        self,
        user_id: str,
        new_password: str,
        reset_by: str = None
    ) -> bool:
        """
        重置密码（管理员操作）
        
        Args:
            user_id: 用户ID
            new_password: 新密码
            reset_by: 重置操作人
            
        Returns:
            bool: 是否成功
        """
        async with db_manager.get_session_factory()() as session:
            user = await self.user_repo.get_by_user_id(session, user_id)
            if not user:
                raise ValueError(f"User {user_id} not found")
            
            # 设置新密码 (Argon2id)
            user.password_hash = self._hash_password(new_password)
            
            await session.commit()
            logger.info(f"Password reset for user {user_id} by {reset_by}")
            
            return True
    
    async def activate_user(self, user_id: str) -> bool:
        """
        激活用户
        
        Args:
            user_id: 用户ID
            
        Returns:
            bool: 是否成功
        """
        async with db_manager.get_session_factory()() as session:
            user = await self.user_repo.get_by_user_id(session, user_id)
            if not user:
                raise ValueError(f"User {user_id} not found")
            
            user.is_active = True
            await session.commit()
            logger.info(f"User activated: {user_id}")
            
            return True
    
    async def deactivate_user(self, user_id: str) -> bool:
        """
        停用用户
        
        Args:
            user_id: 用户ID
            
        Returns:
            bool: 是否成功
        """
        async with db_manager.get_session_factory()() as session:
            user = await self.user_repo.get_by_user_id(session, user_id)
            if not user:
                raise ValueError(f"User {user_id} not found")
            
            user.is_active = False
            await session.commit()
            logger.info(f"User deactivated: {user_id}")
            
            return True
    
    async def get_user_profile(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        获取用户详细信息
        
        Args:
            user_id: 用户ID
            
        Returns:
            Optional[Dict]: 用户详细信息
        """
        async with db_manager.get_session_factory()() as session:
            user = await self.user_repo.get_by_user_id(session, user_id)
            if not user:
                return None
            
            # 获取用户参与的项目
            pm_projects = await self.pm_repo.get_by_project(session, user_id)
            member_projects = await self.member_repo.get_by_project(session, user_id)
            
            return {
                "user_id": user.user_id,
                "user_name": user.user_name,
                "email": user.email,
                "role_level": user.role_level.value,
                "department": user.department,
                "position": user.position,
                "phone": user.phone,
                "is_active": user.is_active,
                "last_login_time": user.last_login_time.isoformat() if user.last_login_time else None,
                "created_at": user.created_at.isoformat() if user.created_at else None,
                "pm_projects": [{"project_id": pm.project_id} for pm in pm_projects],
                "member_projects": [{"project_id": m.project_id, "role": m.role_in_project} for m in member_projects]
            }
    
    async def search_users(
        self,
        keyword: str,
        role: UserRole = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[UserModel]:
        """
        搜索用户
        
        Args:
            keyword: 搜索关键词
            role: 角色筛选
            skip: 跳过数量
            limit: 返回数量
            
        Returns:
            List[UserModel]: 用户列表
        """
        async with db_manager.get_session_factory()() as session:
            users = await self.user_repo.search_users(session, keyword, skip, limit)
            
            if role:
                users = [u for u in users if u.role_level == role]
            
            return users
    
    async def list_users(
        self,
        role: UserRole = None,
        is_active: bool = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[UserModel]:
        """
        获取用户列表
        
        Args:
            role: 角色筛选
            is_active: 激活状态筛选
            skip: 跳过数量
            limit: 返回数量
            
        Returns:
            List[UserModel]: 用户列表
        """
        async with db_manager.get_session_factory()() as session:
            if role:
                return await self.user_repo.get_by_role(session, role, skip, limit)
            
            if is_active:
                return await self.user_repo.get_active_users(session, skip, limit)
            
            # 获取所有用户
            result = await session.execute(
                select(UserModel)
                .where(UserModel.is_deleted == False)
                .offset(skip)
                .limit(limit)
                .order_by(UserModel.created_at.desc())
            )
            return result.scalars().all()
    
    async def check_user_permissions(self, user_id: str, required_permission: str) -> bool:
        """
        检查用户权限
        
        Args:
            user_id: 用户ID
            required_permission: 需要的权限
            
        Returns:
            bool: 是否有权限
        """
        async with db_manager.get_session_factory()() as session:
            user = await self.user_repo.get_by_user_id(session, user_id)
            if not user:
                return False
            
            return RBACManager.check_permission(user.role_level.value, required_permission)


# 全局服务实例
user_management_service = UserManagementService()
