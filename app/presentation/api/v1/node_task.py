"""
节点任务配置API路由
"""
# pylint: disable=all
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from loguru import logger

from app.presentation.schemas.common import BaseResponse
from app.presentation.schemas.node_task import (
    NodeTaskConfigCreate,
    NodeTaskConfigUpdate,
    NodeTaskConfigResponse,
    TaskInstanceUpdate,
    RuleTestRequest,
)
from app.core_business.services.node_task_service import node_task_service
from app.security.auth_rbac import get_current_user

router = APIRouter(prefix="/node-tasks", tags=["节点任务配置"])

security = HTTPBearer(auto_error=False)


async def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Optional[str]:
    """获取当前用户ID"""
    if credentials:
        try:
            user = await get_current_user(credentials)
            return user.get("user_id") if user else None
        except:
            pass
    return None


# ============================================================
# 节点任务配置 CRUD
# ============================================================

@router.post("/configs")
async def create_task_config(
    config: NodeTaskConfigCreate,
    user_id: Optional[str] = Depends(get_current_user_id)
):
    """创建节点任务配置"""
    try:
        result = await node_task_service.create_task_config(
            project_id=config.project_id,
            template_id=config.template_id,
            node_id=config.node_id,
            config_data=config.model_dump(),
            created_by=user_id
        )
        return BaseResponse(
            success=True,
            message="节点任务配置创建成功",
            data={"config_id": result.config_id}
        )
    except Exception as e:
        logger.error(f"Failed to create node task config: {str(e)}")
        return BaseResponse(success=False, code="ERROR", message=str(e))


@router.get("/configs/{config_id}")
async def get_task_config(config_id: str):
    """获取单个节点任务配置"""
    try:
        config = await node_task_service.get_task_config(config_id)
        if not config:
            return BaseResponse(success=False, code="NOT_FOUND", message="配置不存在")
        return BaseResponse(data={
            "config_id": config.config_id,
            "project_id": config.project_id,
            "template_id": config.template_id,
            "node_id": config.node_id,
            "task_name": config.task_name,
            "task_owner_role": config.task_owner_role,
            "importance": config.importance.value if config.importance else "medium",
            "is_required": config.is_required,
            "completion_system": config.completion_system.value if config.completion_system else None,
            "completion_status_requirement": config.completion_status_requirement,
            "email_use_default": config.email_use_default,
            "email_config_id": config.email_config_id,
            "email_filter_keywords": config.email_filter_keywords,
            "email_folder": config.email_folder,
            "check_location": config.check_location,
            "check_content": config.check_content,
            "task_order": config.task_order,
            "is_active": config.is_active,
            "created_at": config.created_at.isoformat() if config.created_at else None,
            "updated_at": config.updated_at.isoformat() if config.updated_at else None
        })
    except Exception as e:
        logger.error(f"Failed to get node task config: {str(e)}")
        return BaseResponse(success=False, code="ERROR", message=str(e))


@router.put("/configs/{config_id}")
async def update_task_config(
    config_id: str,
    config_update: NodeTaskConfigUpdate,
    user_id: Optional[str] = Depends(get_current_user_id)
):
    """更新节点任务配置"""
    try:
        result = await node_task_service.update_task_config(
            config_id=config_id,
            update_data=config_update.model_dump(),
            updated_by=user_id
        )
        if not result:
            return BaseResponse(success=False, code="NOT_FOUND", message="配置不存在")
        return BaseResponse(success=True, message="更新成功", data={"config_id": config_id})
    except Exception as e:
        logger.error(f"Failed to update node task config: {str(e)}")
        return BaseResponse(success=False, code="ERROR", message=str(e))


@router.delete("/configs/{config_id}")
async def delete_task_config(config_id: str):
    """删除节点任务配置"""
    try:
        success = await node_task_service.delete_task_config(config_id)
        if not success:
            return BaseResponse(success=False, code="NOT_FOUND", message="配置不存在")
        return BaseResponse(success=True, message="删除成功")
    except Exception as e:
        logger.error(f"Failed to delete node task config: {str(e)}")
        return BaseResponse(success=False, code="ERROR", message=str(e))


@router.get("/by-node/{project_id}/{node_id}")
async def get_configs_by_node(project_id: str, node_id: str):
    """获取指定节点的所有任务配置"""
    try:
        configs = await node_task_service.get_configs_by_node(project_id, node_id)
        data = []
        for c in configs:
            data.append({
                "config_id": c.config_id,
                "node_id": c.node_id,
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
                "task_order": c.task_order,
                "is_active": c.is_active
            })
        return BaseResponse(data=data)
    except Exception as e:
        logger.error(f"Failed to get configs by node: {str(e)}")
        return BaseResponse(success=False, code="ERROR", message=str(e))


@router.get("/by-template/{template_id}")
async def get_configs_by_template(template_id: str):
    """获取模板的所有任务配置（带节点信息）"""
    try:
        configs = await node_task_service.get_configs_with_node_info(template_id)
        return BaseResponse(data=configs)
    except Exception as e:
        logger.error(f"Failed to get configs by template: {str(e)}")
        return BaseResponse(success=False, code="ERROR", message=str(e))


