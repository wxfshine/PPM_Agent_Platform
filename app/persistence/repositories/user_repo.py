"""
用户仓储
"""
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from app.persistence.repositories.base_repository import BaseRepository
from app.persistence.models.user_model import UserModel, UserRole


class UserRepository(BaseRepository[UserModel]):
    """
    用户仓储类
    """
    
    def __init__(self):
        super().__init__(UserModel)
    
    async def get_by_user_id(
        self,
        session: AsyncSession,
        user_id: str
    ) -> Optional[UserModel]:
        """根据用户ID获取用户"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.user_id == user_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get user by user_id {user_id}: {str(e)}")
            raise
    
    async def get_by_email(
        self,
        session: AsyncSession,
        email: str
    ) -> Optional[UserModel]:
        """根据邮箱获取用户"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.email == email,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get user by email {email}: {str(e)}")
            raise
    
    async def get_by_role(
        self,
        session: AsyncSession,
        role: UserRole,
        skip: int = 0,
        limit: int = 100
    ) -> List[UserModel]:
        """根据角色获取用户列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.role_level == role,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get users by role {role}: {str(e)}")
            raise
    
    async def get_active_users(
        self,
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> List[UserModel]:
        """获取激活的用户列表"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.is_active == True,
                    self.model.is_deleted == False
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get active users: {str(e)}")
            raise
    
    async def search_users(
        self,
        session: AsyncSession,
        keyword: str,
        skip: int = 0,
        limit: int = 100
    ) -> List[UserModel]:
        """搜索用户"""
        try:
            result = await session.execute(
                select(self.model)
                .where(self.model.is_deleted == False)
                .where(
                    (self.model.user_name.like(f"%{keyword}%")) |
                    (self.model.email.like(f"%{keyword}%")) |
                    (self.model.department.like(f"%{keyword}%"))
                )
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to search users with keyword {keyword}: {str(e)}")
            raise

    async def get_by_refresh_token(
        self,
        session: AsyncSession,
        refresh_token: str
    ) -> Optional[UserModel]:
        """根据 refresh_token 获取用户"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.refresh_token == refresh_token,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get user by refresh_token: {str(e)}")
            raise
