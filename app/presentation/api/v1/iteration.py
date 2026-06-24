"""
迭代相关API路由
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from loguru import logger

from app.presentation.schemas.common import BaseResponse, PaginatedResponse
from app.core_business.services.iteration_service import iteration_service
from app.security.auth_rbac import get_current_user, require_permission, Permission

router = APIRouter(prefix="/iterations", tags=["迭代管理"])


class IterationCreateRequest(BaseModel):
    """迭代创建请求"""
    iteration_id: str = Field(..., description="迭代ID")
    project_id: str = Field(..., description="项目ID")
    iteration_name: str = Field(..., description="迭代名称")
    owner: str = Field(..., description="负责人")
    start_date: datetime = Field(..., description="开始日期")
    end_date: datetime = Field(..., description="结束日期")
    description: Optional[str] = Field(None, description="描述")
    template_id: Optional[str] = Field(None, description="泳道图模板ID")


class NaturalMonthIterationRequest(BaseModel):
    """自然月度迭代创建请求"""
    project_id: str = Field(..., description="项目ID")
    year: int = Field(..., description="年份")
    month: int = Field(..., ge=1, le=12, description="月份")
    owner: str = Field(..., description="负责人")
    template_id: Optional[str] = Field(None, description="泳道图模板ID")


class IterationResponse(BaseModel):
    """迭代响应"""
    iteration_id: str
    project_id: str
    iteration_name: str
    owner: str
    status: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None

    class Config:
        from_attributes = True


@router.post("", response_model=BaseResponse)
async def create_iteration(
    request: IterationCreateRequest,
    current_user: dict = Depends(require_permission(Permission.ITERATION_CREATE))
):
    """创建迭代"""
    try:
        result = await iteration_service.create_iteration(
            iteration_id=request.iteration_id,
            project_id=request.project_id,
            iteration_name=request.iteration_name,
            owner=request.owner,
            start_date=request.start_date,
            end_date=request.end_date,
            description=request.description,
            template_id=request.template_id,
            created_by=current_user.get("user_id")
        )
        
        iteration = result["iteration"]
        return BaseResponse(
            data={
                "iteration": IterationResponse(
                    iteration_id=iteration.iteration_id,
                    project_id=iteration.project_id,
                    iteration_name=iteration.iteration_name,
                    owner=iteration.owner,
                    status=iteration.status.value,
                    start_date=iteration.start_date.isoformat() if iteration.start_date else None,
                    end_date=iteration.end_date.isoformat() if iteration.end_date else None
                ),
                "instance_ids": result["instance_ids"]
            },
            message="Iteration created successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="CREATE_FAILED",
            message=str(e)
        )


@router.post("/natural-month", response_model=BaseResponse)
async def create_natural_month_iteration(
    request: NaturalMonthIterationRequest,
    current_user: dict = Depends(require_permission(Permission.ITERATION_CREATE))
):
    """创建自然月度迭代"""
    try:
        result = await iteration_service.create_natural_month_iteration(
            project_id=request.project_id,
            year=request.year,
            month=request.month,
            owner=request.owner,
            template_id=request.template_id
        )
        
        iteration = result["iteration"]
        return BaseResponse(
            data={
                "iteration": IterationResponse(
                    iteration_id=iteration.iteration_id,
                    project_id=iteration.project_id,
                    iteration_name=iteration.iteration_name,
                    owner=iteration.owner,
                    status=iteration.status.value,
                    start_date=iteration.start_date.isoformat() if iteration.start_date else None,
                    end_date=iteration.end_date.isoformat() if iteration.end_date else None
                ),
                "instance_ids": result["instance_ids"]
            },
            message="Natural month iteration created successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="CREATE_FAILED",
            message=str(e)
        )


@router.get("/project/{project_id}", response_model=PaginatedResponse)
async def list_iterations_by_project(
    project_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取项目的迭代列表"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.iteration_repo import IterationRepository
    
    async with db_manager.get_session_factory()() as session:
        repo = IterationRepository()
        iterations = await repo.get_by_project_id(session, project_id)
        
        # 分页
        total = len(iterations)
        iterations = iterations[skip:skip+limit]
        
        return PaginatedResponse(
            data=[
                IterationResponse(
                    iteration_id=i.iteration_id,
                    project_id=i.project_id,
                    iteration_name=i.iteration_name,
                    owner=i.owner,
                    status=i.status.value,
                    start_date=i.start_date.isoformat() if i.start_date else None,
                    end_date=i.end_date.isoformat() if i.end_date else None
                )
                for i in iterations
            ],
            total=total,
            page=skip // limit + 1,
            page_size=limit
        )


@router.get("/{iteration_id}", response_model=BaseResponse)
async def get_iteration(
    iteration_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取迭代详情"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.iteration_repo import IterationRepository
    
    async with db_manager.get_session_factory()() as session:
        repo = IterationRepository()
        iteration = await repo.get_by_iteration_id(session, iteration_id)
        
        if not iteration:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"Iteration {iteration_id} not found"
            )
        
        return BaseResponse(
            data=IterationResponse(
                iteration_id=iteration.iteration_id,
                project_id=iteration.project_id,
                iteration_name=iteration.iteration_name,
                owner=iteration.owner,
                status=iteration.status.value,
                start_date=iteration.start_date.isoformat() if iteration.start_date else None,
                end_date=iteration.end_date.isoformat() if iteration.end_date else None,
                description=iteration.iteration_desc
            )
        )


@router.get("/{iteration_id}/progress", response_model=BaseResponse)
async def get_iteration_progress(
    iteration_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取迭代进度"""
    progress = await iteration_service.get_iteration_progress(iteration_id)
    
    if not progress:
        return BaseResponse(
            success=False,
            code="NOT_FOUND",
            message=f"Iteration {iteration_id} not found"
        )
    
    return BaseResponse(data=progress)


