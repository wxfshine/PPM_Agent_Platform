"""
邮箱采集主服务

提供企业邮箱的连接、同步、存储功能
支持 IMAP 和 EWS (Exchange Web Services) 两种协议，可依次尝试
"""
import warnings
from urllib3.exceptions import InsecureRequestWarning
from typing import Optional, List, Dict, Any
from datetime import datetime
import json
import uuid
from loguru import logger

from app.persistence.models.extension_model import (
    ProjectEmailConfigModel,
    EmailRawMessageModel,
    EmailSyncStatus
)

warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", category=InsecureRequestWarning)


class EmailCollectorService:
    """
    邮箱采集服务

    支持通过 EWS 和 IMAP 两种协议连接企业邮箱
    根据配置依次尝试，成功一种即停止
    """

    def __init__(self):
        self.ews_account = None
        self.imap_mail = None
        self.protocol_used = None  # "ews" 或 "imap"

    def _decrypt_password(self, encrypted_password: str) -> str:
        """解密密码"""
        from cryptography.fernet import Fernet
        import base64

        from app.config import settings
        key = settings.ENCRYPTION_KEY.encode() if hasattr(settings, 'ENCRYPTION_KEY') else b'default-key-32-bytes-long-please!'
        key_bytes = base64.urlsafe_b64encode(key[:32].ljust(32, b'='))
        f = Fernet(key_bytes)
        return f.decrypt(encrypted_password.encode()).decode()

    # ============================================================
    # EWS 协议
    # ============================================================

    async def _connect_ews(self, config: ProjectEmailConfigModel) -> bool:
        """通过 EWS 协议连接邮箱"""
        from exchangelib import Credentials, Account, Configuration
        from exchangelib.protocol import BaseProtocol, NoVerifyHTTPAdapter

        BaseProtocol.HTTP_ADAPTER_CLS = NoVerifyHTTPAdapter

        password = self._decrypt_password(config.email_password)
        server = config.ews_server or config.imap_server

        creds = Credentials(config.email_address, password)
        ews_config = Configuration(server=server, credentials=creds)

        self.ews_account = Account(
            primary_smtp_address=config.email_address,
            config=ews_config,
            autodiscover=False,
            access_type="delegate"
        )
        self.protocol_used = "ews"
        logger.info(f"[EMAIL] EWS连接成功: {config.email_address}")
        return True

    async def _sync_via_ews(
        self, config: ProjectEmailConfigModel, folder: str, limit: int, result: Dict[str, Any]
    ):
        """通过 EWS 协议同步邮件"""
        if folder == "INBOX":
            target_folder = self.ews_account.inbox
        else:
            target_folder = None
            for f in self.ews_account.root.walk():
                if f.name == folder:
                    target_folder = f
                    break
            if not target_folder:
                raise RuntimeError(f"无法找到文件夹: {folder}")

        messages = list(target_folder.all().order_by('-datetime_received')[:limit])
        result["total_messages"] = len(messages)
        logger.info(f"[EMAIL] EWS: 开始同步 {len(messages)} 封邮件 from {folder}")
        return messages

    async def _parse_ews_email(self, msg) -> Dict[str, Any]:
        """解析 EWS 邮件内容"""
        result = {
            'subject': None,
            'sender': None,
            'recipients': [],
            'date': None,
            'received_time': None,
            'body_text': None,
            'body_html': None,
            'attachments': [],
            'headers': {}
        }

        result['subject'] = msg.subject

        if msg.sender and hasattr(msg.sender, 'email_address'):
            result['sender'] = msg.sender.email_address

        to_recipients = getattr(msg, 'to_recipients', None) or []
        for recipient in to_recipients:
            if hasattr(recipient, 'email_address'):
                result['recipients'].append(recipient.email_address)
        cc_recipients = getattr(msg, 'cc_recipients', None) or []
        for recipient in cc_recipients:
            if hasattr(recipient, 'email_address'):
                result['recipients'].append(recipient.email_address)

        if msg.datetime_sent:
            result['date'] = msg.datetime_sent
        if msg.datetime_received:
            result['received_time'] = msg.datetime_received

        # exchangelib: text_body 是纯文本, body 通常是 HTML
        text_body = getattr(msg, 'text_body', None)
        if text_body:
            result['body_text'] = str(text_body)
        body = getattr(msg, 'body', None)
        if body:
            result['body_html'] = str(body)

        attachments = getattr(msg, 'attachments', None) or []
        for attachment in attachments:
            try:
                result['attachments'].append({
                    'filename': getattr(attachment, 'name', 'unknown'),
                    'content_type': getattr(attachment, 'content_type', ''),
                    'size': len(attachment.content) if hasattr(attachment, 'content') and attachment.content is not None else 0
                })
            except Exception:
                pass

        return result

    # ============================================================
    # IMAP 协议
    # ============================================================

    async def _connect_imap(self, config: ProjectEmailConfigModel) -> bool:
        """通过 IMAP 协议连接邮箱"""
        import imaplib

        password = self._decrypt_password(config.email_password)

        if config.use_ssl:
            self.imap_mail = imaplib.IMAP4_SSL(config.imap_server, config.imap_port)
        else:
            self.imap_mail = imaplib.IMAP4(config.imap_server, config.imap_port)

        self.imap_mail.login(config.email_address, password)
        self.protocol_used = "imap"
        logger.info(f"[EMAIL] IMAP连接成功: {config.email_address}")
        return True

    async def _sync_via_imap(
        self, config: ProjectEmailConfigModel, folder: str, limit: int, result: Dict[str, Any]
    ):
        """通过 IMAP 协议同步邮件"""
        status, _ = self.imap_mail.select(folder)
        if status != 'OK':
            raise RuntimeError(f"无法选择文件夹: {folder}")

        status, message_ids = self.imap_mail.search(None, 'ALL')
        if status != 'OK':
            raise RuntimeError("搜索邮件失败")

        id_list = message_ids[0].split()
        result["total_messages"] = len(id_list)
        id_list = id_list[-limit:] if len(id_list) > limit else id_list

        logger.info(f"[EMAIL] IMAP: 开始同步 {len(id_list)} 封邮件 from {folder}")

        messages = []
        for msg_id in id_list:
            status, msg_data = self.imap_mail.fetch(msg_id, '(RFC822)')
            if status == 'OK':
                messages.append(msg_data[0][1])
        return messages

    async def _parse_imap_email(self, raw_bytes: bytes) -> Dict[str, Any]:
        """解析 IMAP 邮件内容"""
        import email
        from email.header import decode_header
        from email.utils import parseaddr, parsedate_to_datetime

        msg = email.message_from_bytes(raw_bytes)

        result = {
            'subject': None,
            'sender': None,
            'recipients': [],
            'date': None,
            'received_time': None,
            'body_text': None,
            'body_html': None,
            'attachments': [],
            'headers': {}
        }

        subject = msg.get('Subject', '')
        if subject:
            decoded_parts = decode_header(subject)
            result['subject'] = ''.join(
                part.decode(encoding or 'utf-8') if isinstance(part, bytes) else part
                for part, encoding in decoded_parts
            )

        from_header = msg.get('From', '')
        if from_header:
            _, sender_addr = parseaddr(from_header)
            result['sender'] = sender_addr or from_header

        for header in ['To', 'Cc']:
            recipients_header = msg.get(header, '')
            if recipients_header:
                for recipient in recipients_header.split(','):
                    _, addr = parseaddr(recipient.strip())
                    if addr:
                        result['recipients'].append(addr)

        date_header = msg.get('Date', '')
        if date_header:
            try:
                result['date'] = parsedate_to_datetime(date_header)
            except Exception:
                pass

        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                disposition = str(part.get('Content-Disposition', ''))
                if 'attachment' in disposition:
                    filename = part.get_filename()
                    if filename:
                        result['attachments'].append({
                            'filename': filename,
                            'content_type': content_type,
                            'size': len(part.get_payload(decode=True) or b'')
                        })
                elif content_type == 'text/plain' and not result['body_text']:
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or 'utf-8'
                        result['body_text'] = payload.decode(charset, errors='ignore')
                elif content_type == 'text/html' and not result['body_html']:
                    payload = part.get_payload(decode=True)
                    if payload:
                        charset = part.get_content_charset() or 'utf-8'
                        result['body_html'] = payload.decode(charset, errors='ignore')
        else:
            content_type = msg.get_content_type()
            payload = msg.get_payload(decode=True)
            if payload:
                charset = msg.get_content_charset() or 'utf-8'
                if content_type == 'text/plain':
                    result['body_text'] = payload.decode(charset, errors='ignore')
                elif content_type == 'text/html':
                    result['body_html'] = payload.decode(charset, errors='ignore')

        message_id = msg.get('Message-ID')
        if message_id:
            result['headers']['Message-ID'] = message_id

        return result

    # ============================================================
    # 统一接口
    # ============================================================

    async def sync_emails(
        self,
        config: ProjectEmailConfigModel,
        folder: str = "INBOX",
        limit: int = 50,
        session=None
    ) -> Dict[str, Any]:
        """
        同步邮件到数据库

        根据配置依次尝试 EWS 和 IMAP 协议，成功一种即停止
        """
        from app.persistence.db_connect import db_manager

        result = {
            "synced_count": 0,
            "skipped_count": 0,
            "error_count": 0,
            "total_messages": 0,
            "protocol_used": None
        }

        errors = []

        # 确定尝试顺序：EWS 优先（VPN环境下更可靠），然后 IMAP
        protocols_to_try = []
        if config.ews_enabled and (config.ews_server or config.imap_server):
            protocols_to_try.append("ews")
        if config.imap_enabled and config.imap_server:
            protocols_to_try.append("imap")

        if not protocols_to_try:
            raise RuntimeError("未配置任何可用的邮箱协议（IMAP/EWS）")

        for protocol in protocols_to_try:
            try:
                logger.info(f"[EMAIL] 尝试使用 {protocol.upper()} 协议连接...")

                if protocol == "ews":
                    await self._connect_ews(config)
                    messages = await self._sync_via_ews(config, folder, limit, result)
                    parse_func = self._parse_ews_email
                else:
                    await self._connect_imap(config)
                    messages = await self._sync_via_imap(config, folder, limit, result)
                    parse_func = self._parse_imap_email

                result["protocol_used"] = protocol

                # 存储邮件
                if not session:
                    async with db_manager.get_session_factory()() as db_session:
                        await self._sync_messages(db_session, config, messages, result, parse_func, protocol)
                        await db_session.commit()
                else:
                    await self._sync_messages(session, config, messages, result, parse_func, protocol)

                logger.info(f"[EMAIL] {protocol.upper()} 同步完成: synced={result['synced_count']}, skipped={result['skipped_count']}, errors={result['error_count']}")
                return result

            except Exception as e:
                logger.warning(f"[EMAIL] {protocol.upper()} 协议失败: {str(e)}")
                errors.append(f"{protocol.upper()}: {str(e)}")
                await self._disconnect()
                continue

        # 所有协议都失败
        raise ConnectionError(f"所有邮箱协议均失败: {'; '.join(errors)}")

    async def _sync_messages(self, session, config, messages, result, parse_func, protocol):
        """存储邮件到数据库"""
        from sqlalchemy import select
        from app.core_business.services.iteration_instance_service import iteration_instance_service
        from app.persistence.repositories.swimlane_repo import SwimlaneTemplateRepository

        # 获取项目下的所有模板，用于关联迭代实例
        template_repo = SwimlaneTemplateRepository()
        templates = await template_repo.get_by_project_id(session, config.project_id)
        templates = [t for t in templates if t.schedule_type and t.schedule_type != "custom"]

        for msg in messages:
            try:
                if protocol == "ews":
                    message_id_header = msg.message_id or f'{uuid.uuid4()}'
                else:
                    # IMAP: 从原始字节解析
                    import email as email_lib
                    parsed = email_lib.message_from_bytes(msg)
                    message_id_header = parsed.get('Message-ID', f'{uuid.uuid4()}')

                existing = await session.execute(
                    select(EmailRawMessageModel).where(
                        EmailRawMessageModel.message_id == message_id_header
                    )
                )
                if existing.scalar_one_or_none():
                    result["skipped_count"] += 1
                    continue

                if protocol == "ews":
                    email_data = await self._parse_ews_email(msg)
                else:
                    email_data = await self._parse_imap_email(msg)

                received_time = email_data.get('received_time') or datetime.now()

                # 根据 received_time 查找所属迭代实例（关联第一个匹配的模板）
                iteration_instance_id = None
                for template in templates:
                    instance = await iteration_instance_service.find_instance_by_email_time(
                        config.project_id, template.template_id, received_time
                    )
                    if instance:
                        iteration_instance_id = instance.instance_id
                        break

                email_record = EmailRawMessageModel(
                    message_id=message_id_header,
                    config_id=config.config_id,
                    project_id=config.project_id,
                    iteration_instance_id=iteration_instance_id,
                    source_type="email",
                    collected_at=datetime.now(),
                    subject=email_data.get('subject'),
                    sender=email_data.get('sender'),
                    recipients=json.dumps(email_data.get('recipients', [])),
                    sent_time=email_data.get('date'),
                    received_time=received_time,
                    folder='INBOX',
                    body_text=email_data.get('body_text'),
                    body_html=email_data.get('body_html'),
                    attachments=json.dumps(email_data.get('attachments', [])),
                    raw_headers=json.dumps(email_data.get('headers', {})),
                    is_processed=False
                )

                session.add(email_record)
                result["synced_count"] += 1

            except Exception as e:
                import traceback
                logger.warning(f"[EMAIL] 处理邮件失败: error={str(e)}\n{traceback.format_exc()}")
                result["error_count"] += 1

    async def _disconnect(self):
        """断开所有连接"""
        if self.ews_account:
            self.ews_account = None
        if self.imap_mail:
            try:
                self.imap_mail.logout()
            except Exception:
                pass
            self.imap_mail = None
        self.protocol_used = None