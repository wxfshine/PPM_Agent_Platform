"""
通用响应模式
"""
from typing import TypeVar, Generic, Optional, Any, List, Dict
from pydantic import BaseModel, Field
from datetime import datetime


T = TypeVar("T")


class BaseResponse(BaseModel, Generic[T]):
    """通用响应模型"""
    success: bool = Field(default=True, description="请求是否成功")
    code: str = Field(default="SUCCESS", description="响应代码")
    message: str = Field(default="操作成功", description="响应消息")
    data: Optional[T] = Field(default=None, description="响应数据")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat(), description="响应时间戳")
    
    class Config:
        from_attributes = True


class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应模型"""
    success: bool = Field(default=True)
    code: str = Field(default="SUCCESS")
    message: str = Field(default="操作成功")
    data: List[T] = Field(default_factory=list, description="数据列表")
    total: int = Field(default=0, description="总数")
    new_count: int = Field(default=0, description="新增数量")
    page: int = Field(default=1, description="当前页")
    page_size: int = Field(default=20, description="每页数量")
    total_pages: int = Field(default=0, description="总页数")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


class ErrorResponse(BaseModel):
    """错误响应模型"""
    success: bool = Field(default=False)
    code: str = Field(description="错误代码")
    message: str = Field(description="错误消息")
    details: Optional[Dict[str, Any]] = Field(default=None, description="错误详情")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
