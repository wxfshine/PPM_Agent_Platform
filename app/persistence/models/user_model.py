"""
用户权限管理模型
"""
from sqlalchemy import Column, String, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Enum as SQLEnum
from typing import Optional
import enum
from datetime import datetime

from app.persistence.models.base_model import BaseModel


class UserRole(str, enum.Enum):
    """用户角色枚举"""
    ADMIN = "admin"
    PM = "pm"
    MEMBER = "member"


class UserModel(BaseModel):
    """
    用户模型
    
    属性:
        user_id: 用户ID
        user_name: 用户名
        email: 邮箱
        password_hash: 密码哈希
        role_level: 权限等级（admin/pm/member）
        department: 部门
        position: 职位
        phone: 电话
        is_active: 是否激活
        last_login_time: 最后登录时间
    """
    
    __tablename__ = "user"
    
    # 基本信息
    user_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="用户ID")
    user_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="用户名")
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True, comment="邮箱")
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False, comment="密码哈希")
    role_level: Mapped[UserRole] = mapped_column(SQLEnum(UserRole), nullable=False, index=True, comment="权限等级")
    
    # 组织信息
    department: Mapped[Optional[str]] = mapped_column(String(100), comment="部门")
    position: Mapped[Optional[str]] = mapped_column(String(100), comment="职位")
    
    # 联系信息
    phone: Mapped[Optional[str]] = mapped_column(String(20), comment="电话")
    
    # 状态信息
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True, comment="是否激活")
    last_login_time: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="最后登录时间")
    refresh_token: Mapped[Optional[str]] = mapped_column(String(512), comment="刷新令牌")
    refresh_token_expire_time: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="刷新令牌过期时间")
    
    # 关系
    project_managers: Mapped[list["ProjectManagerModel"]] = relationship(
        "ProjectManagerModel",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    project_memberships: Mapped[list["ProjectMemberModel"]] = relationship(
        "ProjectMemberModel",
        back_populates="user",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<UserModel(user_id='{self.user_id}', user_name='{self.user_name}', role_level='{self.role_level}')>"