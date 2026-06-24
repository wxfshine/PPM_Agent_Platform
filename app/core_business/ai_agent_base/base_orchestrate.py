"""
AI任务编排抽象服务
提供AI任务编排的基础框架
"""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any, Callable
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
from loguru import logger
import uuid


class TaskType(str, Enum):
    """任务类型枚举"""
    CODE_GENERATION = "code_generation"      # 代码生成
    CODE_REVIEW = "code_review"              # 代码审查
    TEST_GENERATION = "test_generation"      # 测试生成
    DOCUMENTATION = "documentation"          # 文档生成
    DATA_ANALYSIS = "data_analysis"         # 数据分析
    PROCESS_OPTIMIZATION = "process_optimization"  # 流程优化
    RISK_ASSESSMENT = "risk_assessment"      # 风险评估
    DECISION_SUPPORT = "decision_support"    # 决策支持
    CUSTOM = "custom"                        # 自定义


class TaskStatus(str, Enum):
    """任务状态枚举"""
    PENDING = "pending"      # 待处理
    RUNNING = "running"      # 运行中
    COMPLETED = "completed"  # 已完成
    FAILED = "failed"       # 失败
    CANCELLED = "cancelled" # 已取消


@dataclass
class TaskContext:
    """
    任务上下文
    包含任务执行所需的所有信息
    """
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    task_type: TaskType = TaskType.CUSTOM
    project_id: Optional[str] = None
    iteration_id: Optional[str] = None
    user_id: Optional[str] = None
    
    # 输入数据
    input_data: Dict[str, Any] = field(default_factory=dict)
    
    # 上下文数据
    context_data: Dict[str, Any] = field(default_factory=dict)
    
    # 执行信息
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    # 依赖任务
    dependencies: List[str] = field(default_factory=list)
    
    # 回调函数
    callbacks: Dict[str, Callable] = field(default_factory=dict)
    
    def add_context(self, key: str, value: Any) -> None:
        """添加上下文数据"""
        self.context_data[key] = value
    
    def get_context(self, key: str, default: Any = None) -> Any:
        """获取上下文数据"""
        return self.context_data.get(key, default)
    
    def add_dependency(self, task_id: str) -> None:
        """添加依赖任务"""
        if task_id not in self.dependencies:
            self.dependencies.append(task_id)


@dataclass
class OrchestrationResult:
    """
    编排结果
    包含任务执行的结果信息
    """
    task_id: str
    status: TaskStatus
    task_type: TaskType
    
    # 输出数据
    output_data: Dict[str, Any] = field(default_factory=dict)
    
    # 错误信息
    error: Optional[str] = None
    error_details: Optional[Dict[str, Any]] = None
    
    # 执行信息
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    execution_time_ms: int = 0
    
    # 元数据
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    # 子任务结果
    sub_results: List["OrchestrationResult"] = field(default_factory=list)
    
    def add_sub_result(self, result: "OrchestrationResult") -> None:
        """添加子任务结果"""
        self.sub_results.append(result)
    
    def is_success(self) -> bool:
        """是否成功"""
        return self.status == TaskStatus.COMPLETED
    
    def is_failed(self) -> bool:
        """是否失败"""
        return self.status == TaskStatus.FAILED


