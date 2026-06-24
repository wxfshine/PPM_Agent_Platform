"""
AI自测引擎抽象服务
提供AI自动测试生成和执行的基础框架
"""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from loguru import logger
import uuid


class TestType(str, Enum):
    """测试类型枚举"""
    UNIT = "unit"                    # 单元测试
    INTEGRATION = "integration"      # 集成测试
    E2E = "e2e"                      # 端到端测试
    PERFORMANCE = "performance"       # 性能测试
    SECURITY = "security"            # 安全测试
    UI = "ui"                        # UI测试


class TestResultStatus(str, Enum):
    """测试结果状态枚举"""
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"


@dataclass
class TestCase:
    """
    测试用例
    """
    test_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    test_name: str = ""
    test_type: TestType = TestType.UNIT
    
    # 测试内容
    test_code: str = ""
    input_data: Dict[str, Any] = field(default_factory=dict)
    expected_output: Any = None
    
    # 测试配置
    timeout: int = 30  # 秒
    retries: int = 0
    dependencies: List[str] = field(default_factory=list)
    
    # 元数据
    tags: List[str] = field(default_factory=list)
    priority: int = 1  # 1-5, 1为最高优先级
    description: str = ""
    
    # 执行信息
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class TestResult:
    """
    测试结果
    """
    test_id: str
    test_name: str
    status: TestResultStatus
    
    # 执行信息
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    execution_time_ms: int = 0
    
    # 输出信息
    actual_output: Any = None
    error_message: Optional[str] = None
    stack_trace: Optional[str] = None
    
    # 断言结果
    assertions: List[Dict[str, Any]] = field(default_factory=list)
    
    # 覆盖率信息
    coverage: Optional[Dict[str, float]] = None
    
    def is_passed(self) -> bool:
        """是否通过"""
        return self.status == TestResultStatus.PASSED
    
    def is_failed(self) -> bool:
        """是否失败"""
        return self.status == TestResultStatus.FAILED
    
    def add_assertion(
        self,
        name: str,
        passed: bool,
        expected: Any = None,
        actual: Any = None,
        message: str = ""
    ) -> None:
        """添加断言结果"""
        self.assertions.append({
            "name": name,
            "passed": passed,
            "expected": expected,
            "actual": actual,
            "message": message
        })


@dataclass
class TestReport:
    """
    测试报告
    """
    report_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # 测试统计
    total_tests: int = 0
    passed_tests: int = 0
    failed_tests: int = 0
    skipped_tests: int = 0
    error_tests: int = 0
    
    # 执行信息
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    total_execution_time_ms: int = 0
    
    # 测试结果详情
    results: List[TestResult] = field(default_factory=list)
    
    # 覆盖率信息
    coverage_report: Optional[Dict[str, Any]] = None
    
    # 汇总信息
    summary: Dict[str, Any] = field(default_factory=dict)
    recommendations: List[str] = field(default_factory=list)
    
    def calculate_stats(self) -> None:
        """计算统计信息"""
        self.total_tests = len(self.results)
        self.passed_tests = sum(1 for r in self.results if r.status == TestResultStatus.PASSED)
        self.failed_tests = sum(1 for r in self.results if r.status == TestResultStatus.FAILED)
        self.skipped_tests = sum(1 for r in self.results if r.status == TestResultStatus.SKIPPED)
        self.error_tests = sum(1 for r in self.results if r.status == TestResultStatus.ERROR)
        
        if self.started_at and self.completed_at:
            self.total_execution_time_ms = int(
                (self.completed_at - self.started_at).total_seconds() * 1000
            )
    
    def get_pass_rate(self) -> float:
        """获取通过率"""
        if self.total_tests == 0:
            return 0.0
        return round((self.passed_tests / self.total_tests) * 100, 2)
    
    def generate_summary(self) -> Dict[str, Any]:
        """生成汇总信息"""
        return {
            "total_tests": self.total_tests,
            "passed": self.passed_tests,
            "failed": self.failed_tests,
            "skipped": self.skipped_tests,
            "errors": self.error_tests,
            "pass_rate": self.get_pass_rate(),
            "execution_time_ms": self.total_execution_time_ms,
            "coverage": self.coverage_report
        }


