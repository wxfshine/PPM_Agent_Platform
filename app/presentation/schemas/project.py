"""
项目相关模式
"""
from typing import Optional, List
from pydantic import BaseModel, Field
from datetime import datetime


class ProjectBase(BaseModel):
    """项目基础"""
    project_id: str = Field(..., description="项目ID")
    project_name: str = Field(..., description="项目名称")
    owner: str = Field(..., description="项目负责人")
    status: str = Field(default="not_started", description="项目状态")


class ProjectCreate(ProjectBase):
    """创建项目"""
    project_desc: Optional[str] = Field(None, description="项目描述")
    tfs_project: Optional[str] = Field(None, description="TFS项目标识")
    default_template_id: Optional[str] = Field(None, description="默认泳道图模板ID")


class ProjectUpdate(BaseModel):
    """更新项目"""
    project_name: Optional[str] = None
    project_desc: Optional[str] = None
    owner: Optional[str] = None
    status: Optional[str] = None
    tfs_project: Optional[str] = None


class ProjectResponse(ProjectBase):
    """项目响应"""
    project_desc: Optional[str]
    tfs_project: Optional[str]
    default_template_id: Optional[str]
    swimlane_version: int = Field(default=1)
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class IterationBase(BaseModel):
    """迭代基础"""
    iteration_id: str = Field(..., description="迭代ID")
    project_id: str = Field(..., description="项目ID")
    iteration_name: str = Field(..., description="迭代名称")
    owner: str = Field(..., description="负责人")


class IterationCreate(IterationBase):
    """创建迭代"""
    iteration_desc: Optional[str] = None
    start_date: datetime
    end_date: datetime
    template_id: Optional[str] = None


class IterationUpdate(BaseModel):
    """更新迭代"""
    iteration_name: Optional[str] = None
    iteration_desc: Optional[str] = None
    owner: Optional[str] = None
    status: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


class IterationResponse(IterationBase):
    """迭代响应"""
    iteration_desc: Optional[str]
    status: str
    start_date: datetime
    end_date: datetime
    sprint_number: Optional[int]
    swimlane_version: int = Field(default=1)
    created_at: datetime
    
    class Config:
        from_attributes = True


class IterationProgressResponse(BaseModel):
    """迭代进度响应"""
    iteration_id: str
    iteration_name: str
    status: str
    progress: float = Field(description="进度百分比")
    total_nodes: int
    completed_nodes: int
    in_progress_nodes: int
    blocked_nodes: int
    not_started_nodes: int
    remaining_days: int