class BaseOrchestrateService(ABC):
    """
    AI任务编排抽象服务基类
    
    提供统一的AI任务编排框架，支持：
    - 任务创建和调度
    - 任务依赖管理
    - 执行状态跟踪
    - 结果聚合和返回
    """
    
    def __init__(self):
        self.name = self.__class__.__name__
        self._tasks: Dict[str, TaskContext] = {}
        self._results: Dict[str, OrchestrationResult] = {}
        self._handlers: Dict[TaskType, Callable] = {}
        self._middleware: List[Callable] = []
    
    @abstractmethod
    async def execute_task(
        self,
        context: TaskContext
    ) -> OrchestrationResult:
        """
        执行任务
        
        Args:
            context: 任务上下文
            
        Returns:
            OrchestrationResult: 任务执行结果
        """
        pass
    
    @abstractmethod
    async def validate_input(
        self,
        context: TaskContext
    ) -> tuple[bool, Optional[str]]:
        """
        验证输入
        
        Args:
            context: 任务上下文
            
        Returns:
            tuple: (是否有效, 错误信息)
        """
        pass
    
    def register_handler(
        self,
        task_type: TaskType,
        handler: Callable
    ) -> None:
        """
        注册任务处理器
        
        Args:
            task_type: 任务类型
            handler: 处理函数
        """
        self._handlers[task_type] = handler
        logger.info(f"Registered handler for task type: {task_type.value}")
    
    def add_middleware(
        self,
        middleware: Callable
    ) -> None:
        """
        添加中间件
        
        Args:
            middleware: 中间件函数
        """
        self._middleware.append(middleware)
    
    async def create_task(
        self,
        task_type: TaskType,
        input_data: Dict[str, Any],
        project_id: str = None,
        iteration_id: str = None,
        user_id: str = None,
        dependencies: List[str] = None
    ) -> TaskContext:
        """
        创建任务
        
        Args:
            task_type: 任务类型
            input_data: 输入数据
            project_id: 项目ID
            iteration_id: 迭代ID
            user_id: 用户ID
            dependencies: 依赖任务ID列表
            
        Returns:
            TaskContext: 任务上下文
        """
        context = TaskContext(
            task_type=task_type,
            project_id=project_id,
            iteration_id=iteration_id,
            user_id=user_id,
            input_data=input_data,
            dependencies=dependencies or []
        )
        
        self._tasks[context.task_id] = context
        logger.info(f"Task created: {context.task_id}, type: {task_type.value}")
        
        return context
    
    async def execute_task_with_handling(
        self,
        context: TaskContext
    ) -> OrchestrationResult:
        """
        带错误处理的执行任务
        
        Args:
            context: 任务上下文
            
        Returns:
            OrchestrationResult: 任务执行结果
        """
        result = OrchestrationResult(
            task_id=context.task_id,
            status=TaskStatus.PENDING,
            task_type=context.task_type,
            started_at=datetime.now()
        )
        
        try:
            # 验证输入
            is_valid, error_msg = await self.validate_input(context)
            if not is_valid:
                result.status = TaskStatus.FAILED
                result.error = error_msg
                return result
            
            # 执行中间件
            for middleware in self._middleware:
                context = await middleware(context)
                if context is None:
                    result.status = TaskStatus.FAILED
                    result.error = "Middleware returned None"
                    return result
            
            # 执行任务
            result = await self.execute_task(context)
            
        except Exception as e:
            logger.exception(f"Task execution failed: {context.task_id}")
            result.status = TaskStatus.FAILED
            result.error = str(e)
            result.error_details = {
                "exception_type": type(e).__name__,
                "traceback": str(e)
            }
        
        finally:
            result.completed_at = datetime.now()
            if result.started_at:
                result.execution_time_ms = int(
                    (result.completed_at - result.started_at).total_seconds() * 1000
                )
            self._results[context.task_id] = result
        
        return result
    
    async def orchestrate_workflow(
        self,
        tasks: List[TaskContext]
    ) -> List[OrchestrationResult]:
        """
        编排工作流
        
        Args:
            tasks: 任务列表
            
        Returns:
            List[OrchestrationResult]: 执行结果列表
        """
        results = []
        
        # 构建依赖图
        task_map = {t.task_id: t for t in tasks}
        completed_ids = set()
        
        while tasks:
            # 找出可以执行的任务（依赖已满足）
            executable = []
            remaining = []
            
            for task in tasks:
                deps_satisfied = all(dep_id in completed_ids for dep_id in task.dependencies)
                if deps_satisfied:
                    executable.append(task)
                else:
                    remaining.append(task)
            
            if not executable:
                # 无法执行任何任务，可能是循环依赖
                for task in remaining:
                    result = OrchestrationResult(
                        task_id=task.task_id,
                        status=TaskStatus.FAILED,
                        task_type=task.task_type,
                        error="Circular dependency detected"
                    )
                    results.append(result)
                break
            
            # 执行可执行的任务
            for task in executable:
                result = await self.execute_task_with_handling(task)
                results.append(result)
                
                if result.is_success():
                    completed_ids.add(task.task_id)
                else:
                    # 如果有任务失败，可以选择停止或继续
                    logger.warning(f"Task {task.task_id} failed, continuing workflow")
            
            tasks = remaining
        
        return results
    
    async def get_task_result(
        self,
        task_id: str
    ) -> Optional[OrchestrationResult]:
        """
        获取任务结果
        
        Args:
            task_id: 任务ID
            
        Returns:
            Optional[OrchestrationResult]: 任务结果
        """
        return self._results.get(task_id)
    
    async def cancel_task(self, task_id: str) -> bool:
        """
        取消任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            bool: 是否成功取消
        """
        if task_id in self._tasks:
            context = self._tasks[task_id]
            
            if task_id in self._results:
                result = self._results[task_id]
                if result.status in [TaskStatus.COMPLETED, TaskStatus.FAILED]:
                    return False  # 无法取消已结束的任务
            
            # 创建取消结果
            result = OrchestrationResult(
                task_id=task_id,
                status=TaskStatus.CANCELLED,
                task_type=context.task_type,
                completed_at=datetime.now()
            )
            self._results[task_id] = result
            logger.info(f"Task cancelled: {task_id}")
            return True
        
        return False
    
    def get_task_status(self, task_id: str) -> Optional[TaskStatus]:
        """
        获取任务状态
        
        Args:
            task_id: 任务ID
            
        Returns:
            Optional[TaskStatus]: 任务状态
        """
        if task_id in self._results:
            return self._results[task_id].status
        if task_id in self._tasks:
            return TaskStatus.PENDING
        return None