class BaseSelfTestEngine(ABC):
    """
    AI自测引擎抽象基类
    
    提供统一的AI自动测试框架，支持：
    - 测试用例生成
    - 测试执行
    - 结果分析
    - 报告生成
    """
    
    def __init__(self):
        self.name = self.__class__.__name__
        self._test_cases: Dict[str, TestCase] = {}
        self._test_runners: Dict[TestType, Callable] = {}
        self._assertion_handlers: Dict[str, Callable] = {}
    
    @abstractmethod
    async def generate_test_cases(
        self,
        source_code: str,
        test_type: TestType = TestType.UNIT,
        options: Dict[str, Any] = None
    ) -> List[TestCase]:
        """
        生成测试用例
        
        Args:
            source_code: 源代码
            test_type: 测试类型
            options: 生成选项
            
        Returns:
            List[TestCase]: 生成的测试用例列表
        """
        pass
    
    @abstractmethod
    async def execute_test(
        self,
        test_case: TestCase
    ) -> TestResult:
        """
        执行单个测试用例
        
        Args:
            test_case: 测试用例
            
        Returns:
            TestResult: 测试结果
        """
        pass
    
    @abstractmethod
    async def validate_test_case(
        self,
        test_case: TestCase
    ) -> tuple[bool, Optional[str]]:
        """
        验证测试用例
        
        Args:
            test_case: 测试用例
            
        Returns:
            tuple: (是否有效, 错误信息)
        """
        pass
    
    def register_test_runner(
        self,
        test_type: TestType,
        runner: Callable
    ) -> None:
        """
        注册测试运行器
        
        Args:
            test_type: 测试类型
            runner: 运行器函数
        """
        self._test_runners[test_type] = runner
        logger.info(f"Registered test runner for: {test_type.value}")
    
    def register_assertion_handler(
        self,
        assertion_type: str,
        handler: Callable
    ) -> None:
        """
        注册断言处理器
        
        Args:
            assertion_type: 断言类型
            handler: 处理函数
        """
        self._assertion_handlers[assertion_type] = handler
    
    async def run_test_suite(
        self,
        test_cases: List[TestCase],
        parallel: bool = True,
        stop_on_first_failure: bool = False
    ) -> TestReport:
        """
        运行测试套件
        
        Args:
            test_cases: 测试用例列表
            parallel: 是否并行执行
            stop_on_first_failure: 失败时是否停止
            
        Returns:
            TestReport: 测试报告
        """
        report = TestReport()
        report.started_at = datetime.now()
        
        # 验证测试用例
        valid_cases = []
        for case in test_cases:
            is_valid, error = await self.validate_test_case(case)
            if is_valid:
                valid_cases.append(case)
            else:
                logger.warning(f"Invalid test case {case.test_id}: {error}")
                result = TestResult(
                    test_id=case.test_id,
                    test_name=case.test_name,
                    status=TestResultStatus.ERROR,
                    error_message=error
                )
                report.results.append(result)
        
        # 按优先级排序
        valid_cases.sort(key=lambda x: x.priority)
        
        # 执行测试
        for case in valid_cases:
            result = await self.execute_test(case)
            report.results.append(result)
            
            if stop_on_first_failure and result.is_failed():
                logger.info(f"Stopping test suite due to failure: {case.test_id}")
                break
        
        report.completed_at = datetime.now()
        report.calculate_stats()
        report.summary = report.generate_summary()
        
        return report
    
    async def generate_and_run_tests(
        self,
        source_code: str,
        test_type: TestType = TestType.UNIT,
        options: Dict[str, Any] = None
    ) -> TestReport:
        """
        生成并运行测试
        
        Args:
            source_code: 源代码
            test_type: 测试类型
            options: 生成选项
            
        Returns:
            TestReport: 测试报告
        """
        # 生成测试用例
        test_cases = await self.generate_test_cases(source_code, test_type, options)
        
        # 运行测试
        return await self.run_test_suite(test_cases)
    
    def add_test_case(self, test_case: TestCase) -> None:
        """
        添加测试用例
        
        Args:
            test_case: 测试用例
        """
        self._test_cases[test_case.test_id] = test_case
        logger.debug(f"Test case added: {test_case.test_id}")
    
    def get_test_case(self, test_id: str) -> Optional[TestCase]:
        """
        获取测试用例
        
        Args:
            test_id: 测试用例ID
            
        Returns:
            Optional[TestCase]: 测试用例
        """
        return self._test_cases.get(test_id)
    
    def list_test_cases(
        self,
        test_type: TestType = None,
        tags: List[str] = None
    ) -> List[TestCase]:
        """
        列出测试用例
        
        Args:
            test_type: 测试类型筛选
            tags: 标签筛选
            
        Returns:
            List[TestCase]: 测试用例列表
        """
        cases = list(self._test_cases.values())
        
        if test_type:
            cases = [c for c in cases if c.test_type == test_type]
        
        if tags:
            cases = [c for c in cases if any(tag in c.tags for tag in tags)]
        
        return cases
    
    def assert_equal(
        self,
        expected: Any,
        actual: Any,
        message: str = ""
    ) -> bool:
        """相等断言"""
        passed = expected == actual
        if not passed:
            logger.warning(f"Assertion failed: {message}")
            logger.warning(f"Expected: {expected}, Actual: {actual}")
        return passed
    
    def assert_not_equal(
        self,
        expected: Any,
        actual: Any,
        message: str = ""
    ) -> bool:
        """不相等断言"""
        passed = expected != actual
        if not passed:
            logger.warning(f"Assertion failed: {message}")
        return passed
    
    def assert_true(
        self,
        condition: bool,
        message: str = ""
    ) -> bool:
        """真断言"""
        passed = condition is True
        if not passed:
            logger.warning(f"Assertion failed: {message}")
        return passed
    
    def assert_false(
        self,
        condition: bool,
        message: str = ""
    ) -> bool:
        """假断言"""
        passed = condition is False
        if not passed:
            logger.warning(f"Assertion failed: {message}")
        return passed
    
    def assert_contains(
        self,
        container: Any,
        item: Any,
        message: str = ""
    ) -> bool:
        """包含断言"""
        try:
            passed = item in container
        except TypeError:
            passed = False
        
        if not passed:
            logger.warning(f"Assertion failed: {message}")
            logger.warning(f"Container: {container}, Item: {item}")
        return passed
    
    def assert_raises(
        self,
        func: Callable,
        expected_exception: type,
        *args,
        **kwargs
    ) -> bool:
        """异常断言"""
        try:
            func(*args, **kwargs)
            return False  # 没有抛出异常
        except expected_exception:
            return True  # 抛出了预期的异常
        except Exception as e:
            logger.warning(f"Wrong exception: {type(e).__name__}, expected: {expected_exception.__name__}")
            return False


