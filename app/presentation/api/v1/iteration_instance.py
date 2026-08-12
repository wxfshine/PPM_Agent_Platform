"""
迭代实例相关API路由
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from loguru import logger

from app.presentation.schemas.common import BaseResponse, PaginatedResponse
from app.core_business.services.iteration_instance_service import iteration_instance_service
from app.security.auth_rbac import get_current_user, require_permission, Permission

router = APIRouter(prefix="/iteration-instances", tags=["迭代实例管理"])


class IterationInstanceResponse(BaseModel):
    """迭代实例响应"""
    instance_id: str
    project_id: str
    template_id: str
    schedule_type: str
    period_label: str
    status: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    is_auto_generated: bool = True

    class Config:
        from_attributes = True


class IterationInstanceCreateRequest(BaseModel):
    """手动创建迭代实例请求（用于custom类型）"""
    instance_id: str = Field(..., description="迭代实例ID")
    project_id: str = Field(..., description="项目ID")
    template_id: str = Field(..., description="模板ID")
    schedule_type: str = Field(..., description="迭代类型")
    period_label: str = Field(..., description="显示标签")
    start_date: datetime = Field(..., description="开始日期")
    end_date: datetime = Field(..., description="结束日期")


class AutoCreateRequest(BaseModel):
    """自动创建迭代实例请求"""
    project_id: Optional[str] = Field(None, description="项目ID（空则处理所有项目）")
    template_id: Optional[str] = Field(None, description="模板ID（空则处理所有模板）")


class ProjectProgressRequest(BaseModel):
    """项目进度查询请求"""
    project_id: str = Field(..., description="项目ID")
    template_id: Optional[str] = Field(None, description="模板ID（空则查询所有模板）")
    instance_id: Optional[str] = Field(None, description="迭代实例ID（空则查询当前迭代）")


@router.post("/auto-create", response_model=BaseResponse)
async def auto_create_iteration_instances(
    request: AutoCreateRequest,
    current_user: dict = Depends(require_permission(Permission.ITERATION_CREATE))
):
    """自动创建迭代实例"""
    try:
        result = await iteration_instance_service.auto_create_instances(
            project_id=request.project_id,
            template_id=request.template_id
        )
        return BaseResponse(
            data=result,
            message=f"自动创建完成，共创建 {result['total_created']} 个迭代实例"
        )
    except Exception as e:
        logger.error(f"自动创建迭代实例失败: {str(e)}")
        return BaseResponse(
            success=False,
            code="AUTO_CREATE_FAILED",
            message=str(e)
        )


@router.get("/project/{project_id}", response_model=PaginatedResponse)
async def list_iteration_instances(
    project_id: str,
    template_id: Optional[str] = Query(None, description="模板ID"),
    schedule_type: Optional[str] = Query(None, description="迭代类型"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=500),
    current_user: dict = Depends(get_current_user)
):
    """获取项目的迭代实例列表"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.iteration_instance_repo import IterationInstanceRepository

    async with db_manager.get_session_factory()() as session:
        repo = IterationInstanceRepository()
        instances = await repo.get_by_project_id(
            session, project_id, schedule_type=schedule_type
        )

        # 如果指定了模板ID，再过滤
        if template_id:
            instances = [i for i in instances if i.template_id == template_id]

        total = len(instances)
        instances = instances[skip:skip+limit]

        return PaginatedResponse(
            data=[
                IterationInstanceResponse(
                    instance_id=i.instance_id,
                    project_id=i.project_id,
                    template_id=i.template_id,
                    schedule_type=i.schedule_type,
                    period_label=i.period_label,
                    status=i.status,
                    start_date=i.start_date.isoformat() if i.start_date else None,
                    end_date=i.end_date.isoformat() if i.end_date else None,
                    is_auto_generated=i.is_auto_generated
                )
                for i in instances
            ],
            total=total,
            page=skip // limit + 1 if limit > 0 else 1,
            page_size=limit
        )


@router.get("/{instance_id}", response_model=BaseResponse)
async def get_iteration_instance(
    instance_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取迭代实例详情"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.iteration_instance_repo import IterationInstanceRepository

    async with db_manager.get_session_factory()() as session:
        repo = IterationInstanceRepository()
        instance = await repo.get_by_instance_id(session, instance_id)

        if not instance:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"Iteration instance {instance_id} not found"
            )

        return BaseResponse(
            data=IterationInstanceResponse(
                instance_id=instance.instance_id,
                project_id=instance.project_id,
                template_id=instance.template_id,
                schedule_type=instance.schedule_type,
                period_label=instance.period_label,
                status=instance.status,
                start_date=instance.start_date.isoformat() if instance.start_date else None,
                end_date=instance.end_date.isoformat() if instance.end_date else None,
                is_auto_generated=instance.is_auto_generated
            )
        )


