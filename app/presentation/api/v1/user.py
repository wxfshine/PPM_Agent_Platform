"""
用户相关API路由
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from loguru import logger

from app.presentation.schemas.common import BaseResponse, PaginatedResponse
from app.core_business.services.user_management_service import user_management_service
from app.persistence.models.user_model import UserRole
from app.security.auth_rbac import get_current_user, require_permission, Permission

router = APIRouter(prefix="/users", tags=["用户管理"])


class UserCreateRequest(BaseModel):
    """用户创建请求"""
    user_id: str = Field(..., description="用户ID")
    user_name: str = Field(..., description="用户名")
    email: str = Field(..., description="邮箱")
    password: str = Field(..., description="密码")
    role_level: str = Field(..., description="角色等级: admin/pm/member")
    department: Optional[str] = Field(None, description="部门")
    position: Optional[str] = Field(None, description="职位")
    phone: Optional[str] = Field(None, description="电话")


class UserUpdateRequest(BaseModel):
    """用户更新请求"""
    user_name: Optional[str] = Field(None, description="用户名")
    email: Optional[str] = Field(None, description="邮箱")
    department: Optional[str] = Field(None, description="部门")
    position: Optional[str] = Field(None, description="职位")
    phone: Optional[str] = Field(None, description="电话")


class PasswordChangeRequest(BaseModel):
    """修改密码请求"""
    old_password: str = Field(..., description="旧密码")
    new_password: str = Field(..., description="新密码")


class PasswordResetRequest(BaseModel):
    """重置密码请求"""
    user_id: str = Field(..., description="用户ID")
    new_password: str = Field(..., description="新密码")


class LoginRequest(BaseModel):
    """登录请求"""
    email: str = Field(..., description="邮箱")
    password: str = Field(..., description="密码")


class UserResponse(BaseModel):
    """用户响应"""
    user_id: str
    user_name: str
    email: str
    role_level: str
    department: Optional[str] = None
    position: Optional[str] = None
    phone: Optional[str] = None
    is_active: bool
    last_login_time: Optional[str] = None
    created_at: Optional[str] = None

    class Config:
        from_attributes = True


@router.post("/login", response_model=BaseResponse)
async def login(request: LoginRequest):
    """
    用户登录
    
    - **email**: 邮箱地址
    - **password**: 密码
    """
    try:
        # DEBUG: 打印登录请求信息
        logger.info(f"[DEBUG] Login attempt: email={request.email}, password_len={len(request.password)}")
        
        result = await user_management_service.authenticate(request.email, request.password)
        
        # DEBUG: 打印认证结果
        logger.info(f"[DEBUG] Authenticate result type: {type(result)}, value: {result is not None}")
        
        if not result:
            # DEBUG: 查询用户是否存在
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.user_repo import UserRepository
            from sqlalchemy import text
            
            async with db_manager.get_session_factory()() as session:
                user_repo = UserRepository()
                user = await user_repo.get_by_email(session, request.email)
                if user:
                    logger.info(f"[DEBUG] User found: user_id={user.user_id}, email={user.email}, is_active={user.is_active}, role_level={user.role_level}")
                    logger.info(f"[DEBUG] Password hash in DB: {user.password_hash[:50]}...")
                else:
                    logger.info(f"[DEBUG] User not found for email: {request.email}")
            
            return BaseResponse(
                success=False,
                code="INVALID_CREDENTIALS",
                message="Invalid email or password"
            )
        
        return BaseResponse(
            data={
                "user": UserResponse(
                    user_id=result["user"].user_id,
                    user_name=result["user"].user_name,
                    email=result["user"].email,
                    role_level=result["role"],
                    is_active=result["user"].is_active
                ),
                "token": result["token"],
                "refresh_token": result.get("refresh_token")
            },
            message="Login successful"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="AUTH_FAILED",
            message=str(e)
        )


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., description="刷新令牌")


@router.post("/refresh-token", response_model=BaseResponse)
async def refresh_token(request: RefreshTokenRequest):
    """
    使用 refresh_token 刷新 access_token
    """
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.user_repo import UserRepository
    from app.security.auth_rbac import RBACManager
    from datetime import datetime, timedelta
    import secrets

    async with db_manager.get_session_factory()() as session:
        user_repo = UserRepository()
        user = await user_repo.get_by_refresh_token(session, request.refresh_token)
        
        if not user:
            return BaseResponse(
                success=False,
                code="INVALID_REFRESH_TOKEN",
                message="Invalid refresh token"
            )
        
        if user.refresh_token_expire_time and user.refresh_token_expire_time < datetime.now():
            return BaseResponse(
                success=False,
                code="REFRESH_TOKEN_EXPIRED",
                message="Refresh token has expired"
            )
        
        # 生成新的 refresh_token（轮换机制）
        new_refresh_token = secrets.token_urlsafe(32)
        user.refresh_token = new_refresh_token
        user.refresh_token_expire_time = datetime.now() + timedelta(days=7)
        
        # 创建新的 access_token
        new_token = RBACManager.create_token(
            user_id=user.user_id,
            user_role=user.role_level.value
        )
        
        await session.commit()
        
        return BaseResponse(
            data={
                "token": new_token,
                "refresh_token": new_refresh_token,
                "user": UserResponse(
                    user_id=user.user_id,
                    user_name=user.user_name,
                    email=user.email,
                    role_level=user.role_level.value,
                    is_active=user.is_active
                )
            },
            message="Token refreshed successfully"
        )


@router.post("/register", response_model=BaseResponse)
async def register(
    request: UserCreateRequest,
    current_user: dict = Depends(require_permission(Permission.USER_CREATE))
):
    """创建用户（需要管理员权限）"""
    try:
        user = await user_management_service.create_user(
            user_id=request.user_id,
            user_name=request.user_name,
            email=request.email,
            password=request.password,
            role_level=UserRole(request.role_level),
            department=request.department,
            position=request.position,
            phone=request.phone,
            created_by=current_user.get("user_id")
        )
        
        return BaseResponse(
            data=UserResponse(
                user_id=user.user_id,
                user_name=user.user_name,
                email=user.email,
                role_level=user.role_level.value,
                department=user.department,
                position=user.position,
                phone=user.phone,
                is_active=user.is_active,
                created_at=user.created_at.isoformat() if user.created_at else None
            ),
            message="User created successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="CREATE_FAILED",
            message=str(e)
        )


@router.get("", response_model=PaginatedResponse)
async def list_users(
    role: Optional[str] = Query(None, description="角色筛选: admin/pm/member"),
    is_active: Optional[bool] = Query(None, description="激活状态筛选"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取用户列表"""
    try:
        role_level = UserRole(role) if role else None
        users = await user_management_service.list_users(
            role=role_level,
            is_active=is_active,
            skip=skip,
            limit=limit
        )
        
        return PaginatedResponse(
            data=[
                UserResponse(
                    user_id=u.user_id,
                    user_name=u.user_name,
                    email=u.email,
                    role_level=u.role_level.value,
                    department=u.department,
                    position=u.position,
                    is_active=u.is_active,
                    created_at=u.created_at.isoformat() if u.created_at else None
                )
                for u in users
            ],
            total=len(users),
            page=skip // limit + 1,
            page_size=limit
        )
    except Exception as e:
        logger.error(f"Failed to list users: {str(e)}")
        return PaginatedResponse(data=[], total=0)


