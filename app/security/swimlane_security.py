"""
泳道图安全中心
泳道图访问控制、权限验证、操作审计
"""
from typing import Optional, List, Set
from loguru import logger

from app.persistence.models.user_model import UserRole
from app.persistence.models.permission_model import ProjectManagerModel, ProjectMemberModel
from app.config import settings


class SwimlanePermission:
    """泳道图权限枚举"""
    # 模板管理权限
    TEMPLATE_CREATE = "swimlane:template:create"
    TEMPLATE_READ = "swimlane:template:read"
    TEMPLATE_UPDATE = "swimlane:template:update"
    TEMPLATE_DELETE = "swimlane:template:delete"
    
    # 项目泳道图权限
    PROJECT_SWIMLANE_ASSIGN = "swimlane:project:assign"
    PROJECT_SWIMLANE_VIEW = "swimlane:project:view"
    PROJECT_SWIMLANE_CONFIG = "swimlane:project:config"
    
    # 节点实例管理权限
    INSTANCE_CREATE = "swimlane:instance:create"
    INSTANCE_UPDATE = "swimlane:instance:update"
    INSTANCE_DELETE = "swimlane:instance:delete"
    INSTANCE_STATUS_CHANGE = "swimlane:instance:status"
    
    # 泳道图角色配置权限
    ROLE_CONFIG = "swimlane:role:config"
    ROLE_ASSIGN = "swimlane:role:assign"


class SwimlanePermissionMapper:
    """泳道图权限映射"""
    
    # 基于系统角色的泳道图权限
    ROLE_SWIMLANE_PERMISSIONS = {
        UserRole.ADMIN: {
            SwimlanePermission.TEMPLATE_CREATE,
            SwimlanePermission.TEMPLATE_READ,
            SwimlanePermission.TEMPLATE_UPDATE,
            SwimlanePermission.TEMPLATE_DELETE,
            SwimlanePermission.PROJECT_SWIMLANE_ASSIGN,
            SwimlanePermission.PROJECT_SWIMLANE_VIEW,
            SwimlanePermission.PROJECT_SWIMLANE_CONFIG,
            SwimlanePermission.INSTANCE_CREATE,
            SwimlanePermission.INSTANCE_UPDATE,
            SwimlanePermission.INSTANCE_DELETE,
            SwimlanePermission.INSTANCE_STATUS_CHANGE,
            SwimlanePermission.ROLE_CONFIG,
            SwimlanePermission.ROLE_ASSIGN,
        },
        UserRole.PM: {
            SwimlanePermission.TEMPLATE_CREATE,
            SwimlanePermission.TEMPLATE_READ,
            SwimlanePermission.TEMPLATE_UPDATE,
            SwimlanePermission.TEMPLATE_DELETE,
            SwimlanePermission.PROJECT_SWIMLANE_VIEW,
            SwimlanePermission.PROJECT_SWIMLANE_CONFIG,
            SwimlanePermission.INSTANCE_CREATE,
            SwimlanePermission.INSTANCE_UPDATE,
            SwimlanePermission.INSTANCE_STATUS_CHANGE,
            SwimlanePermission.ROLE_ASSIGN,
        },
        UserRole.MEMBER: {
            SwimlanePermission.TEMPLATE_READ,
            SwimlanePermission.PROJECT_SWIMLANE_VIEW,
            SwimlanePermission.INSTANCE_UPDATE,
        },
    }


