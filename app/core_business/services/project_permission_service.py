"""
项目权限服务层
处理项目级别的权限检查
"""
from typing import Optional, List
from loguru import logger

from app.persistence.db_connect import db_manager
from app.persistence.models import (
    UserModel, UserRole, 
    ProjectManagerModel, ProjectMemberModel,
    ProjectModel
)


class ProjectPermissionService:
    """
    项目权限服务类
    
    提供项目级别的权限检查功能：
    - admin：全局所有权限
    - PM：只能操作自己管理的项目
    - Member：只能查看自己参与的项目
    """
    
    @staticmethod
    async def is_admin(user_id: str) -> bool:
        """
        检查用户是否为 admin
        
        Args:
            user_id: 用户ID
            
        Returns:
            bool: 是否为 admin
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(UserModel.role_level).where(
                    UserModel.user_id == user_id,
                    UserModel.is_active == True,
                    UserModel.is_deleted == False
                )
            )
            role = result.scalar_one_or_none()
            return role == UserRole.ADMIN
    
    @staticmethod
    async def is_project_manager(user_id: str, project_id: str) -> bool:
        """
        检查用户是否为指定项目的项目经理
        
        Args:
            user_id: 用户ID
            project_id: 项目ID
            
        Returns:
            bool: 是否为项目经理
        """
        # 首先检查是否为 admin
        if await ProjectPermissionService.is_admin(user_id):
            return True
        
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(ProjectManagerModel).where(
                    ProjectManagerModel.user_id == user_id,
                    ProjectManagerModel.project_id == project_id
                )
            )
            return result.scalar_one_or_none() is not None
    
    @staticmethod
    async def is_project_member(user_id: str, project_id: str) -> bool:
        """
        检查用户是否为指定项目的成员
        
        Args:
            user_id: 用户ID
            project_id: 项目ID
            
        Returns:
            bool: 是否为项目成员
        """
        # admin 和 PM 也视为成员（有查看权限）
        if await ProjectPermissionService.is_project_manager(user_id, project_id):
            return True
        
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(ProjectMemberModel).where(
                    ProjectMemberModel.user_id == user_id,
                    ProjectMemberModel.project_id == project_id,
                    ProjectMemberModel.is_active == True
                )
            )
            return result.scalar_one_or_none() is not None
    
    @staticmethod
    async def can_manage_project(user_id: str, project_id: str) -> bool:
        """
        检查用户是否可以管理项目（修改、删除等）
        
        Args:
            user_id: 用户ID
            project_id: 项目ID
            
        Returns:
            bool: 是否有管理权限
        """
        return await ProjectPermissionService.is_project_manager(user_id, project_id)
    
    @staticmethod
    async def can_view_project(user_id: str, project_id: str) -> bool:
        """
        检查用户是否可以查看项目
        
        Args:
            user_id: 用户ID
            project_id: 项目ID
            
        Returns:
            bool: 是否有查看权限
        """
        return await ProjectPermissionService.is_project_member(user_id, project_id)
    
    @staticmethod
    async def can_configure_swimlane(user_id: str, project_id: str) -> bool:
        """
        检查用户是否可以配置项目泳道图
        
        Args:
            user_id: 用户ID
            project_id: 项目ID
            
        Returns:
            bool: 是否有配置权限
        """
        return await ProjectPermissionService.is_project_manager(user_id, project_id)
    
    @staticmethod
    async def can_configure_iteration(user_id: str, project_id: str) -> bool:
        """
        检查用户是否可以配置项目迭代方式
        
        Args:
            user_id: 用户ID
            project_id: 项目ID
            
        Returns:
            bool: 是否有配置权限
        """
        return await ProjectPermissionService.is_project_manager(user_id, project_id)
    
    @staticmethod
    async def can_configure_tasks(user_id: str, project_id: str) -> bool:
        """
        检查用户是否可以配置项目节点任务
        
        Args:
            user_id: 用户ID
            project_id: 项目ID
            
        Returns:
            bool: 是否有配置权限
        """
        return await ProjectPermissionService.is_project_manager(user_id, project_id)
    
    @staticmethod
    async def can_manage_members(user_id: str, project_id: str) -> bool:
        """
        检查用户是否可以管理项目成员
        
        Args:
            user_id: 用户ID
            project_id: 项目ID
            
        Returns:
            bool: 是否有管理权限
        """
        return await ProjectPermissionService.is_project_manager(user_id, project_id)
    
    @staticmethod
    async def can_create_project(user_id: str) -> bool:
        """
        检查用户是否可以创建项目
        
        Args:
            user_id: 用户ID
            
        Returns:
            bool: 是否有创建权限（仅 admin）
        """
        return await ProjectPermissionService.is_admin(user_id)
    
    @staticmethod
    async def get_user_projects(user_id: str) -> List[dict]:
        """
        获取用户有权限访问的所有项目
        
        Args:
            user_id: 用户ID
            
        Returns:
            List[dict]: 项目列表
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select, or_
            
            # admin 可以看到所有项目
            if await ProjectPermissionService.is_admin(user_id):
                result = await session.execute(
                    select(ProjectModel).where(ProjectModel.is_deleted == False)
                )
                projects = result.scalars().all()
            else:
                # 查询用户作为 PM 或 Member 的项目
                result = await session.execute(
                    select(ProjectModel)
                    .join(
                        ProjectManagerModel,
                        ProjectManagerModel.project_id == ProjectModel.project_id,
                        isouter=True
                    )
                    .join(
                        ProjectMemberModel,
                        ProjectMemberModel.project_id == ProjectModel.project_id,
                        isouter=True
                    )
                    .where(
                        ProjectModel.is_deleted == False,
                        or_(
                            ProjectManagerModel.user_id == user_id,
                            ProjectMemberModel.user_id == user_id
                        )
                    )
                    .distinct()
                )
                projects = result.scalars().all()
            
            return [
                {
                    "project_id": p.project_id,
                    "project_name": p.project_name,
                    "project_desc": p.project_desc,
                    "status": p.status.value,
                    "owner": p.owner,
                    "start_date": p.start_date.isoformat() if p.start_date else None,
                    "end_date": p.end_date.isoformat() if p.end_date else None
                }
                for p in projects
            ]
    
    @staticmethod
    async def add_project_manager(project_id: str, user_id: str, assigned_by: str, is_primary: bool = False) -> bool:
        """
        添加项目经理
        
        Args:
            project_id: 项目ID
            user_id: 用户ID
            assigned_by: 指派人
            is_primary: 是否为主要负责人
            
        Returns:
            bool: 是否添加成功
        """
        async with db_manager.get_session_factory()() as session:
            # 检查是否已经是项目经理
            from sqlalchemy import select
            result = await session.execute(
                select(ProjectManagerModel).where(
                    ProjectManagerModel.project_id == project_id,
                    ProjectManagerModel.user_id == user_id
                )
            )
            if result.scalar_one_or_none():
                logger.warning(f"User {user_id} is already manager of project {project_id}")
                return False
            
            # 添加项目经理
            manager = ProjectManagerModel(
                project_id=project_id,
                user_id=user_id,
                assigned_by=assigned_by,
                is_primary=is_primary
            )
            session.add(manager)
            await session.commit()
            
            logger.info(f"Added manager {user_id} to project {project_id}")
            return True
    
    @staticmethod
    async def add_project_member(project_id: str, user_id: str, role_in_project: str, swimlane_role_id: Optional[str] = None) -> bool:
        """
        添加项目成员
        
        Args:
            project_id: 项目ID
            user_id: 用户ID
            role_in_project: 项目中的角色
            swimlane_role_id: 关联的泳道图角色ID
            
        Returns:
            bool: 是否添加成功
        """
        async with db_manager.get_session_factory()() as session:
            # 检查是否已经是成员
            from sqlalchemy import select
            result = await session.execute(
                select(ProjectMemberModel).where(
                    ProjectMemberModel.project_id == project_id,
                    ProjectMemberModel.user_id == user_id
                )
            )
            if result.scalar_one_or_none():
                logger.warning(f"User {user_id} is already member of project {project_id}")
                return False
            
            # 添加项目成员
            member = ProjectMemberModel(
                project_id=project_id,
                user_id=user_id,
                role_in_project=role_in_project,
                swimlane_role_id=swimlane_role_id,
                is_active=True
            )
            session.add(member)
            await session.commit()
            
            logger.info(f"Added member {user_id} to project {project_id}")
            return True
    
    @staticmethod
    async def remove_project_manager(project_id: str, user_id: str) -> bool:
        """
        移除项目经理
        
        Args:
            project_id: 项目ID
            user_id: 用户ID
            
        Returns:
            bool: 是否移除成功
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(ProjectManagerModel).where(
                    ProjectManagerModel.project_id == project_id,
                    ProjectManagerModel.user_id == user_id
                )
            )
            manager = result.scalar_one_or_none()
            
            if not manager:
                return False
            
            await session.delete(manager)
            await session.commit()
            
            logger.info(f"Removed manager {user_id} from project {project_id}")
            return True
    
    @staticmethod
    async def remove_project_member(project_id: str, user_id: str) -> bool:
        """
        移除项目成员
        
        Args:
            project_id: 项目ID
            user_id: 用户ID
            
        Returns:
            bool: 是否移除成功
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(ProjectMemberModel).where(
                    ProjectMemberModel.project_id == project_id,
                    ProjectMemberModel.user_id == user_id
                )
            )
            member = result.scalar_one_or_none()
            
            if not member:
                return False
            
            await session.delete(member)
            await session.commit()
            
            logger.info(f"Removed member {user_id} from project {project_id}")
            return True
    
    @staticmethod
    async def get_project_managers(project_id: str) -> List[dict]:
        """
        获取项目的所有项目经理
        
        Args:
            project_id: 项目ID
            
        Returns:
            List[dict]: 项目经理列表
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(ProjectManagerModel, UserModel)
                .join(UserModel, ProjectManagerModel.user_id == UserModel.user_id)
                .where(ProjectManagerModel.project_id == project_id)
            )
            
            managers = []
            for manager, user in result.all():
                managers.append({
                    "user_id": user.user_id,
                    "user_name": user.user_name,
                    "email": user.email,
                    "is_primary": manager.is_primary,
                    "assigned_at": manager.assigned_at.isoformat() if manager.assigned_at else None
                })
            
            return managers
    
    @staticmethod
    async def get_project_members(project_id: str) -> List[dict]:
        """
        获取项目的所有成员
        
        Args:
            project_id: 项目ID
            
        Returns:
            List[dict]: 成员列表
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(ProjectMemberModel, UserModel)
                .join(UserModel, ProjectMemberModel.user_id == UserModel.user_id)
                .where(
                    ProjectMemberModel.project_id == project_id,
                    ProjectMemberModel.is_active == True
                )
            )
            
            members = []
            for member, user in result.all():
                members.append({
                    "user_id": user.user_id,
                    "user_name": user.user_name,
                    "email": user.email,
                    "role_in_project": member.role_in_project,
                    "swimlane_role_id": member.swimlane_role_id,
                    "joined_at": member.joined_at.isoformat() if member.joined_at else None
                })
            
            return members


# 服务实例
project_permission_service = ProjectPermissionService()
