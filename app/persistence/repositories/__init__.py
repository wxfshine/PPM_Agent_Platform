"""
仓储包
导出所有仓储类
"""
from app.persistence.repositories.base_repository import BaseRepository
from app.persistence.repositories.project_repo import ProjectRepository
from app.persistence.repositories.user_repo import UserRepository
from app.persistence.repositories.iteration_repo import IterationRepository
from app.persistence.repositories.process_node_repo import ProcessNodeRepository
from app.persistence.repositories.swimlane_repo import (
    SwimlaneTemplateRepository,
    SwimlaneNodeRepository
)
from app.persistence.repositories.node_instance_repo import NodeInstanceRepository
from app.persistence.repositories.task_repo import TaskRepository
from app.persistence.repositories.permission_repo import (
    ProjectManagerRepository,
    ProjectMemberRepository
)
from app.persistence.repositories.schedule_config_repo import IterationScheduleConfigRepository
from app.persistence.repositories.extension_repo import (
    NodeTaskConfigRepository,
    TaskInstanceRepository
)

__all__ = [
    # 基础仓储
    "BaseRepository",
    
    # 业务仓储
    "ProjectRepository",
    "UserRepository",
    "IterationRepository",
    "ProcessNodeRepository",
    "SwimlaneTemplateRepository",
    "SwimlaneNodeRepository",
    "NodeInstanceRepository",
    "TaskRepository",
    "ProjectManagerRepository",
    "ProjectMemberRepository",
    "IterationScheduleConfigRepository",
    "NodeTaskConfigRepository",
    "TaskInstanceRepository",
]


# 仓储单例实例
def get_project_repo() -> ProjectRepository:
    """获取项目仓储实例"""
    return ProjectRepository()


def get_user_repo() -> UserRepository:
    """获取用户仓储实例"""
    return UserRepository()


def get_iteration_repo() -> IterationRepository:
    """获取迭代仓储实例"""
    return IterationRepository()


def get_process_node_repo() -> ProcessNodeRepository:
    """获取流程节点仓储实例"""
    return ProcessNodeRepository()


def get_swimlane_template_repo() -> SwimlaneTemplateRepository:
    """获取泳道图模板仓储实例"""
    return SwimlaneTemplateRepository()


def get_node_instance_repo() -> NodeInstanceRepository:
    """获取节点实例仓储实例"""
    return NodeInstanceRepository()


def get_task_repo() -> TaskRepository:
    """获取任务仓储实例"""
    return TaskRepository()


def get_project_manager_repo() -> ProjectManagerRepository:
    """获取项目经理仓储实例"""
    return ProjectManagerRepository()


def get_project_member_repo() -> ProjectMemberRepository:
    """获取项目成员仓储实例"""
    return ProjectMemberRepository()


def get_schedule_config_repo() -> IterationScheduleConfigRepository:
    """获取迭代周期配置仓储实例"""
    return IterationScheduleConfigRepository()


def get_node_task_config_repo() -> NodeTaskConfigRepository:
    """获取节点任务配置仓储实例"""
    return NodeTaskConfigRepository()


def get_task_instance_repo() -> TaskInstanceRepository:
    """获取任务实例仓储实例"""
    return TaskInstanceRepository()
