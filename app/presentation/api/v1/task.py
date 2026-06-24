"""
任务相关API路由
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from loguru import logger

from app.presentation.schemas.common import BaseResponse, PaginatedResponse
from app.core_business.services.node_instance_service import node_instance_service
from app.persistence.models.extension_model import ExtensionTaskStatus, NodeInstanceStatus
from app.security.auth_rbac import get_current_user, require_permission, Permission

router = APIRouter(prefix="/tasks", tags=["任务管理"])


class TaskCreateRequest(BaseModel):
    """任务创建请求"""
    task_id: str = Field(..., description="任务ID")
    node_instance_id: str = Field(..., description="节点实例ID")
    task_name: str = Field(..., description="任务名称")
    task_type: Optional[str] = Field(None, description="任务类型")
    assignee: Optional[str] = Field(None, description="执行人")
    description: Optional[str] = Field(None, description="任务描述")


class TaskUpdateRequest(BaseModel):
    """任务更新请求"""
    task_name: Optional[str] = Field(None, description="任务名称")
    task_type: Optional[str] = Field(None, description="任务类型")
    description: Optional[str] = Field(None, description="任务描述")
    tfs_task_id: Optional[str] = Field(None, description="TFS任务ID")
    tfs_status: Optional[str] = Field(None, description="TFS状态")


class TaskAssignRequest(BaseModel):
    """任务分配请求"""
    assignee: str = Field(..., description="执行人")


class TaskResponse(BaseModel):
    """任务响应"""
    task_id: str
    node_instance_id: str
    iteration_id: str
    task_name: str
    task_type: Optional[str] = None
    status: str
    assignee: Optional[str] = None
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    tfs_task_id: Optional[str] = None
    tfs_status: Optional[str] = None
    description: Optional[str] = None

    class Config:
        from_attributes = True


@router.post("", response_model=BaseResponse)
async def create_task(
    request: TaskCreateRequest,
    current_user: dict = Depends(require_permission(Permission.NODE_CREATE))
):
    """创建任务"""
    try:
        task = await node_instance_service.create_task(
            task_id=request.task_id,
            node_instance_id=request.node_instance_id,
            task_name=request.task_name,
            task_type=request.task_type,
            assignee=request.assignee,
            description=request.description
        )
        
        return BaseResponse(
            data=TaskResponse(
                task_id=task.task_id,
                node_instance_id=task.node_instance_id,
                iteration_id=task.iteration_id,
                task_name=task.task_name,
                task_type=task.task_type,
                status=task.status.value,
                assignee=task.assignee,
                description=task.description
            ),
            message="Task created successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="CREATE_FAILED",
            message=str(e)
        )


@router.get("/{task_id}", response_model=BaseResponse)
async def get_task(
    task_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取任务详情"""
    task = await node_instance_service.get_task(task_id)
    
    if not task:
        return BaseResponse(
            success=False,
            code="NOT_FOUND",
            message=f"Task {task_id} not found"
        )
    
    return BaseResponse(
        data=TaskResponse(
            task_id=task.task_id,
            node_instance_id=task.node_instance_id,
            iteration_id=task.iteration_id,
            task_name=task.task_name,
            task_type=task.task_type,
            status=task.status.value,
            assignee=task.assignee,
            start_time=task.start_time.isoformat() if task.start_time else None,
            end_time=task.end_time.isoformat() if task.end_time else None,
            tfs_task_id=task.tfs_task_id,
            tfs_status=task.tfs_status,
            description=task.description
        )
    )


@router.patch("/{task_id}", response_model=BaseResponse)
async def update_task(
    task_id: str,
    request: TaskUpdateRequest,
    current_user: dict = Depends(require_permission(Permission.NODE_UPDATE))
):
    """更新任务"""
    try:
        task = await node_instance_service.update_task(
            task_id=task_id,
            task_name=request.task_name,
            task_type=request.task_type,
            description=request.description,
            tfs_task_id=request.tfs_task_id,
            tfs_status=request.tfs_status
        )
        
        return BaseResponse(
            data=TaskResponse(
                task_id=task.task_id,
                node_instance_id=task.node_instance_id,
                iteration_id=task.iteration_id,
                task_name=task.task_name,
                task_type=task.task_type,
                status=task.status.value,
                assignee=task.assignee,
                tfs_task_id=task.tfs_task_id,
                tfs_status=task.tfs_status,
                description=task.description
            ),
            message="Task updated successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="UPDATE_FAILED",
            message=str(e)
        )


@router.post("/{task_id}/start", response_model=BaseResponse)
async def start_task(
    task_id: str,
    assignee: Optional[str] = Query(None, description="执行人"),
    current_user: dict = Depends(require_permission(Permission.NODE_UPDATE))
):
    """开始任务"""
    try:
        # 如果没有指定执行人，使用当前用户
        if not assignee:
            assignee = current_user.get("user_id")
        
        task = await node_instance_service.start_task(task_id, assignee)
        
        return BaseResponse(
            data=TaskResponse(
                task_id=task.task_id,
                node_instance_id=task.node_instance_id,
                iteration_id=task.iteration_id,
                task_name=task.task_name,
                status=task.status.value,
                assignee=task.assignee,
                start_time=task.start_time.isoformat() if task.start_time else None
            ),
            message="Task started successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="START_FAILED",
            message=str(e)
        )


