"""
节点状态机
管理节点状态转换、自动触发动作
"""
from typing import Dict, List, Any, Optional, Callable
from enum import Enum
from datetime import datetime
from loguru import logger

from app.data_processing.rule_engine.rule_engine_base import (
    BaseRuleEngine,
    Rule,
    RuleCondition,
    RuleType,
    RulePriority,
    RuleResult
)
from app.persistence.models.core_model import NodeStatus


class NodeStateMachine(BaseRuleEngine):
    """
    节点状态机
    管理节点状态转换规则和自动动作
    """
    
    # 允许的状态转换
    ALLOWED_TRANSITIONS = {
        NodeStatus.NOT_STARTED: [NodeStatus.PREPARING, NodeStatus.IN_PROGRESS],
        NodeStatus.PREPARING: [NodeStatus.IN_PROGRESS, NodeStatus.BLOCKED],
        NodeStatus.IN_PROGRESS: [NodeStatus.COMPLETED, NodeStatus.BLOCKED, NodeStatus.ERROR],
        NodeStatus.COMPLETED: [],  # 终态
        NodeStatus.ERROR: [NodeStatus.IN_PROGRESS, NodeStatus.BLOCKED],
        NodeStatus.BLOCKED: [NodeStatus.IN_PROGRESS, NodeStatus.ERROR],
    }
    
    # 状态颜色映射
    STATUS_COLORS = {
        NodeStatus.NOT_STARTED: "#808080",  # 灰色
        NodeStatus.PREPARING: "#808080",     # 灰色
        NodeStatus.IN_PROGRESS: "#0078D4",  # 蓝色
        NodeStatus.COMPLETED: "#107C10",    # 绿色
        NodeStatus.ERROR: "#FF8C00",        # 橙色
        NodeStatus.BLOCKED: "#E81123",      # 红色
    }
    
    def __init__(self):
        super().__init__()
        self._init_default_rules()
        self._register_action_handlers()
    
    def _init_default_rules(self):
        """初始化默认规则"""
        # 自动开始规则
        self.register_rule(Rule(
            rule_id="auto_start_on_assignee",
            rule_name="分配负责人后自动开始",
            rule_type=RuleType.TRANSITION,
            priority=RulePriority.MEDIUM,
            conditions=[
                RuleCondition(field="assignee", operator="is_not_null", value=True),
                RuleCondition(field="current_status", operator="eq", value=NodeStatus.NOT_STARTED.value),
            ],
            actions=[
                {"type": "change_status", "params": {"new_status": NodeStatus.IN_PROGRESS.value}},
                {"type": "set_actual_start_time", "params": {"time": "now"}},
            ]
        ))
        
        # 超期自动阻塞规则
        self.register_rule(Rule(
            rule_id="auto_block_on_overdue",
            rule_name="超期自动阻塞",
            rule_type=RuleType.TRANSITION,
            priority=RulePriority.HIGH,
            conditions=[
                RuleCondition(field="plan_end_time", operator="lt", value="now"),
                RuleCondition(field="current_status", operator="in", value=[NodeStatus.IN_PROGRESS.value, NodeStatus.PREPARING.value]),
            ],
            actions=[
                {"type": "change_status", "params": {"new_status": NodeStatus.BLOCKED.value}},
                {"type": "send_notification", "params": {"type": "overdue_alert", "level": "high"}},
            ]
        ))
        
        # 完成时更新实际结束时间
        self.register_rule(Rule(
            rule_id="set_end_time_on_complete",
            rule_name="完成时设置结束时间",
            rule_type=RuleType.TRANSITION,
            priority=RulePriority.MEDIUM,
            conditions=[
                RuleCondition(field="current_status", operator="ne", value=NodeStatus.COMPLETED.value),
                RuleCondition(field="new_status", operator="eq", value=NodeStatus.COMPLETED.value),
            ],
            actions=[
                {"type": "set_actual_end_time", "params": {"time": "now"}},
                {"type": "record_status_history", "params": {}},
            ]
        ))
        
        # SLA预警规则
        self.register_rule(Rule(
            rule_id="sla_warning",
            rule_name="SLA预警",
            rule_type=RuleType.NOTIFICATION,
            priority=RulePriority.HIGH,
            conditions=[
                RuleCondition(field="remaining_hours", operator="lt", value=24),
                RuleCondition(field="current_status", operator="in", value=[NodeStatus.IN_PROGRESS.value, NodeStatus.PREPARING.value]),
            ],
            actions=[
                {"type": "send_notification", "params": {"type": "sla_warning", "level": "medium"}},
            ]
        ))
        
        logger.info(f"Initialized {len(self.rules)} default state machine rules")
    
    def _register_action_handlers(self):
        """注册动作处理器"""
        self.register_action_handler("change_status", self._action_change_status)
        self.register_action_handler("set_actual_start_time", self._action_set_start_time)
        self.register_action_handler("set_actual_end_time", self._action_set_end_time)
        self.register_action_handler("send_notification", self._action_send_notification)
        self.register_action_handler("record_status_history", self._action_record_history)
    
    def can_transition(self, from_status: NodeStatus, to_status: NodeStatus) -> bool:
        """
        检查状态转换是否允许
        
        Args:
            from_status: 原状态
            to_status: 目标状态
            
        Returns:
            bool: 是否允许
        """
        if from_status == to_status:
            return True
        
        allowed = self.ALLOWED_TRANSITIONS.get(from_status, [])
        return to_status in allowed
    
    def get_allowed_transitions(self, current_status: NodeStatus) -> List[NodeStatus]:
        """获取允许的目标状态"""
        return self.ALLOWED_TRANSITIONS.get(current_status, [])
    
    def get_status_color(self, status: NodeStatus) -> str:
        """获取状态颜色"""
        return self.STATUS_COLORS.get(status, "#808080")
    
    async def transition(
        self,
        node_id: str,
        target_status: NodeStatus,
        context: Dict[str, Any],
        reason: str = None
    ) -> bool:
        """
        执行状态转换
        
        Args:
            node_id: 节点ID
            target_status: 目标状态
            context: 上下文数据
            reason: 转换原因
            
        Returns:
            bool: 是否转换成功
        """
        current_status = context.get("current_status")
        
        if isinstance(current_status, str):
            current_status = NodeStatus(current_status)
        
        # 检查是否允许转换
        if not self.can_transition(current_status, target_status):
            logger.warning(
                f"Invalid transition for node {node_id}: "
                f"{current_status.value} -> {target_status.value}"
            )
            return False
        
        # 添加转换信息到上下文
        context["node_id"] = node_id
        context["previous_status"] = current_status.value if current_status else None
        context["new_status"] = target_status.value
        context["transition_reason"] = reason
        context["transition_time"] = datetime.now()
        
        # 处理状态转换规则
        results = await self.process(context)
        
        # 检查是否有执行成功的动作
        for result in results:
            if result.executed:
                logger.info(f"Node {node_id} transitioned: {current_status.value} -> {target_status.value}")
                return True
        
        return True  # 即使没有规则匹配，也允许直接转换
    
    # ========== 动作处理器 ==========
    
    async def _action_change_status(
        self, 
        context: Dict[str, Any], 
        params: Dict[str, Any]
    ) -> bool:
        """改变状态动作"""
        new_status = params.get("new_status")
        node_id = context.get("node_id")
        
        if not node_id:
            return False
        
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.process_node_repo import ProcessNodeRepository
            
            async with db_manager.get_session_factory()() as session:
                repo = ProcessNodeRepository()
                node = await repo.get_by_node_id(session, node_id)
                
                if node:
                    node.status = NodeStatus(new_status)
                    await session.commit()
                    logger.info(f"Node {node_id} status changed to {new_status}")
                    return True
                    
        except Exception as e:
            logger.error(f"Failed to change status: {str(e)}")
        
        return False
    
    async def _action_set_start_time(
        self, 
        context: Dict[str, Any], 
        params: Dict[str, Any]
    ) -> bool:
        """设置开始时间动作"""
        node_id = context.get("node_id")
        
        if not node_id:
            return False
        
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.process_node_repo import ProcessNodeRepository
            
            async with db_manager.get_session_factory()() as session:
                repo = ProcessNodeRepository()
                node = await repo.get_by_node_id(session, node_id)
                
                if node and node.actual_start_time is None:
                    node.actual_start_time = datetime.now()
                    await session.commit()
                    logger.info(f"Node {node_id} start time set")
                    return True
                    
        except Exception as e:
            logger.error(f"Failed to set start time: {str(e)}")
        
        return False
    
    async def _action_set_end_time(
        self, 
        context: Dict[str, Any], 
        params: Dict[str, Any]
    ) -> bool:
        """设置结束时间动作"""
        node_id = context.get("node_id")
        
        if not node_id:
            return False
        
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.process_node_repo import ProcessNodeRepository
            
            async with db_manager.get_session_factory()() as session:
                repo = ProcessNodeRepository()
                node = await repo.get_by_node_id(session, node_id)
                
                if node and node.actual_end_time is None:
                    node.actual_end_time = datetime.now()
                    await session.commit()
                    logger.info(f"Node {node_id} end time set")
                    return True
                    
        except Exception as e:
            logger.error(f"Failed to set end time: {str(e)}")
        
        return False
    
    async def _action_send_notification(
        self, 
        context: Dict[str, Any], 
        params: Dict[str, Any]
    ) -> bool:
        """发送通知动作"""
        notification_type = params.get("type")
        level = params.get("level", "info")
        node_id = context.get("node_id")
        
        logger.warning(
            f"Notification: type={notification_type}, level={level}, node={node_id}"
        )
        
        # TODO: 实现真正的通知发送（邮件、钉钉等）
        return True
    
    async def _action_record_history(
        self, 
        context: Dict[str, Any], 
        params: Dict[str, Any]
    ) -> bool:
        """记录状态历史动作"""
        node_id = context.get("node_id")
        previous_status = context.get("previous_status")
        new_status = context.get("new_status")
        reason = context.get("transition_reason")
        
        if not node_id:
            return False
        
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.models.core_model import NodeStatusHistoryModel
            
            async with db_manager.get_session_factory()() as session:
                history = NodeStatusHistoryModel(
                    node_id=node_id,
                    old_status=previous_status,
                    new_status=new_status,
                    change_reason=reason
                )
                session.add(history)
                await session.commit()
                logger.info(f"Status history recorded for node {node_id}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to record history: {str(e)}")
        
        return False


# 全局节点状态机实例
node_state_machine = NodeStateMachine()
