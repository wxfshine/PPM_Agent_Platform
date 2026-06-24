"""
规则引擎基类
提供规则匹配和执行的基础框架
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from loguru import logger
import json


class RuleType(str, Enum):
    """规则类型"""
    CONDITION = "condition"           # 条件规则
    ACTION = "action"                 # 执行规则
    TRANSITION = "transition"         # 状态转换规则
    VALIDATION = "validation"         # 验证规则
    NOTIFICATION =notification"       # 通知规则


class RulePriority(str, Enum):
    """规则优先级"""
    HIGH = "high"        # 高优先级
    MEDIUM = "medium"    # 中优先级
    LOW = "low"          # 低优先级


@dataclass
class RuleCondition:
    """规则条件"""
    field: str                    # 字段名
    operator: str                 # 操作符 (eq, ne, gt, lt, in, not_in, contains, etc.)
    value: Any                    # 比较值
    

@dataclass
class Rule:
    """规则定义"""
    rule_id: str
    rule_name: str
    rule_type: RuleType
    priority: RulePriority = RulePriority.MEDIUM
    conditions: List[RuleCondition] = field(default_factory=list)
    condition_logic: str = "AND"  # AND / OR
    actions: List[Dict[str, Any]] = field(default_factory=list)
    enabled: bool = True
    description: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "rule_name": self.rule_name,
            "rule_type": self.rule_type.value,
            "priority": self.priority.value,
            "conditions": [{"field": c.field, "operator": c.operator, "value": c.value} for c in self.conditions],
            "condition_logic": self.condition_logic,
            "actions": self.actions,
            "enabled": self.enabled
        }


@dataclass
class RuleResult:
    """规则执行结果"""
    rule_id: str
    matched: bool
    executed: bool
    action_results: List[Dict[str, Any]] = field(default_factory=list)
    error_message: Optional[str] = None
    execution_time: float = 0.0


class BaseRuleEngine(ABC):
    """
    规则引擎基类
    提供规则注册、匹配和执行的基础框架
    """
    
    def __init__(self):
        self.rules: Dict[str, Rule] = {}
        self.action_handlers: Dict[str, Callable] = {}
        logger.info(f"Rule engine initialized: {self.__class__.__name__}")
    
    def register_rule(self, rule: Rule) -> None:
        """
        注册规则
        
        Args:
            rule: 规则定义
        """
        self.rules[rule.rule_id] = rule
        logger.info(f"Rule registered: {rule.rule_id} - {rule.rule_name}")
    
    def unregister_rule(self, rule_id: str) -> bool:
        """
        注销规则
        
        Args:
            rule_id: 规则ID
            
        Returns:
            bool: 是否成功
        """
        if rule_id in self.rules:
            del self.rules[rule_id]
            logger.info(f"Rule unregistered: {rule_id}")
            return True
        return False
    
    def register_action_handler(self, action_type: str, handler: Callable) -> None:
        """
        注册动作处理器
        
        Args:
            action_type: 动作类型
            handler: 处理函数
        """
        self.action_handlers[action_type] = handler
        logger.info(f"Action handler registered: {action_type}")
    
    def evaluate_condition(self, condition: RuleCondition, context: Dict[str, Any]) -> bool:
        """
        评估单个条件
        
        Args:
            condition: 条件
            context: 上下文数据
            
        Returns:
            bool: 是否满足条件
        """
        field_value = self._get_field_value(context, condition.field)
        
        operators = {
            "eq": lambda fv, v: fv == v,
            "ne": lambda fv, v: fv != v,
            "gt": lambda fv, v: fv > v,
            "gte": lambda fv, v: fv >= v,
            "lt": lambda fv, v: fv < v,
            "lte": lambda fv, v: fv <= v,
            "in": lambda fv, v: fv in v if isinstance(v, list) else fv == v,
            "not_in": lambda fv, v: fv not in v if isinstance(v, list) else fv != v,
            "contains": lambda fv, v: v in fv if isinstance(fv, (str, list)) else False,
            "starts_with": lambda fv, v: str(fv).startswith(v) if fv else False,
            "ends_with": lambda fv, v: str(fv).endswith(v) if fv else False,
            "is_null": lambda fv, v: fv is None,
            "is_not_null": lambda fv, v: fv is not None,
            "exists": lambda fv, v: v if v else fv is not None,
        }
        
        op_func = operators.get(condition.operator)
        if not op_func:
            logger.warning(f"Unknown operator: {condition.operator}")
            return False
        
        try:
            return op_func(field_value, condition.value)
        except Exception as e:
            logger.error(f"Condition evaluation error: {str(e)}")
            return False
    
    def _get_field_value(self, context: Dict[str, Any], field: str) -> Any:
        """获取字段值，支持嵌套字段"""
        parts = field.split(".")
        value = context
        
        for part in parts:
            if isinstance(value, dict):
                value = value.get(part)
            elif hasattr(value, part):
                value = getattr(value, part)
            else:
                return None
        
        return value
    
    def match_rule(self, rule: Rule, context: Dict[str, Any]) -> bool:
        """
        匹配规则
        
        Args:
            rule: 规则
            context: 上下文数据
            
        Returns:
            bool: 是否匹配
        """
        if not rule.enabled:
            return False
        
        if rule.condition_logic == "AND":
            return all(self.evaluate_condition(c, context) for c in rule.conditions)
        else:  # OR
            return any(self.evaluate_condition(c, context) for c in rule.conditions)
    
    async def execute_rule(self, rule: Rule, context: Dict[str, Any]) -> RuleResult:
        """
        执行规则
        
        Args:
            rule: 规则
            context: 上下文数据
            
        Returns:
            RuleResult: 执行结果
        """
        import time
        start_time = time.time()
        
        result = RuleResult(
            rule_id=rule.rule_id,
            matched=False,
            executed=False
        )
        
        try:
            # 检查条件匹配
            if self.match_rule(rule, context):
                result.matched = True
                
                # 执行动作
                for action in rule.actions:
                    action_result = await self._execute_action(action, context)
                    result.action_results.append(action_result)
                
                result.executed = True
            else:
                logger.debug(f"Rule not matched: {rule.rule_id}")
                
        except Exception as e:
            result.error_message = str(e)
            logger.error(f"Rule execution error: {rule.rule_id} - {str(e)}")
        
        result.execution_time = time.time() - start_time
        return result
    
    async def _execute_action(self, action: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """执行单个动作"""
        action_type = action.get("type")
        action_params = action.get("params", {})
        
        handler = self.action_handlers.get(action_type)
        
        if handler:
            try:
                result = await handler(context, action_params)
                return {
                    "type": action_type,
                    "success": True,
                    "result": result
                }
            except Exception as e:
                return {
                    "type": action_type,
                    "success": False,
                    "error": str(e)
                }
        else:
            return {
                "type": action_type,
                "success": False,
                "error": f"No handler for action type: {action_type}"
            }
    
    async def process(self, context: Dict[str, Any]) -> List[RuleResult]:
        """
        处理上下文，匹配并执行所有适用规则
        
        Args:
            context: 上下文数据
            
        Returns:
            List[RuleResult]: 执行结果列表
        """
        results = []
        
        # 按优先级排序
        sorted_rules = sorted(
            self.rules.values(),
            key=lambda r: (
                0 if r.priority == RulePriority.HIGH else 
                1 if r.priority == RulePriority.MEDIUM else 2
            )
        )
        
        for rule in sorted_rules:
            if rule.enabled:
                result = await self.execute_rule(rule, context)
                if result.matched:
                    results.append(result)
        
        return results
    
    def get_rules(self, rule_type: RuleType = None, enabled_only: bool = True) -> List[Rule]:
        """获取规则列表"""
        rules = list(self.rules.values())
        
        if rule_type:
            rules = [r for r in rules if r.rule_type == rule_type]
        
        if enabled_only:
            rules = [r for r in rules if r.enabled]
        
        return rules
    
    def load_rules_from_json(self, rules_json: str) -> int:
        """从JSON加载规则"""
        try:
            rules_data = json.loads(rules_json)
            count = 0
            
            for rule_data in rules_data:
                conditions = [
                    RuleCondition(**c) for c in rule_data.get("conditions", [])
                ]
                
                rule = Rule(
                    rule_id=rule_data["rule_id"],
                    rule_name=rule_data["rule_name"],
                    rule_type=RuleType(rule_data["rule_type"]),
                    priority=RulePriority(rule_data.get("priority", "medium")),
                    conditions=conditions,
                    condition_logic=rule_data.get("condition_logic", "AND"),
                    actions=rule_data.get("actions", []),
                    enabled=rule_data.get("enabled", True),
                    description=rule_data.get("description", "")
                )
                
                self.register_rule(rule)
                count += 1
            
            logger.info(f"Loaded {count} rules from JSON")
            return count
            
        except Exception as e:
            logger.error(f"Failed to load rules from JSON: {str(e)}")
            return 0
