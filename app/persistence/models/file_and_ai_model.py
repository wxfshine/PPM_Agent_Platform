"""
文件数据模型和AI预留扩展数据模型
"""
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, Boolean, Text, Float, ForeignKey, Enum as SQLEnum
from datetime import datetime
from typing import Optional
import enum

from app.persistence.models.base_model import BaseModel


class FileRecordModel(BaseModel):
    """
    文件记录模型
    
    属性:
        file_id: 文件ID
        file_name: 文件名
        file_type: 文件类型
        file_size: 文件大小（字节）
        file_path: 存储路径
        encrypted_path: 加密存储路径
        uploader: 上传人
        upload_time: 上传时间
        related_iteration: 关联迭代ID
        related_node: 关联节点ID
        ocr_text: OCR识别文本
        file_hash: 文件哈希值
        mime_type: MIME类型
        is_encrypted: 是否加密
        download_count: 下载次数
        last_download_time: 最后下载时间
    """
    
    __tablename__ = "file_record"
    
    # 基本信息
    file_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="文件ID")
    file_name: Mapped[str] = mapped_column(String(255), nullable=False, comment="文件名")
    file_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="文件类型")
    file_size: Mapped[int] = mapped_column(Integer, nullable=False, comment="文件大小（字节）")
    
    # 存储路径
    file_path: Mapped[str] = mapped_column(String(500), nullable=False, comment="存储路径")
    encrypted_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="加密存储路径")
    
    # 上传信息
    uploader: Mapped[str] = mapped_column(String(50), nullable=False, comment="上传人")
    upload_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="上传时间")
    
    # 关联信息
    related_iteration: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="关联迭代ID")
    related_node: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="关联节点ID")
    
    # OCR和处理
    ocr_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="OCR识别文本")
    file_hash: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, comment="文件哈希值")
    mime_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, comment="MIME类型")
    
    # 加密状态
    is_encrypted: Mapped[bool] = mapped_column(Boolean, default=False, comment="是否加密")
    
    # 下载统计
    download_count: Mapped[int] = mapped_column(Integer, default=0, comment="下载次数")
    last_download_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="最后下载时间")
    
    def __repr__(self) -> str:
        return f"<FileRecordModel(file_id='{self.file_id}', file_name='{self.file_name}')>"


# ==================== AI预留扩展数据模型 ====================

class SessionStatus(str, enum.Enum):
    """会话状态"""
    ACTIVE = "active"
    CLOSED = "closed"
    TIMEOUT = "timeout"


class MessageRole(str, enum.Enum):
    """消息角色"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class TaskStatus(str, enum.Enum):
    """动态任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class FuncStatus(str, enum.Enum):
    """功能状态"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DEPRECATED = "deprecated"


# SQLAlchemy 枚举类型定义
SessionStatusEnum = SQLEnum(SessionStatus, name="session_status", create_constraint=True, native_enum=True)
MessageRoleEnum = SQLEnum(MessageRole, name="message_role", create_constraint=True, native_enum=True)
TaskStatusEnum = SQLEnum(TaskStatus, name="task_status", create_constraint=True, native_enum=True)
FuncStatusEnum = SQLEnum(FuncStatus, name="func_status", create_constraint=True, native_enum=True)


class AgentSessionModel(BaseModel):
    """
    AI对话会话表模型（二期预留）
    
    属性:
        session_id: 会话ID
        user_id: 用户ID
        session_start_time: 会话开始时间
        session_end_time: 会话结束时间
        status: 会话状态
        context: 会话上下文（JSON格式）
        topic: 会话主题
        message_count: 消息数量
    """
    
    __tablename__ = "agent_session"
    
    # 基本信息
    session_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="会话ID")
    user_id: Mapped[str] = mapped_column(String(50), nullable=False, comment="用户ID")
    
    # 时间信息
    session_start_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="会话开始时间")
    session_end_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="会话结束时间")
    
    # 会话状态
    status: Mapped[SessionStatus] = mapped_column(SessionStatusEnum, default=SessionStatus.ACTIVE, nullable=False, comment="会话状态")
    
    # 会话详情
    context: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="会话上下文（JSON格式）")
    topic: Mapped[Optional[str]] = mapped_column(String(200), nullable=True, comment="会话主题")
    message_count: Mapped[int] = mapped_column(Integer, default=0, comment="消息数量")
    
    # 关系
    messages: Mapped[list["AgentMessageModel"]] = relationship(
        "AgentMessageModel",
        back_populates="session",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<AgentSessionModel(session_id='{self.session_id}', status='{self.status}')>"


class MessageRole(str, enum.Enum):
    """消息角色"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class AgentMessageModel(BaseModel):
    """
    AI对话记录表模型（二期预留）
    
    属性:
        message_id: 消息ID
        session_id: 会话ID
        role: 消息角色
        content: 消息内容
        message_time: 消息时间
        token_count: Token数量
        model: 使用的模型
        metadata: 元数据（JSON格式）
    """
    
    __tablename__ = "agent_message"
    
    # 基本信息
    message_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="消息ID")
    session_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("agent_session.session_id"), 
        nullable=False, 
        comment="会话ID"
    )
    
    # 消息内容
    role: Mapped[MessageRole] = mapped_column(MessageRoleEnum, nullable=False, comment="消息角色")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="消息内容")
    
    # 时间信息
    message_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, comment="消息时间")
    
    # Token和模型
    token_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="Token数量")
    model: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="使用的模型")
    
    # 元数据
    extra_data: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="元数据（JSON格式）")
    
    # 关系
    session: Mapped["AgentSessionModel"] = relationship("AgentSessionModel", back_populates="messages")
    
    def __repr__(self) -> str:
        return f"<AgentMessageModel(message_id='{self.message_id}', role='{self.role}')>"


