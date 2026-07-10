"""
核心业务数据模型
项目、迭代、节点相关模型
"""
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, Boolean, Text, Float, ForeignKey, Enum as SQLEnum, func
from datetime import datetime
from typing import Optional, List, TYPE_CHECKING
import enum

from app.persistence.models.base_model import BaseModel

# 为了避免循环导入，在类型检查时导入
if TYPE_CHECKING:
    from app.persistence.models.swimlane_model import SwimlaneNodeModel
    from app.persistence.models.extension_model import (
        SwimlaneNodeInstanceModel,
        TaskProgressModel,
        RiskRecordModel,
        ApprovalRecordModel,
        TFSSyncLogModel,
        NodeTaskConfigModel,
        TaskInstanceModel,
        ProjectEmailConfigModel,
        EmailRawMessageModel
    )


class NodeStatusHistoryModel(BaseModel):
    """
    节点状态历史模型
    
    属性:
        node_id: 节点ID
        old_status: 原状态
        new_status: 新状态
        change_reason: 变更原因
        changed_by: 变更人
    """
    
    __tablename__ = "node_status_history"
    
    # 节点信息
    node_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("process_node.node_id"), 
        nullable=False, 
        index=True,
        comment="节点ID"
    )
    
    # 状态变更
    old_status: Mapped[Optional[str]] = mapped_column(String(32), comment="原状态")
    new_status: Mapped[str] = mapped_column(String(32), nullable=False, comment="新状态")
    
    # 变更信息
    change_reason: Mapped[Optional[str]] = mapped_column(Text, comment="变更原因")
    changed_by: Mapped[Optional[str]] = mapped_column(String(50), comment="变更人")
    change_time: Mapped[datetime] = mapped_column(DateTime, default=func.now(), comment="变更时间")
    
    # 关系
    node: Mapped["ProcessNodeModel"] = relationship("ProcessNodeModel", back_populates="status_history")
    
    def __repr__(self) -> str:
        return f"<NodeStatusHistoryModel(node_id='{self.node_id}', old_status='{self.old_status}', new_status='{self.new_status}')>"


class ProjectStatus(str, enum.Enum):
    """项目状态"""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ON_HOLD = "on_hold"


class ScheduleType(str, enum.Enum):
    """迭代类型"""
    WEEKLY = "weekly"      # 自然周
    MONTHLY = "monthly"    # 自然月
    YEARLY = "yearly"      # 自然年
    CUSTOM = "custom"      # 自定义


class IterationScheduleConfigModel(BaseModel):
    """
    迭代周期配置模型（已迁移到泳道图模板级别）
    
    注意：此表已弃用，迭代配置字段已迁移到 swimlane_template 表。
    保留此表用于向后兼容和历史数据查询。
    
    属性:
        config_id: 配置ID
        template_id: 泳道图模板ID（新增）
        project_id: 项目ID（旧字段，已弃用）
        schedule_type: 迭代类型（weekly/monthly/yearly/custom）
        start_date: 迭代开始日期
        iteration_count: 迭代周期数
        custom_interval_days: 自定义间隔天数
        is_active: 是否启用
    """
    
    __tablename__ = "iteration_schedule_config"
    
    config_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="配置ID")
    
    # 新增：关联到泳道图模板
    template_id: Mapped[Optional[str]] = mapped_column(
        String(50),
        ForeignKey("swimlane_template.template_id"),
        nullable=True,
        index=True,
        comment="泳道图模板ID"
    )
    
    # 旧字段：项目ID（已弃用，保留用于向后兼容）
    project_id: Mapped[Optional[str]] = mapped_column(
        String(50), 
        ForeignKey("project.project_id"), 
        nullable=True, 
        index=True,
        comment="项目ID（已弃用）"
    )
    
    # 迭代配置
    schedule_type: Mapped[ScheduleType] = mapped_column(
        SQLEnum(ScheduleType), 
        nullable=False, 
        comment="迭代类型"
    )
    start_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="迭代开始日期")
    iteration_count: Mapped[int] = mapped_column(Integer, default=12, comment="迭代周期数")
    custom_interval_days: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="自定义间隔天数")
    
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")
    
    # 关系
    template: Mapped[Optional["SwimlaneTemplateModel"]] = relationship(
        "SwimlaneTemplateModel", 
        back_populates="schedule_config"
    )
    project: Mapped[Optional["ProjectModel"]] = relationship("ProjectModel", back_populates="schedule_configs")
    
    def __repr__(self) -> str:
        return f"<IterationScheduleConfigModel(config_id='{self.config_id}', template_id='{self.template_id}', type='{self.schedule_type}')>"


