"""
泳道图相关API路由
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from loguru import logger

from app.presentation.schemas.common import BaseResponse, PaginatedResponse
from app.presentation.schemas.swimlane import (
    SwimlaneTemplateCreate,
    SwimlaneTemplateResponse,
    SwimlaneNodeInstanceUpdate,
    SwimlaneNodeInstanceResponse,
    SWIMLANE_STATUS_COLORS
)
from app.core_business.services.swimlane_service import swimlane_service
from app.security.auth_rbac import get_current_user, require_permission
from app.security.swimlane_security import SwimlanePermission

router = APIRouter(prefix="/swimlane", tags=["泳道图"])

# 可选的认证 - 如果没有token也能访问公开数据
security = HTTPBearer(auto_error=False)


async def optional_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Optional[dict]:
    """可选的用户认证 - 没有token也返回None"""
    if credentials:
        try:
            return await get_current_user(credentials)
        except:
            pass
    return None


@router.get("/public/templates/{template_id}")
async def get_template_public(template_id: str):
    """公开获取泳道图模板详情（无需认证）"""
    try:
        template = await swimlane_service.get_template_with_structure(template_id)
        
        if not template:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"Template {template_id} not found"
            )
        
        return BaseResponse(data=template)
    except Exception as e:
        logger.error(f"Failed to get template: {str(e)}")
        return BaseResponse(
            success=False,
            code="ERROR",
            message=str(e)
        )


@router.get("/public/templates")
async def list_templates_public(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100)
):
    """公开获取泳道图模板列表（无需认证）"""
    try:
        from app.persistence.db_connect import db_manager
        
        async with db_manager.get_session_factory()() as session:
            from app.persistence.repositories.swimlane_repo import SwimlaneTemplateRepository
            repo = SwimlaneTemplateRepository()
            templates = await repo.get_all_with_pagination(session, skip, limit)
            
            return PaginatedResponse(
                data=[SwimlaneTemplateResponse.model_validate(t) for t in templates],
                total=len(templates),
                page=skip // limit + 1,
                page_size=limit
            )
    except Exception as e:
        logger.error(f"Failed to list templates: {str(e)}")
        return PaginatedResponse(
            data=[],
            total=0,
            page=1,
            page_size=limit
        )


@router.get("/templates", response_model=PaginatedResponse)
async def list_templates(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取泳道图模板列表"""
    from app.persistence.db_connect import db_manager
    
    async with db_manager.get_session_factory()() as session:
        from app.persistence.repositories.swimlane_repo import SwimlaneTemplateRepository
        repo = SwimlaneTemplateRepository()
        templates = await repo.get_all_with_pagination(session, skip, limit)
        
        return PaginatedResponse(
            data=[SwimlaneTemplateResponse.model_validate(t) for t in templates],
            total=len(templates),
            page=skip // limit + 1,
            page_size=limit
        )


