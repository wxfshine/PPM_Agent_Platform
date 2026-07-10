"""
项目邮箱配置 API 路由

提供企业邮箱配置的 CRUD 操作，支持 IMAP 协议连接企业自建邮箱
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from loguru import logger
from pydantic import BaseModel
import json
import uuid
from datetime import datetime

from app.presentation.schemas.common import BaseResponse, PaginatedResponse
from app.presentation.schemas.email_config import (
    EmailConfigCreate,
    EmailConfigUpdate,
    EmailConfigResponse,
    EmailConfigListResponse,
    EmailSyncRequest,
    EmailSyncStatusResponse,
    EmailRawMessageResponse,
    EmailRawMessageListResponse,
    EMAIL_PRESETS
)
from app.security.auth_rbac import get_current_user, require_permission, Permission, RBACManager
from app.persistence.db_connect import db_manager
from app.persistence.models.extension_model import (
    ProjectEmailConfigModel,
    EmailRawMessageModel,
    EmailSyncStatus
)
from sqlalchemy import select, func

router = APIRouter(prefix="/projects/{project_id}/email-configs", tags=["项目邮箱配置"])


# ============================================================
# 辅助函数
# ============================================================

async def get_project_email_config(
    session,
    project_id: str,
    config_id: str
) -> Optional[ProjectEmailConfigModel]:
    """获取单个邮箱配置"""
    if config_id == "default":
        result = await session.execute(
            select(ProjectEmailConfigModel).where(
                ProjectEmailConfigModel.project_id == project_id,
                ProjectEmailConfigModel.is_default == True,
                ProjectEmailConfigModel.is_deleted == False
            )
        )
    else:
        result = await session.execute(
            select(ProjectEmailConfigModel).where(
                ProjectEmailConfigModel.config_id == config_id,
                ProjectEmailConfigModel.project_id == project_id,
                ProjectEmailConfigModel.is_deleted == False
            )
        )
    return result.scalar_one_or_none()


def encrypt_password(password: str) -> str:
    """
    加密密码（使用项目已有的加密机制）
    TODO: 对接项目现有的加密工具
    """
    # 暂时使用简单加密，实际应使用项目的 ENCRYPTION_KEY
    from cryptography.fernet import Fernet
    import base64
    import os
    
    # 从环境变量获取加密密钥
    from app.config import settings
    key = settings.ENCRYPTION_KEY.encode() if hasattr(settings, 'ENCRYPTION_KEY') else b'default-key-32-bytes-long-please!'
    # 确保密钥长度正确（Fernet 需要 32 字节 base64 编码的密钥）
    key_bytes = base64.urlsafe_b64encode(key[:32].ljust(32, b'='))
    f = Fernet(key_bytes)
    return f.encrypt(password.encode()).decode()


def decrypt_password(encrypted_password: str) -> str:
    """解密密码"""
    from cryptography.fernet import Fernet
    import base64
    
    from app.config import settings
    key = settings.ENCRYPTION_KEY.encode() if hasattr(settings, 'ENCRYPTION_KEY') else b'default-key-32-bytes-long-please!'
    key_bytes = base64.urlsafe_b64encode(key[:32].ljust(32, b'='))
    f = Fernet(key_bytes)
    return f.decrypt(encrypted_password.encode()).decode()


def model_to_response(model: ProjectEmailConfigModel) -> EmailConfigResponse:
    """将模型转换为响应对象"""
    sync_folders = None
    if model.sync_folders:
        try:
            sync_folders = json.loads(model.sync_folders)
        except:
            sync_folders = [model.sync_folders]
    
    return EmailConfigResponse(
        config_id=model.config_id,
        project_id=model.project_id,
        email_address=model.email_address,
        imap_server=model.imap_server,
        imap_port=model.imap_port,
        use_ssl=model.use_ssl,
        imap_enabled=model.imap_enabled if hasattr(model, 'imap_enabled') else True,
        ews_server=model.ews_server if hasattr(model, 'ews_server') else None,
        ews_enabled=model.ews_enabled if hasattr(model, 'ews_enabled') else False,
        is_default=model.is_default,
        is_active=model.is_active,
        is_auto_sync=model.is_auto_sync,
        sync_interval_minutes=model.sync_interval_minutes,
        last_sync_status=model.last_sync_status,
        last_sync_time=model.last_sync_time,
        last_sync_error=model.last_sync_error,
        sync_folders=sync_folders,
        created_at=model.created_at,
        updated_at=model.updated_at
    )


# ============================================================
# API 路由
# ============================================================

@router.get("/presets", response_model=BaseResponse)
async def get_email_presets(
    current_user: dict = Depends(get_current_user)
):
    """
    获取邮箱服务器预设配置
    
    返回常用的邮箱服务器配置，方便前端快速选择
    """
    return BaseResponse(
        data=EMAIL_PRESETS,
        message="获取邮箱预设配置成功"
    )


@router.get("", response_model=BaseResponse)
async def list_email_configs(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    获取项目的所有邮箱配置列表
    
    返回项目中配置的所有邮箱，密码字段已脱敏
    """
    async with db_manager.get_session_factory()() as session:
        result = await session.execute(
            select(ProjectEmailConfigModel).where(
                ProjectEmailConfigModel.project_id == project_id,
                ProjectEmailConfigModel.is_deleted == False
            ).order_by(
                ProjectEmailConfigModel.is_default.desc(),
                ProjectEmailConfigModel.created_at.desc()
            )
        )
        configs = result.scalars().all()
        
        return BaseResponse(
            data=EmailConfigListResponse(
                total=len(configs),
                items=[model_to_response(c) for c in configs]
            ),
            message=f"获取项目 {project_id} 的邮箱配置成功"
        )


