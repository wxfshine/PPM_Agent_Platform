"""
节点状态追踪和迭代管理扩展模型
"""
import enum
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text, ForeignKey, Float, func, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, List
from datetime import datetime

from app.persistence.models.base_model import BaseModel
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
        ForeignKey("monthly_iteration.iteration_id"), 
        nullable=False, 
        index=True,
        comment="迭代ID"
    )
    template_node_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_node.node_id"), 
        nullable=False, 
        index=True,
        comment="模板节点ID"
    )
    swimlane_node_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_node.node_id"), 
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
    iteration: Mapped["MonthlyIterationModel"] = relationship("MonthlyIterationModel", back_populates="node_instances")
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


# SQLAlchemy 枚举类型定义
TaskImportanceEnum = SQLEnum(TaskImportance, name="task_importance", create_constraint=True, native_enum=True)
CompletionSystemEnum = SQLEnum(CompletionSystem, name="completion_system", create_constraint=True, native_enum=True)
TaskInstanceStatusEnum = SQLEnum(TaskInstanceStatus, name="task_instance_status", create_constraint=True, native_enum=True)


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
        ForeignKey("swimlane_node.node_id"),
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

    task_order: Mapped[int] = mapped_column(Integer, default=0, comment="任务顺序")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")

    # 索引
    __table_args__ = (
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'},
    )

    # 关系
    project: Mapped["ProjectModel"] = relationship("ProjectModel", back_populates="node_task_configs")
    template: Mapped["SwimlaneTemplateModel"] = relationship("SwimlaneTemplateModel", back_populates="task_configs")
    node: Mapped["SwimlaneNodeModel"] = relationship("SwimlaneNodeModel", back_populates="task_configs")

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
        ForeignKey("swimlane_node.node_id"),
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
        ForeignKey("monthly_iteration.iteration_id"),
        nullable=True,
        index=True,
        comment="所属迭代ID"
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
    iteration: Mapped[Optional["MonthlyIterationModel"]] = relationship("MonthlyIterationModel", back_populates="task_instances")

    def __repr__(self) -> str:
        return f"<TaskInstanceModel(instance_id='{self.instance_id}', status='{self.status}')>"