@router.get("/templates/{template_id}", response_model=BaseResponse)
async def get_template(
    template_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取泳道图模板详情"""
    template = await swimlane_service.get_template_with_structure(template_id)

    if not template:
        return BaseResponse(
            success=False,
            code="NOT_FOUND",
            message=f"Template {template_id} not found"
        )

    return BaseResponse(data=template)


@router.get("/templates/project/{project_id}", response_model=PaginatedResponse)
async def get_templates_by_project(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """根据项目ID获取泳道图模板列表"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.swimlane_repo import SwimlaneTemplateRepository

    async with db_manager.get_session_factory()() as session:
        repo = SwimlaneTemplateRepository()
        templates = await repo.get_by_project_id(session, project_id)

        return PaginatedResponse(
            data=[SwimlaneTemplateResponse.model_validate(t) for t in templates],
            total=len(templates),
            page=1,
            page_size=len(templates)
        )


@router.post("/templates", response_model=BaseResponse)
async def create_template(
    template: SwimlaneTemplateCreate,
    current_user: dict = Depends(require_permission(SwimlanePermission.TEMPLATE_CREATE))
):
    """创建泳道图模板"""
    try:
        from app.persistence.db_connect import db_manager
        
        async with db_manager.get_session_factory()() as session:
            from app.persistence.repositories.swimlane_repo import SwimlaneTemplateRepository
            repo = SwimlaneTemplateRepository()
            
            model = await repo.create(
                session,
                template_id=template.template_id,
                template_name=template.template_name,
                version=template.version,
                description=template.description,
                is_default=template.is_default,
                meta=template.meta,
                created_by=current_user.get("user_id")
            )
            
            await session.commit()
            
            return BaseResponse(
                data=SwimlaneTemplateResponse.model_validate(model),
                message="Template created successfully"
            )
    except Exception as e:
        logger.error(f"Failed to create template: {str(e)}")
        return BaseResponse(
            success=False,
            code="CREATE_FAILED",
            message=str(e)
        )


@router.get("/instances", response_model=PaginatedResponse)
async def list_instances(
    iteration_id: str = Query(..., description="迭代ID"),
    status: Optional[str] = Query(None, description="状态过滤"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取泳道图节点实例列表"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.node_instance_repo import NodeInstanceRepository
    from app.persistence.models.extension_model import NodeInstanceStatus
    
    async with db_manager.get_session_factory()() as session:
        repo = NodeInstanceRepository()
        
        if status:
            instances = await repo.get_by_status(session, iteration_id, NodeInstanceStatus(status))
        else:
            instances = await repo.get_by_iteration_id(session, iteration_id, skip, limit)
        
        return PaginatedResponse(
            data=[SwimlaneNodeInstanceResponse.model_validate(i) for i in instances],
            total=len(instances),
            page=skip // limit + 1,
            page_size=limit
        )


@router.patch("/instances/{instance_id}", response_model=BaseResponse)
async def update_instance(
    instance_id: str,
    update_data: SwimlaneNodeInstanceUpdate,
    current_user: dict = Depends(require_permission(SwimlanePermission.INSTANCE_UPDATE))
):
    """更新泳道图节点实例"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.node_instance_repo import NodeInstanceRepository
    from app.persistence.models.extension_model import NodeInstanceStatus
    
    try:
        async with db_manager.get_session_factory()() as session:
            repo = NodeInstanceRepository()
            instance = await repo.get_by_instance_id(session, instance_id)
            
            if not instance:
                return BaseResponse(
                    success=False,
                    code="NOT_FOUND",
                    message=f"Instance {instance_id} not found"
                )
            
            # 更新字段
            if update_data.status:
                instance.status = NodeInstanceStatus(update_data.status)
            if update_data.assignee:
                instance.assignee = update_data.assignee
            if update_data.completed_count is not None:
                instance.completed_count = update_data.completed_count
            if update_data.total_count is not None:
                instance.total_count = update_data.total_count
            
            await session.commit()
            
            return BaseResponse(
                data=SwimlaneNodeInstanceResponse.model_validate(instance),
                message="Instance updated successfully"
            )
    except Exception as e:
        logger.error(f"Failed to update instance: {str(e)}")
        return BaseResponse(
            success=False,
            code="UPDATE_FAILED",
            message=str(e)
        )


@router.get("/status-colors")
async def get_status_colors():
    """获取泳道图状态颜色配置"""
    return BaseResponse(data=SWIMLANE_STATUS_COLORS)


# ==================== 迭代周期配置相关API ====================

@router.get("/templates/{template_id}/schedule", response_model=BaseResponse)
async def get_template_schedule(
    template_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取泳道图模板的迭代周期配置"""
    try:
        template = await swimlane_service.get_template_with_schedule(template_id)
        if not template:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"Template {template_id} not found"
            )
        
        return BaseResponse(data=template)
    except Exception as e:
        logger.error(f"Failed to get template schedule: {str(e)}")
        return BaseResponse(
            success=False,
            code="ERROR",
            message=str(e)
        )


@router.put("/templates/{template_id}/schedule", response_model=BaseResponse)
async def update_template_schedule(
    template_id: str,
    schedule_data: dict,
    current_user: dict = Depends(require_permission(SwimlanePermission.TEMPLATE_UPDATE))
):
    """
    更新泳道图模板的迭代周期配置
    
    Args:
        schedule_data: {
            "schedule_type": "weekly/monthly/yearly/custom",
            "schedule_start_date": "2024-01-01",
            "iteration_count": 12,
            "custom_interval_days": 14
        }
    """
    try:
        updated = await swimlane_service.update_template_schedule(template_id, schedule_data)
        return BaseResponse(
            data={
                "template_id": updated.template_id,
                "schedule_type": updated.schedule_type,
                "schedule_start_date": updated.schedule_start_date,
                "iteration_count": updated.iteration_count,
                "custom_interval_days": updated.custom_interval_days
            },
            message="Schedule configuration updated successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="NOT_FOUND",
            message=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to update template schedule: {str(e)}")
        return BaseResponse(
            success=False,
            code="UPDATE_FAILED",
            message=str(e)
        )


@router.post("/templates/with-schedule", response_model=BaseResponse)
async def create_template_with_schedule(
    template_data: dict,
    current_user: dict = Depends(require_permission(SwimlanePermission.TEMPLATE_CREATE))
):
    """
    创建泳道图模板（包含迭代周期配置）
    
    Args:
        template_data: {
            "template_id": "template_001",
            "template_name": "My Template",
            "version": "1.0",
            "schedule_type": "monthly",
            "schedule_start_date": "2024-01-01",
            "iteration_count": 12,
            "custom_interval_days": null,
            "meta": {"zh_CN": "", "en": ""},
            "description": "",
            "is_default": false
        }
    """
    try:
        template = await swimlane_service.create_template_with_schedule(template_data)
        return BaseResponse(
            data=SwimlaneTemplateResponse.model_validate(template),
            message="Template created successfully with schedule configuration"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="ALREADY_EXISTS",
            message=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to create template with schedule: {str(e)}")
        return BaseResponse(
            success=False,
            code="CREATE_FAILED",
            message=str(e)
        )