@router.get("/default", response_model=BaseResponse)
async def get_default_email_config(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    获取项目的默认邮箱配置
    """
    async with db_manager.get_session_factory()() as session:
        result = await session.execute(
            select(ProjectEmailConfigModel).where(
                ProjectEmailConfigModel.project_id == project_id,
                ProjectEmailConfigModel.is_default == True,
                ProjectEmailConfigModel.is_active == True,
                ProjectEmailConfigModel.is_deleted == False
            )
        )
        config = result.scalar_one_or_none()
        
        if not config:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message="该项目未配置默认邮箱"
            )
        
        return BaseResponse(
            data=model_to_response(config),
            message="获取默认邮箱配置成功"
        )


@router.post("", response_model=BaseResponse)
async def create_email_config(
    project_id: str,
    request: EmailConfigCreate,
    current_user: dict = Depends(require_permission(Permission.PROJECT_UPDATE))
):
    """
    创建邮箱配置
    
    仅管理员和项目经理可以创建
    """
    async with db_manager.get_session_factory()() as session:
        # 检查项目是否存在
        from app.persistence.models.core_model import ProjectModel
        project_result = await session.execute(
            select(ProjectModel).where(ProjectModel.project_id == project_id)
        )
        if not project_result.scalar_one_or_none():
            return BaseResponse(
                success=False,
                code="PROJECT_NOT_FOUND",
                message=f"项目 {project_id} 不存在"
            )
        
        # 生成配置ID
        config_id = f"{project_id}_email_{uuid.uuid4().hex[:8]}"
        
        # 加密密码
        encrypted_password = encrypt_password(request.email_password)
        
        # 如果设为默认，先取消其他默认
        if request.is_default:
            await session.execute(
                select(ProjectEmailConfigModel).where(
                    ProjectEmailConfigModel.project_id == project_id,
                    ProjectEmailConfigModel.is_default == True
                )
            )
            # 更新其他配置为非默认
            existing_defaults = await session.execute(
                select(ProjectEmailConfigModel).where(
                    ProjectEmailConfigModel.project_id == project_id,
                    ProjectEmailConfigModel.is_default == True
                )
            )
            for old_default in existing_defaults.scalars().all():
                old_default.is_default = False
        
        # 创建配置
        new_config = ProjectEmailConfigModel(
            config_id=config_id,
            project_id=project_id,
            email_address=request.email_address,
            email_password=encrypted_password,
            imap_server=request.imap_server,
            imap_port=request.imap_port,
            use_ssl=request.use_ssl,
            imap_enabled=request.imap_enabled,
            ews_server=request.ews_server,
            ews_enabled=request.ews_enabled,
            is_default=request.is_default,
            is_active=request.is_active,
            is_auto_sync=request.is_auto_sync,
            sync_interval_minutes=request.sync_interval_minutes,
            sync_folders=json.dumps(request.sync_folders) if request.sync_folders else None,
            last_sync_status=EmailSyncStatus.IDLE
        )
        
        session.add(new_config)
        await session.commit()
        await session.refresh(new_config)
        
        logger.info(f"[EMAIL] 创建邮箱配置成功: config_id={config_id}, email={request.email_address}, project={project_id}")
        
        return BaseResponse(
            data=model_to_response(new_config),
            message="创建邮箱配置成功"
        )


@router.patch("/{config_id}", response_model=BaseResponse)
async def update_email_config(
    project_id: str,
    config_id: str,
    request: EmailConfigUpdate,
    current_user: dict = Depends(require_permission(Permission.PROJECT_UPDATE))
):
    """
    更新邮箱配置
    
    仅管理员和项目经理可以更新
    """
    async with db_manager.get_session_factory()() as session:
        config = await get_project_email_config(session, project_id, config_id)
        
        if not config:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"邮箱配置 {config_id} 不存在"
            )
        
        # 更新字段
        if request.email_address is not None:
            config.email_address = request.email_address
        if request.email_password is not None:
            config.email_password = encrypt_password(request.email_password)
        if request.imap_server is not None:
            config.imap_server = request.imap_server
        if request.imap_port is not None:
            config.imap_port = request.imap_port
        if request.use_ssl is not None:
            config.use_ssl = request.use_ssl
        if request.imap_enabled is not None:
            config.imap_enabled = request.imap_enabled
        if request.ews_server is not None:
            config.ews_server = request.ews_server
        if request.ews_enabled is not None:
            config.ews_enabled = request.ews_enabled
        if request.is_active is not None:
            config.is_active = request.is_active
        if request.is_auto_sync is not None:
            config.is_auto_sync = request.is_auto_sync
        if request.sync_interval_minutes is not None:
            config.sync_interval_minutes = request.sync_interval_minutes
        if request.sync_folders is not None:
            config.sync_folders = json.dumps(request.sync_folders)
        
        # 处理默认邮箱切换
        if request.is_default is not None and request.is_default:
            # 取消其他默认
            existing_defaults = await session.execute(
                select(ProjectEmailConfigModel).where(
                    ProjectEmailConfigModel.project_id == project_id,
                    ProjectEmailConfigModel.is_default == True,
                    ProjectEmailConfigModel.config_id != config_id
                )
            )
            for old_default in existing_defaults.scalars().all():
                old_default.is_default = False
            config.is_default = True
        
        await session.commit()
        await session.refresh(config)
        
        logger.info(f"[EMAIL] 更新邮箱配置成功: config_id={config_id}")
        
        return BaseResponse(
            data=model_to_response(config),
            message="更新邮箱配置成功"
        )


@router.delete("/{config_id}", response_model=BaseResponse)
async def delete_email_config(
    project_id: str,
    config_id: str,
    current_user: dict = Depends(require_permission(Permission.PROJECT_UPDATE))
):
    """
    删除邮箱配置（软删除）
    
    仅管理员和项目经理可以删除
    """
    async with db_manager.get_session_factory()() as session:
        config = await get_project_email_config(session, project_id, config_id)
        
        if not config:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"邮箱配置 {config_id} 不存在"
            )
        
        config.is_deleted = True
        await session.commit()
        
        logger.info(f"[EMAIL] 删除邮箱配置成功: config_id={config_id}")
        
        return BaseResponse(message="删除邮箱配置成功")


@router.post("/{config_id}/test-connection", response_model=BaseResponse)
async def test_email_connection(
    project_id: str,
    config_id: str,
    current_user: dict = Depends(require_permission(Permission.PROJECT_UPDATE))
):
    """
    测试邮箱连接
    
    尝试连接邮箱服务器，验证配置是否正确
    """
    async with db_manager.get_session_factory()() as session:
        config = await get_project_email_config(session, project_id, config_id)
        
        if not config:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"邮箱配置 {config_id} 不存在"
            )
        
        # 尝试连接
        try:
            import imaplib
            
            # 解密密码
            password = decrypt_password(config.email_password)
            
            # 连接 IMAP 服务器
            if config.use_ssl:
                mail = imaplib.IMAP4_SSL(config.imap_server, config.imap_port)
            else:
                mail = imaplib.IMAP4(config.imap_server, config.imap_port)
            
            # 登录
            mail.login(config.email_address, password)
            
            # 测试列出邮箱
            status, folders = mail.list()
            mail.logout()
            
            logger.info(f"[EMAIL] 邮箱连接测试成功: config_id={config_id}, folders={len(folders)}")
            
            return BaseResponse(
                data={
                    "success": True,
                    "message": f"连接成功，发现 {len(folders)} 个邮箱文件夹",
                    "folders_count": len(folders)
                },
                message="邮箱连接测试成功"
            )
            
        except Exception as e:
            logger.error(f"[EMAIL] 邮箱连接测试失败: config_id={config_id}, error={str(e)}")
            
            return BaseResponse(
                success=False,
                code="CONNECTION_FAILED",
                message=f"连接失败: {str(e)}"
            )


@router.post("/{config_id}/sync", response_model=BaseResponse)
async def trigger_email_sync(
    project_id: str,
    config_id: str,
    request: EmailSyncRequest = None,
    current_user: dict = Depends(require_permission(Permission.PROJECT_UPDATE))
):
    """
    手动触发邮箱同步
    
    从邮箱拉取邮件并存储到数据库
    """
    async with db_manager.get_session_factory()() as session:
        config = await get_project_email_config(session, project_id, config_id)
        
        if not config:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"邮箱配置 {config_id} 不存在"
            )
        
        # 更新同步状态
        config.last_sync_status = EmailSyncStatus.SYNCING
        await session.commit()
        
        try:
            # 执行同步
            # TODO: 调用邮箱采集服务
            from app.data_processing.email_collector.email_collector_service import EmailCollectorService
            
            collector = EmailCollectorService()
            sync_result = await collector.sync_emails(
                config=config,
                folder=request.folder if request else "INBOX",
                limit=request.limit if request else 50
            )
            
            # 更新同步状态
            config.last_sync_status = EmailSyncStatus.SUCCESS
            config.last_sync_time = datetime.now()
            config.last_sync_error = None
            await session.commit()
            
            logger.info(f"[EMAIL] 手动同步成功: config_id={config_id}, synced={sync_result.get('synced_count', 0)}")

            synced = sync_result.get("synced_count", 0)
            total = sync_result.get("total_messages", 0)
            errors = sync_result.get("error_count", 0)
            skipped = sync_result.get("skipped_count", 0)
            protocol = sync_result.get("protocol_used", "unknown")

            # 根据结果给出更准确的提示
            if errors > 0 and synced == 0:
                msg = f"同步完成但未保存任何邮件：收件箱共 {total} 封，失败 {errors} 封（使用 {protocol.upper()} 协议）"
            elif errors > 0 and synced > 0:
                msg = f"同步部分成功：收件箱共 {total} 封，成功 {synced} 封，跳过 {skipped} 封，失败 {errors} 封（使用 {protocol.upper()} 协议）"
            else:
                msg = f"同步成功：收件箱共 {total} 封，新增 {synced} 封，跳过 {skipped} 封（使用 {protocol.upper()} 协议）"

            return BaseResponse(
                data={
                    "synced_count": synced,
                    "total_messages": total,
                    "error_count": errors,
                    "skipped_count": skipped,
                    "protocol_used": protocol,
                    "sync_time": datetime.now().isoformat()
                },
                message=msg
            )
            
        except Exception as e:
            # 更新同步状态为失败
            config.last_sync_status = EmailSyncStatus.FAILED
            config.last_sync_time = datetime.now()
            config.last_sync_error = str(e)
            await session.commit()
            
            logger.error(f"[EMAIL] 手动同步失败: config_id={config_id}, error={str(e)}")
            
            return BaseResponse(
                success=False,
                code="SYNC_FAILED",
                message=f"同步失败: {str(e)}"
            )


@router.get("/{config_id}/sync-status", response_model=BaseResponse)
async def get_email_sync_status(
    project_id: str,
    config_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    获取邮箱同步状态
    """
    async with db_manager.get_session_factory()() as session:
        config = await get_project_email_config(session, project_id, config_id)
        
        if not config:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"邮箱配置 {config_id} 不存在"
            )
        
        # 统计已同步邮件数
        count_result = await session.execute(
            select(func.count(EmailRawMessageModel.message_id)).where(
                EmailRawMessageModel.config_id == config_id
            )
        )
        total_synced = count_result.scalar() or 0
        
        response = EmailSyncStatusResponse(
            config_id=config.config_id,
            project_id=config.project_id,
            email_address=config.email_address,
            sync_status=config.last_sync_status,
            last_sync_time=config.last_sync_time,
            last_sync_error=config.last_sync_error,
            total_messages_synced=total_synced,
            is_auto_sync=config.is_auto_sync,
            sync_interval_minutes=config.sync_interval_minutes
        )
        
        return BaseResponse(data=response)


