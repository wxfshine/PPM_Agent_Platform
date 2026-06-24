"""
动态功能注册抽象管理类
提供AI动态功能注册的基础框架
"""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any, Callable, Type
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from loguru import logger
import uuid
import json


class FunctionType(str, Enum):
    """功能类型枚举"""
    COMMAND = "command"          # 命令
    QUERY = "query"              # 查询
    ACTION = "action"            # 动作
    TRANSFORM = "transform"      # 转换
    VALIDATION = "validation"   # 验证
    NOTIFICATION = "notification"  # 通知
    CUSTOM = "custom"            # 自定义


class RegistrationStatus(str, Enum):
    """注册状态枚举"""
    ACTIVE = "active"        # 活跃
    INACTIVE = "inactive"    # 未激活
    DEPRECATED = "deprecated"  # 已弃用


@dataclass
class FunctionMetadata:
    """
    功能元数据
    """
    function_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    function_name: str = ""
    function_type: FunctionType = FunctionType.COMMAND
    
    # 功能描述
    description: str = ""
    version: str = "1.0.0"
    
    # 参数定义
    parameters: List[Dict[str, Any]] = field(default_factory=list)  # 参数列表
    return_type: str = "any"  # 返回类型
    
    # 功能配置
    timeout: int = 30  # 超时时间（秒）
    retries: int = 0   # 重试次数
    cacheable: bool = False  # 是否可缓存
    
    # 权限配置
    required_permissions: List[str] = field(default_factory=list)
    allowed_roles: List[str] = field(default_factory=list)
    
    # 元数据
    tags: List[str] = field(default_factory=list)
    examples: List[Dict[str, Any]] = field(default_factory=list)
    aliases: List[str] = field(default_factory=list)  # 别名
    
    # 状态
    status: RegistrationStatus = RegistrationStatus.ACTIVE
    
    # 审计信息
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    created_by: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "function_id": self.function_id,
            "function_name": self.function_name,
            "function_type": self.function_type.value,
            "description": self.description,
            "version": self.version,
            "parameters": self.parameters,
            "return_type": self.return_type,
            "timeout": self.timeout,
            "retries": self.retries,
            "cacheable": self.cacheable,
            "required_permissions": self.required_permissions,
            "allowed_roles": self.allowed_roles,
            "tags": self.tags,
            "examples": self.examples,
            "aliases": self.aliases,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "created_by": self.created_by
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FunctionMetadata":
        """从字典创建"""
        metadata = cls()
        metadata.function_id = data.get("function_id", str(uuid.uuid4()))
        metadata.function_name = data.get("function_name", "")
        metadata.function_type = FunctionType(data.get("function_type", "command"))
        metadata.description = data.get("description", "")
        metadata.version = data.get("version", "1.0.0")
        metadata.parameters = data.get("parameters", [])
        metadata.return_type = data.get("return_type", "any")
        metadata.timeout = data.get("timeout", 30)
        metadata.retries = data.get("retries", 0)
        metadata.cacheable = data.get("cacheable", False)
        metadata.required_permissions = data.get("required_permissions", [])
        metadata.allowed_roles = data.get("allowed_roles", [])
        metadata.tags = data.get("tags", [])
        metadata.examples = data.get("examples", [])
        metadata.aliases = data.get("aliases", [])
        metadata.status = RegistrationStatus(data.get("status", "active"))
        metadata.created_by = data.get("created_by")
        
        return metadata


@dataclass
class FunctionRegistration:
    """
    功能注册信息
    包含元数据和实际的处理函数
    """
    metadata: FunctionMetadata
    handler: Callable
    
    # 执行统计
    execution_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    total_execution_time_ms: int = 0
    
    # 最后执行信息
    last_executed_at: Optional[datetime] = None
    last_execution_result: Any = None
    
    def record_execution(
        self,
        success: bool,
        execution_time_ms: int
    ) -> None:
        """记录执行"""
        self.execution_count += 1
        self.total_execution_time_ms += execution_time_ms
        
        if success:
            self.success_count += 1
        else:
            self.failure_count += 1
        
        self.last_executed_at = datetime.now()
    
    def get_success_rate(self) -> float:
        """获取成功率"""
        if self.execution_count == 0:
            return 0.0
        return round((self.success_count / self.execution_count) * 100, 2)
    
    def get_average_execution_time(self) -> float:
        """获取平均执行时间"""
        if self.execution_count == 0:
            return 0.0
        return self.total_execution_time_ms / self.execution_count