class SwimlaneSecurityCenter:
    """
    泳道图安全中心
    提供泳道图相关的权限验证和操作审计
    """
    
    @staticmethod
    def check_swimlane_permission(
        user_role: UserRole,
        required_permission: SwimlanePermission
    ) -> bool:
        """
        检查泳道图权限
        
        Args:
            user_role: 用户角色
            required_permission: 需要的权限
            
        Returns:
            bool: 是否有权限
        """
        role_permissions = SwimlanePermissionMapper.ROLE_SWIMLANE_PERMISSIONS.get(user_role, set())
        return required_permission in role_permissions
    
    @staticmethod
    async def can_access_project_swimlane(
        session,
        user_id: str,
        project_id: str
    ) -> bool:
        """
        检查用户是否有权限访问项目泳道图
        
        Args:
            session: 数据库会话
            user_id: 用户ID
            project_id: 项目ID
            
        Returns:
            bool: 是否有权限
        """
        from app.persistence.repositories.permission_repo import (
            ProjectManagerRepository,
            ProjectMemberRepository
        )
        from sqlalchemy import select
        from app.persistence.models.user_model import UserModel
        
        try:
            # 获取用户角色
            result = await session.execute(
                select(UserModel).where(
                    UserModel.user_id == user_id,
                    UserModel.is_deleted == False
                )
            )
            user = result.scalar_one_or_none()
            
            if not user:
                return False
            
            # 管理员可以访问所有
            if user.role_level == UserRole.ADMIN:
                return True
            
            # PM检查
            if user.role_level == UserRole.PM:
                pm_repo = ProjectManagerRepository()
                return await pm_repo.is_pm_of_project(session, project_id, user_id)
            
            # 成员检查
            member_repo = ProjectMemberRepository()
            return await member_repo.is_member_of_project(session, project_id, user_id)
            
        except Exception as e:
            logger.error(f"Failed to check project swimlane access: {str(e)}")
            return False
    
    @staticmethod
    async def can_modify_swimlane_template(
        session,
        user_id: str,
        template_id: str
    ) -> bool:
        """
        检查用户是否有权限修改泳道图模板
        
        Args:
            session: 数据库会话
            user_id: 用户ID
            template_id: 模板ID
            
        Returns:
            bool: 是否有权限
        """
        from app.persistence.repositories.swimlane_repo import SwimlaneTemplateRepository
        from sqlalchemy import select
        from app.persistence.models.user_model import UserModel
        
        try:
            # 获取用户角色
            result = await session.execute(
                select(UserModel).where(
                    UserModel.user_id == user_id,
                    UserModel.is_deleted == False
                )
            )
            user = result.scalar_one_or_none()
            
            if not user:
                return False
            
            # 管理员可以修改所有模板
            if user.role_level == UserRole.ADMIN:
                return True
            
            # 其他用户不能修改模板
            return False
            
        except Exception as e:
            logger.error(f"Failed to check template modification permission: {str(e)}")
            return False
    
    @staticmethod
    async def can_manage_node_instance(
        session,
        user_id: str,
        instance_id: str
    ) -> bool:
        """
        检查用户是否有权限管理节点实例
        
        Args:
            session: 数据库会话
            user_id: 用户ID
            instance_id: 实例ID
            
        Returns:
            bool: 是否有权限
        """
        from app.persistence.repositories.node_instance_repo import NodeInstanceRepository
        from sqlalchemy import select
        from app.persistence.models.user_model import UserModel
        
        try:
            # 获取用户角色
            result = await session.execute(
                select(UserModel).where(
                    UserModel.user_id == user_id,
                    UserModel.is_deleted == False
                )
            )
            user = result.scalar_one_or_none()
            
            if not user:
                return False
            
            # 管理员可以管理所有实例
            if user.role_level == UserRole.ADMIN:
                return True
            
            # 获取实例信息
            instance_repo = NodeInstanceRepository()
            instance = await instance_repo.get_by_instance_id(session, instance_id)
            
            if not instance:
                return False
            
            # 获取项目ID
            iteration_id = instance.iteration_id
            
            # 检查用户是否是项目PM或成员
            if user.role_level == UserRole.PM:
                pm_repo = ProjectManagerRepository()
                return await pm_repo.is_pm_of_project(session, iteration_id, user_id)
            
            if user.role_level == UserRole.MEMBER:
                member_repo = ProjectMemberRepository()
                return await member_repo.is_member_of_project(session, iteration_id, user_id)
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to check node instance management permission: {str(e)}")
            return False
    
    @staticmethod
    def check_max_pm_constraint(
        current_pm_count: int,
        action: str = "add"
    ) -> bool:
        """
        检查PM最大数量约束
        
        Args:
            current_pm_count: 当前PM数量
            action: 操作类型 (add/remove)
            
        Returns:
            bool: 是否满足约束
        """
        max_pms = settings.security.max_pms_per_project
        
        if action == "add":
            return current_pm_count < max_pms
        else:
            return True
    
    @staticmethod
    def log_swimlane_operation(
        operation: str,
        user_id: str,
        resource_type: str,
        resource_id: str,
        details: dict = None
    ):
        """
        记录泳道图操作日志
        
        Args:
            operation: 操作类型
            user_id: 用户ID
            resource_type: 资源类型
            resource_id: 资源ID
            details: 详细信息
        """
        from app.security.audit_log import audit_logger, AuditOperationType
        
        # 映射操作类型
        operation_mapping = {
            "template_create": AuditOperationType.CONFIG_UPDATE,
            "template_update": AuditOperationType.CONFIG_UPDATE,
            "instance_create": AuditOperationType.NODE_CREATE,
            "instance_update": AuditOperationType.NODE_UPDATE,
            "instance_status_change": AuditOperationType.NODE_STATUS_CHANGE,
        }
        
        audit_type = operation_mapping.get(operation, AuditOperationType.CONFIG_UPDATE)
        
        audit_logger.log_write_operation(
            operation_type=f"SWIMLANE_{audit_type}",
            operator=user_id,
            content={
                "resource_type": resource_type,
                "resource_id": resource_id,
                "details": details or {}
            }
        )


# 全局泳道图安全中心
swimlane_security_center = SwimlaneSecurityCenter()
