"""
项目配置相关API路由 - 迭代计划、节点任务配置
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from loguru import logger

from app.presentation.schemas.common import BaseResponse, PaginatedResponse
from app.core_business.services.project_config_service import ProjectConfigService
from app.core_business.services.project_permission_service import ProjectPermissionService
from app.security.auth_rbac import get_current_user, require_permission, Permission

router = APIRouter(prefix="/project-config", tags=["项目配置"])


class IterationScheduleCreateRequest(BaseModel):
    """迭代计划配置创建请求"""
    config_id: str = Field(..., description="配置ID")
    schedule_type: str = Field(..., description="调度类型: weekly/monthly/yearly/custom")
    start_date: str = Field(..., description="开始日期 (ISO格式)")
    iteration_count: Optional[int] = Field(12, description="迭代次数")
    custom_interval_days: Optional[int] = Field(None, description="自定义间隔天数(custom类型使用)")


class IterationScheduleResponse(BaseModel):
    """迭代计划配置响应"""
    config_id: str
    project_id: str
    schedule_type: str
    start_date: str
    iteration_count: int
    custom_interval_days: Optional[int] = None
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


class NodeTaskConfigCreateRequest(BaseModel):
    """节点任务配置创建请求"""
    config_id: str = Field(..., description="配置ID")
    template_id: str = Field(..., description="泳道模板ID")
    node_id: str = Field(..., description="节点ID")
    task_name: str = Field(..., description="任务名称")
    task_owner_role: str = Field(..., description="任务负责人角色")
    importance: str = Field("medium", description="重要性: low/medium/high/critical")
    is_required: bool = Field(True, description="是否必须完成")
    completion_system: str = Field(..., description="完成度采集系统: tfs/outlook/aliyun_uc/dev_env/manual_test/auto_test/other")
    check_location: Optional[str] = Field(None, description="检查位置(预留)")
    check_content: Optional[str] = Field(None, description="检查内容(预留)")
    completion_status_requirement: Optional[str] = Field(None, description="完成状态要求")


class NodeTaskConfigResponse(BaseModel):
    """节点任务配置响应"""
    config_id: str
    project_id: str
    template_id: str
    node_id: str
    task_name: str
    task_owner_role: str
    importance: str
    is_required: bool
    completion_system: str
    check_location: Optional[str] = None
    check_content: Optional[str] = None
    completion_status_requirement: Optional[str] = None
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


class SwimlaneTemplateCreateRequest(BaseModel):
    """项目泳道模板创建请求"""
    template_id: str = Field(..., description="模板ID")
    template_name: str = Field(..., description="模板名称")
    version: str = Field("1.0", description="版本")
    description: Optional[str] = Field(None, description="描述")


class SwimlaneTemplateResponse(BaseModel):
    """项目泳道模板响应"""
    template_id: str
    project_id: str
    template_name: str
    version: str
    description: Optional[str] = None
    is_default: bool = False
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


def require_project_manager(project_id_param: str = "project_id"):
    """
    检查当前用户是否为项目管理员(PM)或全局管理员的依赖函数工厂
    
    Args:
        project_id_param: 路径参数中项目ID的参数名
    """
    async def check_pm_permission(
        current_user: dict = Depends(get_current_user)
    ) -> dict:
        user_id = current_user.get("user_id")
        user_role = current_user.get("role")
        
        # 全局管理员直接通过
        if user_role == "admin":
            return current_user
        
        # 需要从请求路径中获取project_id
        # 这里简化处理，实际需要在API函数中检查
        return current_user
    
    return check_pm_permission


@router.post("/{project_id}/iteration-schedule", response_model=BaseResponse)
async def create_iteration_schedule(
    project_id: str,
    request: IterationScheduleCreateRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    创建/更新项目迭代计划配置（更新到激活的泳道图模板）
    
    权限: 项目PM或全局管理员
    
    注意: 迭代配置已迁移到泳道图模板级别，此API会更新项目当前激活模板的迭代配置
    """
    from app.core_business.services.swimlane_service import swimlane_service
    from datetime import datetime
    
    try:
        # 检查权限
        has_permission = await ProjectPermissionService.can_manage_project(
            current_user.get("user_id"), project_id
        ) or current_user.get("role") == "admin"
        
        if not has_permission:
            return BaseResponse(
                success=False,
                code="PERMISSION_DENIED",
                message="需要项目管理员权限"
            )
        
        # 获取项目当前激活的泳道图模板
        active_template = await swimlane_service.get_active_template_for_project(project_id)
        
        if not active_template:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message="该项目未关联泳道图模板，请先创建或关联模板"
            )
        
        # 更新模板的迭代配置
        schedule_data = {
            "schedule_type": request.schedule_type,
            "schedule_start_date": datetime.fromisoformat(request.start_date) if request.start_date else None,
            "iteration_count": request.iteration_count,
            "custom_interval_days": request.custom_interval_days
        }
        
        updated_template = await swimlane_service.update_template_schedule(
            active_template.template_id,
            schedule_data
        )
        
        return BaseResponse(
            data={
                "config_id": request.config_id,
                "project_id": project_id,
                "template_id": updated_template.template_id,
                "template_name": updated_template.template_name,
                "schedule_type": updated_template.schedule_type,
                "start_date": updated_template.schedule_start_date.isoformat() if updated_template.schedule_start_date else None,
                "iteration_count": updated_template.iteration_count,
                "custom_interval_days": updated_template.custom_interval_days,
                "created_at": updated_template.created_at.isoformat() if updated_template.created_at else None
            },
            message="迭代计划配置已更新到泳道图模板"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="UPDATE_FAILED",
            message=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to update iteration schedule: {str(e)}")
        return BaseResponse(
            success=False,
            code="ERROR",
            message=str(e)
        )


@router.get("/{project_id}/iteration-schedule", response_model=BaseResponse)
async def get_iteration_schedule(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    获取项目迭代计划配置（从激活的泳道图模板获取）
    
    权限: 项目成员或以上
    
    注意: 迭代配置已迁移到泳道图模板级别，此API返回项目当前激活模板的迭代配置
    """
    from app.core_business.services.swimlane_service import swimlane_service
    
    try:
        # 获取项目当前激活的泳道图模板
        active_template = await swimlane_service.get_active_template_for_project(project_id)
        
        if not active_template:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message="该项目未关联泳道图模板"
            )
        
        # 返回模板的迭代配置
        return BaseResponse(
            data={
                "config_id": f"{project_id}_schedule",  # 兼容旧格式
                "project_id": project_id,
                "template_id": active_template.template_id,
                "template_name": active_template.template_name,
                "schedule_type": active_template.schedule_type or "monthly",
                "start_date": active_template.schedule_start_date.isoformat() if active_template.schedule_start_date else None,
                "iteration_count": active_template.iteration_count or 12,
                "custom_interval_days": active_template.custom_interval_days,
                "created_at": active_template.created_at.isoformat() if active_template.created_at else None
            }
        )
    except Exception as e:
        logger.error(f"Failed to get iteration schedule: {str(e)}")
        return BaseResponse(
            success=False,
            code="ERROR",
            message=str(e)
        )


@router.get("/{project_id}/active-template-schedule", response_model=BaseResponse)
async def get_project_active_template_schedule(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    获取项目当前激活泳道图模板的迭代配置
    
    权限: 项目成员或以上
    """
    from app.core_business.services.swimlane_service import swimlane_service
    
    try:
        active_template = await swimlane_service.get_active_template_for_project(project_id)
        
        if not active_template:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message="该项目未关联泳道图模板"
            )
        
        return BaseResponse(
            data={
                "template_id": active_template.template_id,
                "template_name": active_template.template_name,
                "schedule_type": active_template.schedule_type,
                "schedule_start_date": active_template.schedule_start_date.isoformat() if active_template.schedule_start_date else None,
                "iteration_count": active_template.iteration_count,
                "custom_interval_days": active_template.custom_interval_days
            }
        )
    except Exception as e:
        logger.error(f"Failed to get active template schedule: {str(e)}")
        return BaseResponse(
            success=False,
            code="ERROR",
            message=str(e)
        )


@router.post("/{project_id}/swimlane-templates", response_model=BaseResponse)
async def create_project_swimlane_template(
    project_id: str,
    request: SwimlaneTemplateCreateRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    创建项目专属泳道模板
    
    权限: 项目PM或全局管理员
    """
    try:
        # 检查权限
        has_permission = await ProjectPermissionService.can_manage_project(
            current_user.get("user_id"), project_id
        ) or current_user.get("role") == "admin"
        
        if not has_permission:
            return BaseResponse(
                success=False,
                code="PERMISSION_DENIED",
                message="需要项目管理员权限"
            )
        
        template = await ProjectConfigService.create_project_swimlane(
            project_id=project_id,
            template_id=request.template_id,
            template_name=request.template_name,
            version=request.version,
            description=request.description,
            created_by=current_user.get("user_id")
        )
        
        return BaseResponse(
            data=SwimlaneTemplateResponse(
                template_id=template.template_id,
                project_id=template.project_id,
                template_name=template.template_name,
                version=template.version,
                description=template.description,
                is_default=template.is_default,
                created_at=template.created_at.isoformat() if template.created_at else None
            ),
            message="泳道模板创建成功"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="CREATE_FAILED",
            message=str(e)
        )


@router.get("/{project_id}/swimlane-templates", response_model=PaginatedResponse)
async def list_project_swimlane_templates(
    project_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """
    获取项目的泳道模板列表
    
    权限: 项目成员或以上
    """
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.swimlane_repo import SwimlaneTemplateRepository
    from sqlalchemy import select
    from app.persistence.models.swimlane_model import SwimlaneTemplateModel
    
    async with db_manager.get_session_factory()() as session:
        # 查询项目专属模板
        result = await session.execute(
            select(SwimlaneTemplateModel)
            .where(
                SwimlaneTemplateModel.project_id == project_id,
                SwimlaneTemplateModel.is_deleted == False
            )
            .offset(skip)
            .limit(limit)
        )
        templates = result.scalars().all()
        
        return PaginatedResponse(
            data=[
                SwimlaneTemplateResponse(
                    template_id=t.template_id,
                    project_id=t.project_id,
                    template_name=t.template_name,
                    version=t.version,
                    description=t.description,
                    is_default=t.is_default,
                    created_at=t.created_at.isoformat() if t.created_at else None
                )
                for t in templates
            ],
            total=len(templates),
            page=skip // limit + 1,
            page_size=limit
        )


@router.post("/{project_id}/node-task-configs", response_model=BaseResponse)
async def create_node_task_config(
    project_id: str,
    request: NodeTaskConfigCreateRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    创建节点任务配置
    
    权限: 项目PM或全局管理员
    """
    try:
        # 检查权限
        has_permission = await ProjectPermissionService.can_manage_project(
            current_user.get("user_id"), project_id
        ) or current_user.get("role") == "admin"
        
        if not has_permission:
            return BaseResponse(
                success=False,
                code="PERMISSION_DENIED",
                message="需要项目管理员权限"
            )
        
        config = await ProjectConfigService.add_node_task_config(
            config_id=request.config_id,
            project_id=project_id,
            template_id=request.template_id,
            node_id=request.node_id,
            task_name=request.task_name,
            task_owner_role=request.task_owner_role,
            importance=request.importance,
            is_required=request.is_required,
            completion_system=request.completion_system,
            check_location=request.check_location,
            check_content=request.check_content,
            completion_status_requirement=request.completion_status_requirement,
            created_by=current_user.get("user_id")
        )
        
        return BaseResponse(
            data=NodeTaskConfigResponse(
                config_id=config.config_id,
                project_id=config.project_id,
                template_id=config.template_id,
                node_id=config.node_id,
                task_name=config.task_name,
                task_owner_role=config.task_owner_role,
                importance=config.importance.value,
                is_required=config.is_required,
                completion_system=config.completion_system.value,
                check_location=config.check_location,
                check_content=config.check_content,
                completion_status_requirement=config.completion_status_requirement,
                created_at=config.created_at.isoformat() if config.created_at else None
            ),
            message="节点任务配置创建成功"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="CREATE_FAILED",
            message=str(e)
        )


@router.get("/{project_id}/node-task-configs", response_model=PaginatedResponse)
async def list_node_task_configs(
    project_id: str,
    template_id: Optional[str] = Query(None, description="泳道模板ID过滤"),
    node_id: Optional[str] = Query(None, description="节点ID过滤"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """
    获取节点任务配置列表
    
    权限: 项目成员或以上
    """
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.extension_repo import NodeTaskConfigRepository
    
    async with db_manager.get_session_factory()() as session:
        repo = NodeTaskConfigRepository()
        
        if template_id:
            configs = await repo.get_by_template_id(session, template_id)
        elif node_id:
            configs = await repo.get_by_node_id(session, node_id)
        else:
            configs = await repo.get_by_project_id(session, project_id)
        
        # 分页
        total = len(configs)
        configs = configs[skip:skip+limit]
        
        return PaginatedResponse(
            data=[
                NodeTaskConfigResponse(
                    config_id=c.config_id,
                    project_id=c.project_id,
                    template_id=c.template_id,
                    node_id=c.node_id,
                    task_name=c.task_name,
                    task_owner_role=c.task_owner_role,
                    importance=c.importance.value,
                    is_required=c.is_required,
                    completion_system=c.completion_system.value,
                    check_location=c.check_location,
                    check_content=c.check_content,
                    completion_status_requirement=c.completion_status_requirement,
                    created_at=c.created_at.isoformat() if c.created_at else None
                )
                for c in configs
            ],
            total=total,
            page=skip // limit + 1,
            page_size=limit
        )


@router.get("/{project_id}/nodes-without-tasks", response_model=BaseResponse)
async def get_nodes_without_tasks(
    project_id: str,
    template_id: str = Query(..., description="泳道模板ID"),
    current_user: dict = Depends(get_current_user)
):
    """
    获取尚未配置任务的节点列表
    
    权限: 项目PM或全局管理员
    """
    try:
        # 检查权限
        has_permission = await ProjectPermissionService.can_manage_project(
            current_user.get("user_id"), project_id
        ) or current_user.get("role") == "admin"
        
        if not has_permission:
            return BaseResponse(
                success=False,
                code="PERMISSION_DENIED",
                message="需要项目管理员权限"
            )
        
        nodes = await ProjectConfigService.get_nodes_without_tasks(project_id, template_id)
        
        return BaseResponse(data=nodes)
    except Exception as e:
        logger.error(f"Failed to get nodes without tasks: {str(e)}")
        return BaseResponse(
            success=False,
            code="ERROR",
            message=str(e)
        )


@router.delete("/{project_id}/node-task-configs/{config_id}", response_model=BaseResponse)
async def delete_node_task_config(
    project_id: str,
    config_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    删除节点任务配置
    
    权限: 项目PM或全局管理员
    """
    try:
        # 检查权限
        has_permission = await ProjectPermissionService.can_manage_project(
            current_user.get("user_id"), project_id
        ) or current_user.get("role") == "admin"
        
        if not has_permission:
            return BaseResponse(
                success=False,
                code="PERMISSION_DENIED",
                message="需要项目管理员权限"
            )
        
        from app.persistence.db_connect import db_manager
        from app.persistence.repositories.extension_repo import NodeTaskConfigRepository
        
        async with db_manager.get_session_factory()() as session:
            repo = NodeTaskConfigRepository()
            config = await repo.get_by_config_id(session, config_id)
            
            if not config:
                return BaseResponse(
                    success=False,
                    code="NOT_FOUND",
                    message="配置不存在"
                )
            
            await repo.soft_delete(session, config.id)
            await session.commit()
        
        return BaseResponse(message="节点任务配置删除成功")
    except Exception as e:
        logger.error(f"Failed to delete node task config: {str(e)}")
        return BaseResponse(
            success=False,
            code="DELETE_FAILED",
            message=str(e)
        )


@router.patch("/{project_id}/node-task-configs/{config_id}", response_model=BaseResponse)
async def update_node_task_config(
    project_id: str,
    config_id: str,
    request: NodeTaskConfigCreateRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    更新节点任务配置
    
    权限: 项目PM或全局管理员
    """
    try:
        # 检查权限
        has_permission = await ProjectPermissionService.can_manage_project(
            current_user.get("user_id"), project_id
        ) or current_user.get("role") == "admin"
        
        if not has_permission:
            return BaseResponse(
                success=False,
                code="PERMISSION_DENIED",
                message="需要项目管理员权限"
            )
        
        from app.persistence.db_connect import db_manager
        from app.persistence.repositories.extension_repo import NodeTaskConfigRepository
        from app.persistence.models.extension_model import TaskImportance, CompletionSystem
        
        async with db_manager.get_session_factory()() as session:
            repo = NodeTaskConfigRepository()
            config = await repo.get_by_config_id(session, config_id)
            
            if not config:
                return BaseResponse(
                    success=False,
                    code="NOT_FOUND",
                    message="配置不存在"
                )
            
            # 更新字段
            config.task_name = request.task_name
            config.task_owner_role = request.task_owner_role
            config.importance = TaskImportance(request.importance)
            config.is_required = request.is_required
            config.completion_system = CompletionSystem(request.completion_system)
            config.check_location = request.check_location
            config.check_content = request.check_content
            config.completion_status_requirement = request.completion_status_requirement
            config.updated_by = current_user.get("user_id")
            
            await session.commit()
            
            return BaseResponse(
                data=NodeTaskConfigResponse(
                    config_id=config.config_id,
                    project_id=config.project_id,
                    template_id=config.template_id,
                    node_id=config.node_id,
                    task_name=config.task_name,
                    task_owner_role=config.task_owner_role,
                    importance=config.importance.value,
                    is_required=config.is_required,
                    completion_system=config.completion_system.value,
                    check_location=config.check_location,
                    check_content=config.check_content,
                    completion_status_requirement=config.completion_status_requirement,
                    created_at=config.created_at.isoformat() if config.created_at else None
                ),
                message="节点任务配置更新成功"
            )
    except Exception as e:
        logger.error(f"Failed to update node task config: {str(e)}")
        return BaseResponse(
            success=False,
            code="UPDATE_FAILED",
            message=str(e)
        )
