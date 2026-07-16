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


@router.put("/templates/{template_id}", response_model=BaseResponse)
async def update_template(
    template_id: str,
    update_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """更新泳道图模板基本信息"""
    from app.core_business.services.project_permission_service import ProjectPermissionService

    user_role = current_user.get("role")
    has_permission = user_role in ("admin", "pm", "super_admin")

    if not has_permission:
        return BaseResponse(
            success=False,
            code="PERMISSION_DENIED",
            message="需要项目管理员权限"
        )

    try:
        from app.persistence.db_connect import db_manager
        from app.persistence.repositories.swimlane_repo import SwimlaneTemplateRepository
        from app.persistence.models.swimlane_model import SwimlaneTemplateModel
        from sqlalchemy import update
        
        async with db_manager.get_session_factory()() as session:
            repo = SwimlaneTemplateRepository()
            template = await repo.get_by_template_id(session, template_id)
            if not template:
                return BaseResponse(
                    success=False,
                    code="NOT_FOUND",
                    message="模板不存在"
                )
            
            update_dict = {}
            if "template_name" in update_data:
                update_dict["template_name"] = update_data["template_name"]
            if "description" in update_data:
                update_dict["description"] = update_data["description"]
            if "version" in update_data:
                update_dict["version"] = update_data["version"]
            
            if update_dict:
                await session.execute(
                    update(SwimlaneTemplateModel)
                    .where(SwimlaneTemplateModel.template_id == template_id)
                    .values(**update_dict)
                )
                await session.commit()
            
            updated = await repo.get_by_template_id(session, template_id)
            return BaseResponse(
                data=SwimlaneTemplateResponse.model_validate(updated),
                message="模板更新成功"
            )
    except Exception as e:
        logger.error(f"Failed to update template {template_id}: {str(e)}")
        return BaseResponse(
            success=False,
            code="UPDATE_FAILED",
            message=str(e)
        )


@router.delete("/templates/{template_id}", response_model=BaseResponse)
async def delete_template(
    template_id: str,
    current_user: dict = Depends(get_current_user)
):
    """删除泳道图模板（软删除）"""
    from app.core_business.services.project_permission_service import ProjectPermissionService

    user_role = current_user.get("role")
    has_permission = user_role in ("admin", "pm", "super_admin")

    if not has_permission:
        return BaseResponse(
            success=False,
            code="PERMISSION_DENIED",
            message="需要项目管理员权限"
        )

    try:
        from app.persistence.db_connect import db_manager
        from app.persistence.repositories.swimlane_repo import SwimlaneTemplateRepository
        from app.persistence.models.swimlane_model import SwimlaneTemplateModel
        from sqlalchemy import update
        
        async with db_manager.get_session_factory()() as session:
            repo = SwimlaneTemplateRepository()
            template = await repo.get_by_template_id(session, template_id)
            if not template:
                return BaseResponse(
                    success=False,
                    code="NOT_FOUND",
                    message="模板不存在"
                )
            
            await session.execute(
                update(SwimlaneTemplateModel)
                .where(SwimlaneTemplateModel.template_id == template_id)
                .values(is_deleted=True)
            )
            await session.commit()
            
            return BaseResponse(message="模板删除成功")
    except Exception as e:
        logger.error(f"Failed to delete template {template_id}: {str(e)}")
        return BaseResponse(
            success=False,
            code="DELETE_FAILED",
            message=str(e)
        )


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


@router.post("/templates/import", response_model=BaseResponse)
async def import_template_full(
    template_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    批量创建完整泳道图模板（包含角色/阶段/分支/节点/连线）

    权限：PM角色或管理员

    Args:
        template_data: {
            "template_id": "xxx",
            "template_name": "xxx",
            "project_id": "xxx",
            "version": "1.0",
            "schedule_type": "monthly",
            "description": "",
            "is_default": false,
            "roles": [{ "role_id": "...", "role_name": {"zh-CN":"...","en-US":"..."}, "order": 0 }],
            "stages": [{ "stage_id": "...", "stage_name": {...}, "order": 0, "branches": [{...}] }],
            "nodes": [{ "node_id":"...","role_id":"...","stage_id":"...","branch_id":"...","node_type":"task","title":{...},"order":0 }],
            "edges": [{ "edge_id":"...","from_node_id":"...","to_node_id":"...","edge_type":"sequence" }]
        }
    """
    from app.core_business.services.project_permission_service import ProjectPermissionService

    try:
        project_id = template_data.get("project_id")
        user_role = current_user.get("role")
        has_permission = user_role in ("admin", "pm", "super_admin")

        if not has_permission and project_id:
            has_permission = await ProjectPermissionService.can_manage_project(
                current_user.get("user_id"), project_id
            )

        if not has_permission:
            return BaseResponse(
                success=False,
                code="PERMISSION_DENIED",
                message="需要项目管理员权限"
            )

        # 如果指定了 project_id，设置到模板上
        if project_id:
            template_data.setdefault("meta", {})
            template_data["meta"]["project_id"] = project_id

        template = await swimlane_service.import_template_from_json(template_data)

        # 如果有 project_id，更新模板的 project_id 字段
        if project_id:
            from app.persistence.db_connect import db_manager
            from sqlalchemy import update
            from app.persistence.models.swimlane_model import SwimlaneTemplateModel
            async with db_manager.get_session_factory()() as session:
                await session.execute(
                    update(SwimlaneTemplateModel)
                    .where(SwimlaneTemplateModel.template_id == template.template_id)
                    .values(project_id=project_id)
                )
                await session.commit()

        return BaseResponse(
            data=SwimlaneTemplateResponse.model_validate(template),
            message="泳道图模板创建成功"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="ALREADY_EXISTS",
            message=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to import template: {str(e)}")
        return BaseResponse(
            success=False,
            code="CREATE_FAILED",
            message=str(e)
        )


@router.post("/templates/draft", response_model=BaseResponse)
async def save_template_draft(
    template_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """
    保存泳道图模板草稿（支持部分更新）

    权限：PM角色或管理员

    Args:
        template_data: {
            "template_id": "xxx",
            "template_name": "xxx",
            "project_id": "xxx",
            "version": "1.0",
            "schedule_type": "monthly",
            "schedule_start_date": "2026-04-01",
            "iteration_count": 12,
            "description": "",
            "roles": [...],
            "stages": [...],
            "nodes": [...],
            "edges": [...],
            "_action": "create" or "update"
        }
    """
    from app.core_business.services.project_permission_service import ProjectPermissionService

    try:
        project_id = template_data.get("project_id")
        user_role = current_user.get("role")
        has_permission = user_role in ("admin", "pm", "super_admin")

        if not has_permission and project_id:
            has_permission = await ProjectPermissionService.can_manage_project(
                current_user.get("user_id"), project_id
            )

        if not has_permission:
            return BaseResponse(
                success=False,
                code="PERMISSION_DENIED",
                message="需要项目管理员权限"
            )

        template_id = template_data.get("template_id")
        action = template_data.get("_action", "create")

        if action == "create":
            template = await swimlane_service.import_template_from_json(template_data)

            if project_id:
                from app.persistence.db_connect import db_manager
                from sqlalchemy import update
                from app.persistence.models.swimlane_model import SwimlaneTemplateModel
                async with db_manager.get_session_factory()() as session:
                    await session.execute(
                        update(SwimlaneTemplateModel)
                        .where(SwimlaneTemplateModel.template_id == template.template_id)
                        .values(project_id=project_id)
                    )
                    await session.commit()

            return BaseResponse(
                data=SwimlaneTemplateResponse.model_validate(template),
                message="泳道图模板草稿保存成功"
            )

        elif action == "update":
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.swimlane_repo import (
                SwimlaneRoleRepository,
                SwimlaneStageRepository,
                SwimlaneBranchRepository,
                SwimlaneNodeRepository,
                SwimlaneEdgeRepository
            )
            from app.persistence.models.swimlane_model import (
                SwimlaneRoleModel, SwimlaneStageModel, SwimlaneBranchModel,
                SwimlaneNodeModel, SwimlaneEdgeModel
            )
            from sqlalchemy import delete, update

            async with db_manager.get_session_factory()() as session:
                if "roles" in template_data:
                    # 获取数据库中现有的角色ID
                    existing_roles = await session.execute(
                        SwimlaneRoleModel.__table__.select()
                        .where(SwimlaneRoleModel.template_id == template_id)
                    )
                    existing_role_ids = {row.role_id for row in existing_roles}
                    
                    # 计算要删除的角色ID（数据库中有但前端没传）
                    incoming_role_ids = {role_data["role_id"] for role_data in template_data["roles"]}
                    roles_to_delete = existing_role_ids - incoming_role_ids
                    
                    # 只删除真正被移除的角色（及其节点）
                    if roles_to_delete:
                        await session.execute(
                            delete(SwimlaneRoleModel)
                            .where(SwimlaneRoleModel.role_id.in_(roles_to_delete))
                        )
                    
                    for role_data in template_data["roles"]:
                        # 检查角色是否已存在（更新）或需要新建
                        existing_role = await session.execute(
                            SwimlaneRoleModel.__table__.select()
                            .where(SwimlaneRoleModel.role_id == role_data["role_id"])
                        )
                        if existing_role.first():
                            # 更新现有角色
                            await session.execute(
                                update(SwimlaneRoleModel)
                                .where(SwimlaneRoleModel.role_id == role_data["role_id"])
                                .values(
                                    role_name=role_data["role_name"],
                                    short_name=role_data.get("short_name"),
                                    order=role_data.get("order", 0),
                                    description=role_data.get("description")
                                )
                            )
                        else:
                            # 创建新角色
                            await SwimlaneRoleRepository().create(
                                session,
                                role_id=role_data["role_id"],
                                template_id=template_id,
                                role_name=role_data["role_name"],
                                short_name=role_data.get("short_name"),
                                order=role_data.get("order", 0),
                                description=role_data.get("description")
                            )

                if "stages" in template_data:
                    from app.persistence.repositories.swimlane_repo import SwimlaneStageRepository, SwimlaneBranchRepository
                    
                    # 获取数据库中现有的阶段ID和分支ID
                    existing_stages = await session.execute(
                        SwimlaneStageModel.__table__.select()
                        .where(SwimlaneStageModel.template_id == template_id)
                    )
                    existing_stage_ids = {row.stage_id for row in existing_stages}
                    
                    existing_branches = await session.execute(
                        SwimlaneBranchModel.__table__.select()
                        .where(SwimlaneBranchModel.template_id == template_id)
                    )
                    existing_branch_ids = {row.branch_id for row in existing_branches}
                    
                    # 计算要删除的阶段ID（数据库中有但前端没传）
                    incoming_stage_ids = {stage_data["stage_id"] for stage_data in template_data["stages"]}
                    stages_to_delete = existing_stage_ids - incoming_stage_ids
                    
                    # 只删除真正被移除的阶段（及其分支和节点）
                    if stages_to_delete:
                        await session.execute(
                            delete(SwimlaneBranchModel)
                            .where(
                                SwimlaneBranchModel.template_id == template_id,
                                SwimlaneBranchModel.stage_id.in_(stages_to_delete)
                            )
                        )
                        await session.execute(
                            delete(SwimlaneStageModel)
                            .where(SwimlaneStageModel.stage_id.in_(stages_to_delete))
                        )
                    
                    stage_default_branch_map = {}
                    for stage_data in template_data["stages"]:
                        # 检查阶段是否已存在（更新）或需要新建
                        existing_stage = await session.execute(
                            SwimlaneStageModel.__table__.select()
                            .where(
                                SwimlaneStageModel.template_id == template_id,
                                SwimlaneStageModel.stage_id == stage_data["stage_id"]
                            )
                        )
                        existing_stage_row = existing_stage.first()
                        
                        if existing_stage_row:
                            # 更新现有阶段
                            await session.execute(
                                update(SwimlaneStageModel)
                                .where(SwimlaneStageModel.stage_id == stage_data["stage_id"])
                                .values(
                                    stage_name=stage_data["stage_name"],
                                    order=stage_data.get("order", 0),
                                    description=stage_data.get("description")
                                )
                            )
                            stage = existing_stage_row
                        else:
                            # 创建新阶段
                            stage = await SwimlaneStageRepository().create(
                                session,
                                stage_id=stage_data["stage_id"],
                                template_id=template_id,
                                stage_name=stage_data["stage_name"],
                                order=stage_data.get("order", 0),
                                description=stage_data.get("description")
                            )
                        
                        stage_branches = stage_data.get("branches", [])
                        if not stage_branches:
                            default_branch_id = f"{stage.stage_id}_default"
                            # 检查默认分支是否已存在
                            existing_default = await session.execute(
                                SwimlaneBranchModel.__table__.select()
                                .where(SwimlaneBranchModel.branch_id == default_branch_id)
                            )
                            if not existing_default.first():
                                await SwimlaneBranchRepository().create(
                                    session,
                                    branch_id=default_branch_id,
                                    template_id=template_id,
                                    stage_id=stage.stage_id,
                                    branch_name={"zh-CN": "默认", "en-US": "Default"},
                                    order=0,
                                    description=None
                                )
                            stage_default_branch_map[stage.stage_id] = default_branch_id
                        else:
                            # 查询现有分支（按id排序，保留最早创建的）
                            existing_stage_branches_result = await session.execute(
                                SwimlaneBranchModel.__table__.select()
                                .where(
                                    SwimlaneBranchModel.template_id == template_id,
                                    SwimlaneBranchModel.stage_id == stage.stage_id
                                )
                                .order_by(SwimlaneBranchModel.id)
                            )
                            existing_branch_rows = existing_stage_branches_result.fetchall()

                            incoming_branch_ids = {branch_data["branch_id"] for branch_data in stage_branches}

                            # 收集要删除的分支主键ID：不在incoming中的 + 重复的（保留第一个）
                            seen_branch_ids = set()
                            ids_to_delete = []
                            for row in existing_branch_rows:
                                if row.branch_id not in incoming_branch_ids:
                                    ids_to_delete.append(row.id)
                                elif row.branch_id in seen_branch_ids:
                                    ids_to_delete.append(row.id)
                                else:
                                    seen_branch_ids.add(row.branch_id)

                            if ids_to_delete:
                                await session.execute(
                                    delete(SwimlaneBranchModel)
                                    .where(SwimlaneBranchModel.id.in_(ids_to_delete))
                                )

                            for branch_data in stage_branches:
                                # 检查分支是否已存在（按template_id和branch_id过滤）
                                existing_branch = await session.execute(
                                    SwimlaneBranchModel.__table__.select()
                                    .where(
                                        SwimlaneBranchModel.template_id == template_id,
                                        SwimlaneBranchModel.branch_id == branch_data["branch_id"]
                                    )
                                )
                                if existing_branch.first():
                                    # 更新现有分支
                                    await session.execute(
                                        update(SwimlaneBranchModel)
                                        .where(
                                            SwimlaneBranchModel.template_id == template_id,
                                            SwimlaneBranchModel.branch_id == branch_data["branch_id"]
                                        )
                                        .values(
                                            branch_name=branch_data["branch_name"],
                                            order=branch_data.get("order", 0),
                                            description=branch_data.get("description")
                                        )
                                    )
                                else:
                                    # 创建新分支
                                    await SwimlaneBranchRepository().create(
                                        session,
                                        branch_id=branch_data["branch_id"],
                                        template_id=template_id,
                                        stage_id=stage.stage_id,
                                        branch_name=branch_data["branch_name"],
                                        order=branch_data.get("order", 0),
                                        description=branch_data.get("description")
                                    )

                if "nodes" in template_data:
                    from app.persistence.repositories.swimlane_repo import SwimlaneNodeRepository
                    
                    # 获取数据库中现有的节点ID
                    existing_nodes = await session.execute(
                        SwimlaneNodeModel.__table__.select()
                        .where(SwimlaneNodeModel.template_id == template_id)
                    )
                    existing_node_ids = {row.node_id for row in existing_nodes}
                    
                    # 计算要删除的节点ID（数据库中有但前端没传）
                    incoming_node_ids = {node_data["node_id"] for node_data in template_data["nodes"]}
                    nodes_to_delete = existing_node_ids - incoming_node_ids
                    
                    # 只删除真正被移除的节点（及其任务配置等）
                    if nodes_to_delete:
                        await session.execute(
                            delete(SwimlaneNodeModel)
                            .where(SwimlaneNodeModel.node_id.in_(nodes_to_delete))
                        )
                    
                    for node_data in template_data["nodes"]:
                        raw_branch_id = node_data.get("branch_id", "")
                        node_stage_id = node_data["stage_id"]
                        if not raw_branch_id:
                            resolved_branch_id = stage_default_branch_map.get(
                                node_stage_id,
                                f"{node_stage_id}_default"
                            )
                        else:
                            resolved_branch_id = raw_branch_id
                        
                        # 检查节点是否已存在（更新）或需要新建
                        existing_node = await session.execute(
                            SwimlaneNodeModel.__table__.select()
                            .where(SwimlaneNodeModel.node_id == node_data["node_id"])
                        )
                        if existing_node.first():
                            # 更新现有节点
                            await session.execute(
                                update(SwimlaneNodeModel)
                                .where(SwimlaneNodeModel.node_id == node_data["node_id"])
                                .values(
                                    role_id=node_data["role_id"],
                                    stage_id=node_stage_id,
                                    branch_id=resolved_branch_id,
                                    order=node_data.get("order", 0),
                                    node_type=node_data.get("node_type", "task"),
                                    title=node_data.get("title", {}),
                                    description=node_data.get("description"),
                                    outputs=node_data.get("outputs", []),
                                    output_ids=node_data.get("output_ids", []),
                                    links=node_data.get("links", [])
                                )
                            )
                        else:
                            # 创建新节点
                            await SwimlaneNodeRepository().create(
                                session,
                                node_id=node_data["node_id"],
                                template_id=template_id,
                                role_id=node_data["role_id"],
                                stage_id=node_stage_id,
                                branch_id=resolved_branch_id,
                                order=node_data.get("order", 0),
                                node_type=node_data.get("node_type", "task"),
                                title=node_data.get("title", {}),
                                description=node_data.get("description"),
                                outputs=node_data.get("outputs", []),
                                output_ids=node_data.get("output_ids", []),
                                links=node_data.get("links", [])
                            )

                if "edges" in template_data:
                    from app.persistence.repositories.swimlane_repo import SwimlaneEdgeRepository
                    
                    # 获取数据库中现有的边ID
                    existing_edges = await session.execute(
                        SwimlaneEdgeModel.__table__.select()
                        .where(SwimlaneEdgeModel.template_id == template_id)
                    )
                    existing_edge_ids = {row.edge_id for row in existing_edges}
                    
                    # 计算要删除的边ID（数据库中有但前端没传）
                    incoming_edge_ids = {edge_data["edge_id"] for edge_data in template_data["edges"]}
                    edges_to_delete = existing_edge_ids - incoming_edge_ids
                    
                    # 只删除真正被移除的边
                    if edges_to_delete:
                        await session.execute(
                            delete(SwimlaneEdgeModel)
                            .where(SwimlaneEdgeModel.edge_id.in_(edges_to_delete))
                        )
                    
                    for edge_data in template_data["edges"]:
                        # 检查边是否已存在（更新）或需要新建
                        existing_edge = await session.execute(
                            SwimlaneEdgeModel.__table__.select()
                            .where(SwimlaneEdgeModel.edge_id == edge_data["edge_id"])
                        )
                        if existing_edge.first():
                            # 更新现有边
                            await session.execute(
                                update(SwimlaneEdgeModel)
                                .where(SwimlaneEdgeModel.edge_id == edge_data["edge_id"])
                                .values(
                                    from_node_id=edge_data["from_node_id"],
                                    to_node_id=edge_data["to_node_id"],
                                    edge_type=edge_data.get("edge_type", "sequence"),
                                    label=edge_data.get("label"),
                                    source_side=edge_data.get("source_side"),
                                    target_side=edge_data.get("target_side")
                                )
                            )
                        else:
                            # 创建新边
                            await SwimlaneEdgeRepository().create(
                                session,
                                edge_id=edge_data["edge_id"],
                                template_id=template_id,
                                from_node_id=edge_data["from_node_id"],
                                to_node_id=edge_data["to_node_id"],
                                edge_type=edge_data.get("edge_type", "sequence"),
                                label=edge_data.get("label"),
                                source_side=edge_data.get("source_side"),
                                target_side=edge_data.get("target_side")
                            )

                if "template_name" in template_data or "description" in template_data:
                    from app.persistence.models.swimlane_model import SwimlaneTemplateModel
                    update_data = {}
                    if "template_name" in template_data:
                        update_data["template_name"] = template_data["template_name"]
                    if "description" in template_data:
                        update_data["description"] = template_data["description"]
                    if update_data:
                        await session.execute(
                            update(SwimlaneTemplateModel)
                            .where(SwimlaneTemplateModel.template_id == template_id)
                            .values(**update_data)
                        )

                await session.commit()

            return BaseResponse(
                data={"template_id": template_id},
                message="泳道图模板草稿更新成功"
            )

    except ValueError as e:
        return BaseResponse(
            success=False,
            code="ALREADY_EXISTS",
            message=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to save template draft: {str(e)}")
        return BaseResponse(
            success=False,
            code="SAVE_FAILED",
            message=str(e)
        )