class ProjectModel(BaseModel):
    """
    项目模型
    
    属性:
        project_id: 项目ID
        project_name: 项目名称
        project_desc: 项目描述
        owner: 项目负责人
        status: 项目状态
        start_date: 开始日期
        end_date: 结束日期
        tfs_project: TFS项目标识
    """
    
    __tablename__ = "project"
    
    # 基本信息
    project_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="项目ID")
    project_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="项目名称")
    project_desc: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="项目描述")
    owner: Mapped[str] = mapped_column(String(50), nullable=False, comment="项目负责人")
    
    # 状态和时间
    status: Mapped[ProjectStatus] = mapped_column(
        SQLEnum(ProjectStatus), 
        default=ProjectStatus.NOT_STARTED, 
        comment="项目状态"
    )
    start_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="开始日期")
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="结束日期")
    
    # TFS集成
    tfs_project: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="TFS项目标识")
    
    # 泳道图关联
    default_template_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True, comment="默认泳道图模板ID")
    swimlane_version: Mapped[Optional[int]] = mapped_column(Integer, default=1, comment="泳道图版本")
    
    # 关系
    iterations: Mapped[List["MonthlyIterationModel"]] = relationship(
        "MonthlyIterationModel",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    managers: Mapped[List["ProjectManagerModel"]] = relationship(
        "ProjectManagerModel",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    members: Mapped[List["ProjectMemberModel"]] = relationship(
        "ProjectMemberModel",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    swimlane_associations: Mapped[List["ProjectSwimlaneModel"]] = relationship(
        "ProjectSwimlaneModel",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    schedule_configs: Mapped[List["IterationScheduleConfigModel"]] = relationship(
        "IterationScheduleConfigModel",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    
    # 新增关系：项目专属的泳道图模板
    swimlane_templates: Mapped[List["SwimlaneTemplateModel"]] = relationship(
        "SwimlaneTemplateModel",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    
    # 新增关系：节点任务配置
    node_task_configs: Mapped[List["NodeTaskConfigModel"]] = relationship(
        "NodeTaskConfigModel",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    
    # 新增关系：任务实例
    task_instances: Mapped[List["TaskInstanceModel"]] = relationship(
        "TaskInstanceModel",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    
    # 新增关系：项目邮箱配置
    email_configs: Mapped[List["ProjectEmailConfigModel"]] = relationship(
        "ProjectEmailConfigModel",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    
    # 新增关系：邮件原始数据
    email_messages: Mapped[List["EmailRawMessageModel"]] = relationship(
        "EmailRawMessageModel",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<ProjectModel(project_id='{self.project_id}', project_name='{self.project_name}', status='{self.status}')>"


class TaskProgressModel(BaseModel):
    """
    任务进度模型
    
    属性:
        node_id: 节点ID
        total_tasks: 总任务数
        completed_tasks: 已完成任务数
        progress_percentage: 进度百分比
    """
    
    __tablename__ = "task_progress"
    
    # 节点信息
    node_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("process_node.node_id"), 
        nullable=False, 
        unique=True,
        comment="节点ID"
    )
    
    # 进度信息
    total_tasks: Mapped[int] = mapped_column(Integer, default=0, comment="总任务数")
    completed_tasks: Mapped[int] = mapped_column(Integer, default=0, comment="已完成任务数")
    progress_percentage: Mapped[float] = mapped_column(Float, default=0.0, comment="进度百分比")
    
    # 更新时间
    last_update_time: Mapped[datetime] = mapped_column(DateTime, default=func.now(), onupdate=func.now(), comment="最后更新时间")
    
    # 关系
    node: Mapped["ProcessNodeModel"] = relationship("ProcessNodeModel", back_populates="progress")
    
    def __repr__(self) -> str:
        return f"<TaskProgressModel(node_id='{self.node_id}', progress='{self.progress_percentage}%')>"


class RiskLevel(str, enum.Enum):
    """风险等级"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskStatus(str, enum.Enum):
    """风险状态"""
    IDENTIFIED = "identified"
    ASSESSED = "assessed"
    MITIGATING = "mitigating"
    RESOLVED = "resolved"
    ACCEPTED = "accepted"


class RiskRecordModel(BaseModel):
    """
    风险记录模型
    
    属性:
        node_id: 节点ID
        risk_title: 风险标题
        risk_level: 风险等级
        risk_status: 风险状态
        probability: 发生概率
        impact: 影响程度
        mitigation_plan: 缓解计划
        owner: 负责人
    """
    
    __tablename__ = "risk_record"
    
    # 节点信息
    node_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("process_node.node_id"), 
        nullable=False, 
        index=True,
        comment="节点ID"
    )
    
    # 风险信息
    risk_title: Mapped[str] = mapped_column(String(200), nullable=False, comment="风险标题")
    risk_desc: Mapped[Optional[str]] = mapped_column(Text, comment="风险描述")
    risk_level: Mapped[RiskLevel] = mapped_column(SQLEnum(RiskLevel), default=RiskLevel.MEDIUM, comment="风险等级")
    risk_status: Mapped[RiskStatus] = mapped_column(SQLEnum(RiskStatus), default=RiskStatus.IDENTIFIED, comment="风险状态")
    
    # 评估信息
    probability: Mapped[Optional[float]] = mapped_column(Float, comment="发生概率（0-1）")
    impact: Mapped[Optional[float]] = mapped_column(Float, comment="影响程度（0-1）")
    
    # 缓解计划
    mitigation_plan: Mapped[Optional[str]] = mapped_column(Text, comment="缓解计划")
    contingency_plan: Mapped[Optional[str]] = mapped_column(Text, comment="应急计划")
    
    # 负责人
    owner: Mapped[Optional[str]] = mapped_column(String(50), comment="负责人")
    
    # 关系
    node: Mapped["ProcessNodeModel"] = relationship("ProcessNodeModel", back_populates="risks")
    
    def __repr__(self) -> str:
        return f"<RiskRecordModel(risk_title='{self.risk_title}', level='{self.risk_level}')>"


class ApprovalType(str, enum.Enum):
    """审批类型"""
    NODE_APPROVAL = "node_approval"
    MILESTONE_APPROVAL = "milestone_approval"
    DELIVERY_APPROVAL = "delivery_approval"
    CHANGE_APPROVAL = "change_approval"


class ApprovalStatus(str, enum.Enum):
    """审批状态"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    CANCELLED = "cancelled"


class ApprovalRecordModel(BaseModel):
    """
    审批记录模型
    
    属性:
        node_id: 节点ID
        approval_type: 审批类型
        approval_title: 审批标题
        approval_status: 审批状态
        approver: 审批人
        approval_comment: 审批意见
    """
    
    __tablename__ = "approval_record"
    
    # 节点信息
    node_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("process_node.node_id"), 
        nullable=False, 
        index=True,
        comment="节点ID"
    )
    
    # 审批信息
    approval_type: Mapped[ApprovalType] = mapped_column(SQLEnum(ApprovalType), nullable=False, comment="审批类型")
    approval_title: Mapped[str] = mapped_column(String(200), nullable=False, comment="审批标题")
    approval_desc: Mapped[Optional[str]] = mapped_column(Text, comment="审批描述")
    approval_status: Mapped[ApprovalStatus] = mapped_column(SQLEnum(ApprovalStatus), default=ApprovalStatus.PENDING, comment="审批状态")
    
    # 审批人信息
    approver: Mapped[Optional[str]] = mapped_column(String(50), comment="审批人")
    approval_time: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="审批时间")
    approval_comment: Mapped[Optional[str]] = mapped_column(Text, comment="审批意见")
    
    # 申请人信息
    applicant: Mapped[Optional[str]] = mapped_column(String(50), comment="申请人")
    apply_time: Mapped[datetime] = mapped_column(DateTime, default=func.now(), comment="申请时间")
    
    # 关系
    node: Mapped["ProcessNodeModel"] = relationship("ProcessNodeModel", back_populates="approvals")
    
    def __repr__(self) -> str:
        return f"<ApprovalRecordModel(approval_title='{self.approval_title}', status='{self.approval_status}')>"


class SyncType(str, enum.Enum):
    """同步类型"""
    PULL = "pull"
    PUSH = "push"


class SyncStatus(str, enum.Enum):
    """同步状态"""
    SUCCESS = "success"
    FAILED = "failed"
    PARTIAL = "partial"


class TFSSyncLogModel(BaseModel):
    """
    TFS同步日志模型
    
    属性:
        node_id: 节点ID
        sync_type: 同步类型
        tfs_work_item_id: TFS工作项ID
        sync_status: 同步状态
        sync_result: 同步结果
        error_message: 错误信息
    """
    
    __tablename__ = "tfs_sync_log"
    
    # 节点信息
    node_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("process_node.node_id"), 
        nullable=False, 
        index=True,
        comment="节点ID"
    )
    
    # 同步信息
    sync_type: Mapped[SyncType] = mapped_column(SQLEnum(SyncType), nullable=False, comment="同步类型")
    tfs_work_item_id: Mapped[Optional[str]] = mapped_column(String(50), comment="TFS工作项ID")
    sync_status: Mapped[SyncStatus] = mapped_column(SQLEnum(SyncStatus), nullable=False, comment="同步状态")
    
    # 同步详情
    sync_data: Mapped[Optional[str]] = mapped_column(Text, comment="同步数据")
    sync_result: Mapped[Optional[str]] = mapped_column(Text, comment="同步结果")
    error_message: Mapped[Optional[str]] = mapped_column(Text, comment="错误信息")
    
    # 同步时间
    sync_time: Mapped[datetime] = mapped_column(DateTime, default=func.now(), comment="同步时间")
    
    # 关系
    node: Mapped["ProcessNodeModel"] = relationship("ProcessNodeModel", back_populates="sync_logs")
    
    def __repr__(self) -> str:
        return f"<TFSSyncLogModel(node_id='{self.node_id}', sync_status='{self.sync_status}')>"


class IterationStatus(str, enum.Enum):
    """迭代状态"""
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ON_HOLD = "on_hold"


class MonthlyIterationModel(BaseModel):
    """
    月度迭代模型
    
    属性:
        iteration_id: 迭代ID
        project_id: 项目ID
        iteration_name: 迭代名称
        iteration_desc: 迭代描述
        owner: 迭代负责人
        status: 迭代状态
        start_date: 开始日期
        end_date: 结束日期
        sprint_number: 冲刺编号
    """
    
    __tablename__ = "monthly_iteration"
    
    # 基本信息
    iteration_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="迭代ID")
    project_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("project.project_id"), 
        nullable=False, 
        comment="项目ID"
    )
    iteration_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="迭代名称")
    iteration_desc: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="迭代描述")
    owner: Mapped[str] = mapped_column(String(50), nullable=False, comment="迭代负责人")
    
    # 状态和时间
    status: Mapped[IterationStatus] = mapped_column(
        SQLEnum(IterationStatus), 
        default=IterationStatus.NOT_STARTED, 
        comment="迭代状态"
    )
    start_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="开始日期")
    end_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="结束日期")
    sprint_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="冲刺编号")
    
    # 关系
    project: Mapped["ProjectModel"] = relationship("ProjectModel", back_populates="iterations")
    nodes: Mapped[List["ProcessNodeModel"]] = relationship(
        "ProcessNodeModel",
        back_populates="iteration",
        cascade="all, delete-orphan"
    )
    node_instances: Mapped[List["SwimlaneNodeInstanceModel"]] = relationship(
        "SwimlaneNodeInstanceModel",
        back_populates="iteration",
        cascade="all, delete-orphan"
    )
    tasks: Mapped[List["TaskModel"]] = relationship(
        "TaskModel",
        back_populates="iteration",
        cascade="all, delete-orphan"
    )
    # 新增关系：任务实例
    task_instances: Mapped[List["TaskInstanceModel"]] = relationship(
        "TaskInstanceModel",
        back_populates="iteration",
        cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<MonthlyIterationModel(iteration_id='{self.iteration_id}', iteration_name='{self.iteration_name}')>"


class NodeType(str, enum.Enum):
    """节点类型"""
    REQUIREMENT = "requirement"
    DEVELOPMENT = "development"
    TESTING = "testing"
    DEPLOYMENT = "deployment"
    REVIEW = "review"
    OTHER = "other"


class NodeStatus(str, enum.Enum):
    """节点状态"""
    NOT_STARTED = "not_started"
    PREPARING = "preparing"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    ERROR = "error"
    BLOCKED = "blocked"


class ProcessNodeModel(BaseModel):
    """
    流程节点模型
    
    属性:
        node_id: 节点ID
        iteration_id: 迭代ID
        node_name: 节点名称
        node_type: 节点类型
        sequence: 节点顺序
        status: 节点状态
        plan_start_time: 计划开始时间
        plan_end_time: 计划结束时间
        sla_threshold: SLA预警阈值（小时）
        actual_start_time: 实际开始时间
        actual_end_time: 实际结束时间
        dependencies: 依赖节点ID列表（JSON格式）
        owner: 节点负责人
        assignees: 分配人员列表（JSON格式）
        tfs_work_item_id: TFS工作项ID
        description: 节点描述
    """
    
    __tablename__ = "process_node"
    
    # 基本信息
    node_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="节点ID")
    iteration_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("monthly_iteration.iteration_id"), 
        nullable=False, 
        comment="迭代ID"
    )
    node_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="节点名称")
    node_type: Mapped[NodeType] = mapped_column(
        SQLEnum(NodeType), 
        default=NodeType.OTHER, 
        comment="节点类型"
    )
    sequence: Mapped[int] = mapped_column(Integer, default=0, comment="节点顺序")
    status: Mapped[NodeStatus] = mapped_column(
        SQLEnum(NodeStatus), 
        default=NodeStatus.NOT_STARTED, 
        comment="节点状态"
    )
    
    # 时间计划
    plan_start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="计划开始时间")
    plan_end_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="计划结束时间")
    sla_threshold: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="SLA预警阈值（小时）")
    
    # 实际时间
    actual_start_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="实际开始时间")
    actual_end_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="实际结束时间")
    
    # 依赖和人员
    dependencies: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="依赖节点ID列表（JSON格式）")
    owner: Mapped[str] = mapped_column(String(50), nullable=False, comment="节点负责人")
    assignees: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="分配人员列表（JSON格式）")
    
    # TFS集成
    tfs_work_item_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="TFS工作项ID")
    
    # 泳道图关联
    template_node_id: Mapped[Optional[str]] = mapped_column(
        String(50), 
        nullable=True, 
        comment="泳道图模板节点ID"
    )
    swimlane_node_instance_id: Mapped[Optional[str]] = mapped_column(
        String(50), 
        ForeignKey("swimlane_node_instance.instance_id"), 
        nullable=True, 
        comment="泳道图节点实例ID"
    )
    
    # 描述
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="节点描述")
    
    # 关系
    iteration: Mapped["MonthlyIterationModel"] = relationship("MonthlyIterationModel", back_populates="nodes")
    node_instance: Mapped[Optional["SwimlaneNodeInstanceModel"]] = relationship(
        "SwimlaneNodeInstanceModel",
        primaryjoin="ProcessNodeModel.swimlane_node_instance_id==foreign(SwimlaneNodeInstanceModel.instance_id)",
        viewonly=True
    )
    node_instance: Mapped[Optional["SwimlaneNodeInstanceModel"]] = relationship(
        "SwimlaneNodeInstanceModel",
        foreign_keys=[swimlane_node_instance_id],
        backref="process_nodes"
    )
    status_history: Mapped[List["NodeStatusHistoryModel"]] = relationship(
        "NodeStatusHistoryModel",
        back_populates="node",
        cascade="all, delete-orphan"
    )
    progress: Mapped[Optional["TaskProgressModel"]] = relationship(
        "TaskProgressModel",
        back_populates="node",
        uselist=False,
        cascade="all, delete-orphan"
    )
    risks: Mapped[List["RiskRecordModel"]] = relationship(
        "RiskRecordModel",
        back_populates="node",
        cascade="all, delete-orphan"
    )
    approvals: Mapped[List["ApprovalRecordModel"]] = relationship(
        "ApprovalRecordModel",
        back_populates="node",
        cascade="all, delete-orphan"
    )
    sync_logs: Mapped[List["TFSSyncLogModel"]] = relationship(
        "TFSSyncLogModel",
        back_populates="node",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<ProcessNodeModel(node_id='{self.node_id}', node_name='{self.node_name}')>"