@router.post("/{iteration_id}/start", response_model=BaseResponse)
async def start_iteration(
    iteration_id: str,
    current_user: dict = Depends(require_permission(Permission.ITERATION_UPDATE))
):
    """开始迭代"""
    try:
        await iteration_service.start_iteration(iteration_id)
        return BaseResponse(message="Iteration started successfully")
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="START_FAILED",
            message=str(e)
        )


@router.post("/{iteration_id}/complete", response_model=BaseResponse)
async def complete_iteration(
    iteration_id: str,
    current_user: dict = Depends(require_permission(Permission.ITERATION_UPDATE))
):
    """完成迭代"""
    try:
        await iteration_service.complete_iteration(iteration_id)
        return BaseResponse(message="Iteration completed successfully")
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="COMPLETE_FAILED",
            message=str(e)
        )


@router.post("/{iteration_id}/generate-next", response_model=BaseResponse)
async def generate_next_iterations(
    iteration_id: str,
    count: int = Query(3, ge=1, le=12, description="生成数量"),
    current_user: dict = Depends(require_permission(Permission.ITERATION_CREATE))
):
    """生成后续迭代"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.iteration_repo import IterationRepository
    from app.persistence.models.extension_model import ScheduleType
    
    async with db_manager.get_session_factory()() as session:
        repo = IterationRepository()
        iteration = await repo.get_by_iteration_id(session, iteration_id)
        
        if not iteration:
            return BaseResponse(
                success=False,
                code="NOT_FOUND",
                message=f"Iteration {iteration_id} not found"
            )
        
        try:
            iterations = await iteration_service.generate_next_iterations(
                project_id=iteration.project_id,
                count=count,
                schedule_type=ScheduleType.MONTHLY
            )
            
            return BaseResponse(
                data=[
                    IterationResponse(
                        iteration_id=i.iteration_id,
                        project_id=i.project_id,
                        iteration_name=i.iteration_name,
                        owner=i.owner,
                        status=i.status.value,
                        start_date=i.start_date.isoformat() if i.start_date else None,
                        end_date=i.end_date.isoformat() if i.end_date else None
                    )
                    for i in iterations
                ],
                message=f"Generated {len(iterations)} iterations"
            )
        except ValueError as e:
            return BaseResponse(
                success=False,
                code="GENERATE_FAILED",
                message=str(e)
            )