@router.get("/search", response_model=PaginatedResponse)
async def search_users(
    keyword: str = Query(..., description="搜索关键词"),
    role: Optional[str] = Query(None, description="角色筛选"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """搜索用户"""
    try:
        role_level = UserRole(role) if role else None
        users = await user_management_service.search_users(
            keyword=keyword,
            role=role_level,
            skip=skip,
            limit=limit
        )
        
        return PaginatedResponse(
            data=[
                UserResponse(
                    user_id=u.user_id,
                    user_name=u.user_name,
                    email=u.email,
                    role_level=u.role_level.value,
                    department=u.department,
                    position=u.position,
                    is_active=u.is_active
                )
                for u in users
            ],
            total=len(users),
            page=skip // limit + 1,
            page_size=limit
        )
    except Exception as e:
        logger.error(f"Failed to search users: {str(e)}")
        return PaginatedResponse(data=[], total=0)


@router.get("/me", response_model=BaseResponse)
async def get_current_user_info(
    current_user: dict = Depends(get_current_user)
):
    """获取当前用户信息"""
    user_id = current_user.get("user_id")
    profile = await user_management_service.get_user_profile(user_id)
    
    if not profile:
        return BaseResponse(
            success=False,
            code="NOT_FOUND",
            message="User not found"
        )
    
    return BaseResponse(data=profile)


@router.get("/{user_id}", response_model=BaseResponse)
async def get_user(
    user_id: str,
    current_user: dict = Depends(get_current_user)
):
    """获取用户详情"""
    profile = await user_management_service.get_user_profile(user_id)
    
    if not profile:
        return BaseResponse(
            success=False,
            code="NOT_FOUND",
            message=f"User {user_id} not found"
        )
    
    return BaseResponse(data=profile)


@router.patch("/{user_id}", response_model=BaseResponse)
async def update_user(
    user_id: str,
    request: UserUpdateRequest,
    current_user: dict = Depends(get_current_user)
):
    """更新用户信息"""
    try:
        # 只有管理员或本人可以更新
        if current_user.get("user_id") != user_id and current_user.get("role") != "admin":
            return BaseResponse(
                success=False,
                code="PERMISSION_DENIED",
                message="Permission denied"
            )
        
        user = await user_management_service.update_user(
            user_id=user_id,
            user_name=request.user_name,
            email=request.email,
            department=request.department,
            position=request.position,
            phone=request.phone
        )
        
        return BaseResponse(
            data=UserResponse(
                user_id=user.user_id,
                user_name=user.user_name,
                email=user.email,
                role_level=user.role_level.value,
                department=user.department,
                position=user.position,
                phone=user.phone,
                is_active=user.is_active
            ),
            message="User updated successfully"
        )
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="UPDATE_FAILED",
            message=str(e)
        )


@router.post("/change-password", response_model=BaseResponse)
async def change_password(
    request: PasswordChangeRequest,
    current_user: dict = Depends(get_current_user)
):
    """修改密码"""
    try:
        user_id = current_user.get("user_id")
        await user_management_service.change_password(
            user_id=user_id,
            old_password=request.old_password,
            new_password=request.new_password
        )
        
        return BaseResponse(message="Password changed successfully")
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="CHANGE_FAILED",
            message=str(e)
        )


