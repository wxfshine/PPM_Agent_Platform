"""
看板相关API路由
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from loguru import logger

from app.presentation.schemas.common import BaseResponse, PaginatedResponse
from app.core_business.services.node_instance_service import node_instance_service
from app.persistence.models.extension_model import NodeInstanceStatus
from app.security.auth_rbac import get_current_user, require_permission

router = APIRouter(prefix="/board", tags=["看板"])


class InstanceResponse(BaseModel):
    """节点实例响应"""
    instance_id: str
    template_node_id: str
    status: str
    assignee: Optional[str] = None
    completed_count: int = 0
    total_count: int = 0
    progress: float = 0
    actual_start_time: Optional[str] = None
    actual_end_time: Optional[str] = None

    class Config:
        from_attributes = True


class BoardSummary(BaseModel):
    """看板汇总"""
    total: int = 0
    planned: int = 0
    active: int = 0
    completed: int = 0
    blocked: int = 0
    error: int = 0


class BoardColumn(BaseModel):
    """看板列"""
    status: str
    label: str
    color: str
    instances: List[InstanceResponse]


class BoardResponse(BaseModel):
    """看板响应"""
    iteration_id: str
    iteration_name: str
    status: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    columns: List[BoardColumn]
    summary: BoardSummary


@router.get("/iteration/{iteration_id}", response_model=BaseResponse)
async def get_iteration_board(
    iteration_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取迭代看板"""
    try:
        board_data = await node_instance_service.get_iteration_board(iteration_id)
        
        # 构建看板列
        columns = []
        status_config = {
            "planned": ("计划中", "#9e9e9e"),      # 灰色
            "active": ("进行中", "#2196f3"),       # 蓝色
            "completed": ("已完成", "#4caf50"),    # 绿色
            "blocked": ("已阻塞", "#f44336"),       # 红色
            "error": ("异常", "#ff9800")            # 橙色
        }
        
        for status_key, (label, color) in status_config.items():
            instances = board_data["columns"].get(status_key, [])
            columns.append(BoardColumn(
                status=status_key,
                label=label,
                color=color,
                instances=[
                    InstanceResponse(
                        instance_id=inst["instance_id"],
                        template_node_id=inst["template_node_id"],
                        status=status_key,
                        assignee=inst["assignee"],
                        completed_count=inst["completed_count"],
                        total_count=inst["total_count"],
                        progress=inst["progress"],
                        actual_start_time=inst["actual_start_time"],
                        actual_end_time=inst["actual_end_time"]
                    )
                    for inst in instances
                ]
            ))
        
        iteration = board_data["iteration"]
        summary_data = board_data["summary"]
        
        return BaseResponse(
            data=BoardResponse(
                iteration_id=iteration.iteration_id,
                iteration_name=iteration.iteration_name,
                status=iteration.status.value,
                start_date=iteration.start_date.isoformat() if iteration.start_date else None,
                end_date=iteration.end_date.isoformat() if iteration.end_date else None,
                columns=columns,
                summary=BoardSummary(
                    total=summary_data["total"],
                    planned=summary_data["planned"],
                    active=summary_data["active"],
                    completed=summary_data["completed"],
                    blocked=summary_data["blocked"],
                    error=summary_data["error"]
                )
            )
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="NOT_FOUND",
            message=str(e)
        )