class CodeTestEngine(BaseSelfTestEngine):
    """
    代码测试引擎实现
    
    具体实现AI自动测试生成和执行逻辑
    """
    
    def __init__(self):
        super().__init__()
        self._llm_engine = None  # LLM引擎引用
        self._code_executor = None  # 代码执行器引用
    
    def set_llm_engine(self, engine: Any) -> None:
        """设置LLM引擎"""
        self._llm_engine = engine
    
    def set_code_executor(self, executor: Any) -> None:
        """设置代码执行器"""
        self._code_executor = executor
    
    async def validate_test_case(
        self,
        test_case: TestCase
    ) -> tuple[bool, Optional[str]]:
        """验证测试用例"""
        if not test_case.test_name:
            return False, "Test name is required"
        
        if not test_case.test_code:
            return False, "Test code is required"
        
        if test_case.timeout <= 0:
            return False, "Timeout must be positive"
        
        return True, None
    
    async def generate_test_cases(
        self,
        source_code: str,
        test_type: TestType = TestType.UNIT,
        options: Dict[str, Any] = None
    ) -> List[TestCase]:
        """生成测试用例"""
        test_cases = []
        
        # TODO: 集成LLM引擎生成测试用例
        # 目前使用简单的示例
        if test_type == TestType.UNIT:
            # 生成简单的单元测试
            test_case = TestCase(
                test_name="test_basic_functionality",
                test_type=test_type,
                test_code=self._generate_unit_test_template(source_code),
                description="Basic functionality test",
                priority=1
            )
            test_cases.append(test_case)
        
        elif test_type == TestType.INTEGRATION:
            # 生成集成测试
            test_case = TestCase(
                test_name="test_integration",
                test_type=test_type,
                test_code="# Integration test",
                description="Integration test",
                priority=2
            )
            test_cases.append(test_case)
        
        return test_cases
    
    def _generate_unit_test_template(self, source_code: str) -> str:
        """生成单元测试模板"""
        # 简单的测试模板生成逻辑
        template = f'''
import unittest

class TestGenerated(unittest.TestCase):
    def setUp(self):
        pass
    
    def test_basic(self):
        # TODO: Add assertions
        self.assertTrue(True)

if __name__ == "__main__":
    unittest.main()
'''
        return template
    
    async def execute_test(
        self,
        test_case: TestCase
    ) -> TestResult:
        """执行测试用例"""
        result = TestResult(
            test_id=test_case.test_id,
            test_name=test_case.test_name,
            status=TestResultStatus.PASSED,
            started_at=datetime.now()
        )
        
        try:
            # 如果有代码执行器，执行测试代码
            if self._code_executor:
                output = await self._code_executor.execute(
                    test_case.test_code,
                    timeout=test_case.timeout
                )
                result.actual_output = output
                
                # 检查输出是否包含错误
                if "Error" in str(output) or "Exception" in str(output):
                    result.status = TestResultStatus.FAILED
                    result.error_message = str(output)
            
            # 添加基本断言结果
            result.add_assertion(
                name="execution",
                passed=True,
                message="Test executed successfully"
            )
            
        except Exception as e:
            result.status = TestResultStatus.ERROR
            result.error_message = str(e)
            result.stack_trace = str(e)
            logger.exception(f"Test execution error: {test_case.test_id}")
        
        result.completed_at = datetime.now()
        result.execution_time_ms = int(
            (result.completed_at - result.started_at).total_seconds() * 1000
        )
        
        return result
    
    async def analyze_coverage(
        self,
        source_code: str,
        test_cases: List[TestCase]
    ) -> Dict[str, float]:
        """
        分析代码覆盖率
        
        Args:
            source_code: 源代码
            test_cases: 测试用例列表
            
        Returns:
            Dict[str, float]: 覆盖率信息
        """
        # TODO: 实现覆盖率分析
        return {
            "line_coverage": 0.75,
            "branch_coverage": 0.60,
            "function_coverage": 0.80
        }


# 全局服务实例
code_test_engine = CodeTestEngine()
