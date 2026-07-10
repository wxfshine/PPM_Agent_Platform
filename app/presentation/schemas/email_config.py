"""
邮箱配置相关模式定义
"""
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from enum import Enum


class EmailSyncStatus(str, Enum):
    """邮箱同步状态"""
    IDLE = "idle"
    SYNCING = "syncing"
    SUCCESS = "success"
    FAILED = "failed"
    DISABLED = "disabled"


# ============================================================
# 邮箱配置相关
# ============================================================

class EmailConfigBase(BaseModel):
    """邮箱配置基础"""
    email_address: str = Field(..., description="邮箱地址")
    # IMAP配置（可选）
    imap_server: Optional[str] = Field(None, description="IMAP服务器地址（可选）")
    imap_port: int = Field(default=993, description="IMAP端口")
    use_ssl: bool = Field(default=True, description="是否使用SSL")
    imap_enabled: bool = Field(default=True, description="是否启用IMAP协议")
    # EWS配置（可选）
    ews_server: Optional[str] = Field(None, description="EWS服务器地址（可选）")
    ews_enabled: bool = Field(default=False, description="是否启用EWS协议")
    is_default: bool = Field(default=False, description="是否为项目默认邮箱")
    is_active: bool = Field(default=True, description="是否启用")
    sync_folders: Optional[List[str]] = Field(default=["INBOX"], description="同步的邮件文件夹")


class EmailConfigCreate(EmailConfigBase):
    """创建邮箱配置"""
    email_password: str = Field(..., description="邮箱密码")
    is_auto_sync: bool = Field(default=False, description="是否开启自动同步")
    sync_interval_minutes: int = Field(default=5, description="同步间隔（分钟）")


class EmailConfigUpdate(BaseModel):
    """更新邮箱配置"""
    email_address: Optional[str] = None
    email_password: Optional[str] = Field(None, description="新密码（不修改则不传）")
    imap_server: Optional[str] = None
    imap_port: Optional[int] = None
    use_ssl: Optional[bool] = None
    imap_enabled: Optional[bool] = None
    ews_server: Optional[str] = None
    ews_enabled: Optional[bool] = None
    is_default: Optional[bool] = None
    is_active: Optional[bool] = None
    is_auto_sync: Optional[bool] = None
    sync_interval_minutes: Optional[int] = None
    sync_folders: Optional[List[str]] = None


class EmailConfigResponse(BaseModel):
    """邮箱配置响应（不含密码）"""
    config_id: str
    project_id: str
    email_address: str
    imap_server: Optional[str] = None
    imap_port: int
    use_ssl: bool
    imap_enabled: bool = True
    ews_server: Optional[str] = None
    ews_enabled: bool = False
    is_default: bool
    is_active: bool
    is_auto_sync: bool
    sync_interval_minutes: int
    last_sync_status: EmailSyncStatus
    last_sync_time: Optional[datetime] = None
    last_sync_error: Optional[str] = None
    sync_folders: Optional[List[str]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class EmailConfigListResponse(BaseModel):
    """邮箱配置列表响应"""
    total: int
    items: List[EmailConfigResponse]


# ============================================================
# 邮件原始数据相关
# ============================================================

class EmailRawMessageResponse(BaseModel):
    """邮件原始数据响应"""
    message_id: str
    config_id: str
    project_id: str
    subject: Optional[str] = None
    sender: Optional[str] = None
    recipients: Optional[List[str]] = None
    sent_time: Optional[datetime] = None
    received_time: Optional[datetime] = None
    folder: Optional[str] = None
    body_text: Optional[str] = None
    has_attachment: bool = Field(default=False, description="是否有附件")
    is_processed: bool
    processed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class EmailRawMessageListResponse(BaseModel):
    """邮件原始数据列表响应"""
    total: int
    items: List[EmailRawMessageResponse]


# ============================================================
# 节点任务配置 - 邮箱扩展
# ============================================================

class NodeTaskConfigEmailExtension(BaseModel):
    """节点任务配置 - 企业邮箱扩展字段"""
    email_use_default: bool = Field(default=True, description="是否使用项目默认邮箱")
    email_config_id: Optional[str] = Field(None, description="自定义邮箱配置ID")
    email_filter_keywords: Optional[str] = Field(None, description="邮件过滤关键词（逗号分隔）")
    email_folder: Optional[str] = Field(default="INBOX", description="读取的邮件文件夹")


# ============================================================
# 同步相关
# ============================================================

class EmailSyncRequest(BaseModel):
    """手动同步请求"""
    folder: Optional[str] = Field(default="INBOX", description="同步的邮件文件夹")
    limit: Optional[int] = Field(default=50, description="最大同步邮件数量")


class EmailSyncStatusResponse(BaseModel):
    """同步状态响应"""
    config_id: str
    project_id: str
    email_address: str
    sync_status: EmailSyncStatus
    last_sync_time: Optional[datetime] = None
    last_sync_error: Optional[str] = None
    total_messages_synced: int = Field(default=0, description="已同步邮件总数")
    is_auto_sync: bool
    sync_interval_minutes: int


# ============================================================
# 预设邮箱服务器配置
# ============================================================

EMAIL_PRESETS = {
    "outlook": {
        "name": "Outlook",
        "imap_server": "outlook.office365.com",
        "imap_port": 993,
        "use_ssl": True
    },
    "qq": {
        "name": "QQ邮箱",
        "imap_server": "imap.qq.com",
        "imap_port": 993,
        "use_ssl": True
    },
    "163": {
        "name": "163邮箱",
        "imap_server": "imap.163.com",
        "imap_port": 993,
        "use_ssl": True
    },
    "enterprise_non_ssl": {
        "name": "企业自建邮箱（非SSL，端口143）",
        "imap_server": "mail.cmgos.com",
        "imap_port": 143,
        "use_ssl": False
    },
    "enterprise_ssl": {
        "name": "企业自建邮箱（SSL，端口993）",
        "imap_server": "mail.cmgos.com",
        "imap_port": 993,
        "use_ssl": True
    }
}