@router.post("/reset-password", response_model=BaseResponse)
async def reset_password(
    request: PasswordResetRequest,
    current_user: dict = Depends(require_permission(Permission.USER_UPDATE))
):
    """重置密码（需要管理员权限）"""
    try:
        await user_management_service.reset_password(
            user_id=request.user_id,
            new_password=request.new_password,
            reset_by=current_user.get("user_id")
        )
        
        return BaseResponse(message="Password reset successfully")
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="RESET_FAILED",
            message=str(e)
        )


@router.post("/{user_id}/activate", response_model=BaseResponse)
async def activate_user(
    user_id: str,
    current_user: dict = Depends(require_permission(Permission.USER_UPDATE))
):
    """激活用户"""
    try:
        await user_management_service.activate_user(user_id)
        return BaseResponse(message="User activated successfully")
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="ACTIVATE_FAILED",
            message=str(e)
        )


@router.post("/{user_id}/deactivate", response_model=BaseResponse)
async def deactivate_user(
    user_id: str,
    current_user: dict = Depends(require_permission(Permission.USER_UPDATE))
):
    """停用用户"""
    try:
        await user_management_service.deactivate_user(user_id)
        return BaseResponse(message="User deactivated successfully")
    except ValueError as e:
        return BaseResponse(
            success=False,
            code="DEACTIVATE_FAILED",
            message=str(e)
        )
