"""
节点状态追踪和迭代管理扩展模型
"""
import enum
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, ForeignKey, Float, func, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
from datetime import datetime

from app.persistence.models.base_model import BaseModel, Base
from app.persistence.models.core_model import (
    RiskLevel,
    RiskStatus,
    ApprovalType,
    ApprovalStatus,
    SyncType,
    SyncStatus,
    ScheduleType,
)


class NodeInstanceStatus(str, enum.Enum):
    """节点实例状态枚举"""
    PLANNED = "planned"      # 计划中（灰色）
    ACTIVE = "active"        # 进行中（蓝色）
    COMPLETED = "completed"  # 已完成（绿色）
    BLOCKED = "blocked"      # 已阻塞（红色）
    ERROR = "error"          # 异常（橙色）


class ExtensionTaskStatus(str, enum.Enum):
    """任务状态枚举（用于泳道图任务）"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


# SQLAlchemy 枚举类型定义
NodeInstanceStatusEnum = SQLEnum(NodeInstanceStatus, name="node_instance_status", create_constraint=True, native_enum=True)
ExtensionTaskStatusEnum = SQLEnum(ExtensionTaskStatus, name="extension_task_status", create_constraint=True, native_enum=True)
ScheduleTypeEnum = SQLEnum(ScheduleType, name="schedule_type", create_constraint=True, native_enum=True)


class IterationInstanceModel(BaseModel):
    """
    迭代实例模型
    
    属性:
        instance_id: 迭代实例ID
        project_id: 项目ID
        template_id: 泳道图模板ID
        schedule_type: 迭代类型
        period_label: 显示标签
        start_date: 开始日期
        end_date: 结束日期
        status: 状态
        is_auto_generated: 是否自动生成
    """
    
    __tablename__ = "iteration_instance"
    
    # 业务主键
    instance_id: Mapped[str] = mapped_column(
        String(50), 
        unique=True, 
        nullable=False, 
        comment="迭代实例ID"
    )
    
    # 关联信息
    project_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("project.project_id"),
        nullable=False,
        index=True,
        comment="项目ID"
    )
    template_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_template.template_id"),
        nullable=False,
        index=True,
        comment="泳道图模板ID"
    )
    
    # 迭代信息
    schedule_type: Mapped[str] = mapped_column(
        String(20), 
        default="monthly", 
        index=True,
        comment="迭代类型: monthly/weekly/yearly/custom"
    )
    period_label: Mapped[str] = mapped_column(String(50), nullable=False, comment="显示标签")
    start_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="开始日期")
    end_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="结束日期")
    status: Mapped[str] = mapped_column(String(20), default="planned", comment="状态: planned/in_progress/completed")
    is_auto_generated: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否自动生成")
    
    # 索引
    __table_args__ = (
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'},
    )
    
    # 关系
    node_instances: Mapped[list["SwimlaneNodeInstanceModel"]] = relationship(
        "SwimlaneNodeInstanceModel",
        back_populates="iteration",
        cascade="all, delete-orphan"
    )
    email_messages: Mapped[list["EmailRawMessageModel"]] = relationship(
        "EmailRawMessageModel",
        back_populates="iteration_instance"
    )
    task_instances: Mapped[list["TaskInstanceModel"]] = relationship(
        "TaskInstanceModel",
        back_populates="iteration"
    )
    
    def __repr__(self) -> str:
        return f"<IterationInstanceModel(instance_id='{self.instance_id}', period_label='{self.period_label}')>"


class SwimlaneNodeInstanceModel(BaseModel):
    """
    泳道图节点实例模型
    
    属性:
        instance_id: 实例ID
        iteration_id: 迭代ID
        template_node_id: 模板节点ID
        swimlane_node_id: 泳道节点ID
        status: 节点状态
        actual_start_time: 实际开始时间
        actual_end_time: 实际结束时间
        assignee: 负责人
        completed_count: 完成数量
        total_count: 总数量
        links: 关联链接
    """
    
    __tablename__ = "swimlane_node_instance"
    
    # 基本信息
    instance_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, primary_key=True, comment="实例ID")
    iteration_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("iteration_instance.instance_id"),
        nullable=False,
        index=True,
        comment="迭代实例ID"
    )
    template_node_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_node.node_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="模板节点ID"
    )
    swimlane_node_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_node.node_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="泳道节点ID"
    )
    
    # 状态信息
    status: Mapped[NodeInstanceStatus] = mapped_column(
        NodeInstanceStatusEnum, 
        default=NodeInstanceStatus.PLANNED, 
        index=True,
        comment="节点状态"
    )
    
    # 时间信息
    actual_start_time: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="实际开始时间")
    actual_end_time: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="实际结束时间")
    
    # 负责人
    assignee: Mapped[Optional[str]] = mapped_column(String(50), index=True, comment="负责人")
    
    # 进度信息
    completed_count: Mapped[int] = mapped_column(Integer, default=0, comment="完成数量")
    total_count: Mapped[int] = mapped_column(Integer, default=0, comment="总数量")
    
    # 关联信息
    links: Mapped[Optional[dict]] = mapped_column(Text, comment="关联链接")
    
    # 索引
    __table_args__ = (
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'},
    )
    
    # 关系
    iteration: Mapped["IterationInstanceModel"] = relationship("IterationInstanceModel", back_populates="node_instances")
    template_node: Mapped["SwimlaneNodeModel"] = relationship(
        "SwimlaneNodeModel",
        foreign_keys=[template_node_id],
        back_populates="instances"
    )
    swimlane_node: Mapped["SwimlaneNodeModel"] = relationship(
        "SwimlaneNodeModel",
        foreign_keys=[swimlane_node_id]
    )
    tasks: Mapped[list["TaskModel"]] = relationship(
        "TaskModel",
        back_populates="node_instance",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<SwimlaneNodeInstanceModel(instance_id='{self.instance_id}', status='{self.status}')>"


class TaskModel(BaseModel):
    """
    任务模型
    
    属性:
        task_id: 任务ID
        node_instance_id: 节点实例ID
        iteration_id: 迭代ID
        task_name: 任务名称
        task_type: 任务类型
        status: 任务状态
        assignee: 执行人
        start_time: 开始时间
        end_time: 结束时间
        tfs_task_id: TFS任务ID
        tfs_status: TFS状态
        description: 任务描述
        output_file_id: 输出文件ID
    """
    
    __tablename__ = "task"
    
    # 基本信息
    task_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, primary_key=True, comment="任务ID")
    node_instance_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_node_instance.instance_id"), 
        nullable=False, 
        index=True,
        comment="节点实例ID"
    )
    iteration_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("monthly_iteration.iteration_id"), 
        nullable=False, 
        index=True,
        comment="迭代ID"
    )
    
    # 任务信息
    task_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="任务名称")
    task_type: Mapped[Optional[str]] = mapped_column(String(50), comment="任务类型")
    status: Mapped[ExtensionTaskStatus] = mapped_column(ExtensionTaskStatusEnum, default=ExtensionTaskStatus.PENDING, index=True, comment="任务状态")
    
    # 执行信息
    assignee: Mapped[Optional[str]] = mapped_column(String(50), index=True, comment="执行人")
    start_time: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="开始时间")
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime, comment="结束时间")
    
    # TFS集成
    tfs_task_id: Mapped[Optional[str]] = mapped_column(String(50), index=True, comment="TFS任务ID")
    tfs_status: Mapped[Optional[str]] = mapped_column(String(50), comment="TFS状态")
    
    # 任务详情
    description: Mapped[Optional[str]] = mapped_column(Text, comment="任务描述")
    output_file_id: Mapped[Optional[str]] = mapped_column(String(50), comment="输出文件ID")
    
    # 索引
    __table_args__ = (
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'},
    )
    
    # 关系
    node_instance: Mapped["SwimlaneNodeInstanceModel"] = relationship("SwimlaneNodeInstanceModel", back_populates="tasks")
    iteration: Mapped["MonthlyIterationModel"] = relationship("MonthlyIterationModel", back_populates="tasks")

    def __repr__(self) -> str:
        return f"<TaskModel(task_id='{self.task_id}', status='{self.status}')>"


class TaskImportance(str, enum.Enum):
    """任务重要性"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class CompletionSystem(str, enum.Enum):
    """任务完成系统"""
    TFS = "tfs"
    OUTLOOK = "outlook"
    EMAIL_IMAP = "email_imap"  # 企业邮箱（IMAP）
    ALIYUN_UC = "aliyun_uc"
    DEV_ENV = "dev_env"
    MANUAL_TEST = "manual_test"
    AUTO_TEST = "auto_test"
    OTHER = "other"


