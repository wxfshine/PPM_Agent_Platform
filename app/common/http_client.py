"""
HTTP客户端工具类
统一HTTP请求管理，支持重试、超时、错误处理
"""
import httpx
from typing import Dict, Optional, Any
from loguru import logger
import time

from app.config import settings


class HTTPClient:
    """HTTP客户端类"""
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        timeout: int = 30,
        max_retries: int = 3,
        retry_delay: float = 1.0
    ):
        """
        初始化HTTP客户端
        
        Args:
            base_url: 基础URL
            timeout: 超时时间（秒）
            max_retries: 最大重试次数
            retry_delay: 重试延迟（秒）
        """
        self.base_url = base_url
        self.timeout = timeout
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.client = httpx.AsyncClient(
            timeout=timeout,
            follow_redirects=True
        )
    
    async def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        params: Optional[Dict[str, Any]] = None,
        json: Optional[Dict[str, Any]] = None,
        data: Optional[Any] = None,
        files: Optional[Dict[str, Any]] = None,
        **kwargs
    ) -> httpx.Response:
        """
        发送HTTP请求（带重试）
        
        Args:
            method: HTTP方法
            url: 请求URL
            headers: 请求头
            params: 查询参数
            json: JSON数据
            data: 表单数据
            files: 文件数据
            **kwargs: 其他参数
            
        Returns:
            httpx.Response: 响应对象
        """
        # 构建完整URL
        if self.base_url and not url.startswith("http"):
            url = f"{self.base_url}/{url.lstrip('/')}"
        
        last_error = None
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"HTTP Request: {method} {url} (Attempt {attempt + 1}/{self.max_retries})")
                
                response = await self.client.request(
                    method=method,
                    url=url,
                    headers=headers,
                    params=params,
                    json=json,
                    data=data,
                    files=files,
                    **kwargs
                )
                
                logger.debug(f"HTTP Response: {response.status_code} - {method} {url}")
                return response
                
            except httpx.TimeoutException as e:
                last_error = e
                logger.warning(f"HTTP Timeout: {method} {url} - Attempt {attempt + 1}/{self.max_retries}")
                await self._sleep_retry(attempt)
                
            except httpx.HTTPStatusError as e:
                last_error = e
                logger.warning(f"HTTP Error: {e.response.status_code} - {method} {url} - Attempt {attempt + 1}/{self.max_retries}")
                
                # 5xx错误重试，4xx错误不重试
                if 500 <= e.response.status_code < 600:
                    await self._sleep_retry(attempt)
                else:
                    raise
                    
            except httpx.RequestError as e:
                last_error = e
                logger.warning(f"HTTP Request Error: {str(e)} - {method} {url} - Attempt {attempt + 1}/{self.max_retries}")
                await self._sleep_retry(attempt)
        
        # 所有重试都失败
        logger.error(f"HTTP Request Failed after {self.max_retries} attempts: {method} {url}")
        raise HTTPClientError(f"HTTP request failed after {self.max_retries} attempts: {last_error}")
    
    async def _sleep_retry(self, attempt: int):
        """指数退避重试"""
        delay = self.retry_delay * (2 ** attempt)
        logger.debug(f"Retry after {delay:.1f} seconds")
        await asyncio.sleep(delay)
    
    async def get(self, url: str, **kwargs) -> httpx.Response:
        """GET请求"""
        return await self.request("GET", url, **kwargs)
    
    async def post(self, url: str, **kwargs) -> httpx.Response:
        """POST请求"""
        return await self.request("POST", url, **kwargs)
    
    async def put(self, url: str, **kwargs) -> httpx.Response:
        """PUT请求"""
        return await self.request("PUT", url, **kwargs)
    
    async def delete(self, url: str, **kwargs) -> httpx.Response:
        """DELETE请求"""
        return await self.request("DELETE", url, **kwargs)
    
    async def patch(self, url: str, **kwargs) -> httpx.Response:
        """PATCH请求"""
        return await self.request("PATCH", url, **kwargs)
    
    async def close(self):
        """关闭客户端"""
        await self.client.aclose()
        logger.debug("HTTP Client closed")
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self.close()


class HTTPClientError(Exception):
    """HTTP客户端异常"""
    pass


def create_http_client(
    base_url: Optional[str] = None,
    timeout: Optional[int] = None,
    max_retries: Optional[int] = None,
    retry_delay: Optional[float] = None
) -> HTTPClient:
    """
    创建HTTP客户端的便捷函数
    
    Args:
        base_url: 基础URL
        timeout: 超时时间
        max_retries: 最大重试次数
        retry_delay: 重试延迟
        
    Returns:
        HTTPClient: HTTP客户端实例
    """
    return HTTPClient(
        base_url=base_url or "",
        timeout=timeout or settings.performance.request_timeout,
        max_retries=max_retries or 3,
        retry_delay=retry_delay or 1.0
    )


# 导入asyncio
import asyncio