@router.post("/{task_id}/complete", response_model=BaseResponse)
async def complete_task(
    task_id: str,
    current_user: dict = Depends(require_permission(Permission.NODE_UPDATE))
):
    """完成任务"""
    try:
        task = await node_instance_service.complete_task(task_id)
        
        return BaseResponse(
            data=TaskResponse(
                task_id=task.task_id,
                node_instance_id=task.node_instance_id,
                iteration_id=task.iteration_id,
                task_name=task.task_name,
                status=task.status.value,
                assignee=task.assignee,
                start_time=task.start_time.isoformat() if task.start_time else None,
                end_time=task.end_time.isoformat() if task.end_time else None
            ),
            message="Task completed successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="COMPLETE_FAILED",
            message=str(e)
        )


@router.post("/{task_id}/fail", response_model=BaseResponse)
async def fail_task(
    task_id: str,
    reason: Optional[str] = Query(None, description="失败原因"),
    current_user: dict = Depends(require_permission(Permission.NODE_UPDATE))
):
    """标记任务失败"""
    try:
        task = await node_instance_service.fail_task(task_id, reason)
        
        return BaseResponse(
            data=TaskResponse(
                task_id=task.task_id,
                status=task.status.value
            ),
            message="Task marked as failed"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="FAIL_FAILED",
            message=str(e)
        )


@router.post("/{task_id}/cancel", response_model=BaseResponse)
async def cancel_task(
    task_id: str,
    current_user: dict = Depends(require_permission(Permission.NODE_UPDATE))
):
    """取消任务"""
    try:
        task = await node_instance_service.cancel_task(task_id)
        
        return BaseResponse(
            data=TaskResponse(
                task_id=task.task_id,
                status=task.status.value
            ),
            message="Task cancelled successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="CANCEL_FAILED",
            message=str(e)
        )


@router.post("/{task_id}/assign", response_model=BaseResponse)
async def assign_task(
    task_id: str,
    request: TaskAssignRequest,
    current_user: dict = Depends(require_permission(Permission.NODE_UPDATE))
):
    """分配任务"""
    try:
        task = await node_instance_service.assign_task(task_id, request.assignee)
        
        return BaseResponse(
            data=TaskResponse(
                task_id=task.task_id,
                assignee=task.assignee,
                status=task.status.value
            ),
            message="Task assigned successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="ASSIGN_FAILED",
            message=str(e)
        )


@router.get("/iteration/{iteration_id}", response_model=PaginatedResponse)
async def get_tasks_by_iteration(
    iteration_id: str,
    status: Optional[str] = Query(None, description="状态筛选: pending/in_progress/completed/failed/cancelled"),
    assignee: Optional[str] = Query(None, description="执行人筛选"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取迭代的任务列表"""
    task_status = ExtensionTaskStatus(status) if status else None
    
    tasks = await node_instance_service.get_tasks_by_iteration(
        iteration_id=iteration_id,
        status=task_status,
        assignee=assignee,
        skip=skip,
        limit=limit
    )
    
    return PaginatedResponse(
        data=[
            TaskResponse(
                task_id=t.task_id,
                node_instance_id=t.node_instance_id,
                iteration_id=t.iteration_id,
                task_name=t.task_name,
                task_type=t.task_type,
                status=t.status.value,
                assignee=t.assignee,
                start_time=t.start_time.isoformat() if t.start_time else None,
                end_time=t.end_time.isoformat() if t.end_time else None
            )
            for t in tasks
        ],
        total=len(tasks),
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/my/tasks", response_model=PaginatedResponse)
async def get_my_tasks(
    iteration_id: Optional[str] = Query(None, description="迭代ID筛选"),
    status: Optional[str] = Query(None, description="状态筛选"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取我的任务"""
    user_id = current_user.get("user_id")
    task_status = ExtensionTaskStatus(status) if status else None
    
    tasks = await node_instance_service.get_my_tasks(
        user_id=user_id,
        iteration_id=iteration_id,
        status=task_status,
        skip=skip,
        limit=limit
    )
    
    return PaginatedResponse(
        data=[
            TaskResponse(
                task_id=t.task_id,
                node_instance_id=t.node_instance_id,
                iteration_id=t.iteration_id,
                task_name=t.task_name,
                task_type=t.task_type,
                status=t.status.value,
                assignee=t.assignee,
                start_time=t.start_time.isoformat() if t.start_time else None,
                end_time=t.end_time.isoformat() if t.end_time else None
            )
            for t in tasks
        ],
        total=len(tasks),
        page=skip // limit + 1,
        page_size=limit
    )
