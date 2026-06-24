"""
schemas模块
"""
from app.presentation.schemas.common import (
    BaseResponse,
    PaginatedResponse,
    ErrorResponse
)

from app.presentation.schemas.swimlane import (
    SwimlaneTemplateCreate,
    SwimlaneTemplateResponse,
    SwimlaneNodeInstanceUpdate,
    SwimlaneNodeInstanceResponse,
    SWIMLANE_STATUS_COLORS
)

from app.presentation.schemas.project import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    IterationCreate,
    IterationUpdate,
    IterationResponse,
    IterationProgressResponse
)

__all__ = [
    # 通用
    "BaseResponse",
    "PaginatedResponse",
    "ErrorResponse",
    
    # 泳道图
    "SwimlaneTemplateCreate",
    "SwimlaneTemplateResponse",
    "SwimlaneNodeInstanceUpdate",
    "SwimlaneNodeInstanceResponse",
    "SWIMLANE_STATUS_COLORS",
    
    # 项目
    "ProjectCreate",
    "ProjectUpdate",
    "ProjectResponse",
    "IterationCreate",
    "IterationUpdate",
    "IterationResponse",
    "IterationProgressResponse",
]