class TaskInstanceStatus(str, enum.Enum):
    """任务实例状态"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"


# SQLAlchemy 枚举类型定义（使用枚举值而非名称，匹配前端传值）
TaskImportanceEnum = SQLEnum(TaskImportance, name="task_importance", create_constraint=True, native_enum=True, values_callable=lambda e: [x.value for x in e])
CompletionSystemEnum = SQLEnum(CompletionSystem, name="completion_system", create_constraint=True, native_enum=True, values_callable=lambda e: [x.value for x in e])
TaskInstanceStatusEnum = SQLEnum(TaskInstanceStatus, name="task_instance_status", create_constraint=True, native_enum=True, values_callable=lambda e: [x.value for x in e])


class NodeTaskConfigModel(BaseModel):
    """
    节点任务配置模型

    属性:
        config_id: 配置ID
        project_id: 项目ID
        template_id: 泳道图模板ID
        node_id: 节点ID
        task_name: 任务名称
        task_owner_role: 任务所有人角色
        importance: 任务重要性
        is_required: 任务是否必须
        completion_system: 任务完成系统
        check_location: 任务检查地点（预留）
        check_content: 任务检查内容（预留）
        completion_status_requirement: 任务完成状态要求
        task_order: 任务顺序
        is_active: 是否启用
    """

    __tablename__ = "node_task_config"

    config_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, primary_key=True, comment="配置ID")

    # 关联信息
    project_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("project.project_id"),
        nullable=False,
        index=True,
        comment="项目ID"
    )
    template_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_template.template_id"),
        nullable=False,
        index=True,
        comment="泳道图模板ID"
    )
    node_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_node.node_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="节点ID"
    )

    # 任务基本信息
    task_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="任务名称")
    task_owner_role: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="任务所有人角色")
    importance: Mapped[TaskImportance] = mapped_column(TaskImportanceEnum, default=TaskImportance.MEDIUM, comment="任务重要性")
    is_required: Mapped[bool] = mapped_column(Boolean, default=True, comment="任务是否必须")

    # 任务完成系统
    completion_system: Mapped[Optional[CompletionSystem]] = mapped_column(CompletionSystemEnum, nullable=True, comment="任务完成系统")

    # 检查信息（预留字段，后期填补）
    check_location: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="任务检查地点（预留）")
    check_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="任务检查内容（预留）")
    completion_status_requirement: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="任务完成状态要求")

    # 企业邮箱配置（当 completion_system 为 EMAIL_IMAP 时使用）
    email_use_default: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否使用项目默认邮箱")
    email_config_id: Mapped[Optional[str]] = mapped_column(
        String(50),
        ForeignKey("project_email_config.config_id"),
        nullable=True,
        comment="自定义邮箱配置ID"
    )
    email_filter_keywords: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="邮件过滤关键词（逗号分隔）")
    email_folder: Mapped[Optional[str]] = mapped_column(String(100), default="INBOX", comment="读取的邮件文件夹")

    task_order: Mapped[int] = mapped_column(Integer, default=0, comment="任务顺序")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")

    email_parse_mode: Mapped[str] = mapped_column(
        String(20),
        default="keyword",
        comment="邮件解析模式: keyword(关键词)/template(结构化模板)"
    )
    email_template_pattern: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="结构化模板规则JSON"
    )
    email_status_mapping: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="状态值映射JSON，如{'已完成':'completed'}"
    )

    # 索引
    __table_args__ = (
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'},
    )

    # 关系
    project: Mapped["ProjectModel"] = relationship("ProjectModel", back_populates="node_task_configs")
    template: Mapped["SwimlaneTemplateModel"] = relationship("SwimlaneTemplateModel", back_populates="task_configs")
    node: Mapped["SwimlaneNodeModel"] = relationship("SwimlaneNodeModel", back_populates="task_configs")
    email_config: Mapped[Optional["ProjectEmailConfigModel"]] = relationship("ProjectEmailConfigModel")

    def __repr__(self) -> str:
        return f"<NodeTaskConfigModel(config_id='{self.config_id}', node_id='{self.node_id}', task_name='{self.task_name}')>"


class TaskInstanceModel(BaseModel):
    """
    任务实例模型（数据采集层写入）

    属性:
        instance_id: 实例ID
        project_id: 项目ID
        template_id: 泳道图模板ID
        node_id: 节点ID
        config_id: 关联的node_task_config配置ID
        iteration_id: 所属迭代ID
        task_name: 任务名称
        task_owner: 实际任务所有人
        system_source: 数据来源系统
        external_task_id: 外部系统任务ID
        status: 任务状态
        planned_start_date: 计划开始日期
        planned_end_date: 计划结束日期
        actual_start_date: 实际开始日期
        actual_end_date: 实际结束日期
        collected_at: 数据采集时间
        collector_type: 采集器类型
        raw_data: 原始采集数据
    """

    __tablename__ = "task_instance"

    instance_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, primary_key=True, comment="实例ID")

    # 关联信息
    project_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("project.project_id"),
        nullable=False,
        index=True,
        comment="项目ID"
    )
    template_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_template.template_id"),
        nullable=False,
        index=True,
        comment="泳道图模板ID"
    )
    node_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_node.node_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        comment="节点ID"
    )
    config_id: Mapped[Optional[str]] = mapped_column(
        String(50),
        ForeignKey("node_task_config.config_id"),
        nullable=True,
        index=True,
        comment="关联的node_task_config配置ID"
    )
    iteration_id: Mapped[Optional[str]] = mapped_column(
        String(50),
        ForeignKey("iteration_instance.instance_id"),
        nullable=True,
        index=True,
        comment="所属迭代实例ID"
    )

    # 任务信息
    task_name: Mapped[str] = mapped_column(String(200), nullable=False, comment="任务名称")
    task_owner: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="实际任务所有人")

    # 采集信息
    system_source: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="数据来源系统")
    external_task_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="外部系统任务ID")

    # 状态
    status: Mapped[TaskInstanceStatus] = mapped_column(TaskInstanceStatusEnum, default=TaskInstanceStatus.PENDING, comment="任务状态")

    # 时间
    planned_start_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="计划开始日期")
    planned_end_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="计划结束日期")
    actual_start_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="实际开始日期")
    actual_end_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="实际结束日期")

    # 采集元数据
    collected_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="数据采集时间")
    collector_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="采集器类型")
    raw_data: Mapped[Optional[dict]] = mapped_column(Text, nullable=True, comment="原始采集数据")

    # 索引
    __table_args__ = (
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'},
    )

    # 关系
    project: Mapped["ProjectModel"] = relationship("ProjectModel", back_populates="task_instances")
    template: Mapped["SwimlaneTemplateModel"] = relationship("SwimlaneTemplateModel", back_populates="task_instances")
    node: Mapped["SwimlaneNodeModel"] = relationship("SwimlaneNodeModel", back_populates="task_instances")
    config: Mapped[Optional["NodeTaskConfigModel"]] = relationship("NodeTaskConfigModel")
    iteration: Mapped[Optional["IterationInstanceModel"]] = relationship("IterationInstanceModel", back_populates="task_instances")

    def __repr__(self) -> str:
        return f"<TaskInstanceModel(instance_id='{self.instance_id}', status='{self.status}')>"


# ============================================================
# 企业邮箱配置相关模型
# ============================================================

class EmailSyncStatus(str, enum.Enum):
    """邮箱同步状态枚举"""
    IDLE = "idle"           # 空闲（未开始同步）
    SYNCING = "syncing"     # 正在同步
    SUCCESS = "success"     # 同步成功
    FAILED = "failed"       # 同步失败
    DISABLED = "disabled"   # 已禁用


# SQLAlchemy 枚举类型定义
EmailSyncStatusEnum = SQLEnum(EmailSyncStatus, name="email_sync_status", create_constraint=True, native_enum=True, values_callable=lambda x: [e.value for e in x])


class ProjectEmailConfigModel(Base):
    """
    项目邮箱配置模型
    
    支持企业自建邮箱（IMAP协议），用于自动采集项目进度信息
    
    属性:
        config_id: 配置ID
        project_id: 项目ID
        email_address: 邮箱地址
        email_password: 加密后的密码
        imap_server: IMAP服务器地址
        imap_port: IMAP端口
        use_ssl: 是否使用SSL
        is_default: 是否为项目默认邮箱
        is_active: 是否启用
        is_auto_sync: 是否开启自动同步
        sync_interval_minutes: 同步间隔（分钟）
        last_sync_status: 最后同步状态
        last_sync_time: 最后同步时间
        last_sync_error: 最后同步错误信息
        sync_folders: 同步的邮件文件夹列表（JSON）
    """
    
    __tablename__ = "project_email_config"
    
    config_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, primary_key=True, comment="配置ID")
    
    # 关联项目
    project_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("project.project_id"),
        nullable=False,
        index=True,
        comment="项目ID"
    )
    
    # 邮箱基本信息
    email_address: Mapped[str] = mapped_column(String(200), nullable=False, comment="邮箱地址")
    email_password: Mapped[str] = mapped_column(Text, nullable=False, comment="加密后的密码")
    
    # IMAP配置（可选，用户可只使用EWS）
    imap_server: Mapped[Optional[str]] = mapped_column(String(200), nullable=True, comment="IMAP服务器地址（可选）")
    imap_port: Mapped[int] = mapped_column(Integer, default=993, comment="IMAP端口")
    use_ssl: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否使用SSL")
    imap_enabled: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用IMAP协议")

    # EWS配置（可选，用户可只使用IMAP）
    ews_server: Mapped[Optional[str]] = mapped_column(String(200), nullable=True, comment="EWS服务器地址（可选）")
    ews_enabled: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否启用EWS协议")

    # 默认邮箱标识
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否为项目默认邮箱")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")
    
    # 自动同步配置
    is_auto_sync: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否开启自动同步")
    sync_interval_minutes: Mapped[int] = mapped_column(Integer, default=5, comment="同步间隔（分钟）")
    
    # 同步状态
    last_sync_status: Mapped[EmailSyncStatus] = mapped_column(
        EmailSyncStatusEnum,
        default=EmailSyncStatus.IDLE,
        comment="最后同步状态"
    )
    last_sync_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="最后同步时间")
    last_sync_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="最后同步错误信息")
    
    # 同步文件夹配置（JSON格式，如 ["INBOX", "Sent"]）
    sync_folders: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="同步的邮件文件夹列表（JSON）")
    
    # 审计字段
    created_by: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="创建人")
    updated_by: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="更新人")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否删除（软删除）")
    
    # 索引
    __table_args__ = (
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'},
    )
    
    # 关系
    project: Mapped["ProjectModel"] = relationship("ProjectModel", back_populates="email_configs")
    
    def __repr__(self) -> str:
        return f"<ProjectEmailConfigModel(config_id='{self.config_id}', email='{self.email_address}', is_default={self.is_default})>"


class EmailRawMessageModel(Base):
    """
    邮件原始数据模型
    
    存储从邮箱采集的原始邮件信息，用于后续解析和回溯
    
    属性:
        message_id: 邮件唯一标识（来自邮件系统）
        config_id: 邮箱配置ID
        project_id: 项目ID
        subject: 邮件主题
        sender: 发件人
        recipients: 收件人列表
        sent_time: 发送时间
        received_time: 接收时间
        folder: 邮件文件夹
        body_text: 纯文本正文
        body_html: HTML正文
        attachments: 附件元数据（JSON）
        raw_headers: 原始邮件头（JSON）
        is_processed: 是否已解析处理
        processed_at: 解析处理时间
    """
    
    __tablename__ = "email_raw_message"
    
    # 邮件唯一标识（来自IMAP系统的Message-ID）
    message_id: Mapped[str] = mapped_column(String(200), unique=True, nullable=False, primary_key=True, comment="邮件唯一标识")
    
    # 关联邮箱配置和项目
    config_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("project_email_config.config_id"),
        nullable=False,
        index=True,
        comment="邮箱配置ID"
    )
    project_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("project.project_id"),
        nullable=False,
        index=True,
        comment="项目ID"
    )
    iteration_instance_id: Mapped[Optional[str]] = mapped_column(
        String(50),
        ForeignKey("iteration_instance.instance_id"),
        nullable=True,
        index=True,
        comment="关联迭代实例ID"
    )
    source_type: Mapped[str] = mapped_column(
        String(20),
        default="email",
        comment="采集来源类型"
    )
    collected_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        comment="系统采集时间"
    )
    
    # 邮件基本信息
    subject: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="邮件主题")
    sender: Mapped[Optional[str]] = mapped_column(String(200), nullable=True, comment="发件人")
    recipients: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="收件人列表（JSON）")
    
    # 时间信息
    sent_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="发送时间")
    received_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="接收时间")
    
    # 邮件位置
    folder: Mapped[Optional[str]] = mapped_column(String(100), default="INBOX", comment="邮件文件夹")
    
    # 邮件内容
    body_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="纯文本正文")
    body_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="HTML正文")
    
    # 附件元数据（JSON格式，存储文件名、大小、类型等）
    attachments: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="附件元数据（JSON）")
    
    # 原始邮件头（用于调试和高级解析）
    raw_headers: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="原始邮件头（JSON）")
    
    # 解析状态
    is_processed: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否已解析处理")
    processed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="解析处理时间")
    
    # 审计字段
    created_by: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="创建人")
    updated_by: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="更新人")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="创建时间")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否删除（软删除）")
    
    # 索引
    __table_args__ = (
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'},
    )
    
    # 关系
    email_config: Mapped["ProjectEmailConfigModel"] = relationship("ProjectEmailConfigModel")
    project: Mapped["ProjectModel"] = relationship("ProjectModel", back_populates="email_messages")
    iteration_instance: Mapped[Optional["IterationInstanceModel"]] = relationship("IterationInstanceModel", back_populates="email_messages")
    
    def __repr__(self) -> str:
        return f"<EmailRawMessageModel(message_id='{self.message_id}', subject='{self.subject}')>"