class TaskOrchestrateService(BaseOrchestrateService):
    """
    任务编排服务实现
    
    具体实现AI任务编排逻辑
    """
    
    def __init__(self):
        super().__init__()
        self._llm_engine = None  # LLM引擎引用
    
    def set_llm_engine(self, engine: Any) -> None:
        """设置LLM引擎"""
        self._llm_engine = engine
    
    async def validate_input(
        self,
        context: TaskContext
    ) -> tuple[bool, Optional[str]]:
        """验证输入"""
        if not context.input_data:
            return False, "Input data is required"
        
        if context.task_type == TaskType.CODE_GENERATION:
            if "specification" not in context.input_data:
                return False, "Code generation requires 'specification' in input"
        
        elif context.task_type == TaskType.CODE_REVIEW:
            if "code" not in context.input_data:
                return False, "Code review requires 'code' in input"
        
        elif context.task_type == TaskType.TEST_GENERATION:
            if "code" not in context.input_data:
                return False, "Test generation requires 'code' in input"
        
        return True, None
    
    async def execute_task(
        self,
        context: TaskContext
    ) -> OrchestrationResult:
        """执行任务"""
        result = OrchestrationResult(
            task_id=context.task_id,
            status=TaskStatus.RUNNING,
            task_type=context.task_type,
            started_at=datetime.now()
        )
        
        try:
            # 根据任务类型执行不同的处理逻辑
            if context.task_type == TaskType.CODE_GENERATION:
                result = await self._generate_code(context, result)
            elif context.task_type == TaskType.CODE_REVIEW:
                result = await self._review_code(context, result)
            elif context.task_type == TaskType.TEST_GENERATION:
                result = await self._generate_tests(context, result)
            elif context.task_type == TaskType.RISK_ASSESSMENT:
                result = await self._assess_risk(context, result)
            else:
                result = await self._handle_custom_task(context, result)
            
            result.status = TaskStatus.COMPLETED
            
        except Exception as e:
            result.status = TaskStatus.FAILED
            result.error = str(e)
            logger.exception(f"Task execution error: {context.task_id}")
        
        return result
    
    async def _generate_code(
        self,
        context: TaskContext,
        result: OrchestrationResult
    ) -> OrchestrationResult:
        """代码生成"""
        # TODO: 集成LLM引擎进行代码生成
        specification = context.input_data.get("specification", "")
        
        result.output_data = {
            "generated_code": f"# Generated code based on: {specification}",
            "language": context.input_data.get("language", "python"),
            "confidence": 0.85
        }
        
        return result
    
    async def _review_code(
        self,
        context: TaskContext,
        result: OrchestrationResult
    ) -> OrchestrationResult:
        """代码审查"""
        # TODO: 集成LLM引擎进行代码审查
        code = context.input_data.get("code", "")
        
        result.output_data = {
            "issues": [],
            "suggestions": [],
            "score": 85
        }
        
        return result
    
    async def _generate_tests(
        self,
        context: TaskContext,
        result: OrchestrationResult
    ) -> OrchestrationResult:
        """测试生成"""
        # TODO: 集成LLM引擎生成测试
        code = context.input_data.get("code", "")
        
        result.output_data = {
            "test_code": f"# Generated tests for: {code[:100]}...",
            "coverage": 80
        }
        
        return result
    
    async def _assess_risk(
        self,
        context: TaskContext,
        result: OrchestrationResult
    ) -> OrchestrationResult:
        """风险评估"""
        # TODO: 集成LLM引擎进行风险评估
        project_id = context.project_id
        
        result.output_data = {
            "risk_level": "medium",
            "risk_factors": [],
            "recommendations": []
        }
        
        return result
    
    async def _handle_custom_task(
        self,
        context: TaskContext,
        result: OrchestrationResult
    ) -> OrchestrationResult:
        """处理自定义任务"""
        # 检查是否有注册的自定义处理器
        if context.task_type in self._handlers:
            handler = self._handlers[context.task_type]
            result = await handler(context, result)
        else:
            result.output_data = {
                "message": "Custom task processed without specific handler"
            }
        
        return result


# 全局服务实例
task_orchestrate_service = TaskOrchestrateService()