@router.get("/{instance_id}/emails", response_model=PaginatedResponse)
async def get_iteration_instance_emails(
    instance_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=500),
    current_user: dict = Depends(get_current_user)
):
    """获取迭代实例关联的邮件列表"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.iteration_instance_repo import IterationInstanceRepository
    from sqlalchemy import select
    from app.persistence.models.extension_model import EmailRawMessageModel

    async with db_manager.get_session_factory()() as session:
        repo = IterationInstanceRepository()
        instance = await repo.get_by_instance_id(session, instance_id)

        if not instance:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"Iteration instance {instance_id} not found"
            )

        result = await session.execute(
            select(EmailRawMessageModel)
            .where(
                EmailRawMessageModel.iteration_instance_id == instance_id,
                EmailRawMessageModel.is_deleted == False
            )
            .offset(skip)
            .limit(limit)
            .order_by(EmailRawMessageModel.received_time.desc())
        )
        emails = result.scalars().all()

        count_result = await session.execute(
            select(EmailRawMessageModel).where(
                EmailRawMessageModel.iteration_instance_id == instance_id,
                EmailRawMessageModel.is_deleted == False
            )
        )
        total = len(count_result.scalars().all())

        # 计算本周/月/年新增邮件数
        # 根据迭代周期范围统计在周期内收到的邮件
        new_count = total
        if instance.start_date and instance.end_date:
            from datetime import datetime, time
            # start_date 可能是 date 或 str 类型
            if isinstance(instance.start_date, str):
                start_dt = datetime.strptime(instance.start_date, "%Y-%m-%d")
            else:
                start_dt = datetime.combine(instance.start_date, time.min)
            if isinstance(instance.end_date, str):
                end_dt = datetime.strptime(instance.end_date, "%Y-%m-%d")
            else:
                end_dt = datetime.combine(instance.end_date, time.max)
            new_result = await session.execute(
                select(EmailRawMessageModel).where(
                    EmailRawMessageModel.iteration_instance_id == instance_id,
                    EmailRawMessageModel.is_deleted == False,
                    EmailRawMessageModel.received_time >= start_dt,
                    EmailRawMessageModel.received_time <= end_dt
                )
            )
            new_count = len(new_result.scalars().all())

        return PaginatedResponse(
            data=[
                {
                    "message_id": e.message_id,
                    "subject": e.subject,
                    "sender": e.sender,
                    "received_time": e.received_time.isoformat() if e.received_time else None,
                    "collected_at": e.collected_at.isoformat() if e.collected_at else None
                }
                for e in emails
            ],
            total=total,
            new_count=new_count,
            page=skip // limit + 1 if limit > 0 else 1,
            page_size=limit
        )


@router.post("/manual-create", response_model=BaseResponse)
async def manual_create_iteration_instance(
    request: IterationInstanceCreateRequest,
    current_user: dict = Depends(require_permission(Permission.ITERATION_CREATE))
):
    """手动创建迭代实例（用于custom类型）"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.iteration_instance_repo import IterationInstanceRepository

    async with db_manager.get_session_factory()() as session:
        repo = IterationInstanceRepository()

        # 检查是否已存在
        exists = await repo.exists_by_period(
            session, request.project_id, request.template_id, request.period_label
        )
        if exists:
            return BaseResponse(
                success=False,
                code="ALREADY_EXISTS",
                message=f"迭代实例 {request.period_label} 已存在"
            )

        instance = await repo.create(
            session,
            instance_id=request.instance_id,
            project_id=request.project_id,
            template_id=request.template_id,
            schedule_type=request.schedule_type,
            period_label=request.period_label,
            start_date=request.start_date,
            end_date=request.end_date,
            status="planned",
            is_auto_generated=False,
            created_by=current_user.get("user_id")
        )
        await session.commit()

        return BaseResponse(
            data=IterationInstanceResponse(
                instance_id=instance.instance_id,
                project_id=instance.project_id,
                template_id=instance.template_id,
                schedule_type=instance.schedule_type,
                period_label=instance.period_label,
                status=instance.status,
                start_date=instance.start_date.isoformat() if instance.start_date else None,
                end_date=instance.end_date.isoformat() if instance.end_date else None,
                is_auto_generated=instance.is_auto_generated
            ),
            message="手动创建迭代实例成功"
        )


@router.post("/reassociate-emails", response_model=BaseResponse)
async def reassociate_emails(
    request: AutoCreateRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    手动重新关联邮件到迭代实例

    查找所有 iteration_instance_id 为 NULL 的邮件，
    根据 received_time 重新匹配到对应的迭代实例。
    用于修复邮件同步时迭代实例尚未创建导致的未关联问题。
    """
    try:
        result = await iteration_instance_service.reassociate_emails(
            project_id=request.project_id,
            template_id=request.template_id
        )
        return BaseResponse(
            data=result,
            message=f"邮件重新关联完成：扫描 {result['total_scanned']} 封，"
                    f"已关联 {result['reassociated']} 封，"
                    f"仍未关联 {result['still_unassigned']} 封"
        )
    except Exception as e:
        logger.error(f"邮件重新关联失败: {str(e)}", exc_info=True)
        return BaseResponse(
            success=False,
            code="REASSOCIATE_FAILED",
            message=f"邮件重新关联失败: {str(e)}"
        )
