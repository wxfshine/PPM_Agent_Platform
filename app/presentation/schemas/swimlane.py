"""
泳道图相关模式
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class SwimlaneTemplateBase(BaseModel):
    """泳道图模板基础"""
    template_id: str = Field(..., description="模板ID")
    template_name: str = Field(..., description="模板名称")
    version: str = Field(default="1.0", description="版本号")
    description: Optional[str] = Field(None, description="描述")
    is_default: bool = Field(default=False, description="是否默认")


class SwimlaneTemplateCreate(SwimlaneTemplateBase):
    """创建泳道图模板"""
    meta: Dict[str, Any] = Field(..., description="元信息(中英文)")


class SwimlaneTemplateResponse(SwimlaneTemplateBase):
    """泳道图模板响应"""
    created_at: datetime
    updated_at: datetime
    meta: Dict[str, Any]
    
    class Config:
        from_attributes = True


class SwimlaneNodeInstanceBase(BaseModel):
    """泳道图节点实例基础"""
    instance_id: str = Field(..., description="实例ID")
    template_node_id: str = Field(..., description="模板节点ID")
    status: str = Field(default="planned", description="状态")
    assignee: Optional[str] = Field(None, description="负责人")


class SwimlaneNodeInstanceUpdate(BaseModel):
    """更新泳道图节点实例"""
    status: Optional[str] = Field(None, description="状态")
    assignee: Optional[str] = Field(None, description="负责人")
    completed_count: Optional[int] = Field(None, description="完成数量")
    total_count: Optional[int] = Field(None, description="总数量")


class SwimlaneNodeInstanceResponse(SwimlaneNodeInstanceBase):
    """泳道图节点实例响应"""
    iteration_id: str
    progress: float = Field(default=0.0, description="进度百分比")
    actual_start_time: Optional[datetime]
    actual_end_time: Optional[datetime]
    
    class Config:
        from_attributes = True


class SwimlaneStatusColor(BaseModel):
    """泳道图状态颜色"""
    status: str
    color: str
    label_zh: str
    label_en: str


# 预定义状态颜色
SWIMLANE_STATUS_COLORS = {
    "planned": {"color": "#808080", "label_zh": "计划中", "label_en": "Planned"},
    "active": {"color": "#0078D4", "label_zh": "进行中", "label_en": "Active"},
    "completed": {"color": "#107C10", "label_zh": "已完成", "label_en": "Completed"},
    "blocked": {"color": "#E81123", "label_zh": "已阻塞", "label_en": "Blocked"},
    "error": {"color": "#FF8C00", "label_zh": "异常", "label_en": "Error"},
}
