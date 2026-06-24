"""
泳道图管理模型
"""
from sqlalchemy import Column, String, JSON, DateTime, func, ForeignKey, Boolean, Text, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, TYPE_CHECKING
from datetime import datetime

from app.persistence.models.base_model import BaseModel

if TYPE_CHECKING:
    from app.persistence.models.core_model import IterationScheduleConfigModel


class SwimlaneTemplateModel(BaseModel):
    """
    泳道图模板模型
    
    属性:
        id: 主键ID（UUID字符串）
        template_id: 模板唯一标识（业务主键）
        template_name: 模板名称（多语言JSON）
        version: 版本号
        description: 模板描述（多语言JSON）
        is_default: 是否默认模板
        meta: 扩展元数据（JSON）
        project_id: 关联项目ID
        schedule_type: 迭代周期类型
        schedule_start_date: 迭代开始日期
        iteration_count: 迭代周期数
        custom_interval_days: 自定义间隔天数
    """
    
    __tablename__ = "swimlane_template"
    
    # 覆盖id字段为String类型
    id: Mapped[str] = mapped_column(String(50), primary_key=True, comment="主键ID")
    
    # 基本信息
    template_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, primary_key=True, comment="模板ID")
    template_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="模板名称")
    version: Mapped[str] = mapped_column(String(20), nullable=False, comment="版本号")
    description: Mapped[Optional[str]] = mapped_column(Text, comment="描述")
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, index=True, comment="是否默认模板")
    
    # 新增：所属项目ID（NULL表示全局模板，非NULL表示项目专属模板）
    project_id: Mapped[Optional[str]] = mapped_column(
        String(50),
        ForeignKey("project.project_id"),
        nullable=True,
        index=True,
        comment="所属项目ID，NULL表示全局模板"
    )
    
    # 元信息
    meta: Mapped[dict] = mapped_column(JSON, nullable=False, comment="元信息JSON（中英文）")
    
    # 新增：迭代周期配置（从项目级别迁移到模板级别）
    schedule_type: Mapped[Optional[str]] = mapped_column(
        String(20),
        nullable=True,
        default="monthly",
        index=True,
        comment="迭代周期类型(weekly/monthly/yearly/custom)"
    )
    schedule_start_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="迭代开始日期"
    )
    iteration_count: Mapped[int] = mapped_column(
        Integer,
        default=12,
        comment="迭代周期数"
    )
    custom_interval_days: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="自定义间隔天数"
    )
    
    # 关系
    project: Mapped[Optional["ProjectModel"]] = relationship(
        "ProjectModel",
        back_populates="swimlane_templates"
    )
    project_associations: Mapped[list["ProjectSwimlaneModel"]] = relationship(
        "ProjectSwimlaneModel",
        back_populates="template",
        cascade="all, delete-orphan"
    )
    roles: Mapped[list["SwimlaneRoleModel"]] = relationship(
        "SwimlaneRoleModel",
        back_populates="template",
        cascade="all, delete-orphan",
        order_by="SwimlaneRoleModel.order"
    )
    stages: Mapped[list["SwimlaneStageModel"]] = relationship(
        "SwimlaneStageModel",
        back_populates="template",
        cascade="all, delete-orphan",
        order_by="SwimlaneStageModel.order"
    )
    branches: Mapped[list["SwimlaneBranchModel"]] = relationship(
        "SwimlaneBranchModel",
        back_populates="template",
        cascade="all, delete-orphan"
    )
    nodes: Mapped[list["SwimlaneNodeModel"]] = relationship(
        "SwimlaneNodeModel",
        back_populates="template",
        cascade="all, delete-orphan"
    )
    edges: Mapped[list["SwimlaneEdgeModel"]] = relationship(
        "SwimlaneEdgeModel",
        back_populates="template",
        cascade="all, delete-orphan"
    )
    artifacts: Mapped[list["SwimlaneArtifactModel"]] = relationship(
        "SwimlaneArtifactModel",
        back_populates="template",
        cascade="all, delete-orphan"
    )
    # 新增关系：任务配置
    task_configs: Mapped[list["NodeTaskConfigModel"]] = relationship(
        "NodeTaskConfigModel",
        back_populates="template",
        cascade="all, delete-orphan"
    )
    # 新增关系：任务实例
    task_instances: Mapped[list["TaskInstanceModel"]] = relationship(
        "TaskInstanceModel",
        back_populates="template",
        cascade="all, delete-orphan"
    )
    
    # 新增关系：迭代配置（一对多，用于向后兼容）
    schedule_config: Mapped[Optional["IterationScheduleConfigModel"]] = relationship(
        "IterationScheduleConfigModel",
        back_populates="template",
        uselist=False,
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<SwimlaneTemplateModel(template_id='{self.template_id}', template_name='{self.template_name}')>"


class ProjectSwimlaneModel(BaseModel):
    """
    项目泳道图关联模型
    
    属性:
        id: 主键ID（UUID字符串）
        project_id: 项目ID
        template_id: 模板ID
        version: 版本号
        is_active: 是否激活
    """
    
    __tablename__ = "project_swimlane"
    
    # 覆盖id字段为String类型
    id: Mapped[str] = mapped_column(String(50), primary_key=True, comment="主键ID")
    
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
        comment="模板ID"
    )
    
    # 版本信息
    version: Mapped[str] = mapped_column(String(20), nullable=False, comment="使用版本")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否激活")
    
    # 关联信息
    assigned_at: Mapped[datetime] = mapped_column(DateTime, default=func.now(), comment="关联时间")
    assigned_by: Mapped[Optional[str]] = mapped_column(String(50), comment="关联人")
    
    # 关系
    project: Mapped["ProjectModel"] = relationship("ProjectModel", back_populates="swimlane_associations")
    template: Mapped["SwimlaneTemplateModel"] = relationship("SwimlaneTemplateModel", back_populates="project_associations")
    
    def __repr__(self) -> str:
        return f"<ProjectSwimlaneModel(project_id='{self.project_id}', template_id='{self.template_id}')>"


