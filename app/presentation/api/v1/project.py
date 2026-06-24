"""
项目相关API路由
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from loguru import logger

from app.presentation.schemas.common import BaseResponse, PaginatedResponse
from app.core_business.services.project_service import project_service
from app.security.auth_rbac import get_current_user, require_permission, Permission

router = APIRouter(prefix="/projects", tags=["项目管理"])


class ProjectCreateRequest(BaseModel):
    """项目创建请求"""
    project_id: str = Field(..., description="项目ID")
    project_name: str = Field(..., description="项目名称")
    owner: str = Field(..., description="负责人")
    description: Optional[str] = Field(None, description="描述")
    tfs_project: Optional[str] = Field(None, description="TFS项目标识")


class PMAssignRequest(BaseModel):
    """项目经理分配请求"""
    user_id: str = Field(..., description="用户ID")
    is_primary: bool = Field(False, description="是否主要PM")


class MemberAssignRequest(BaseModel):
    """成员分配请求"""
    user_id: str = Field(..., description="用户ID")
    role_in_project: str = Field(..., description="项目角色")
    swimlane_role_id: Optional[str] = Field(None, description="泳道图角色ID")


class ProjectResponse(BaseModel):
    """项目响应"""
    project_id: str
    project_name: str
    owner: str
    project_desc: Optional[str] = None
    status: str
    tfs_project: Optional[str] = None
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


@router.post("", response_model=BaseResponse)
async def create_project(
    request: ProjectCreateRequest,
    current_user: dict = Depends(require_permission(Permission.PROJECT_CREATE))
):
    """创建项目"""
    try:
        project = await project_service.create_project(
            project_id=request.project_id,
            project_name=request.project_name,
            owner=request.owner,
            description=request.description,
            tfs_project=request.tfs_project,
            created_by=current_user.get("user_id")
        )
        
        return BaseResponse(
            data=ProjectResponse(
                project_id=project.project_id,
                project_name=project.project_name,
                owner=project.owner,
                project_desc=project.project_desc,
                status=project.status.value,
                tfs_project=project.tfs_project,
                created_at=project.created_at.isoformat() if project.created_at else None
            ),
            message="Project created successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="CREATE_FAILED",
            message=str(e)
        )


@router.get("", response_model=PaginatedResponse)
async def list_projects(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取项目列表"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.project_repo import ProjectRepository
    
    async with db_manager.get_session_factory()() as session:
        repo = ProjectRepository()
        projects = await repo.get_all_with_pagination(session, skip, limit)
        
        return PaginatedResponse(
            data=[
                ProjectResponse(
                    project_id=p.project_id,
                    project_name=p.project_name,
                    owner=p.owner,
                    project_desc=p.project_desc,
                    status=p.status.value,
                    tfs_project=p.tfs_project,
                    created_at=p.created_at.isoformat() if p.created_at else None
                )
                for p in projects
            ],
            total=len(projects),
            page=skip // limit + 1,
            page_size=limit
        )


@router.get("/my", response_model=PaginatedResponse)
async def get_my_projects(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取我参与的项目"""
    from app.persistence.models.user_model import UserRole
    
    user_id = current_user.get("user_id")
    role_str = current_user.get("role", "member")
    
    try:
        role = UserRole(role_str)
    except ValueError:
        role = UserRole.MEMBER
    
    projects = await project_service.get_user_projects(user_id, role)
    
    return PaginatedResponse(
        data=[
            {
                "project": ProjectResponse(
                    project_id=p["project"].project_id,
                    project_name=p["project"].project_name,
                    owner=p["project"].owner,
                    status=p["project"].status.value
                ),
                "role": p["role"],
                "is_primary": p.get("is_primary", False)
            }
            for p in projects[skip:skip+limit]
        ],
        total=len(projects),
        page=skip // limit + 1,
        page_size=limit
    )


