"""
数据模型包
导出所有数据模型
"""

from app.persistence.models.base_model import Base, BaseModel

from app.persistence.models.core_model import (
    ProjectModel,
    MonthlyIterationModel,
    ProcessNodeModel,
    ProjectStatus,
    IterationStatus,
    NodeType,
    NodeStatus,
    # 节点追踪模型
    NodeStatusHistoryModel,
    TaskProgressModel,
    RiskRecordModel,
    ApprovalRecordModel,
    TFSSyncLogModel,
    RiskLevel,
    RiskStatus,
    ApprovalType,
    ApprovalStatus,
    SyncType,
    SyncStatus,
    # 新增模型
    IterationScheduleConfigModel,
    ScheduleType,
)

from app.persistence.models.extension_model import (
    SwimlaneNodeInstanceModel,
    TaskModel,
    NodeInstanceStatus,
    ExtensionTaskStatus,
    ScheduleType,
    # 新增模型
    NodeTaskConfigModel,
    TaskInstanceModel,
    TaskImportance,
    CompletionSystem,
    TaskInstanceStatus,
    # 企业邮箱配置模型
    ProjectEmailConfigModel,
    EmailRawMessageModel,
    EmailSyncStatus,
)

from app.persistence.models.user_model import (
    UserModel,
    UserRole
)

from app.persistence.models.permission_model import (
    ProjectManagerModel,
    ProjectMemberModel
)

from app.persistence.models.swimlane_model import (
    SwimlaneTemplateModel,
    ProjectSwimlaneModel,
    SwimlaneRoleModel,
    SwimlaneStageModel,
    SwimlaneBranchModel,
    SwimlaneNodeModel,
    SwimlaneEdgeModel,
    SwimlaneArtifactModel
)

from app.persistence.models.file_and_ai_model import (
    FileRecordModel,
    AgentSessionModel,
    AgentMessageModel,
    DynamicTaskModel,
    DynamicFuncModel,
    SessionStatus,
    MessageRole,
    TaskStatus,
    FuncStatus
)

__all__ = [
    # 基础模型
    "Base",
    "BaseModel",

    # 核心业务模型
    "ProjectModel",
    "MonthlyIterationModel",
    "ProcessNodeModel",
    "ProjectStatus",
    "IterationStatus",
    "NodeType",
    "NodeStatus",

    # 扩展业务模型
    "NodeStatusHistoryModel",
    "TaskProgressModel",
    "RiskRecordModel",
    "ApprovalRecordModel",
    "TFSSyncLogModel",
    "RiskLevel",
    "RiskStatus",
    "ApprovalType",
    "ApprovalStatus",
    "SyncType",
    "SyncStatus",
    "SwimlaneNodeInstanceModel",
    "TaskModel",
    "IterationScheduleConfigModel",
    "NodeInstanceStatus",
    "ScheduleType",
    "ExtensionTaskStatus",
    # 新增模型
    "NodeTaskConfigModel",
    "TaskInstanceModel",
    "TaskImportance",
    "CompletionSystem",
    "TaskInstanceStatus",
    # 企业邮箱配置模型
    "ProjectEmailConfigModel",
    "EmailRawMessageModel",
    "EmailSyncStatus",

    # 用户权限模型
    "UserModel",
    "UserRole",
    "ProjectManagerModel",
    "ProjectMemberModel",

    # 泳道图模型
    "SwimlaneTemplateModel",
    "ProjectSwimlaneModel",
    "SwimlaneRoleModel",
    "SwimlaneStageModel",
    "SwimlaneBranchModel",
    "SwimlaneNodeModel",
    "SwimlaneEdgeModel",
    "SwimlaneArtifactModel",

    # 文件和AI模型
    "FileRecordModel",
    "AgentSessionModel",
    "AgentMessageModel",
    "DynamicTaskModel",
    "DynamicFuncModel",
    "SessionStatus",
    "MessageRole",
    "TaskStatus",
    "FuncStatus"
]