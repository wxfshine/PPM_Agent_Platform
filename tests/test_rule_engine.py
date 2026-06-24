"""
规则引擎测试
"""
import pytest
from unittest.mock import MagicMock, AsyncMock


class TestRuleEngine:
    """规则引擎测试"""
    
    def test_condition_operators(self):
        """测试条件操作符"""
        from app.data_processing.rule_engine.rule_engine_base import BaseRuleEngine, RuleCondition
        
        engine = BaseRuleEngine()
        
        # 相等
        condition = RuleCondition(field="status", operator="eq", value="active")
        context = {"status": "active"}
        assert engine.evaluate_condition(condition, context)
        
        # 不等于
        condition = RuleCondition(field="status", operator="ne", value="completed")
        assert engine.evaluate_condition(condition, context)
        
        # 大于
        condition = RuleCondition(field="count", operator="gt", value=5)
        context = {"count": 10}
        assert engine.evaluate_condition(condition, context)
        
        # 包含
        condition = RuleCondition(field="name", operator="contains", value="test")
        context = {"name": "this is a test"}
        assert engine.evaluate_condition(condition, context)
    
    def test_nested_field_access(self):
        """测试嵌套字段访问"""
        from app.data_processing.rule_engine.rule_engine_base import BaseRuleEngine, RuleCondition
        
        engine = BaseRuleEngine()
        
        condition = RuleCondition(field="node.status", operator="eq", value="active")
        context = {
            "node": {
                "status": "active",
                "name": "test_node"
            }
        }
        
        assert engine.evaluate_condition(condition, context)
    
    def test_rule_matching_and_logic(self):
        """测试规则匹配与逻辑"""
        from app.data_processing.rule_engine.rule_engine_base import (
            BaseRuleEngine, Rule, RuleCondition, RuleType, RulePriority
        )
        
        engine = BaseRuleEngine()
        
        rule = Rule(
            rule_id="test_rule",
            rule_name="测试规则",
            rule_type=RuleType.CONDITION,
            priority=RulePriority.MEDIUM,
            conditions=[
                RuleCondition(field="status", operator="eq", value="active"),
                RuleCondition(field="count", operator="gt", value=0)
            ],
            condition_logic="AND"
        )
        
        engine.register_rule(rule)
        
        # 匹配
        context = {"status": "active", "count": 5}
        assert engine.match_rule(rule, context)
        
        # 不匹配
        context = {"status": "active", "count": -1}
        assert not engine.match_rule(rule, context)
    
    def test_or_logic(self):
        """测试OR逻辑"""
        from app.data_processing.rule_engine.rule_engine_base import (
            BaseRuleEngine, Rule, RuleCondition, RuleType, RulePriority
        )
        
        engine = BaseRuleEngine()
        
        rule = Rule(
            rule_id="or_rule",
            rule_name="OR规则",
            rule_type=RuleType.CONDITION,
            priority=RulePriority.MEDIUM,
            conditions=[
                RuleCondition(field="type", operator="eq", value="A"),
                RuleCondition(field="type", operator="eq", value="B")
            ],
            condition_logic="OR"
        )
        
        engine.register_rule(rule)
        
        # 匹配第一个条件
        assert engine.match_rule(rule, {"type": "A"})
        
        # 匹配第二个条件
        assert engine.match_rule(rule, {"type": "B"})
        
        # 不匹配
        assert not engine.match_rule(rule, {"type": "C"})


class TestBaseCollector:
    """采集器基类测试"""
    
    @pytest.mark.asyncio
    async def test_collector_status(self):
        """测试采集器状态"""
        from app.common.base_collector import BaseDataCollector, CollectorConfig, CollectorResult
        
        class TestCollector(BaseDataCollector):
            async def collect(self):
                return CollectorResult(success=True, data=[])
            
            async def get_config(self):
                return self.config
        
        config = CollectorConfig(
            collector_name="test_collector",
            enabled=True,
            collect_interval=60
        )
        
        collector = TestCollector(config)
        status = collector.get_status()
        
        assert status["collector_name"] == "test_collector"
        assert status["enabled"] == True
        assert status["total_records"] == 0
        assert status["total_errors"] == 0