@router.get("/instances", response_model=PaginatedResponse)
async def list_instances(
    iteration_id: str = Query(..., description="迭代ID"),
    status: Optional[str] = Query(None, description="状态筛选"),
    assignee: Optional[str] = Query(None, description="负责人筛选"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取节点实例列表"""
    node_status = NodeInstanceStatus(status) if status else None
    
    instances = await node_instance_service.get_iteration_instances(
        iteration_id=iteration_id,
        status=node_status,
        skip=skip,
        limit=limit
    )
    
    # 如果有负责人筛选，在内存中过滤
    if assignee:
        instances = [i for i in instances if i.assignee == assignee]
    
    return PaginatedResponse(
        data=[
            InstanceResponse(
                instance_id=i.instance_id,
                template_node_id=i.template_node_id,
                status=i.status.value,
                assignee=i.assignee,
                completed_count=i.completed_count,
                total_count=i.total_count,
                progress=round((i.completed_count / i.total_count) * 100, 2) if i.total_count > 0 else 0,
                actual_start_time=i.actual_start_time.isoformat() if i.actual_start_time else None,
                actual_end_time=i.actual_end_time.isoformat() if i.actual_end_time else None
            )
            for i in instances
        ],
        total=len(instances),
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/instances/{instance_id}", response_model=BaseResponse)
async def get_instance(
    instance_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取节点实例详情"""
    instance = await node_instance_service.get_instance(instance_id)
    
    if not instance:
        return BaseResponse(
            success=False,
            code="NOT_FOUND",
            message=f"Instance {instance_id} not found"
        )
    
    return BaseResponse(
        data={
            "instance": InstanceResponse(
                instance_id=instance.instance_id,
                template_node_id=instance.template_node_id,
                status=instance.status.value,
                assignee=instance.assignee,
                completed_count=instance.completed_count,
                total_count=instance.total_count,
                progress=round((instance.completed_count / instance.total_count) * 100, 2) if instance.total_count > 0 else 0,
                actual_start_time=instance.actual_start_time.isoformat() if instance.actual_start_time else None,
                actual_end_time=instance.actual_end_time.isoformat() if instance.actual_end_time else None
            )
        }
    )


@router.get("/instances/{instance_id}/detail", response_model=BaseResponse)
async def get_instance_with_tasks(
    instance_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取节点实例详情及任务"""
    detail = await node_instance_service.get_instance_with_tasks(instance_id)
    
    if not detail:
        return BaseResponse(
            success=False,
            code="NOT_FOUND",
            message=f"Instance {instance_id} not found"
        )
    
    instance = detail["instance"]
    tasks = detail["tasks"]
    progress = detail["progress"]
    
    return BaseResponse(
        data={
            "instance": InstanceResponse(
                instance_id=instance.instance_id,
                template_node_id=instance.template_node_id,
                status=instance.status.value,
                assignee=instance.assignee,
                completed_count=instance.completed_count,
                total_count=instance.total_count,
                progress=round((instance.completed_count / instance.total_count) * 100, 2) if instance.total_count > 0 else 0,
                actual_start_time=instance.actual_start_time.isoformat() if instance.actual_start_time else None,
                actual_end_time=instance.actual_end_time.isoformat() if instance.actual_end_time else None
            ),
            "tasks": [
                {
                    "task_id": t.task_id,
                    "task_name": t.task_name,
                    "status": t.status.value,
                    "assignee": t.assignee,
                    "start_time": t.start_time.isoformat() if t.start_time else None,
                    "end_time": t.end_time.isoformat() if t.end_time else None
                }
                for t in tasks
            ],
            "progress": progress
        }
    )


@router.post("/instances/{instance_id}/start", response_model=BaseResponse)
async def start_instance(
    instance_id: str,
    assignee: Optional[str] = Query(None, description="负责人"),
    current_user: dict = Depends(require_permission("node:update"))
):
    """开始节点实例"""
    try:
        # 如果没有指定负责人，使用当前用户
        if not assignee:
            assignee = current_user.get("user_id")
        
        instance = await node_instance_service.start_instance(instance_id, assignee)
        
        return BaseResponse(
            data=InstanceResponse(
                instance_id=instance.instance_id,
                template_node_id=instance.template_node_id,
                status=instance.status.value,
                assignee=instance.assignee,
                actual_start_time=instance.actual_start_time.isoformat() if instance.actual_start_time else None
            ),
            message="Instance started successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="START_FAILED",
            message=str(e)
        )


@router.post("/instances/{instance_id}/complete", response_model=BaseResponse)
async def complete_instance(
    instance_id: str,
    current_user: dict = Depends(require_permission("node:update"))
):
    """完成节点实例"""
    try:
        instance = await node_instance_service.complete_instance(instance_id)
        
        return BaseResponse(
            data=InstanceResponse(
                instance_id=instance.instance_id,
                status=instance.status.value,
                actual_end_time=instance.actual_end_time.isoformat() if instance.actual_end_time else None
            ),
            message="Instance completed successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="COMPLETE_FAILED",
            message=str(e)
        )


@router.post("/instances/{instance_id}/block", response_model=BaseResponse)
async def block_instance(
    instance_id: str,
    reason: Optional[str] = Query(None, description="阻塞原因"),
    current_user: dict = Depends(require_permission("node:update"))
):
    """阻塞节点实例"""
    try:
        instance = await node_instance_service.block_instance(instance_id, reason)
        
        return BaseResponse(
            data=InstanceResponse(
                instance_id=instance.instance_id,
                status=instance.status.value
            ),
            message="Instance blocked"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="BLOCK_FAILED",
            message=str(e)
        )


@router.post("/instances/{instance_id}/unblock", response_model=BaseResponse)
async def unblock_instance(
    instance_id: str,
    current_user: dict = Depends(require_permission("node:update"))
):
    """解除阻塞节点实例"""
    try:
        instance = await node_instance_service.unblock_instance(instance_id)
        
        return BaseResponse(
            data=InstanceResponse(
                instance_id=instance.instance_id,
                status=instance.status.value
            ),
            message="Instance unblocked"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="UNBLOCK_FAILED",
            message=str(e)
        )


@router.post("/instances/{instance_id}/assign", response_model=BaseResponse)
async def assign_instance(
    instance_id: str,
    assignee: str = Query(..., description="负责人"),
    current_user: dict = Depends(require_permission("node:update"))
):
    """分配节点实例"""
    try:
        instance = await node_instance_service.assign_instance(instance_id, assignee)
        
        return BaseResponse(
            data=InstanceResponse(
                instance_id=instance.instance_id,
                status=instance.status.value,
                assignee=instance.assignee
            ),
            message="Instance assigned successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="ASSIGN_FAILED",
            message=str(e)
        )


@router.patch("/instances/{instance_id}/progress", response_model=BaseResponse)
async def update_instance_progress(
    instance_id: str,
    completed_count: int = Query(..., ge=0, description="完成数量"),
    total_count: Optional[int] = Query(None, ge=0, description="总数量"),
    current_user: dict = Depends(require_permission("node:update"))
):
    """更新节点实例进度"""
    try:
        instance = await node_instance_service.update_instance_progress(
            instance_id,
            completed_count,
            total_count
        )
        
        return BaseResponse(
            data=InstanceResponse(
                instance_id=instance.instance_id,
                status=instance.status.value,
                completed_count=instance.completed_count,
                total_count=instance.total_count,
                progress=round((instance.completed_count / instance.total_count) * 100, 2) if instance.total_count > 0 else 0
            ),
            message="Progress updated successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="UPDATE_FAILED",
            message=str(e)
        )
