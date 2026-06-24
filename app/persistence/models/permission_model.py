"""
用户权限管理相关模型
"""
from sqlalchemy import Column, String, Boolean, DateTime, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional
from datetime import datetime

from app.persistence.models.base_model import BaseModel


class ProjectManagerModel(BaseModel):
    """
    项目经理关联模型
    
    属性:
        project_id: 项目ID
        user_id: 用户ID
        assigned_at: 指派时间
        assigned_by: 指派人
        is_primary: 是否主要负责人
    """
    
    __tablename__ = "project_manager"
    
    # 关联信息
    project_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("project.project_id"), 
        nullable=False, 
        index=True,
        comment="项目ID"
    )
    user_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("user.user_id"), 
        nullable=False, 
        index=True,
        comment="用户ID"
    )
    
    # 指派信息
    assigned_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), comment="指派时间")
    assigned_by: Mapped[Optional[str]] = mapped_column(String(50), comment="指派人")
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否主要负责人")
    
    # 关系
    project: Mapped["ProjectModel"] = relationship("ProjectModel", back_populates="managers")
    user: Mapped["UserModel"] = relationship("UserModel", back_populates="project_managers")
    
    def __repr__(self) -> str:
        return f"<ProjectManagerModel(project_id='{self.project_id}', user_id='{self.user_id}')>"


class ProjectMemberModel(BaseModel):
    """
    项目成员模型
    
    属性:
        project_id: 项目ID
        user_id: 用户ID
        role_in_project: 项目中的角色
        swimlane_role_id: 关联的泳道图角色ID
        joined_at: 加入时间
        is_active: 是否激活
    """
    
    __tablename__ = "project_member"
    
    # 关联信息
    project_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("project.project_id"), 
        nullable=False, 
        index=True,
        comment="项目ID"
    )
    user_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("user.user_id"), 
        nullable=False, 
        index=True,
        comment="用户ID"
    )
    
    # 角色信息
    role_in_project: Mapped[str] = mapped_column(String(100), nullable=False, comment="项目中的角色")
    swimlane_role_id: Mapped[Optional[str]] = mapped_column(String(50), index=True, comment="关联的泳道图角色ID")
    
    # 状态信息
    joined_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), comment="加入时间")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否激活")
    
    # 关系
    project: Mapped["ProjectModel"] = relationship("ProjectModel", back_populates="members")
    user: Mapped["UserModel"] = relationship("UserModel", back_populates="project_memberships")
    
    def __repr__(self) -> str:
        return f"<ProjectMemberModel(project_id='{self.project_id}', user_id='{self.user_id}', role_in_project='{self.role_in_project}')>"