class SwimlaneRoleModel(BaseModel):
    """
    泳道图角色模型（水平泳道）
    
    属性:
        id: 主键ID（UUID字符串）
        role_id: 角色唯一标识
        template_id: 所属模板ID
        role_name: 角色名称（多语言JSON）
        order: 排序序号
    """
    
    __tablename__ = "swimlane_role"
    
    # 覆盖id字段为String类型
    id: Mapped[str] = mapped_column(String(50), primary_key=True, comment="主键ID")
    
    # 基本信息
    role_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, primary_key=True, comment="角色ID")
    template_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_template.template_id"), 
        nullable=False, 
        index=True,
        comment="模板ID"
    )
    
    # 角色信息
    role_name: Mapped[dict] = mapped_column(JSON, nullable=False, comment="角色名称（JSON，中英文）")
    short_name: Mapped[Optional[dict]] = mapped_column(JSON, comment="简称（JSON，中英文）")
    order: Mapped[int] = mapped_column(nullable=False, index=True, comment="顺序")
    description: Mapped[Optional[dict]] = mapped_column(JSON, comment="描述（JSON，中英文）")
    
    # 关系
    template: Mapped["SwimlaneTemplateModel"] = relationship("SwimlaneTemplateModel", back_populates="roles")
    nodes: Mapped[list["SwimlaneNodeModel"]] = relationship(
        "SwimlaneNodeModel",
        back_populates="role",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<SwimlaneRoleModel(role_id='{self.role_id}', template_id='{self.template_id}')>"


class SwimlaneStageModel(BaseModel):
    """
    泳道图阶段模型（垂直泳道）
    
    属性:
        id: 主键ID（UUID字符串）
        stage_id: 阶段唯一标识
        template_id: 所属模板ID
        stage_name: 阶段名称（多语言JSON）
        order: 排序序号
    """
    
    __tablename__ = "swimlane_stage"
    
    # 覆盖id字段为String类型
    id: Mapped[str] = mapped_column(String(50), primary_key=True, comment="主键ID")
    
    # 基本信息
    stage_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, primary_key=True, comment="阶段ID")
    template_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_template.template_id"), 
        nullable=False, 
        index=True,
        comment="模板ID"
    )
    
    # 阶段信息
    stage_name: Mapped[dict] = mapped_column(JSON, nullable=False, comment="阶段名称（JSON，中英文）")
    order: Mapped[int] = mapped_column(nullable=False, index=True, comment="顺序")
    description: Mapped[Optional[dict]] = mapped_column(JSON, comment="描述（JSON，中英文）")
    
    # 关系
    template: Mapped["SwimlaneTemplateModel"] = relationship("SwimlaneTemplateModel", back_populates="stages")
    branches: Mapped[list["SwimlaneBranchModel"]] = relationship(
        "SwimlaneBranchModel",
        back_populates="stage",
        cascade="all, delete-orphan",
        order_by="SwimlaneBranchModel.order"
    )
    
    def __repr__(self) -> str:
        return f"<SwimlaneStageModel(stage_id='{self.stage_id}', template_id='{self.template_id}')>"


