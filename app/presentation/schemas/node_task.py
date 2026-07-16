"""
节点任务配置相关Schema
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


# ============================================================
# 节点任务配置 Schema
# ============================================================

class NodeTaskConfigBase(BaseModel):
    """节点任务配置基础"""
    task_name: str = Field(..., description="任务名称")
    task_owner_role: Optional[str] = Field(None, description="任务所有人角色")
    importance: str = Field(default="medium", description="任务重要性: low/medium/high/critical")
    is_required: bool = Field(default=True, description="任务是否必须完成")
    completion_system: Optional[str] = Field(None, description="任务完成系统: tfs/outlook/email_imap/aliyun_uc/dev_env/manual_test/auto_test/other")
    completion_status_requirement: Optional[str] = Field(None, description="任务完成状态要求")
    # 邮箱配置
    email_use_default: bool = Field(default=True, description="是否使用项目默认邮箱")
    email_config_id: Optional[str] = Field(None, description="自定义邮箱配置ID")
    email_filter_keywords: Optional[str] = Field(None, description="邮件过滤关键词（逗号分隔）")
    email_folder: str = Field(default="INBOX", description="读取的邮件文件夹")

    email_parse_mode: str = Field(default="keyword", description="邮件解析模式: keyword(关键词)/template(结构化模板)")
    email_template_pattern: Optional[str] = Field(None, description="结构化模板规则JSON")
    email_status_mapping: Optional[str] = Field(None, description="状态值映射JSON，如{'已完成':'completed'}")

    check_location: Optional[str] = Field(None, description="任务检查地点（预留）")
    check_content: Optional[str] = Field(None, description="任务检查内容（预留）")

    task_order: int = Field(default=0, description="任务顺序")
    is_active: bool = Field(default=True, description="是否启用")


class NodeTaskConfigCreate(NodeTaskConfigBase):
    """创建节点任务配置"""
    project_id: str = Field(..., description="项目ID")
    template_id: str = Field(..., description="泳道图模板ID")
    node_id: str = Field(..., description="节点ID")


class NodeTaskConfigUpdate(BaseModel):
    """更新节点任务配置（所有字段可选）"""
    task_name: Optional[str] = Field(None, description="任务名称")
    task_owner_role: Optional[str] = Field(None, description="任务所有人角色")
    importance: Optional[str] = Field(None, description="任务重要性")
    is_required: Optional[bool] = Field(None, description="任务是否必须完成")
    completion_system: Optional[str] = Field(None, description="任务完成系统")
    completion_status_requirement: Optional[str] = Field(None, description="任务完成状态要求")
    email_use_default: Optional[bool] = Field(None, description="是否使用项目默认邮箱")
    email_config_id: Optional[str] = Field(None, description="自定义邮箱配置ID")
    email_filter_keywords: Optional[str] = Field(None, description="邮件过滤关键词")
    email_folder: Optional[str] = Field(None, description="邮件文件夹")
    email_parse_mode: Optional[str] = Field(None, description="邮件解析模式")
    email_template_pattern: Optional[str] = Field(None, description="结构化模板规则JSON")
    email_status_mapping: Optional[str] = Field(None, description="状态值映射JSON")
    check_location: Optional[str] = Field(None, description="任务检查地点")
    check_content: Optional[str] = Field(None, description="任务检查内容")
    task_order: Optional[int] = Field(None, description="任务顺序")
    is_active: Optional[bool] = Field(None, description="是否启用")


class NodeTaskConfigResponse(NodeTaskConfigBase):
    """节点任务配置响应"""
    config_id: str
    project_id: str
    template_id: str
    node_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============================================================
# 任务实例 Schema
# ============================================================

class TaskInstanceResponse(BaseModel):
    """任务实例响应"""
    instance_id: str
    project_id: str
    template_id: str
    node_id: str
    config_id: Optional[str] = None
    iteration_id: Optional[str] = None
    task_name: str
    task_owner: Optional[str] = None
    system_source: Optional[str] = None
    external_task_id: Optional[str] = None
    status: str
    planned_start_date: Optional[datetime] = None
    planned_end_date: Optional[datetime] = None
    actual_start_date: Optional[datetime] = None
    actual_end_date: Optional[datetime] = None
    collected_at: Optional[datetime] = None
    collector_type: Optional[str] = None
    raw_data: Optional[Any] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskInstanceUpdate(BaseModel):
    """更新任务实例（主要用于手动修改状态）"""
    status: Optional[str] = Field(None, description="任务状态: pending/in_progress/completed/blocked/cancelled")
    task_owner: Optional[str] = Field(None, description="任务所有人")
    actual_start_date: Optional[datetime] = Field(None, description="实际开始日期")
    actual_end_date: Optional[datetime] = Field(None, description="实际结束日期")


# ============================================================
# 节点进度 Schema
# ============================================================

class NodeProgressResponse(BaseModel):
    """节点进度响应"""
    node_id: str
    node_title: Optional[Any] = None
    role_id: Optional[str] = None
    stage_id: Optional[str] = None
    total_tasks: int = 0
    completed_tasks: int = 0
    in_progress_tasks: int = 0
    pending_tasks: int = 0
    blocked_tasks: int = 0
    status: str = "planned"  # planned/active/completed/blocked
    progress_percentage: float = 0.0
    tasks: List[TaskInstanceResponse] = []


# ============================================================
# 规则测试匹配 Schema
# ============================================================

class RuleTestRequest(BaseModel):
    """规则测试匹配请求"""
    config_id: str = Field(..., description="节点任务配置ID")
    iteration_id: Optional[str] = Field(None, description="限定迭代ID（可选，不传则测试所有邮件）")
    limit: int = Field(default=20, description="最多返回匹配数量")


class MatchedEmailInfo(BaseModel):
    """匹配到的邮件信息"""
    message_id: str
    subject: Optional[str] = None
    sender: Optional[str] = None
    received_time: Optional[datetime] = None
    body_preview: Optional[str] = None
    iteration_instance_id: Optional[str] = None
    matched_keywords: List[str] = []


class RuleTestResponse(BaseModel):
    """规则测试匹配响应"""
    config_id: str
    total_matched: int
    matched_emails: List[MatchedEmailInfo] = []
