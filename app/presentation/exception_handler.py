"""
全局异常处理
统一异常处理和错误响应
"""
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from loguru import logger
from typing import Union, Dict, Any


class BusinessError(Exception):
    """
    业务异常类
    """
    
    def __init__(
        self,
        message: str,
        code: str = "BUSINESS_ERROR",
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: Dict[str, Any] = None
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class PermissionError(Exception):
    """
    权限异常类
    """
    
    def __init__(self, message: str = "Permission denied"):
        self.message = message
        self.code = "PERMISSION_DENIED"
        self.status_code = status.HTTP_403_FORBIDDEN
        super().__init__(self.message)


class NotFoundError(Exception):
    """
    资源不存在异常类
    """
    
    def __init__(self, message: str = "Resource not found"):
        self.message = message
        self.code = "NOT_FOUND"
        self.status_code = status.HTTP_404_NOT_FOUND
        super().__init__(self.message)


class ValidationError(Exception):
    """
    数据验证异常类
    """
    
    def __init__(self, message: str, field: str = None):
        self.message = message
        self.code = "VALIDATION_ERROR"
        self.status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
        self.field = field
        super().__init__(self.message)


class DatabaseError(Exception):
    """
    数据库异常类
    """
    
    def __init__(self, message: str = "Database operation failed"):
        self.message = message
        self.code = "DATABASE_ERROR"
        self.status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
        super().__init__(self.message)


class ExternalServiceError(Exception):
    """
    外部服务异常类
    """
    
    def __init__(self, message: str, service_name: str = "External Service"):
        self.message = message
        self.code = "EXTERNAL_SERVICE_ERROR"
        self.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        self.service_name = service_name
        super().__init__(self.message)


def create_error_response(
    message: str,
    code: str = "ERROR",
    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
    details: Dict[str, Any] = None,
    timestamp: str = None
) -> JSONResponse:
    """
    创建标准错误响应
    
    Args:
        message: 错误消息
        code: 错误代码
        status_code: HTTP状态码
        details: 错误详情
        timestamp: 时间戳
        
    Returns:
        JSONResponse: 错误响应
    """
    from datetime import datetime
    
    if timestamp is None:
        timestamp = datetime.now().isoformat()
    
    content = {
        "code": code,
        "message": message,
        "success": False,
        "timestamp": timestamp
    }
    
    if details:
        content["details"] = details
    
    return JSONResponse(
        status_code=status_code,
        content=content
    )


async def global_exception_handler(request: Request, exc: Exception):
    """
    全局异常处理器
    
    Args:
        request: 请求对象
        exc: 异常对象
        
    Returns:
        JSONResponse: 错误响应
    """
    from datetime import datetime
    
    # 记录异常日志
    logger.error(
        f"Unhandled exception: {type(exc).__name__}: {str(exc)}",
        extra={
            "url": str(request.url),
            "method": request.method,
            "path_params": request.path_params,
            "query_params": request.query_params,
            "client": request.client.host if request.client else None
        }
    )
    
    # 处理自定义业务异常
    if isinstance(exc, BusinessError):
        return create_error_response(
            message=exc.message,
            code=exc.code,
            status_code=exc.status_code,
            details=exc.details
        )
    
    if isinstance(exc, PermissionError):
        return create_error_response(
            message=exc.message,
            code=exc.code,
            status_code=exc.status_code
        )
    
    if isinstance(exc, NotFoundError):
        return create_error_response(
            message=exc.message,
            code=exc.code,
            status_code=exc.status_code
        )
    
    if isinstance(exc, ValidationError):
        return create_error_response(
            message=exc.message,
            code=exc.code,
            status_code=exc.status_code,
            details={"field": exc.field} if exc.field else None
        )
    
    if isinstance(exc, DatabaseError):
        return create_error_response(
            message=exc.message,
            code=exc.code,
            status_code=exc.status_code
        )
    
    if isinstance(exc, ExternalServiceError):
        return create_error_response(
            message=exc.message,
            code=exc.code,
            status_code=exc.status_code,
            details={"service": exc.service_name}
        )
    
    # 处理未捕获的异常
    return create_error_response(
        message="Internal server error",
        code="INTERNAL_ERROR",
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    请求验证异常处理器
    
    Args:
        request: 请求对象
        exc: 验证异常对象
        
    Returns:
        JSONResponse: 错误响应
    """
    logger.warning(
        f"Validation error: {exc.errors()}",
        extra={
            "url": str(request.url),
            "method": request.method,
            "body": exc.body
        }
    )
    
    # 格式化验证错误
    errors = []
    for error in exc.errors():
        errors.append({
            "field": ".".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    return create_error_response(
        message="Validation failed",
        code="VALIDATION_ERROR",
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        details={"errors": errors}
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """
    HTTP异常处理器
    
    Args:
        request: 请求对象
        exc: HTTP异常对象
        
    Returns:
        JSONResponse: 错误响应
    """
    logger.warning(
        f"HTTP exception: {exc.status_code} - {exc.detail}",
        extra={
            "url": str(request.url),
            "method": request.method
        }
    )
    
    return create_error_response(
        message=exc.detail,
        code="HTTP_ERROR",
        status_code=exc.status_code
    )