@router.get("/{project_id}", response_model=BaseResponse)
async def get_project(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取项目详情"""
    details = await project_service.get_project_details(project_id)
    
    if not details:
        return BaseResponse(
            success=False,
            code="NOT_FOUND",
            message=f"Project {project_id} not found"
        )
    
    project = details["project"]
    return BaseResponse(
        data={
            "project": ProjectResponse(
                project_id=project.project_id,
                project_name=project.project_name,
                owner=project.owner,
                project_desc=project.project_desc,
                status=project.status.value,
                tfs_project=project.tfs_project,
                created_at=project.created_at.isoformat() if project.created_at else None
            ),
            "iterations": [
                {
                    "iteration_id": i.iteration_id,
                    "iteration_name": i.iteration_name,
                    "status": i.status.value
                }
                for i in details["iterations"]
            ],
            "project_managers": [
                {"user_id": pm.user_id, "is_primary": pm.is_primary}
                for pm in details["project_managers"]
            ],
            "project_members": [
                {"user_id": m.user_id, "role": m.role_in_project}
                for m in details["project_members"]
            ]
        }
    )


@router.post("/{project_id}/pm", response_model=BaseResponse)
async def assign_pm(
    project_id: str,
    request: PMAssignRequest,
    current_user: dict = Depends(require_permission(Permission.PROJECT_UPDATE))
):
    """分配项目经理"""
    try:
        await project_service.assign_pm(
            project_id=project_id,
            user_id=request.user_id,
            assigned_by=current_user.get("user_id"),
            is_primary=request.is_primary
        )
        
        return BaseResponse(message="PM assigned successfully")
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="ASSIGN_FAILED",
            message=str(e)
        )


@router.post("/{project_id}/members", response_model=BaseResponse)
async def assign_member(
    project_id: str,
    request: MemberAssignRequest,
    current_user: dict = Depends(require_permission(Permission.PROJECT_UPDATE))
):
    """分配项目成员"""
    try:
        await project_service.assign_member(
            project_id=project_id,
            user_id=request.user_id,
            role_in_project=request.role_in_project,
            swimlane_role_id=request.swimlane_role_id
        )
        
        return BaseResponse(message="Member assigned successfully")
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="ASSIGN_FAILED",
            message=str(e)
        )


@router.get("/{project_id}/pms", response_model=BaseResponse)
async def get_project_pms(
    project_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取项目经理列表"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.permission_repo import ProjectManagerRepository
    
    async with db_manager.get_session_factory()() as session:
        repo = ProjectManagerRepository()
        pms = await repo.get_by_project(session, project_id)
        
        return BaseResponse(
            data=[
                {
                    "user_id": pm.user_id,
                    "is_primary": pm.is_primary,
                    "assigned_at": pm.assigned_at.isoformat() if pm.assigned_at else None
                }
                for pm in pms
            ]
        )


@router.get("/{project_id}/members", response_model=BaseResponse)
async def get_project_members(
    project_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取项目成员列表"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.permission_repo import ProjectMemberRepository
    
    async with db_manager.get_session_factory()() as session:
        repo = ProjectMemberRepository()
        members = await repo.get_by_project(session, project_id, skip, limit)
        
        return BaseResponse(
            data=[
                {
                    "user_id": m.user_id,
                    "role_in_project": m.role_in_project,
                    "swimlane_role_id": m.swimlane_role_id,
                    "joined_at": m.joined_at.isoformat() if m.joined_at else None
                }
                for m in members
            ]
        )


@router.delete("/{project_id}/pm/{user_id}", response_model=BaseResponse)
async def remove_pm(
    project_id: str,
    user_id: str,
    current_user: dict = Depends(require_permission(Permission.PROJECT_UPDATE))
):
    """移除项目经理"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.permission_repo import ProjectManagerRepository
    
    async with db_manager.get_session_factory()() as session:
        repo = ProjectManagerRepository()
        pm = await repo.get_by_id(session, user_id)
        
        if pm:
            await repo.soft_delete(session, pm.id)
            await session.commit()
        
        return BaseResponse(message="PM removed successfully")


@router.delete("/{project_id}/members/{user_id}", response_model=BaseResponse)
async def remove_member(
    project_id: str,
    user_id: str,
    current_user: dict = Depends(require_permission(Permission.PROJECT_UPDATE))
):
    """移除项目成员"""
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.permission_repo import ProjectMemberRepository
    
    async with db_manager.get_session_factory()() as session:
        repo = ProjectMemberRepository()
        # 需要根据project_id和user_id查找
        from sqlalchemy import select
        from app.persistence.models.permission_model import ProjectMemberModel
        
        result = await session.execute(
            select(ProjectMemberModel)
            .where(
                ProjectMemberModel.project_id == project_id,
                ProjectMemberModel.user_id == user_id,
                ProjectMemberModel.is_deleted == False
            )
        )
        member = result.scalar_one_or_none()
        
        if member:
            await repo.soft_delete(session, member.id)
            await session.commit()
        
        return BaseResponse(message="Member removed successfully")
