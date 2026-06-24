"""
用户服务层
处理用户认证、密码管理、初始化数据
"""
from typing import Optional, List
from datetime import datetime
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from loguru import logger

from app.persistence.db_connect import db_manager
from app.persistence.models import UserModel, UserRole
from app.security.auth_rbac import RBACManager

# 初始化 Argon2id 密码哈希器
ph = PasswordHasher(
    time_cost=3,      # 迭代次数
    memory_cost=65536, # 内存成本（64MB）
    parallelism=4,    # 并行度
    hash_len=32,      # 哈希长度
    salt_len=16       # 盐长度
)


class UserService:
    """
    用户服务类
    
    提供用户认证、密码管理、用户信息查询等功能
    """
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        使用 Argon2id 哈希密码
        
        Args:
            password: 明文密码
            
        Returns:
            str: 哈希后的密码
        """
        return ph.hash(password)
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """
        验证密码
        
        Args:
            password: 明文密码
            password_hash: 哈希后的密码
            
        Returns:
            bool: 验证是否通过
        """
        try:
            ph.verify(password_hash, password)
            # 检查是否需要重新哈希（参数升级时）
            if ph.check_needs_rehash(password_hash):
                # 这里可以选择更新数据库中的哈希值
                pass
            return True
        except VerifyMismatchError:
            return False
    
    @staticmethod
    async def authenticate_user(username: str, password: str) -> Optional[dict]:
        """
        用户认证
        
        Args:
            username: 用户名（user_id）
            password: 明文密码
            
        Returns:
            Optional[dict]: 用户信息（认证成功）或 None（认证失败）
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(UserModel).where(
                    UserModel.user_id == username,
                    UserModel.is_active == True,
                    UserModel.is_deleted == False
                )
            )
            user = result.scalar_one_or_none()
            
            if not user:
                logger.warning(f"User not found: {username}")
                return None
            
            if not UserService.verify_password(password, user.password_hash):
                logger.warning(f"Invalid password for user: {username}")
                return None
            
            # 更新最后登录时间
            user.last_login_time = datetime.now()
            await session.commit()
            
            logger.info(f"User authenticated successfully: {username}")
            return {
                "user_id": user.user_id,
                "user_name": user.user_name,
                "email": user.email,
                "role_level": user.role_level.value,
                "department": user.department,
                "position": user.position,
                "last_login_time": user.last_login_time.isoformat() if user.last_login_time else None
            }
    
    @staticmethod
    async def create_user(
        user_id: str,
        user_name: str,
        email: str,
        password: str,
        role_level: UserRole,
        department: Optional[str] = None,
        position: Optional[str] = None,
        phone: Optional[str] = None
    ) -> str:
        """
        创建用户
        
        Args:
            user_id: 用户ID
            user_name: 用户名
            email: 邮箱
            password: 明文密码
            role_level: 角色级别
            department: 部门
            position: 职位
            phone: 电话
            
        Returns:
            str: 创建的用户ID
        """
        async with db_manager.get_session_factory()() as session:
            # 检查用户ID是否已存在
            from sqlalchemy import select
            result = await session.execute(
                select(UserModel).where(UserModel.user_id == user_id)
            )
            if result.scalar_one_or_none():
                raise ValueError(f"User ID already exists: {user_id}")
            
            # 检查邮箱是否已存在
            result = await session.execute(
                select(UserModel).where(UserModel.email == email)
            )
            if result.scalar_one_or_none():
                raise ValueError(f"Email already exists: {email}")
            
            # 创建用户
            user = UserModel(
                user_id=user_id,
                user_name=user_name,
                email=email,
                password_hash=UserService.hash_password(password),
                role_level=role_level,
                department=department,
                position=position,
                phone=phone,
                is_active=True
            )
            
            session.add(user)
            await session.commit()
            
            logger.info(f"User created: {user_id}, role: {role_level.value}")
            return user_id
    
    @staticmethod
    async def get_user_by_id(user_id: str) -> Optional[dict]:
        """
        根据ID获取用户信息
        
        Args:
            user_id: 用户ID
            
        Returns:
            Optional[dict]: 用户信息
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(UserModel).where(
                    UserModel.user_id == user_id,
                    UserModel.is_deleted == False
                )
            )
            user = result.scalar_one_or_none()
            
            if not user:
                return None
            
            return {
                "user_id": user.user_id,
                "user_name": user.user_name,
                "email": user.email,
                "role_level": user.role_level.value,
                "department": user.department,
                "position": user.position,
                "phone": user.phone,
                "is_active": user.is_active,
                "last_login_time": user.last_login_time.isoformat() if user.last_login_time else None
            }
    
    @staticmethod
    async def list_users(skip: int = 0, limit: int = 100) -> List[dict]:
        """
        获取用户列表
        
        Args:
            skip: 跳过数量
            limit: 返回数量限制
            
        Returns:
            List[dict]: 用户列表
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(UserModel)
                .where(UserModel.is_deleted == False)
                .order_by(UserModel.created_at.desc())
                .offset(skip)
                .limit(limit)
            )
            users = result.scalars().all()
            
            return [
                {
                    "user_id": user.user_id,
                    "user_name": user.user_name,
                    "email": user.email,
                    "role_level": user.role_level.value,
                    "department": user.department,
                    "position": user.position,
                    "is_active": user.is_active,
                    "created_at": user.created_at.isoformat() if user.created_at else None
                }
                for user in users
            ]
    
    @staticmethod
    async def update_user(user_id: str, **kwargs) -> bool:
        """
        更新用户信息
        
        Args:
            user_id: 用户ID
            **kwargs: 要更新的字段
            
        Returns:
            bool: 是否更新成功
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(UserModel).where(
                    UserModel.user_id == user_id,
                    UserModel.is_deleted == False
                )
            )
            user = result.scalar_one_or_none()
            
            if not user:
                return False
            
            # 处理密码更新
            if "password" in kwargs:
                kwargs["password_hash"] = UserService.hash_password(kwargs.pop("password"))
            
            # 更新字段
            for key, value in kwargs.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            
            await session.commit()
            logger.info(f"User updated: {user_id}")
            return True
    
    @staticmethod
    async def delete_user(user_id: str) -> bool:
        """
        软删除用户
        
        Args:
            user_id: 用户ID
            
        Returns:
            bool: 是否删除成功
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(UserModel).where(
                    UserModel.user_id == user_id,
                    UserModel.is_deleted == False
                )
            )
            user = result.scalar_one_or_none()
            
            if not user:
                return False
            
            user.is_deleted = True
            user.is_active = False
            await session.commit()
            
            logger.info(f"User deleted: {user_id}")
            return True
    
    @staticmethod
    async def initialize_default_users():
        """
        初始化默认用户
        创建 admin、PM、Member 三个测试账号
        """
        logger.info("Initializing default users...")
        
        # 检查是否已存在用户
        existing_users = await UserService.list_users(limit=1)
        if existing_users:
            logger.info("Users already exist, skipping initialization")
            return
        
        try:
            # 创建 admin 账号
            await UserService.create_user(
                user_id="wangxf",
                user_name="管理员",
                email="wangxf@example.com",
                password="wxf123",
                role_level=UserRole.ADMIN,
                department="技术部",
                position="系统管理员"
            )
            logger.info("Admin user created: wangxf")
            
            # 创建 PM 账号
            await UserService.create_user(
                user_id="wangxf_pm",
                user_name="项目经理",
                email="wangxf_pm@example.com",
                password="wxf_pm",
                role_level=UserRole.PM,
                department="项目部",
                position="项目经理"
            )
            logger.info("PM user created: wangxf_pm")
            
            # 创建 Member 账号
            await UserService.create_user(
                user_id="wangxf_member",
                user_name="项目成员",
                email="wangxf_member@example.com",
                password="wxf_member",
                role_level=UserRole.MEMBER,
                department="研发部",
                position="开发工程师"
            )
            logger.info("Member user created: wangxf_member")
            
            logger.info("Default users initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize default users: {str(e)}")
            raise


# 服务实例
user_service = UserService()
