"""
项目服务
项目创建、迭代管理、人员分配
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from loguru import logger

from app.persistence.db_connect import db_manager
from app.persistence.repositories import (
    ProjectRepository,
    IterationRepository,
    ProjectManagerRepository,
    ProjectMemberRepository,
    IterationScheduleConfigRepository
)
from app.persistence.models.core_model import ProjectModel, ProjectStatus, IterationStatus
from app.persistence.models.user_model import UserRole
from app.security.swimlane_security import swimlane_security_center


class ProjectService:
    """
    项目服务
    提供项目相关的业务逻辑
    """
    
    def __init__(self):
        self.project_repo = ProjectRepository()
        self.iteration_repo = IterationRepository()
        self.pm_repo = ProjectManagerRepository()
        self.member_repo = ProjectMemberRepository()
        self.schedule_config_repo = IterationScheduleConfigRepository()
    
    async def create_project(
        self,
        project_id: str,
        project_name: str,
        owner: str,
        description: str = None,
        tfs_project: str = None,
        created_by: str = None
    ) -> ProjectModel:
        """
        创建项目
        
        Args:
            project_id: 项目ID
            project_name: 项目名称
            owner: 负责人
            description: 描述
            tfs_project: TFS项目标识
            created_by: 创建人
            
        Returns:
            ProjectModel: 创建的项目
        """
        async with db_manager.get_session_factory()() as session:
            # 检查是否已存在
            existing = await self.project_repo.get_by_project_id(session, project_id)
            if existing:
                raise ValueError(f"Project {project_id} already exists")
            
            # 创建项目
            project = await self.project_repo.create(
                session,
                project_id=project_id,
                project_name=project_name,
                owner=owner,
                project_desc=description,
                status=ProjectStatus.NOT_STARTED,
                tfs_project=tfs_project,
                created_by=created_by
            )
            
            # 创建默认月度迭代配置
            from app.persistence.models.core_model import ScheduleType
            schedule_config = await self.schedule_config_repo.create(
                session,
                config_id=f"schedule_{project_id}",
                project_id=project_id,
                schedule_type=ScheduleType.MONTHLY,
                start_date=datetime.now(),
                iteration_count=12,
                custom_interval_days=None
            )
            
            await session.commit()
            logger.info(f"Project created: {project_id}")
            
            return project
    
    async def assign_pm(
        self,
        project_id: str,
        user_id: str,
        assigned_by: str = None,
        is_primary: bool = False
    ) -> bool:
        """
        分配项目经理
        
        Args:
            project_id: 项目ID
            user_id: 用户ID
            assigned_by: 指派人
            is_primary: 是否主要PM
            
        Returns:
            bool: 是否成功
        """
        async with db_manager.get_session_factory()() as session:
            # 检查当前PM数量
            current_count = await self.pm_repo.count_by_project(session, project_id)
            
            # 检查约束
            if not swimlane_security_center.check_max_pm_constraint(current_count, "add"):
                raise ValueError(f"Maximum PM count ({3}) reached for project {project_id}")
            
            # 检查是否已是PM
            if await self.pm_repo.is_pm_of_project(session, project_id, user_id):
                raise ValueError(f"User {user_id} is already a PM of project {project_id}")
            
            # 创建PM关联
            await self.pm_repo.create(
                session,
                project_id=project_id,
                user_id=user_id,
                assigned_by=assigned_by,
                is_primary=is_primary
            )
            
            await session.commit()
            logger.info(f"PM {user_id} assigned to project {project_id}")
            return True
    
    async def assign_member(
        self,
        project_id: str,
        user_id: str,
        role_in_project: str,
        swimlane_role_id: str = None
    ) -> bool:
        """
        分配项目成员
        
        Args:
            project_id: 项目ID
            user_id: 用户ID
            role_in_project: 项目角色
            swimlane_role_id: 泳道图角色ID
            
        Returns:
            bool: 是否成功
        """
        async with db_manager.get_session_factory()() as session:
            # 检查是否已是成员
            if await self.member_repo.is_member_of_project(session, project_id, user_id):
                raise ValueError(f"User {user_id} is already a member of project {project_id}")
            
            # 创建成员关联
            await self.member_repo.create(
                session,
                project_id=project_id,
                user_id=user_id,
                role_in_project=role_in_project,
                swimlane_role_id=swimlane_role_id
            )
            
            await session.commit()
            logger.info(f"Member {user_id} assigned to project {project_id}")
            return True
    
    async def get_project_details(self, project_id: str) -> Optional[Dict[str, Any]]:
        """获取项目详情"""
        async with db_manager.get_session_factory()() as session:
            project = await self.project_repo.get_by_project_id(session, project_id)
            if not project:
                return None
            
            # 获取迭代列表
            iterations = await self.iteration_repo.get_by_project_id(session, project_id)
            
            # 获取PM列表
            pms = await self.pm_repo.get_by_project(session, project_id)
            
            # 获取成员列表
            members = await self.member_repo.get_by_project(session, project_id)
            
            return {
                "project": project,
                "iterations": iterations,
                "project_managers": pms,
                "project_members": members
            }
    
    async def get_user_projects(self, user_id: str, role: UserRole = None) -> List[Dict[str, Any]]:
        """获取用户参与的项目"""
        async with db_manager.get_session_factory()() as session:
            projects = []
            
            if role == UserRole.PM:
                pm_records = await self.pm_repo.get_user_projects(session, user_id)
                for pm in pm_records:
                    project = await self.project_repo.get_by_project_id(session, pm.project_id)
                    if project:
                        projects.append({
                            "project": project,
                            "role": "pm",
                            "is_primary": pm.is_primary
                        })
            elif role == UserRole.MEMBER:
                member_records = await self.member_repo.get_user_projects(session, user_id)
                for member in member_records:
                    project = await self.project_repo.get_by_project_id(session, member.project_id)
                    if project:
                        projects.append({
                            "project": project,
                            "role": member.role_in_project,
                            "swimlane_role_id": member.swimlane_role_id
                        })
            
            return projects


# 全局服务实例
project_service = ProjectService()
