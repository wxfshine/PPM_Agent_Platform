"""
节点任务配置服务
处理节点任务配置的CRUD、邮件规则匹配、任务状态更新
"""
import json
from typing import List, Optional, Dict, Any
from datetime import datetime
from loguru import logger

from sqlalchemy import select, and_, not_
from sqlalchemy.ext.asyncio import AsyncSession

from app.persistence.db_connect import db_manager
from app.persistence.repositories.extension_repo import (
    NodeTaskConfigRepository,
    TaskInstanceRepository
)
from app.persistence.repositories.iteration_instance_repo import IterationInstanceRepository
from app.persistence.models.extension_model import (
    NodeTaskConfigModel,
    TaskInstanceModel,
    TaskInstanceStatus,
    CompletionSystem,
    EmailRawMessageModel,
    ProjectEmailConfigModel,
    NodeInstanceStatus
)
from app.persistence.models.swimlane_model import (
    SwimlaneNodeModel,
    SwimlaneRoleModel,
    SwimlaneStageModel
)
from app.core_business.services.email_template_parser import email_template_parser


class NodeTaskService:
    """
    节点任务配置服务
    """

    def __init__(self):
        self.config_repo = NodeTaskConfigRepository()
        self.instance_repo = TaskInstanceRepository()
        self.iteration_repo = IterationInstanceRepository()

    # ============================================================
    # 节点任务配置 CRUD
    # ============================================================

    async def create_task_config(
        self,
        project_id: str,
        template_id: str,
        node_id: str,
        config_data: Dict[str, Any],
        created_by: str = None
    ) -> NodeTaskConfigModel:
        """创建节点任务配置"""
        async with db_manager.get_session_factory()() as session:
            # 生成 config_id
            import time
            config_id = f"{project_id}_ntc_{int(time.time() * 1000)}"

            config = await self.config_repo.create(
                session,
                config_id=config_id,
                project_id=project_id,
                template_id=template_id,
                node_id=node_id,
                task_name=config_data["task_name"],
                task_owner_role=config_data.get("task_owner_role"),
                importance=config_data.get("importance", "medium"),
                is_required=config_data.get("is_required", True),
                completion_system=config_data.get("completion_system"),
                completion_status_requirement=config_data.get("completion_status_requirement"),
                email_use_default=config_data.get("email_use_default", True),
                email_config_id=config_data.get("email_config_id"),
                email_filter_keywords=config_data.get("email_filter_keywords"),
                email_folder=config_data.get("email_folder", "INBOX"),
                email_parse_mode=config_data.get("email_parse_mode", "keyword"),
                email_template_pattern=config_data.get("email_template_pattern"),
                email_status_mapping=config_data.get("email_status_mapping"),
                check_location=config_data.get("check_location"),
                check_content=config_data.get("check_content"),
                task_order=config_data.get("task_order", 0),
                is_active=config_data.get("is_active", True),
                created_by=created_by
            )

            await session.commit()
            logger.info(f"Created node task config: {config_id} for node {node_id}")
            return config

    async def update_task_config(
        self,
        config_id: str,
        update_data: Dict[str, Any],
        updated_by: str = None
    ) -> Optional[NodeTaskConfigModel]:
        """更新节点任务配置"""
        async with db_manager.get_session_factory()() as session:
            config = await self.config_repo.get_by_config_id(session, config_id)
            if not config:
                return None

            # 过滤掉 None 值，只更新提供的字段
            filtered_data = {k: v for k, v in update_data.items() if v is not None}
            if updated_by:
                filtered_data["updated_by"] = updated_by

            config = await self.config_repo.update(session, config, **filtered_data)
            await session.commit()
            logger.info(f"Updated node task config: {config_id}")
            return config

    async def delete_task_config(self, config_id: str) -> bool:
        """删除节点任务配置（软删除）"""
        async with db_manager.get_session_factory()() as session:
            config = await self.config_repo.get_by_config_id(session, config_id)
            if not config:
                return False

            await self.config_repo.delete(session, config)
            await session.commit()
            logger.info(f"Deleted node task config: {config_id}")
            return True

    async def get_task_config(self, config_id: str) -> Optional[NodeTaskConfigModel]:
        """获取单个任务配置"""
        async with db_manager.get_session_factory()() as session:
            return await self.config_repo.get_by_config_id(session, config_id)

    async def get_configs_by_node(
        self,
        project_id: str,
        node_id: str
    ) -> List[NodeTaskConfigModel]:
        """获取节点的所有任务配置"""
        async with db_manager.get_session_factory()() as session:
            return await self.config_repo.get_by_project_and_node(session, project_id, node_id)

    async def get_configs_by_template(
        self,
        template_id: str
    ) -> List[NodeTaskConfigModel]:
        """获取模板的所有任务配置"""
        async with db_manager.get_session_factory()() as session:
            return await self.config_repo.get_by_template_id(session, template_id)

    async def get_configs_by_project(
        self,
        project_id: str
    ) -> List[NodeTaskConfigModel]:
        """获取项目的所有任务配置"""
        async with db_manager.get_session_factory()() as session:
            return await self.config_repo.get_by_project_id(session, project_id)

    async def get_configs_with_node_info(
        self,
        template_id: str
    ) -> List[Dict[str, Any]]:
        """获取任务配置列表（带节点信息）"""
        async with db_manager.get_session_factory()() as session:
            configs = await self.config_repo.get_by_template_id(session, template_id)
            if not configs:
                return []

            # 查询节点信息
            node_ids = list(set(c.node_id for c in configs))
            result = await session.execute(
                select(SwimlaneNodeModel).where(SwimlaneNodeModel.node_id.in_(node_ids))
            )
            nodes = {n.node_id: n for n in result.scalars().all()}

            config_list = []
            for c in configs:
                node = nodes.get(c.node_id)
                config_list.append({
                    "config_id": c.config_id,
                    "node_id": c.node_id,
                    "node_title": node.title if node else None,
                    "role_id": node.role_id if node else None,
                    "stage_id": node.stage_id if node else None,
                    "task_name": c.task_name,
                    "task_owner_role": c.task_owner_role,
                    "importance": c.importance.value if c.importance else "medium",
                    "is_required": c.is_required,
                    "completion_system": c.completion_system.value if c.completion_system else None,
                    "completion_status_requirement": c.completion_status_requirement,
                    "email_use_default": c.email_use_default,
                    "email_config_id": c.email_config_id,
                    "email_filter_keywords": c.email_filter_keywords,
                    "email_folder": c.email_folder,
                    "email_parse_mode": c.email_parse_mode,
                    "email_template_pattern": c.email_template_pattern,
                    "email_status_mapping": c.email_status_mapping,
                    "task_order": c.task_order,
                    "is_active": c.is_active,
                    "created_at": c.created_at,
                    "updated_at": c.updated_at
                })

            return config_list

    # ============================================================
    # 任务实例管理
    # ============================================================

    async def get_task_instances_by_iteration(
        self,
        iteration_id: str,
        template_id: str = None
    ) -> List[TaskInstanceModel]:
        """获取迭代的任务实例"""
        async with db_manager.get_session_factory()() as session:
            if template_id:
                return await self.instance_repo.get_by_iteration_and_template(
                    session, iteration_id, template_id
                )
            else:
                return await self.instance_repo.get_by_iteration_id(session, iteration_id)

    async def update_task_instance_status(
        self,
        instance_id: str,
        status: str,
        updated_by: str = None
    ) -> Optional[TaskInstanceModel]:
        """手动更新任务实例状态"""
        async with db_manager.get_session_factory()() as session:
            instance = await self.instance_repo.get_by_instance_id(session, instance_id)
            if not instance:
                return None

            try:
                status_enum = TaskInstanceStatus(status)
            except ValueError:
                raise ValueError(f"Invalid status: {status}. Must be one of: pending/in_progress/completed/blocked/cancelled")

            update_data = {"status": status_enum}
            if updated_by:
                update_data["updated_by"] = updated_by

            # 如果标记为完成，设置实际结束时间
            if status_enum == TaskInstanceStatus.COMPLETED and not instance.actual_end_date:
                update_data["actual_end_date"] = datetime.now()
            elif status_enum == TaskInstanceStatus.IN_PROGRESS and not instance.actual_start_date:
                update_data["actual_start_date"] = datetime.now()

            instance = await self.instance_repo.update(session, instance, **update_data)
            await session.commit()
            logger.info(f"Updated task instance {instance_id} status to {status}")
            return instance

    async def get_node_progress(
        self,
        iteration_id: str,
        template_id: str
    ) -> List[Dict[str, Any]]:
        """
        获取模板在指定迭代中各节点的进度

        返回每个节点的任务完成情况，用于进度可视化
        """
        async with db_manager.get_session_factory()() as session:
            # 获取该迭代下该模板的所有任务实例
            instances = await self.instance_repo.get_by_iteration_and_template(
                session, iteration_id, template_id
            )

            # 获取模板的所有节点
            result = await session.execute(
                select(SwimlaneNodeModel)
                .where(SwimlaneNodeModel.template_id == template_id)
                .order_by(SwimlaneNodeModel.order)
            )
            nodes = result.scalars().all()

            # 获取模板的所有角色和阶段名称
            role_result = await session.execute(
                select(SwimlaneRoleModel)
                .where(SwimlaneRoleModel.template_id == template_id)
            )
            role_map = {r.role_id: r.role_name for r in role_result.scalars().all()}

            stage_result = await session.execute(
                select(SwimlaneStageModel)
                .where(SwimlaneStageModel.template_id == template_id)
            )
            stage_map = {s.stage_id: s.stage_name for s in stage_result.scalars().all()}

            # 获取所有相关的任务配置（含已删除的），用于标记任务来源
            from app.persistence.models.extension_model import NodeTaskConfigModel
            config_ids = {inst.config_id for inst in instances if inst.config_id}
            config_map = {}
            if config_ids:
                config_result = await session.execute(
                    select(NodeTaskConfigModel).where(
                        NodeTaskConfigModel.config_id.in_(config_ids)
                    )
                )
                for cfg in config_result.scalars().all():
                    config_map[cfg.config_id] = cfg

            # 按节点分组任务实例
            node_instances: Dict[str, List[TaskInstanceModel]] = {}
            for inst in instances:
                if inst.node_id not in node_instances:
                    node_instances[inst.node_id] = []
                node_instances[inst.node_id].append(inst)

            # 构建节点进度列表
            progress_list = []
            for node in nodes:
                tasks = node_instances.get(node.node_id, [])
                total = len(tasks)
                completed = sum(1 for t in tasks if t.status == TaskInstanceStatus.COMPLETED)
                in_progress = sum(1 for t in tasks if t.status == TaskInstanceStatus.IN_PROGRESS)
                pending = sum(1 for t in tasks if t.status == TaskInstanceStatus.PENDING)
                blocked = sum(1 for t in tasks if t.status == TaskInstanceStatus.BLOCKED)

                # 节点状态判定
                if total == 0:
                    node_status = "planned"
                elif completed == total:
                    node_status = "completed"
                elif blocked > 0:
                    node_status = "blocked"
                elif in_progress > 0 or completed > 0:
                    node_status = "active"
                else:
                    node_status = "planned"

                progress_percentage = (completed / total * 100) if total > 0 else 0.0

                # 计算节点完成时间（取所有已完成任务中最早的邮件接收时间，即节点第一次转成已完成时的时间）
                # 优先使用 raw_data 中的 received_time（邮件接收时间），其次用 actual_end_date
                node_end_time = None
                if node_status == "completed" and completed > 0:
                    for t in tasks:
                        if t.status == TaskInstanceStatus.COMPLETED:
                            task_end_time = None
                            if t.raw_data:
                                raw_data = t.raw_data
                                if isinstance(raw_data, str):
                                    try:
                                        raw_data = json.loads(raw_data)
                                    except (ValueError, TypeError):
                                        raw_data = None
                                if isinstance(raw_data, dict):
                                    rt = raw_data.get("received_time")
                                    if rt:
                                        try:
                                            task_end_time = datetime.fromisoformat(rt)
                                        except (ValueError, TypeError):
                                            pass
                            if task_end_time is None and t.actual_end_date:
                                task_end_time = t.actual_end_date
                            if task_end_time and (node_end_time is None or task_end_time < node_end_time):
                                node_end_time = task_end_time

                # 解析节点标题
                node_title = node.title
                if isinstance(node_title, str):
                    try:
                        node_title = json.loads(node_title)
                    except:
                        pass

                progress_list.append({
                    "node_id": node.node_id,
                    "node_title": node_title,
                    "role_id": node.role_id,
                    "role_name": role_map.get(node.role_id),
                    "stage_id": node.stage_id,
                    "stage_name": stage_map.get(node.stage_id),
                    "total_tasks": total,
                    "completed_tasks": completed,
                    "in_progress_tasks": in_progress,
                    "pending_tasks": pending,
                    "blocked_tasks": blocked,
                    "status": node_status,
                    "progress_percentage": round(progress_percentage, 1),
                    "actual_end_time": node_end_time.isoformat() if node_end_time else None,
                    "tasks": [
                        {
                            "instance_id": t.instance_id,
                            "task_name": t.task_name,
                            "status": t.status.value if t.status else "pending",
                            "task_owner": t.task_owner,
                            "actual_start_date": t.actual_start_date,
                            "actual_end_date": t.actual_end_date,
                            "collected_at": t.collected_at,
                            "config_id": t.config_id,
                            "config_name": config_map.get(t.config_id).task_name if t.config_id and config_map.get(t.config_id) else None,
                            "config_is_active": config_map.get(t.config_id).is_active if t.config_id and config_map.get(t.config_id) else False,
                            "config_is_deleted": config_map.get(t.config_id).is_deleted if t.config_id and config_map.get(t.config_id) else False
                        }
                        for t in tasks
                    ]
                })

            return progress_list

    # ============================================================
    # 邮件规则匹配
    # ============================================================

    async def test_match_emails(
        self,
        config_id: str,
        iteration_id: str = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        测试任务配置的邮件匹配规则

        根据配置的筛选规则（发件人、关键词、主题等）从已采集的邮件中查找匹配项
        支持关键词模式和结构化模板模式
        """
        async with db_manager.get_session_factory()() as session:
            config = await self.config_repo.get_by_config_id(session, config_id)
            if not config:
                return {"config_id": config_id, "total_matched": 0, "matched_emails": []}

            # 只处理邮件类采集
            if not config.completion_system or config.completion_system != CompletionSystem.EMAIL_IMAP:
                return {
                    "config_id": config_id,
                    "total_matched": 0,
                    "matched_emails": [],
                    "message": "该任务的采集系统不是企业邮箱(IMAP)"
                }

            parse_mode = config.email_parse_mode or "keyword"

            if parse_mode == "keyword":
                return await self._test_match_keyword_mode(session, config, iteration_id, limit)
            elif parse_mode == "template":
                return await self._test_match_template_mode(session, config, iteration_id, limit)
            else:
                return {"config_id": config_id, "total_matched": 0, "matched_emails": []}

    async def _test_match_keyword_mode(
        self,
        session: AsyncSession,
        config: NodeTaskConfigModel,
        iteration_id: str = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        测试关键词模式的邮件匹配
        """
        keywords = []
        if config.email_filter_keywords:
            keywords = [k.strip() for k in config.email_filter_keywords.split(",") if k.strip()]

        query = select(EmailRawMessageModel).where(
            EmailRawMessageModel.project_id == config.project_id,
            EmailRawMessageModel.is_deleted == False
        )

        if iteration_id:
            query = query.where(EmailRawMessageModel.iteration_instance_id == iteration_id)

        if config.email_folder:
            query = query.where(EmailRawMessageModel.folder == config.email_folder)

        query = query.order_by(EmailRawMessageModel.received_time.desc()).limit(limit * 3)

        result = await session.execute(query)
        emails = result.scalars().all()

        matched_emails = []
        for email in emails:
            matched_kws = self._match_email(email, keywords, config)

            if matched_kws is not None:
                body_preview = ""
                if email.body_text:
                    body_preview = email.body_text[:200].replace("\n", " ").strip()
                elif email.body_html:
                    import re
                    body_preview = re.sub(r'<[^>]+>', '', email.body_html)[:200].strip()

                matched_emails.append({
                    "message_id": email.message_id,
                    "subject": email.subject,
                    "sender": email.sender,
                    "received_time": email.received_time,
                    "body_preview": body_preview,
                    "iteration_instance_id": email.iteration_instance_id,
                    "matched_keywords": matched_kws
                })

                if len(matched_emails) >= limit:
                    break

        return {
            "config_id": config.config_id,
            "total_matched": len(matched_emails),
            "matched_emails": matched_emails
        }

    async def _test_match_template_mode(
        self,
        session: AsyncSession,
        config: NodeTaskConfigModel,
        iteration_id: str = None,
        limit: int = 20
    ) -> Dict[str, Any]:
        """
        测试结构化模板模式的邮件解析
        """
        if not config.email_template_pattern:
            return {
                "config_id": config.config_id,
                "total_matched": 0,
                "matched_emails": [],
                "message": "该任务未配置结构化模板"
            }

        try:
            pattern = json.loads(config.email_template_pattern)
        except json.JSONDecodeError:
            return {
                "config_id": config.config_id,
                "total_matched": 0,
                "matched_emails": [],
                "message": "模板配置格式无效"
            }

        try:
            status_mapping = json.loads(config.email_status_mapping or '{}')
        except json.JSONDecodeError:
            status_mapping = {}

        query = select(EmailRawMessageModel).where(
            EmailRawMessageModel.project_id == config.project_id,
            EmailRawMessageModel.is_deleted == False
        )

        if iteration_id:
            query = query.where(EmailRawMessageModel.iteration_instance_id == iteration_id)

        if config.email_folder:
            query = query.where(EmailRawMessageModel.folder == config.email_folder)

        query = query.order_by(EmailRawMessageModel.received_time.desc()).limit(limit * 3)

        result = await session.execute(query)
        emails = result.scalars().all()

        logger.info(f"[DEBUG] Template test match: config_id={config.config_id}, project_id={config.project_id}, node_id={config.node_id}, email_count={len(emails)}")

        node_result = await session.execute(
            select(SwimlaneNodeModel).where(SwimlaneNodeModel.node_id == config.node_id)
        )
        node = node_result.scalars().first()

        if not node:
            logger.error(f"[DEBUG] Node not found: node_id={config.node_id}, trying to find any node with similar ID")
            
            all_nodes_result = await session.execute(
                select(SwimlaneNodeModel.node_id, SwimlaneNodeModel.title).where(
                    SwimlaneNodeModel.template_id == config.template_id
                )
            )
            all_nodes = all_nodes_result.all()
            logger.error(f"[DEBUG] All nodes in template {config.template_id}: {[(n[0], n[1]) for n in all_nodes]}")
            
            return {
                "config_id": config.config_id,
                "total_matched": 0,
                "matched_emails": [],
                "message": f"关联节点不存在 (node_id={config.node_id})"
            }

        target_node_name = self._extract_zh_title(node.title)
        logger.info(f"[DEBUG] Found node: node_id={node.node_id}, title={node.title}, target_node_name={target_node_name}")

        matched_emails = []
        for email in emails:
            body = email.body_text or email.body_html or ""
            records = email_template_parser.parse(body, pattern)

            matched_record = None
            for record in records:
                node_name = record.get("node_name", "")
                if node_name == target_node_name:
                    matched_record = record
                    break

            if matched_record:
                body_preview = ""
                if email.body_text:
                    body_preview = email.body_text[:200].replace("\n", " ").strip()
                elif email.body_html:
                    import re
                    body_preview = re.sub(r'<[^>]+>', '', email.body_html)[:200].strip()

                raw_status = matched_record.get("node_status", "")
                mapped_status = status_mapping.get(raw_status, raw_status)

                matched_emails.append({
                    "message_id": email.message_id,
                    "subject": email.subject,
                    "sender": email.sender,
                    "received_time": email.received_time,
                    "body_preview": body_preview,
                    "iteration_instance_id": email.iteration_instance_id,
                    "matched_keywords": [],
                    "parsed_record": matched_record,
                    "mapped_status": mapped_status
                })

                if len(matched_emails) >= limit:
                    break

        return {
            "config_id": config.config_id,
            "total_matched": len(matched_emails),
            "matched_emails": matched_emails,
            "message": f"结构化模板匹配，目标节点: {target_node_name}"
        }

    def _match_email(
        self,
        email: EmailRawMessageModel,
        keywords: List[str],
        config: NodeTaskConfigModel
    ) -> Optional[List[str]]:
        """
        匹配单封邮件

        Returns:
            None: 不匹配
            List[str]: 匹配的关键词列表（空列表表示无条件匹配成功）
        """
        matched = []

        # 关键词匹配（主题或正文包含任一关键词）
        if keywords:
            subject = (email.subject or "").lower()
            body = (email.body_text or "").lower()

            for kw in keywords:
                kw_lower = kw.lower()
                if kw_lower in subject or kw_lower in body:
                    matched.append(kw)

            if not matched:
                return None  # 有关键词但没匹配上

        # 如果没有配关键词，默认匹配所有邮件
        return matched

    async def auto_match_and_update(
        self,
        project_id: str,
        iteration_id: str = None
    ) -> Dict[str, Any]:
        """
        自动匹配邮件并更新任务状态

        支持两种模式：
        1. keyword模式：关键词匹配（现有逻辑）
        2. template模式：结构化模板解析（新增）

        Returns:
            匹配统计信息
        """
        # 先重新关联未归属的邮件到迭代实例
        try:
            from app.core_business.services.iteration_instance_service import iteration_instance_service
            reassociate_result = await iteration_instance_service.reassociate_emails(
                project_id=project_id
            )
            logger.info(f"自动匹配前邮件重新关联: {reassociate_result}")
        except Exception as e:
            logger.warning(f"邮件重新关联失败（不影响后续匹配）: {str(e)}")

        async with db_manager.get_session_factory()() as session:
            configs = await self.config_repo.get_by_project_id(session, project_id)
            email_configs = [
                c for c in configs
                if c.is_active
                and c.completion_system == CompletionSystem.EMAIL_IMAP
                and not c.is_deleted
            ]

            if not email_configs:
                return {"project_id": project_id, "matched_configs": 0, "updated_instances": 0}

            updated_count = 0
            matched_configs = 0

            for config in email_configs:
                parse_mode = config.email_parse_mode or "keyword"

                if parse_mode == "keyword":
                    stats = await self._process_keyword_mode(session, config, project_id, iteration_id)
                elif parse_mode == "template":
                    stats = await self._process_template_mode(session, config, project_id, iteration_id)
                else:
                    stats = {"updated": 0, "matched": 0}

                updated_count += stats["updated"]
                matched_configs += stats["matched"]

            await session.commit()
            logger.info(f"Auto match completed: project={project_id}, iteration={iteration_id}, updated={updated_count}")

            return {
                "project_id": project_id,
                "iteration_id": iteration_id,
                "matched_configs": matched_configs,
                "updated_instances": updated_count
            }

    async def _process_keyword_mode(
        self,
        session: AsyncSession,
        config: NodeTaskConfigModel,
        project_id: str,
        iteration_id: str = None
    ) -> Dict[str, int]:
        """
        处理关键词模式的邮件匹配（原有逻辑）

        Returns:
            {"updated": 更新数量, "matched": 匹配配置数量}
        """
        keywords = []
        if config.email_filter_keywords:
            keywords = [k.strip() for k in config.email_filter_keywords.split(",") if k.strip()]

        query = select(EmailRawMessageModel).where(
            EmailRawMessageModel.project_id == project_id,
            EmailRawMessageModel.is_deleted == False
        )

        if iteration_id:
            query = query.where(EmailRawMessageModel.iteration_instance_id == iteration_id)

        if config.email_folder:
            query = query.where(EmailRawMessageModel.folder == config.email_folder)

        query = query.order_by(EmailRawMessageModel.received_time.desc()).limit(500)

        result = await session.execute(query)
        emails = result.scalars().all()

        updated_count = 0
        matched_config = 0

        for email in emails:
            matched_kws = self._match_email(email, keywords, config)
            if matched_kws is None:
                continue

            iter_id = email.iteration_instance_id or iteration_id
            if not iter_id:
                continue

            existing = await self.instance_repo.get_by_iteration_and_node(
                session, iter_id, config.node_id
            )

            existing_for_config = None
            for inst in existing:
                if inst.config_id == config.config_id:
                    existing_for_config = inst
                    break

            if existing_for_config:
                if existing_for_config.status != TaskInstanceStatus.COMPLETED:
                    await self.instance_repo.update(
                        session,
                        existing_for_config,
                        status=TaskInstanceStatus.COMPLETED,
                        actual_end_date=datetime.now(),
                        collected_at=datetime.now(),
                        collector_type="email_auto_match",
                        system_source="email_imap"
                    )
                    await self._update_node_instance_by_config(session, config, iter_id, "completed", email.received_time)
                    updated_count += 1
            else:
                import time
                instance_id = f"{project_id}_ti_{int(time.time() * 1000)}"

                await self.instance_repo.create(
                    session,
                    instance_id=instance_id,
                    project_id=project_id,
                    template_id=config.template_id,
                    node_id=config.node_id,
                    config_id=config.config_id,
                    iteration_id=iter_id,
                    task_name=config.task_name,
                    task_owner=config.task_owner_role,
                    system_source="email_imap",
                    status=TaskInstanceStatus.COMPLETED,
                    actual_end_date=datetime.now(),
                    collected_at=datetime.now(),
                    collector_type="email_auto_match",
                    raw_data=json.dumps({
                        "matched_email_id": email.message_id,
                        "matched_keywords": matched_kws,
                        "subject": email.subject,
                        "sender": email.sender,
                        "received_time": email.received_time.isoformat() if email.received_time else None
                    })
                )
                await self._update_node_instance_by_config(session, config, iter_id, "completed", email.received_time)
                updated_count += 1
                matched_config += 1

        return {"updated": updated_count, "matched": matched_config}

    async def _process_template_mode(
        self,
        session: AsyncSession,
        config: NodeTaskConfigModel,
        project_id: str,
        iteration_id: str = None
    ) -> Dict[str, int]:
        """
        处理结构化模板模式的邮件解析（新增）

        Returns:
            {"updated": 更新数量, "matched": 匹配配置数量}
        """
        if not config.email_template_pattern:
            logger.warning(f"Template mode config {config.config_id} has no template pattern")
            return {"updated": 0, "matched": 0}

        try:
            pattern = json.loads(config.email_template_pattern)
        except json.JSONDecodeError:
            logger.error(f"Invalid template pattern JSON for config {config.config_id}")
            return {"updated": 0, "matched": 0}

        try:
            status_mapping = json.loads(config.email_status_mapping or '{}')
        except json.JSONDecodeError:
            status_mapping = {}

        processed_ids = await self._get_processed_message_ids_for_config(session, config.config_id)

        query = select(EmailRawMessageModel).where(
            EmailRawMessageModel.project_id == project_id,
            EmailRawMessageModel.is_deleted == False,
            EmailRawMessageModel.message_id.notin_(processed_ids) if processed_ids else True
        )

        if iteration_id:
            query = query.where(EmailRawMessageModel.iteration_instance_id == iteration_id)

        if config.email_folder:
            query = query.where(EmailRawMessageModel.folder == config.email_folder)

        query = query.order_by(EmailRawMessageModel.received_time.desc()).limit(500)

        result = await session.execute(query)
        emails = result.scalars().all()

        node_result = await session.execute(
            select(SwimlaneNodeModel).where(SwimlaneNodeModel.node_id == config.node_id)
        )
        node = node_result.scalars().first()
        if not node:
            logger.error(f"Node {config.node_id} not found for config {config.config_id}")
            return {"updated": 0, "matched": 0}

        target_node_name = self._extract_zh_title(node.title)

        updated_count = 0
        matched_config = 0

        for email in emails:
            body = email.body_text or email.body_html or ""
            records = email_template_parser.parse(body, pattern)

            for record in records:
                node_name = record.get("node_name", "")
                if node_name != target_node_name:
                    continue

                raw_status = record.get("node_status", "")
                mapped_status = status_mapping.get(raw_status, raw_status)

                if mapped_status not in ["planned", "active", "completed", "blocked", "error"]:
                    logger.warning(f"Invalid status '{mapped_status}' from email")
                    continue

                iter_id = email.iteration_instance_id or iteration_id
                if not iter_id:
                    continue

                await self._update_node_instance_by_config(session, config, iter_id, mapped_status, email.received_time)

                existing = await self.instance_repo.get_by_iteration_and_node(
                    session, iter_id, config.node_id
                )

                existing_for_config = None
                for inst in existing:
                    if inst.config_id == config.config_id:
                        existing_for_config = inst
                        break

                if existing_for_config:
                    if existing_for_config.status != TaskInstanceStatus.COMPLETED and mapped_status == "completed":
                        await self.instance_repo.update(
                            session,
                            existing_for_config,
                            status=TaskInstanceStatus.COMPLETED,
                            actual_end_date=datetime.now(),
                            collected_at=datetime.now(),
                            collector_type="email_template_parse",
                            system_source="email_imap",
                            raw_data=json.dumps({
                                "matched_email_id": email.message_id,
                                "parsed_record": record,
                                "subject": email.subject,
                                "sender": email.sender,
                                "received_time": email.received_time.isoformat() if email.received_time else None
                            })
                        )
                        updated_count += 1
                    elif existing_for_config.status != TaskInstanceStatus.IN_PROGRESS and mapped_status == "active":
                        await self.instance_repo.update(
                            session,
                            existing_for_config,
                            status=TaskInstanceStatus.IN_PROGRESS,
                            actual_start_date=datetime.now() if not existing_for_config.actual_start_date else existing_for_config.actual_start_date,
                            collected_at=datetime.now(),
                            collector_type="email_template_parse",
                            system_source="email_imap",
                            raw_data=json.dumps({
                                "matched_email_id": email.message_id,
                                "parsed_record": record,
                                "subject": email.subject,
                                "sender": email.sender,
                                "received_time": email.received_time.isoformat() if email.received_time else None
                            })
                        )
                        updated_count += 1
                else:
                    import time
                    instance_id = f"{project_id}_ti_{int(time.time() * 1000)}"

                    task_status = TaskInstanceStatus.COMPLETED if mapped_status == "completed" else \
                                 TaskInstanceStatus.IN_PROGRESS if mapped_status == "active" else \
                                 TaskInstanceStatus.PENDING

                    await self.instance_repo.create(
                        session,
                        instance_id=instance_id,
                        project_id=project_id,
                        template_id=config.template_id,
                        node_id=config.node_id,
                        config_id=config.config_id,
                        iteration_id=iter_id,
                        task_name=config.task_name,
                        task_owner=record.get("reporter") or config.task_owner_role,
                        system_source="email_imap",
                        status=task_status,
                        actual_start_date=datetime.now() if mapped_status == "active" else None,
                        actual_end_date=datetime.now() if mapped_status == "completed" else None,
                        collected_at=datetime.now(),
                        collector_type="email_template_parse",
                        raw_data=json.dumps({
                            "matched_email_id": email.message_id,
                            "parsed_record": record,
                            "subject": email.subject,
                            "sender": email.sender,
                            "received_time": email.received_time.isoformat() if email.received_time else None
                        })
                    )
                    updated_count += 1
                    matched_config += 1

        return {"updated": updated_count, "matched": matched_config}

    async def _get_processed_message_ids_for_config(
        self,
        session: AsyncSession,
        config_id: str
    ) -> List[str]:
        """
        获取指定配置已处理过的邮件ID列表（增量控制）

        Returns:
            已处理邮件ID列表
        """
        instances = await self.instance_repo.get_by_config_id(session, config_id)
        processed_ids = []

        for inst in instances:
            if inst.raw_data:
                try:
                    raw = json.loads(inst.raw_data)
                    msg_id = raw.get("matched_email_id")
                    if msg_id:
                        processed_ids.append(msg_id)
                except json.JSONDecodeError:
                    pass

        return processed_ids

    async def _update_node_instance_by_config(
        self,
        session: AsyncSession,
        config: NodeTaskConfigModel,
        iteration_id: str,
        status: str,
        event_time: Optional[datetime] = None
    ):
        """
        根据任务配置更新对应的节点实例状态

        Args:
            config: 任务配置
            iteration_id: 迭代实例ID
            status: 新状态
            event_time: 事件发生时间（如邮件接收时间），为None时使用当前时间
        """
        from app.persistence.models.extension_model import SwimlaneNodeInstanceModel

        result = await session.execute(
            select(SwimlaneNodeInstanceModel).where(
                SwimlaneNodeInstanceModel.iteration_id == iteration_id,
                SwimlaneNodeInstanceModel.template_node_id == config.node_id
            )
        )
        node_instance = result.scalars().first()

        if node_instance:
            try:
                new_status = NodeInstanceStatus(status)
            except ValueError:
                logger.warning(f"Invalid node instance status: {status}")
                return

            if node_instance.status != new_status:
                node_instance.status = new_status

                now = event_time or datetime.now()
                if new_status == NodeInstanceStatus.COMPLETED and not node_instance.actual_end_time:
                    node_instance.actual_end_time = now
                elif new_status == NodeInstanceStatus.ACTIVE and not node_instance.actual_start_time:
                    node_instance.actual_start_time = now

                await session.flush()

    def _extract_zh_title(self, title: Any) -> str:
        """
        从节点标题中提取中文名称

        Args:
            title: 节点标题（可能是JSON字符串或字典）

        Returns:
            中文名称
        """
        if isinstance(title, str):
            try:
                title_dict = json.loads(title)
                title = title_dict
            except json.JSONDecodeError:
                return title

        if isinstance(title, dict):
            for key in ["zh-CN", "zh_CN", "zh", "default"]:
                if key in title:
                    return str(title[key])

        return str(title) if title else ""


# 全局实例
node_task_service = NodeTaskService()