class SwimlaneBranchModel(BaseModel):
    """
    泳道图分支模型（阶段内的子分区）
    
    属性:
        id: 主键ID（UUID字符串）
        branch_id: 分支唯一标识
        template_id: 所属模板ID
        stage_id: 所属阶段ID
        branch_name: 分支名称（多语言JSON）
        order: 排序序号
    """
    
    __tablename__ = "swimlane_branch"
    
    # 覆盖id字段为String类型
    id: Mapped[str] = mapped_column(String(50), primary_key=True, comment="主键ID")

    # 基本信息
    branch_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, primary_key=True, comment="分支ID")
    
    # 新增：所属泳道图模板ID
    template_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_template.template_id"),
        nullable=False,
        index=True,
        comment="所属泳道图模板ID"
    )
    
    stage_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_stage.stage_id"),
        nullable=False,
        index=True,
        comment="阶段ID"
    )

    # 分支信息
    branch_name: Mapped[dict] = mapped_column(JSON, nullable=False, comment="分支名称（JSON，中英文）")
    order: Mapped[int] = mapped_column(nullable=False, comment="顺序")
    description: Mapped[Optional[dict]] = mapped_column(JSON, comment="描述（JSON，中英文）")

    # 关系
    template: Mapped["SwimlaneTemplateModel"] = relationship("SwimlaneTemplateModel", back_populates="branches")
    stage: Mapped["SwimlaneStageModel"] = relationship("SwimlaneStageModel", back_populates="branches")
    nodes: Mapped[list["SwimlaneNodeModel"]] = relationship(
        "SwimlaneNodeModel",
        back_populates="branch",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<SwimlaneBranchModel(branch_id='{self.branch_id}', stage_id='{self.stage_id}')>"


class SwimlaneNodeModel(BaseModel):
    """
    泳道图节点模型

    属性:
        id: 主键ID（UUID字符串）
        node_id: 节点唯一标识
        template_id: 所属模板ID
        role_id: 所属角色ID
        stage_id: 所属阶段ID
        branch_id: 所属分支ID
        node_type: 节点类型（task/review/decision/milestone）
        title: 节点标题（多语言JSON）
        description: 节点描述（多语言JSON）
        output_ids: 产出物ID列表（JSON数组）
        order: 排序序号
    """

    __tablename__ = "swimlane_node"

    # 覆盖id字段为String类型
    id: Mapped[str] = mapped_column(String(50), primary_key=True, comment="主键ID")
    
    # 基本信息
    node_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, primary_key=True, comment="节点ID")
    template_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_template.template_id"), 
        nullable=False, 
        index=True,
        comment="模板ID"
    )
    
    # 位置信息
    role_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_role.role_id"), 
        nullable=False, 
        index=True,
        comment="角色ID"
    )
    stage_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_stage.stage_id"), 
        nullable=False, 
        index=True,
        comment="阶段ID"
    )
    branch_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_branch.branch_id"), 
        nullable=False, 
        index=True,
        comment="分支ID"
    )
    order: Mapped[int] = mapped_column(nullable=False, comment="顺序")
    
    # 节点类型
    node_type: Mapped[str] = mapped_column(String(32), nullable=False, comment="节点类型")
    
    # 节点内容
    title: Mapped[dict] = mapped_column(JSON, nullable=False, comment="节点标题（JSON，中英文）")
    description: Mapped[Optional[dict]] = mapped_column(JSON, comment="描述（JSON，中英文）")
    outputs: Mapped[Optional[dict]] = mapped_column(JSON, default=[], comment="输出名称列表（JSON）")
    output_ids: Mapped[Optional[dict]] = mapped_column(JSON, default=[], comment="产出物ID引用（JSON）")
    
    # 关联信息
    links: Mapped[Optional[dict]] = mapped_column(JSON, default=[], comment="链接列表（JSON）")
    
    # 索引
    __table_args__ = (
        {'mysql_charset': 'utf8mb4', 'mysql_collate': 'utf8mb4_unicode_ci'},
    )
    
    # 关系
    template: Mapped["SwimlaneTemplateModel"] = relationship("SwimlaneTemplateModel", back_populates="nodes")
    role: Mapped["SwimlaneRoleModel"] = relationship("SwimlaneRoleModel", back_populates="nodes")
    stage: Mapped["SwimlaneStageModel"] = relationship("SwimlaneStageModel")
    branch: Mapped["SwimlaneBranchModel"] = relationship("SwimlaneBranchModel", back_populates="nodes")
    
    # 作为源节点的边
    outgoing_edges: Mapped[list["SwimlaneEdgeModel"]] = relationship(
        "SwimlaneEdgeModel",
        foreign_keys="[SwimlaneEdgeModel.from_node_id]",
        back_populates="from_node",
        cascade="all, delete-orphan"
    )
    # 作为目标节点的边
    incoming_edges: Mapped[list["SwimlaneEdgeModel"]] = relationship(
        "SwimlaneEdgeModel",
        foreign_keys="[SwimlaneEdgeModel.to_node_id]",
        back_populates="to_node",
        cascade="all, delete-orphan"
    )
    
    # 实例关系
    instances: Mapped[list["SwimlaneNodeInstanceModel"]] = relationship(
        "SwimlaneNodeInstanceModel",
        primaryjoin="SwimlaneNodeModel.node_id==foreign(SwimlaneNodeInstanceModel.template_node_id)",
        back_populates="template_node",
        cascade="all, delete-orphan",
        viewonly=True
    )
    
    # 任务配置关系
    task_configs: Mapped[list["NodeTaskConfigModel"]] = relationship(
        "NodeTaskConfigModel",
        back_populates="node",
        cascade="all, delete-orphan"
    )
    
    # 任务实例关系
    task_instances: Mapped[list["TaskInstanceModel"]] = relationship(
        "TaskInstanceModel",
        back_populates="node",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<SwimlaneNodeModel(node_id='{self.node_id}', template_id='{self.template_id}')>"


class SwimlaneEdgeModel(BaseModel):
    """
    泳道图边模型（节点连接关系）
    
    属性:
        id: 主键ID（UUID字符串）
        edge_id: 边唯一标识
        template_id: 所属模板ID
        from_node_id: 起始节点ID
        to_node_id: 目标节点ID
        edge_type: 边类型（sequence/dependency/feedback/handoff）
        label: 边标签（多语言JSON）
        source_side: 起始连接边（left/right/top/bottom）
        target_side: 目标连接边（left/right/top/bottom）
    """
    
    __tablename__ = "swimlane_edge"
    
    # 覆盖id字段为String类型
    id: Mapped[str] = mapped_column(String(50), primary_key=True, comment="主键ID")
    
    # 基本信息
    edge_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, primary_key=True, comment="边ID")
    template_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_template.template_id"), 
        nullable=False, 
        index=True,
        comment="模板ID"
    )
    
    # 连接信息
    from_node_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_node.node_id"), 
        nullable=False, 
        index=True,
        comment="源节点ID"
    )
    to_node_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_node.node_id"), 
        nullable=False, 
        index=True,
        comment="目标节点ID"
    )
    edge_type: Mapped[str] = mapped_column(String(32), nullable=False, comment="边类型")
    
    # 边信息
    label: Mapped[Optional[dict]] = mapped_column(JSON, comment="边标签（JSON，中英文）")
    source_side: Mapped[Optional[str]] = mapped_column(String(16), comment="源连接边")
    target_side: Mapped[Optional[str]] = mapped_column(String(16), comment="目标连接边")
    
    # 关系
    template: Mapped["SwimlaneTemplateModel"] = relationship("SwimlaneTemplateModel", back_populates="edges")
    from_node: Mapped["SwimlaneNodeModel"] = relationship("SwimlaneNodeModel", foreign_keys=[from_node_id], back_populates="outgoing_edges")
    to_node: Mapped["SwimlaneNodeModel"] = relationship("SwimlaneNodeModel", foreign_keys=[to_node_id], back_populates="incoming_edges")
    
    def __repr__(self) -> str:
        return f"<SwimlaneEdgeModel(edge_id='{self.edge_id}', from_node_id='{self.from_node_id}', to_node_id='{self.to_node_id}')>"