@router.get("/by-project/{project_id}")
async def get_configs_by_project(project_id: str):
    """获取项目的所有任务配置"""
    try:
        configs = await node_task_service.get_configs_by_project(project_id)
        data = []
        for c in configs:
            data.append({
                "config_id": c.config_id,
                "project_id": c.project_id,
                "template_id": c.template_id,
                "node_id": c.node_id,
                "task_name": c.task_name,
                "completion_system": c.completion_system.value if c.completion_system else None,
                "is_active": c.is_active,
                "is_required": c.is_required
            })
        return BaseResponse(data=data)
    except Exception as e:
        logger.error(f"Failed to get configs by project: {str(e)}")
        return BaseResponse(success=False, code="ERROR", message=str(e))


# ============================================================
# 规则测试匹配
# ============================================================

@router.post("/test-match")
async def test_match_emails(req: RuleTestRequest):
    """测试任务配置的邮件匹配规则，预览能匹配到哪些邮件"""
    try:
        result = await node_task_service.test_match_emails(
            config_id=req.config_id,
            iteration_id=req.iteration_id,
            limit=req.limit
        )
        return BaseResponse(data=result)
    except Exception as e:
        import traceback
        logger.error(f"Failed to test match emails: {str(e)}\n{traceback.format_exc()}")
        return BaseResponse(success=False, code="ERROR", message=str(e))


@router.post("/auto-match/{project_id}")
async def auto_match_and_update(
    project_id: str,
    iteration_id: Optional[str] = Query(None, description="限定迭代ID（可选）")
):
    """手动触发自动匹配邮件并更新任务状态"""
    try:
        result = await node_task_service.auto_match_and_update(
            project_id=project_id,
            iteration_id=iteration_id
        )
        return BaseResponse(
            success=True,
            message=f"自动匹配完成：匹配配置 {result['matched_configs']} 个，更新实例 {result['updated_instances']} 个",
            data=result
        )
    except Exception as e:
        import traceback
        logger.error(f"Failed to auto match: {str(e)}\n{traceback.format_exc()}")
        return BaseResponse(success=False, code="ERROR", message=str(e))


# ============================================================
# 任务实例管理
# ============================================================

@router.get("/instances/by-iteration/{iteration_id}")
async def get_instances_by_iteration(
    iteration_id: str,
    template_id: Optional[str] = Query(None, description="模板ID（可选过滤）")
):
    """获取迭代的任务实例"""
    try:
        instances = await node_task_service.get_task_instances_by_iteration(
            iteration_id, template_id
        )
        data = []
        for inst in instances:
            data.append({
                "instance_id": inst.instance_id,
                "project_id": inst.project_id,
                "template_id": inst.template_id,
                "node_id": inst.node_id,
                "config_id": inst.config_id,
                "iteration_id": inst.iteration_id,
                "task_name": inst.task_name,
                "task_owner": inst.task_owner,
                "system_source": inst.system_source,
                "status": inst.status.value if inst.status else "pending",
                "planned_start_date": inst.planned_start_date.isoformat() if inst.planned_start_date else None,
                "planned_end_date": inst.planned_end_date.isoformat() if inst.planned_end_date else None,
                "actual_start_date": inst.actual_start_date.isoformat() if inst.actual_start_date else None,
                "actual_end_date": inst.actual_end_date.isoformat() if inst.actual_end_date else None,
                "collected_at": inst.collected_at.isoformat() if inst.collected_at else None,
                "collector_type": inst.collector_type
            })
        return BaseResponse(data=data)
    except Exception as e:
        logger.error(f"Failed to get instances by iteration: {str(e)}")
        return BaseResponse(success=False, code="ERROR", message=str(e))


@router.put("/instances/{instance_id}/status")
async def update_instance_status(
    instance_id: str,
    update: TaskInstanceUpdate,
    user_id: Optional[str] = Depends(get_current_user_id)
):
    """手动更新任务实例状态"""
    try:
        if not update.status:
            return BaseResponse(success=False, code="VALIDATION_ERROR", message="status 不能为空")

        result = await node_task_service.update_task_instance_status(
            instance_id=instance_id,
            status=update.status,
            updated_by=user_id
        )
        if not result:
            return BaseResponse(success=False, code="NOT_FOUND", message="任务实例不存在")
        return BaseResponse(success=True, message="状态更新成功", data={"instance_id": instance_id, "status": update.status})
    except ValueError as e:
        return BaseResponse(success=False, code="VALIDATION_ERROR", message=str(e))
    except Exception as e:
        logger.error(f"Failed to update instance status: {str(e)}")
        return BaseResponse(success=False, code="ERROR", message=str(e))


# ============================================================
# 节点进度
# ============================================================

@router.get("/progress/{iteration_id}/{template_id}")
async def get_node_progress(iteration_id: str, template_id: str):
    """获取模板在指定迭代中各节点的进度"""
    try:
        progress = await node_task_service.get_node_progress(iteration_id, template_id)
        return BaseResponse(data=progress)
    except Exception as e:
        logger.error(f"Failed to get node progress: {str(e)}")
        return BaseResponse(success=False, code="ERROR", message=str(e))
