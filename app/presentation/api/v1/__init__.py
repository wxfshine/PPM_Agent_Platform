"""
API v1 模块
"""
from app.presentation.api.v1.swimlane import router as swimlane_router
from app.presentation.api.v1.user import router as user_router
from app.presentation.api.v1.project import router as project_router
from app.presentation.api.v1.iteration import router as iteration_router
from app.presentation.api.v1.task import router as task_router
from app.presentation.api.v1.board import router as board_router
from app.presentation.api.v1.project_config import router as project_config_router
from app.presentation.api.v1.email_config import router as email_config_router
from app.presentation.api.v1.iteration_instance import router as iteration_instance_router
from app.presentation.api.v1.node_task import router as node_task_router

__all__ = [
    "swimlane_router",
    "user_router",
    "project_router",
    "iteration_router",
    "task_router",
    "board_router",
    "project_config_router",
    "email_config_router",
    "iteration_instance_router",
    "node_task_router",
]