class SwimlaneArtifactModel(BaseModel):
    """
    泳道图产出物模型
    
    属性:
        id: 主键ID（UUID字符串）
        artifact_id: 产出物唯一标识
        template_id: 所属模板ID
        artifact_name: 产出物名称（多语言JSON）
        artifact_type: 产出物类型
    """
    
    __tablename__ = "swimlane_artifact"
    
    # 覆盖id字段为String类型
    id: Mapped[str] = mapped_column(String(50), primary_key=True, comment="主键ID")
    
    # 基本信息
    artifact_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, primary_key=True, comment="产出物ID")
    template_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_template.template_id"), 
        nullable=False, 
        index=True,
        comment="模板ID"
    )
    
    # 产出物信息
    artifact_name: Mapped[dict] = mapped_column(JSON, nullable=False, comment="产出物名称（JSON，中英文）")
    artifact_type: Mapped[str] = mapped_column(String(32), nullable=False, comment="产出物类型")
    description: Mapped[Optional[dict]] = mapped_column(JSON, comment="描述（JSON，中英文）")
    
    # 关系
    template: Mapped["SwimlaneTemplateModel"] = relationship("SwimlaneTemplateModel", back_populates="artifacts")
    
    def __repr__(self) -> str:
        return f"<SwimlaneArtifactModel(artifact_id='{self.artifact_id}', template_id='{self.template_id}')>"