class TaskStatus(str, enum.Enum):
    """动态任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class DynamicTaskModel(BaseModel):
    """
    自定义任务表模型（二期预留）
    
    属性:
        task_id: 任务ID
        task_name: 任务名称
        task_desc: 任务描述
        task_config: 任务配置（JSON格式）
        task_type: 任务类型
        status: 任务状态
        priority: 优先级
        start_time: 开始时间
        end_time: 结束时间
        result: 任务结果（JSON格式）
        error_message: 错误信息
        related_session_id: 关联会话ID
    """
    
    __tablename__ = "dynamic_task"
    
    # 基本信息
    task_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="任务ID")
    task_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="任务名称")
    task_desc: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="任务描述")
    task_config: Mapped[str] = mapped_column(Text, nullable=False, comment="任务配置（JSON格式）")
    task_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="任务类型")
    
    # 任务状态
    status: Mapped[TaskStatus] = mapped_column(TaskStatusEnum, default=TaskStatus.PENDING, comment="任务状态")
    priority: Mapped[int] = mapped_column(Integer, default=5, comment="优先级")
    
    # 时间信息
    start_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="开始时间")
    end_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="结束时间")
    
    # 结果信息
    result: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="任务结果（JSON格式）")
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="错误信息")
    
    # 关联
    related_session_id: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="关联会话ID")
    
    def __repr__(self) -> str:
        return f"<DynamicTaskModel(task_id='{self.task_id}', status='{self.status}')>"


class FuncStatus(str, enum.Enum):
    """功能状态"""
    ACTIVE = "active"
    INACTIVE = "inactive"
    DISABLED = "disabled"


class DynamicFuncModel(BaseModel):
    """
    动态功能注册表模型（二期预留）
    
    属性:
        func_id: 功能ID
        func_name: 功能名称
        func_desc: 功能描述
        func_type: 功能类型
        status: 功能状态
        config: 配置（JSON格式）
        code: 功能代码
        version: 版本
        created_by: 创建人
        last_executed_time: 最后执行时间
        execution_count: 执行次数
    """
    
    __tablename__ = "dynamic_func"
    
    # 基本信息
    func_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="功能ID")
    func_name: Mapped[str] = mapped_column(String(100), nullable=False, comment="功能名称")
    func_desc: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="功能描述")
    func_type: Mapped[str] = mapped_column(String(50), nullable=False, comment="功能类型")
    
    # 功能状态
    status: Mapped[FuncStatus] = mapped_column(FuncStatusEnum, default=FuncStatus.INACTIVE, comment="功能状态")
    
    # 配置和代码
    config: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="配置（JSON格式）")
    code: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="功能代码")
    version: Mapped[str] = mapped_column(String(20), default="1.0.0", comment="版本")
    
    # 执行统计
    last_executed_time: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="最后执行时间")
    execution_count: Mapped[int] = mapped_column(Integer, default=0, comment="执行次数")
    
    def __repr__(self) -> str:
        return f"<DynamicFuncModel(func_id='{self.func_id}', status='{self.status}')>"