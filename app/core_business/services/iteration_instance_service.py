"""
迭代实例自动创建服务

根据泳道图模板的 schedule_type 自动创建迭代实例
支持 monthly/weekly/yearly 自动创建，custom 需人工创建
时间范围：最早 2026-04，最晚当前时间所在周期
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from calendar import monthrange
from loguru import logger

from app.persistence.db_connect import db_manager
from app.persistence.repositories.iteration_instance_repo import IterationInstanceRepository
from app.persistence.repositories.swimlane_repo import SwimlaneTemplateRepository
from app.persistence.models.extension_model import IterationInstanceModel


class IterationInstanceService:
    """
    迭代实例服务
    提供迭代实例的自动创建、查询等业务逻辑
    """

    def __init__(self):
        self.instance_repo = IterationInstanceRepository()
        self.template_repo = SwimlaneTemplateRepository()

    def _get_week_range(self, year: int, week: int) -> tuple:
        """获取指定年份和周数的日期范围"""
        # ISO 周：周一为第一天
        jan4 = datetime(year, 1, 4)
        start_of_week1 = jan4 - timedelta(days=jan4.isoweekday() - 1)
        start_date = start_of_week1 + timedelta(weeks=week - 1)
        end_date = start_date + timedelta(days=6, hours=23, minutes=59, seconds=59)
        return start_date, end_date

    def _get_week_label(self, year: int, week: int) -> str:
        """获取周标签"""
        return f"{year}年第{week:02d}周"

    def _get_month_label(self, year: int, month: int) -> str:
        """获取月标签"""
        return f"{year}年{month}月"

    def _get_year_label(self, year: int) -> str:
        """获取年标签"""
        return f"{year}年"

    def _generate_instance_id(
        self,
        schedule_type: str,
        project_id: str,
        template_id: str,
        start_date: datetime
    ) -> str:
        """生成短唯一迭代实例ID"""
        import hashlib
        raw = f"{schedule_type}_{project_id}_{template_id}_{start_date.strftime('%Y%m%d')}"
        return hashlib.md5(raw.encode()).hexdigest()[:16]

    async def _create_instance(
        self,
        session,
        project_id: str,
        template_id: str,
        schedule_type: str,
        period_label: str,
        start_date: datetime,
        end_date: datetime,
        instance_id: str = None
    ) -> IterationInstanceModel:
        """创建单个迭代实例"""
        if not instance_id:
            instance_id = self._generate_instance_id(schedule_type, project_id, template_id, start_date)

        # 先检查同 instance_id 是否存在（包括软删除的）
        existing_by_id = await self.instance_repo.get_by_instance_id(
            session, instance_id, include_deleted=True
        )
        if existing_by_id:
            if not existing_by_id.is_deleted:
                # 正常存在，跳过
                logger.debug(f"迭代实例已存在: {period_label}")
                return None
            else:
                # 软删除的记录存在，恢复它（is_deleted=0）
                existing_by_id.is_deleted = False
                existing_by_id.status = "planned"
                existing_by_id.updated_at = datetime.now()
                logger.info(f"恢复已软删除的迭代实例: {instance_id} ({period_label})")
                return existing_by_id

        # 再检查同周期同模板是否存在未删除的（防御性检查）
        exists = await self.instance_repo.exists_by_period(
            session, project_id, template_id, period_label
        )
        if exists:
            logger.debug(f"迭代实例已存在: {period_label}")
            return None

        instance = await self.instance_repo.create(
            session,
            instance_id=instance_id,
            project_id=project_id,
            template_id=template_id,
            schedule_type=schedule_type,
            period_label=period_label,
            start_date=start_date,
            end_date=end_date,
            status="planned",
            is_auto_generated=True
        )
        logger.info(f"自动创建迭代实例: {instance_id} ({period_label})")
        return instance

    async def auto_create_instances(
        self,
        project_id: str = None,
        template_id: str = None
    ) -> Dict[str, Any]:
        """
        自动创建迭代实例

        Args:
            project_id: 指定项目ID（None则处理所有项目）
            template_id: 指定模板ID（None则处理所有模板）

        Returns:
            Dict: 创建统计信息
        """
        result = {
            "total_created": 0,
            "templates_processed": 0,
            "details": []
        }

        async with db_manager.get_session_factory()() as session:
            # 获取需要处理的模板列表
            if template_id:
                templates = [await self.template_repo.get_by_template_id(session, template_id)]
            elif project_id:
                templates = await self.template_repo.get_by_project_id(session, project_id)
            else:
                templates = await self.template_repo.get_all_with_pagination(session, limit=1000)

            for template in templates:
                if not template or not template.schedule_type:
                    continue

                schedule_type = template.schedule_type
                # custom 类型不自动创建
                if schedule_type == "custom":
                    continue

                template_result = await self._auto_create_for_template(
                    session, template.project_id, template.template_id, schedule_type
                )

                result["templates_processed"] += 1
                result["total_created"] += template_result["created_count"]
                if template_result["created_count"] > 0:
                    result["details"].append({
                        "template_id": template.template_id,
                        "schedule_type": schedule_type,
                        "created": template_result["created_count"],
                        "instances": template_result["instances"]
                    })

            await session.commit()

        logger.info(f"迭代实例自动创建完成: 共创建 {result['total_created']} 个实例")

        # 自动创建迭代后，重新关联未归属的邮件到新的迭代实例
        try:
            reassociate_result = await self.reassociate_emails(
                project_id=project_id,
                template_id=template_id
            )
            result["reassociate_emails"] = reassociate_result
            logger.info(f"邮件重新关联完成: {reassociate_result}")
        except Exception as e:
            logger.error(f"邮件重新关联失败: {str(e)}")
            result["reassociate_emails"] = {"error": str(e)}

        return result

    async def _auto_create_for_template(
        self,
        session,
        project_id: str,
        template_id: str,
        schedule_type: str
    ) -> Dict[str, Any]:
        """为单个模板自动创建迭代实例"""
        result = {
            "created_count": 0,
            "instances": []
        }

        now = datetime.now()
        earliest_date = datetime(2026, 4, 1)

        if schedule_type == "monthly":
            await self._create_monthly_instances(
                session, project_id, template_id, earliest_date, now, result
            )
        elif schedule_type == "weekly":
            await self._create_weekly_instances(
                session, project_id, template_id, earliest_date, now, result
            )
        elif schedule_type == "yearly":
            await self._create_yearly_instances(
                session, project_id, template_id, earliest_date, now, result
            )

        return result

    async def _create_monthly_instances(
        self,
        session,
        project_id: str,
        template_id: str,
        earliest_date: datetime,
        now: datetime,
        result: Dict[str, Any]
    ):
        """创建月度迭代实例"""
        current_year = earliest_date.year
        current_month = earliest_date.month
        end_year = now.year
        end_month = now.month

        while (current_year < end_year) or (current_year == end_year and current_month <= end_month):
            start_date = datetime(current_year, current_month, 1)
            last_day = monthrange(current_year, current_month)[1]
            end_date = datetime(current_year, current_month, last_day, 23, 59, 59)
            period_label = self._get_month_label(current_year, current_month)
            instance = await self._create_instance(
                session, project_id, template_id, "monthly",
                period_label, start_date, end_date
            )
            if instance:
                result["created_count"] += 1
                result["instances"].append(instance.instance_id)

            # 下一个月
            if current_month == 12:
                current_year += 1
                current_month = 1
            else:
                current_month += 1

    async def _create_weekly_instances(
        self,
        session,
        project_id: str,
        template_id: str,
        earliest_date: datetime,
        now: datetime,
        result: Dict[str, Any]
    ):
        """创建周度迭代实例"""
        current_year = earliest_date.year
        # 找到 earliest_date 所在的 ISO 周
        current_week = earliest_date.isocalendar()[1]
        end_year = now.year
        end_week = now.isocalendar()[1]

        # 处理跨年周
        while (current_year < end_year) or (current_year == end_year and current_week <= end_week):
            start_date, end_date = self._get_week_range(current_year, current_week)
            period_label = self._get_week_label(current_year, current_week)

            instance = await self._create_instance(
                session, project_id, template_id, "weekly",
                period_label, start_date, end_date
            )
            if instance:
                result["created_count"] += 1
                result["instances"].append(instance.instance_id)

            # 下一周
            # 获取当前年份的总周数
            last_day_of_year = datetime(current_year, 12, 31)
            total_weeks = last_day_of_year.isocalendar()[1]
            # 处理跨年周的特殊情况（有些年份最后一周可能算到下一年）
            if current_week >= total_weeks:
                current_year += 1
                current_week = 1
            else:
                current_week += 1

            # 安全退出
            if current_year > end_year + 1:
                break

    async def _create_yearly_instances(
        self,
        session,
        project_id: str,
        template_id: str,
        earliest_date: datetime,
        now: datetime,
        result: Dict[str, Any]
    ):
        """创建年度迭代实例"""
        current_year = earliest_date.year
        end_year = now.year

        while current_year <= end_year:
            start_date = datetime(current_year, 1, 1)
            end_date = datetime(current_year, 12, 31, 23, 59, 59)
            period_label = self._get_year_label(current_year)

            instance = await self._create_instance(
                session, project_id, template_id, "yearly",
                period_label, start_date, end_date
            )
            if instance:
                result["created_count"] += 1
                result["instances"].append(instance.instance_id)

            current_year += 1

    async def get_or_create_current_instance(
        self,
        project_id: str,
        template_id: str,
        schedule_type: str
    ) -> Optional[IterationInstanceModel]:
        """
        获取当前时间所在的迭代实例，如果不存在则自动创建
        """
        now = datetime.now()
        async with db_manager.get_session_factory()() as session:
            # 先查找包含当前时间的迭代实例
            instance = await self.instance_repo.get_by_date_range(
                session, project_id, template_id,
                now, now
            )
            if instance:
                return instance

            # 如果不存在且不是 custom 类型，自动创建当前周期的实例
            if schedule_type == "custom":
                return None

            # 创建当前周期实例
            if schedule_type == "monthly":
                start_date = datetime(now.year, now.month, 1)
                last_day = monthrange(now.year, now.month)[1]
                end_date = datetime(now.year, now.month, last_day, 23, 59, 59)
                period_label = self._get_month_label(now.year, now.month)
            elif schedule_type == "weekly":
                year, week, _ = now.isocalendar()
                start_date, end_date = self._get_week_range(year, week)
                period_label = self._get_week_label(year, week)
            elif schedule_type == "yearly":
                start_date = datetime(now.year, 1, 1)
                end_date = datetime(now.year, 12, 31, 23, 59, 59)
                period_label = self._get_year_label(now.year)
            else:
                return None

            instance = await self._create_instance(
                session, project_id, template_id, schedule_type,
                period_label, start_date, end_date
            )
            await session.commit()
            return instance

    async def find_instance_by_email_time(
        self,
        project_id: str,
        template_id: str,
        received_time: datetime
    ) -> Optional[IterationInstanceModel]:
        """
        根据邮件接收时间查找所属迭代实例
        """
        if not received_time:
            return None

        async with db_manager.get_session_factory()() as session:
            instance = await self.instance_repo.get_by_date_range(
                session, project_id, template_id,
                received_time, received_time
            )
            return instance

    async def reassociate_emails(
        self,
        project_id: str = None,
        template_id: str = None
    ) -> Dict[str, Any]:
        """
        重新关联邮件到迭代实例

        扫描所有邮件（包括已关联和未关联），根据 received_time
        重新匹配到正确的迭代实例。修复以下问题：
        1. iteration_instance_id 为 NULL 的邮件
        2. 关联到错误迭代实例的邮件（received_time 不在迭代周期内）

        应在以下场景调用：
        1. 自动创建迭代实例之后
        2. 自动匹配邮件之前
        """
        from app.persistence.models.extension_model import EmailRawMessageModel
        from sqlalchemy import select

        result = {
            "total_scanned": 0,
            "reassociated": 0,
            "still_unassigned": 0,
            "already_correct": 0
        }

        async with db_manager.get_session_factory()() as session:
            # 查找所有邮件（包括已关联和未关联的）
            query = select(EmailRawMessageModel).where(
                EmailRawMessageModel.is_deleted == False
            )
            if project_id:
                query = query.where(EmailRawMessageModel.project_id == project_id)

            email_result = await session.execute(query)
            all_emails = email_result.scalars().all()
            result["total_scanned"] = len(all_emails)

            if not all_emails:
                logger.info("[ITERATION] 没有需要处理的邮件")
                return result

            # 获取所有模板（用于查找迭代实例）
            if template_id:
                templates = [await self.template_repo.get_by_template_id(session, template_id)]
            elif project_id:
                templates = await self.template_repo.get_by_project_id(session, project_id)
            else:
                templates = await self.template_repo.get_all_with_pagination(session, limit=1000)

            templates = [t for t in templates if t and t.schedule_type and t.schedule_type != "custom"]

            if not templates:
                logger.warning("[ITERATION] 没有可用的模板来关联邮件")
                result["still_unassigned"] = result["total_scanned"]
                return result

            # 预加载所有迭代实例（按 project_id + template_id 分组）
            instance_cache = {}
            for template in templates:
                instances = await self.instance_repo.get_by_template_id(
                    session, template.template_id, limit=500
                )
                for inst in instances:
                    key = (template.project_id, template.template_id)
                    if key not in instance_cache:
                        instance_cache[key] = []
                    instance_cache[key].append(inst)

            for email in all_emails:
                try:
                    received_time = email.received_time
                    if not received_time:
                        result["still_unassigned"] += 1
                        continue

                    # received_time 是 datetime，将其转为 date 用于比较
                    received_date = received_time.date() if isinstance(received_time, datetime) else received_time

                    # 根据 received_time 查找正确的迭代实例
                    correct_instance_id = None
                    for template in templates:
                        key = (email.project_id, template.template_id)
                        instances = instance_cache.get(key, [])
                        for inst in instances:
                            # start_date/end_date 在数据库中是 date 类型
                            s = inst.start_date
                            e = inst.end_date
                            # 统一转为 date 比较，避免 datetime vs date 类型错误
                            if s <= received_date <= e:
                                correct_instance_id = inst.instance_id
                                break
                        if correct_instance_id:
                            break

                    if correct_instance_id:
                        # 检查当前关联是否已正确
                        if email.iteration_instance_id == correct_instance_id:
                            result["already_correct"] += 1
                        else:
                            # 修复：更新为正确的迭代实例
                            old_id = email.iteration_instance_id
                            email.iteration_instance_id = correct_instance_id
                            result["reassociated"] += 1
                            logger.debug(
                                f"[ITERATION] 邮件 {email.message_id} 关联更新: "
                                f"{old_id} -> {correct_instance_id}"
                            )
                    else:
                        result["still_unassigned"] += 1
                except Exception as e:
                    logger.warning(f"[ITERATION] 关联邮件失败 message_id={email.message_id}: {str(e)}")
                    result["still_unassigned"] += 1

            await session.commit()
            logger.info(
                f"[ITERATION] 邮件重新关联完成: "
                f"扫描={result['total_scanned']}, "
                f"已修正={result['reassociated']}, "
                f"已正确={result['already_correct']}, "
                f"仍未关联={result['still_unassigned']}"
            )

        return result


# 全局服务实例
iteration_instance_service = IterationInstanceService()
