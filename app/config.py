"""
全局配置类
从环境变量加载所有配置项
"""
from typing import List, Union
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator


class DatabaseConfig(BaseSettings):
    """数据库配置"""
    
    db_host: str = Field(default="localhost", description="数据库主机")
    db_port: int = Field(default=3306, description="数据库端口")
    db_user: str = Field(default="root", description="数据库用户")
    db_password: str = Field(default="", description="数据库密码")
    db_name: str = Field(default="ppm_platform", description="数据库名称")
    
    @property
    def database_url(self) -> str:
        """生成数据库连接URL"""
        return f"mysql+pymysql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="",
        extra="ignore"
    )


class AppConfig(BaseSettings):
    """应用配置"""
    
    app_host: str = Field(default="0.0.0.0", description="应用主机")
    app_port: int = Field(default=8000, description="应用端口")
    app_debug: bool = Field(default=False, description="调试模式")
    secret_key: str = Field(default="your-secret-key", description="JWT密钥")
    algorithm: str = Field(default="HS256", description="JWT算法")
    access_token_expire_minutes: int = Field(default=30, description="Token过期时间（分钟）")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class SharePointConfig(BaseSettings):
    """SharePoint配置"""
    
    sharepoint_api_url: str = Field(default="", description="SharePoint API地址")
    sharepoint_api_key: str = Field(default="", description="SharePoint API密钥")
    sharepoint_site_id: str = Field(default="", description="SharePoint站点ID")
    sharepoint_enabled: bool = Field(default=True, description="是否启用SharePoint采集")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class TFSConfig(BaseSettings):
    """TFS配置"""
    
    tfs_api_url: str = Field(default="", description="TFS API地址")
    tfs_api_token: str = Field(default="", description="TFS API令牌")
    tfs_project: str = Field(default="", description="TFS项目名称")
    tfs_enabled: bool = Field(default=True, description="是否启用TFS同步")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class OutlookConfig(BaseSettings):
    """Outlook配置"""
    
    outlook_email: str = Field(default="", description="项目邮箱")
    outlook_password: str = Field(default="", description="邮箱密码")
    outlook_imap_server: str = Field(default="", description="IMAP服务器")
    outlook_imap_port: int = Field(default=993, description="IMAP端口")
    outlook_enabled: bool = Field(default=True, description="是否启用Outlook采集")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class TestLinkConfig(BaseSettings):
    """TestLink配置"""
    
    testlink_api_url: str = Field(default="", description="TestLink API地址")
    testlink_api_key: str = Field(default="", description="TestLink API密钥")
    testlink_enabled: bool = Field(default=True, description="是否启用TestLink采集")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class FTPConfig(BaseSettings):
    """FTP配置"""
    
    ftp_host: str = Field(default="", description="FTP主机")
    ftp_port: int = Field(default=21, description="FTP端口")
    ftp_user: str = Field(default="", description="FTP用户")
    ftp_password: str = Field(default="", description="FTP密码")
    ftp_enabled: bool = Field(default=True, description="是否启用FTP采集")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class HawkeyeConfig(BaseSettings):
    """Hawkeye配置"""
    
    hawkeye_api_url: str = Field(default="", description="Hawkeye API地址")
    hawkeye_api_key: str = Field(default="", description="Hawkeye API密钥")
    hawkeye_enabled: bool = Field(default=True, description="是否启用Hawkeye采集")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class EmailConfig(BaseSettings):
    """邮件配置"""
    
    smtp_host: str = Field(default="", description="SMTP服务器")
    smtp_port: int = Field(default=587, description="SMTP端口")
    smtp_user: str = Field(default="", description="SMTP用户")
    smtp_password: str = Field(default="", description="SMTP密码")
    smtp_from: str = Field(default="", description="发件人")
    smtp_use_tls: bool = Field(default=True, description="是否使用TLS")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class OCRConfig(BaseSettings):
    """OCR配置"""
    
    ocr_engine: str = Field(default="tesseract", description="OCR引擎")
    ocr_lang: str = Field(default="chi_sim+eng", description="OCR语言")
    ocr_path: str = Field(default="C:\\Program Files\\Tesseract-OCR\\tesseract.exe", description="OCR路径")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class LogConfig(BaseSettings):
    """日志配置"""
    
    log_level: str = Field(default="INFO", description="日志级别")
    log_file: str = Field(default="logs/ppm_platform.log", description="日志文件路径")
    log_rotation: str = Field(default="10 MB", description="日志轮转大小")
    log_retention: str = Field(default="30 days", description="日志保留时间")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class FileStorageConfig(BaseSettings):
    """文件存储配置"""
    
    file_storage_path: str = Field(default="./uploads", description="文件存储路径")
    file_max_size: int = Field(default=104857600, description="文件最大大小（字节）")
    file_allowed_extensions: str = Field(
        default=".png,.jpg,.jpeg,.pdf,.txt,.log,.doc,.docx,.xls,.xlsx",
        description="允许的文件扩展名（逗号分隔）"
    )
    
    def get_extension_list(self) -> List[str]:
        """获取扩展名列表"""
        return [ext.strip() for ext in self.file_allowed_extensions.split(",")]
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class SchedulerConfig(BaseSettings):
    """定时任务配置"""
    
    scheduler_timezone: str = Field(default="Asia/Shanghai", description="时区")
    scheduler_collector_enabled: bool = Field(default=True, description="是否启用采集任务")
    scheduler_sla_scan_enabled: bool = Field(default=True, description="是否启用SLA扫描")
    scheduler_risk_check_enabled: bool = Field(default=True, description="是否启用风险检查")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class SecurityConfig(BaseSettings):
    """安全配置"""

    encryption_key: str = Field(default="your-32-byte-encryption-key", description="加密密钥")
    security_audit_enabled: bool = Field(default=True, description="是否启用审计")
    security_monitor_enabled: bool = Field(default=True, description="是否启用监控")
    max_pms_per_project: int = Field(default=3, description="每个项目最大PM数量")

    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class PerformanceConfig(BaseSettings):
    """性能配置"""
    
    max_workers: int = Field(default=4, description="最大工作进程数")
    batch_size: int = Field(default=100, description="批处理大小")
    request_timeout: int = Field(default=30, description="请求超时时间（秒）")
    db_pool_size: int = Field(default=10, description="数据库连接池大小")
    db_max_overflow: int = Field(default=20, description="数据库连接池最大溢出")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class LLMConfig(BaseSettings):
    """LLM配置（二期预留）"""
    
    openai_api_key: str = Field(default="", description="OpenAI API密钥")
    openai_api_base: str = Field(default="https://api.openai.com/v1", description="OpenAI API地址")
    openai_model: str = Field(default="gpt-4", description="OpenAI模型")
    openai_temperature: float = Field(default=0.7, description="温度参数")
    openai_max_tokens: int = Field(default=2000, description="最大Token数")
    llm_enabled: bool = Field(default=False, description="是否启用LLM功能")
    
    model_config = SettingsConfigDict(env_prefix="", extra="ignore")


class Settings(BaseSettings):
    """全局配置类"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # 子配置
    database: DatabaseConfig = DatabaseConfig()
    app: AppConfig = AppConfig()
    sharepoint: SharePointConfig = SharePointConfig()
    tfs: TFSConfig = TFSConfig()
    outlook: OutlookConfig = OutlookConfig()
    testlink: TestLinkConfig = TestLinkConfig()
    ftp: FTPConfig = FTPConfig()
    hawkeye: HawkeyeConfig = HawkeyeConfig()
    email: EmailConfig = EmailConfig()
    ocr: OCRConfig = OCRConfig()
    log: LogConfig = LogConfig()
    file_storage: FileStorageConfig = FileStorageConfig()
    scheduler: SchedulerConfig = SchedulerConfig()
    security: SecurityConfig = SecurityConfig()
    performance: PerformanceConfig = PerformanceConfig()
    llm: LLMConfig = LLMConfig()


# 全局配置实例
settings = Settings()