class DynamicFunctionRegistry(ABC):
    """
    动态功能注册抽象管理类
    
    提供统一的动态功能注册框架，支持：
    - 功能注册和注销
    - 功能查找和匹配
    - 功能执行和统计
    - 功能版本管理
    """
    
    def __init__(self):
        self.name = self.__class__.__name__
        self._functions: Dict[str, FunctionRegistration] = {}
        self._name_index: Dict[str, str] = {}  # 名称 -> ID
        self._alias_index: Dict[str, str] = {}  # 别名 -> ID
        self._tag_index: Dict[str, set] = {}  # 标签 -> ID集合
        self._type_index: Dict[FunctionType, set] = {}  # 类型 -> ID集合
    
    @abstractmethod
    async def before_execute(
        self,
        registration: FunctionRegistration,
        params: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """
        执行前钩子
        
        Args:
            registration: 功能注册信息
            params: 执行参数
            
        Returns:
            tuple: (是否继续, 错误信息)
        """
        pass
    
    @abstractmethod
    async def after_execute(
        self,
        registration: FunctionRegistration,
        params: Dict[str, Any],
        result: Any,
        error: Optional[str]
    ) -> None:
        """
        执行后钩子
        
        Args:
            registration: 功能注册信息
            params: 执行参数
            result: 执行结果
            error: 错误信息
        """
        pass
    
    def register(
        self,
        metadata: FunctionMetadata,
        handler: Callable,
        created_by: str = None
    ) -> str:
        """
        注册功能
        
        Args:
            metadata: 功能元数据
            handler: 处理函数
            created_by: 创建人
            
        Returns:
            str: 功能ID
        """
        metadata.created_by = created_by
        registration = FunctionRegistration(
            metadata=metadata,
            handler=handler
        )
        
        self._functions[metadata.function_id] = registration
        self._build_indices(registration)
        
        logger.info(f"Function registered: {metadata.function_id} - {metadata.function_name}")
        return metadata.function_id
    
    def register_decorator(
        self,
        function_type: FunctionType = FunctionType.COMMAND,
        name: str = None,
        description: str = "",
        tags: List[str] = None,
        timeout: int = 30
    ) -> Callable:
        """
        注册装饰器
        
        Args:
            function_type: 功能类型
            name: 功能名称
            description: 功能描述
            tags: 标签
            timeout: 超时时间
            
        Returns:
            Callable: 装饰器函数
        """
        def decorator(func: Callable) -> Callable:
            metadata = FunctionMetadata(
                function_name=name or func.__name__,
                function_type=function_type,
                description=description,
                tags=tags or [],
                timeout=timeout
            )
            self.register(metadata, func)
            return func
        return decorator
    
    def unregister(self, function_id: str) -> bool:
        """
        注销功能
        
        Args:
            function_id: 功能ID
            
        Returns:
            bool: 是否成功注销
        """
        if function_id not in self._functions:
            return False
        
        registration = self._functions[function_id]
        self._remove_indices(registration)
        del self._functions[function_id]
        
        logger.info(f"Function unregistered: {function_id}")
        return True
    
    def update(
        self,
        function_id: str,
        metadata: FunctionMetadata = None,
        handler: Callable = None
    ) -> bool:
        """
        更新功能
        
        Args:
            function_id: 功能ID
            metadata: 新元数据
            handler: 新处理函数
            
        Returns:
            bool: 是否成功更新
        """
        if function_id not in self._functions:
            return False
        
        registration = self._functions[function_id]
        
        # 移除旧索引
        self._remove_indices(registration)
        
        # 更新元数据
        if metadata:
            registration.metadata = metadata
            registration.metadata.updated_at = datetime.now()
        
        # 更新处理函数
        if handler:
            registration.handler = handler
        
        # 重建索引
        self._build_indices(registration)
        
        logger.info(f"Function updated: {function_id}")
        return True
    
    def get(self, function_id: str) -> Optional[FunctionRegistration]:
        """
        获取功能
        
        Args:
            function_id: 功能ID
            
        Returns:
            Optional[FunctionRegistration]: 功能注册信息
        """
        return self._functions.get(function_id)
    
    def get_by_name(self, name: str) -> Optional[FunctionRegistration]:
        """
        通过名称获取功能
        
        Args:
            name: 功能名称
            
        Returns:
            Optional[FunctionRegistration]: 功能注册信息
        """
        function_id = self._name_index.get(name)
        if function_id:
            return self._functions.get(function_id)
        
        # 尝试通过别名查找
        function_id = self._alias_index.get(name)
        if function_id:
            return self._functions.get(function_id)
        
        return None
    
    def find_by_tags(self, tags: List[str]) -> List[FunctionRegistration]:
        """
        通过标签查找功能
        
        Args:
            tags: 标签列表
            
        Returns:
            List[FunctionRegistration]: 匹配的功能列表
        """
        result_ids = set()
        for tag in tags:
            if tag in self._tag_index:
                result_ids.update(self._tag_index[tag])
        
        return [self._functions[fid] for fid in result_ids if fid in self._functions]
    
    def find_by_type(self, function_type: FunctionType) -> List[FunctionRegistration]:
        """
        通过类型查找功能
        
        Args:
            function_type: 功能类型
            
        Returns:
            List[FunctionRegistration]: 匹配的功能列表
        """
        if function_type not in self._type_index:
            return []
        
        return [self._functions[fid] for fid in self._type_index[function_type] if fid in self._functions]
    
    def search(
        self,
        query: str = None,
        function_type: FunctionType = None,
        tags: List[str] = None,
        status: RegistrationStatus = None
    ) -> List[FunctionRegistration]:
        """
        搜索功能
        
        Args:
            query: 搜索关键词
            function_type: 功能类型
            tags: 标签
            status: 状态
            
        Returns:
            List[FunctionRegistration]: 匹配的功能列表
        """
        results = list(self._functions.values())
        
        # 按关键词过滤
        if query:
            query_lower = query.lower()
            results = [
                r for r in results
                if query_lower in r.metadata.function_name.lower()
                or query_lower in r.metadata.description.lower()
                or any(query_lower in alias.lower() for alias in r.metadata.aliases)
            ]
        
        # 按类型过滤
        if function_type:
            results = [r for r in results if r.metadata.function_type == function_type]
        
        # 按标签过滤
        if tags:
            results = [r for r in results if any(tag in r.metadata.tags for tag in tags)]
        
        # 按状态过滤
        if status:
            results = [r for r in results if r.metadata.status == status]
        
        return results
    
    async def execute(
        self,
        function_id_or_name: str,
        params: Dict[str, Any] = None
    ) -> Any:
        """
        执行功能
        
        Args:
            function_id_or_name: 功能ID或名称
            params: 执行参数
            
        Returns:
            Any: 执行结果
        """
        # 查找功能
        registration = self.get(function_id_or_name)
        if not registration:
            # 尝试通过名称查找
            registration = self.get_by_name(function_id_or_name)
        
        if not registration:
            raise ValueError(f"Function not found: {function_id_or_name}")
        
        if registration.metadata.status != RegistrationStatus.ACTIVE:
            raise ValueError(f"Function is not active: {function_id_or_name}")
        
        params = params or {}
        start_time = datetime.now()
        error = None
        result = None
        
        try:
            # 执行前钩子
            can_execute, error_msg = await self.before_execute(registration, params)
            if not can_execute:
                raise PermissionError(f"Execution not allowed: {error_msg}")
            
            # 执行功能
            result = await self._execute_handler(registration.handler, params)
            
        except Exception as e:
            error = str(e)
            logger.exception(f"Function execution error: {function_id_or_name}")
            raise
        
        finally:
            # 计算执行时间
            end_time = datetime.now()
            execution_time_ms = int((end_time - start_time).total_seconds() * 1000)
            
            # 记录执行
            registration.record_execution(
                success=error is None,
                execution_time_ms=execution_time_ms
            )
            registration.last_execution_result = result
            
            # 执行后钩子
            await self.after_execute(registration, params, result, error)
        
        return result
    
    async def _execute_handler(
        self,
        handler: Callable,
        params: Dict[str, Any]
    ) -> Any:
        """执行处理函数"""
        import asyncio
        from inspect import signature
        
        sig = signature(handler)
        
        # 检查是否为异步函数
        if asyncio.iscoroutinefunction(handler):
            # 异步函数
            if len(sig.parameters) == 0:
                return await handler()
            else:
                return await handler(**params)
        else:
            # 同步函数
            if len(sig.parameters) == 0:
                return handler()
            else:
                return handler(**params)
    
    def list_functions(
        self,
        function_type: FunctionType = None,
        status: RegistrationStatus = None,
        include_inactive: bool = True
    ) -> List[FunctionMetadata]:
        """
        列出所有功能
        
        Args:
            function_type: 功能类型筛选
            status: 状态筛选
            include_inactive: 是否包含未激活的
            
        Returns:
            List[FunctionMetadata]: 功能元数据列表
        """
        functions = list(self._functions.values())
        
        if function_type:
            functions = [f for f in functions if f.metadata.function_type == function_type]
        
        if status:
            functions = [f for f in functions if f.metadata.status == status]
        elif not include_inactive:
            functions = [f for f in functions if f.metadata.status == RegistrationStatus.ACTIVE]
        
        return [f.metadata for f in functions]
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息
        
        Returns:
            Dict[str, Any]: 统计信息
        """
        total = len(self._functions)
        active = sum(1 for f in self._functions.values() if f.metadata.status == RegistrationStatus.ACTIVE)
        inactive = sum(1 for f in self._functions.values() if f.metadata.status == RegistrationStatus.INACTIVE)
        deprecated = sum(1 for f in self._functions.values() if f.metadata.status == RegistrationStatus.DEPRECATED)
        
        total_executions = sum(f.execution_count for f in self._functions.values())
        total_success = sum(f.success_count for f in self._functions.values())
        
        return {
            "total_functions": total,
            "active_functions": active,
            "inactive_functions": inactive,
            "deprecated_functions": deprecated,
            "total_executions": total_executions,
            "total_success": total_success,
            "overall_success_rate": round((total_success / total_executions) * 100, 2) if total_executions > 0 else 0
        }
    
    def _build_indices(self, registration: FunctionRegistration) -> None:
        """构建索引"""
        metadata = registration.metadata
        
        # 名称索引
        self._name_index[metadata.function_name] = metadata.function_id
        
        # 别名索引
        for alias in metadata.aliases:
            self._alias_index[alias] = metadata.function_id
        
        # 标签索引
        for tag in metadata.tags:
            if tag not in self._tag_index:
                self._tag_index[tag] = set()
            self._tag_index[tag].add(metadata.function_id)
        
        # 类型索引
        if metadata.function_type not in self._type_index:
            self._type_index[metadata.function_type] = set()
        self._type_index[metadata.function_type].add(metadata.function_id)
    
    def _remove_indices(self, registration: FunctionRegistration) -> None:
        """移除索引"""
        metadata = registration.metadata
        
        # 名称索引
        if metadata.function_name in self._name_index:
            del self._name_index[metadata.function_name]
        
        # 别名索引
        for alias in metadata.aliases:
            if alias in self._alias_index:
                del self._alias_index[alias]
        
        # 标签索引
        for tag in metadata.tags:
            if tag in self._tag_index:
                self._tag_index[tag].discard(metadata.function_id)
        
        # 类型索引
        if metadata.function_type in self._type_index:
            self._type_index[metadata.function_type].discard(metadata.function_id)


class DefaultFunctionRegistry(DynamicFunctionRegistry):
    """
    默认功能注册表实现
    """
    
    async def before_execute(
        self,
        registration: FunctionRegistration,
        params: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """执行前钩子 - 默认实现"""
        return True, None
    
    async def after_execute(
        self,
        registration: FunctionRegistration,
        params: Dict[str, Any],
        result: Any,
        error: Optional[str]
    ) -> None:
        """执行后钩子 - 默认实现"""
        pass


# 全局服务实例
function_registry = DefaultFunctionRegistry()