@router.get("/{config_id}/messages", response_model=BaseResponse)
async def list_email_messages(
    project_id: str,
    config_id: str,
    folder: Optional[str] = Query(None, description="按文件夹筛选"),
    is_processed: Optional[bool] = Query(None, description="按是否已解析筛选"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """
    获取已同步的邮件列表
    """
    async with db_manager.get_session_factory()() as session:
        # 验证配置存在
        config = await get_project_email_config(session, project_id, config_id)
        if not config:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"邮箱配置 {config_id} 不存在"
            )
        
        # 构建查询
        query = select(EmailRawMessageModel).where(
            EmailRawMessageModel.config_id == config_id
        )
        
        if folder:
            query = query.where(EmailRawMessageModel.folder == folder)
        if is_processed is not None:
            query = query.where(EmailRawMessageModel.is_processed == is_processed)
        
        query = query.order_by(EmailRawMessageModel.sent_time.desc()).offset(skip).limit(limit)
        
        result = await session.execute(query)
        messages = result.scalars().all()
        
        # 统计总数
        count_query = select(func.count(EmailRawMessageModel.message_id)).where(
            EmailRawMessageModel.config_id == config_id
        )
        if folder:
            count_query = count_query.where(EmailRawMessageModel.folder == folder)
        if is_processed is not None:
            count_query = count_query.where(EmailRawMessageModel.is_processed == is_processed)
        
        total_result = await session.execute(count_query)
        total = total_result.scalar() or 0
        
        items = []
        for msg in messages:
            recipients = None
            if msg.recipients:
                try:
                    recipients = json.loads(msg.recipients)
                except:
                    recipients = [msg.recipients]
            
            has_attachment = False
            if msg.attachments:
                try:
                    attachments = json.loads(msg.attachments)
                    has_attachment = len(attachments) > 0 if isinstance(attachments, list) else bool(attachments)
                except:
                    pass
            
            items.append(EmailRawMessageResponse(
                message_id=msg.message_id,
                config_id=msg.config_id,
                project_id=msg.project_id,
                subject=msg.subject,
                sender=msg.sender,
                recipients=recipients,
                sent_time=msg.sent_time,
                received_time=msg.received_time,
                folder=msg.folder,
                body_text=msg.body_text[:200] + "..." if msg.body_text and len(msg.body_text) > 200 else msg.body_text,
                has_attachment=has_attachment,
                is_processed=msg.is_processed,
                processed_at=msg.processed_at,
                created_at=msg.created_at
            ))
        
        return BaseResponse(
            data=EmailRawMessageListResponse(total=total, items=items)
        )


@router.get("/{config_id}/messages/{message_id}", response_model=BaseResponse)
async def get_email_message_detail(
    project_id: str,
    config_id: str,
    message_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    获取邮件详情（包含完整正文）
    """
    async with db_manager.get_session_factory()() as session:
        result = await session.execute(
            select(EmailRawMessageModel).where(
                EmailRawMessageModel.message_id == message_id,
                EmailRawMessageModel.config_id == config_id
            )
        )
        msg = result.scalar_one_or_none()
        
        if not msg:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"邮件 {message_id} 不存在"
            )
        
        recipients = None
        if msg.recipients:
            try:
                recipients = json.loads(msg.recipients)
            except:
                recipients = [msg.recipients]
        
        attachments = None
        if msg.attachments:
            try:
                attachments = json.loads(msg.attachments)
            except:
                attachments = msg.attachments
        
        return BaseResponse(
            data={
                "message_id": msg.message_id,
                "config_id": msg.config_id,
                "project_id": msg.project_id,
                "subject": msg.subject,
                "sender": msg.sender,
                "recipients": recipients,
                "sent_time": msg.sent_time,
                "received_time": msg.received_time,
                "folder": msg.folder,
                "body_text": msg.body_text,
                "body_html": msg.body_html,
                "attachments": attachments,
                "is_processed": msg.is_processed,
                "processed_at": msg.processed_at,
                "created_at": msg.created_at
            }
        )