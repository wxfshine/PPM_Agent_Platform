"""
泳道图服务测试
"""
import pytest
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch


class TestSwimlaneService:
    """泳道图服务测试"""
    
    @pytest.fixture
    def mock_db_session(self):
        """模拟数据库会话"""
        session = AsyncMock()
        session.flush = AsyncMock()
        session.commit = AsyncMock()
        return session
    
    @pytest.mark.asyncio
    async def test_create_template(self, mock_db_session):
        """测试创建泳道图模板"""
        from app.core_business.services.swimlane_service import SwimlaneService
        
        service = SwimlaneService()
        
        # 模拟仓储方法
        with patch.object(service.template_repo, 'get_by_template_id', new_callable=AsyncMock) as mock_get:
            with patch.object(service.template_repo, 'create', new_callable=AsyncMock) as mock_create:
                mock_get.return_value = None  # 不存在
                mock_create.return_value = MagicMock(
                    template_id="test_template",
                    template_name="测试模板"
                )
                
                result = await service.create_template(
                    template_id="test_template",
                    template_name="测试模板",
                    version="1.0",
                    meta={"zh_CN": "测试模板", "en": "Test Template"}
                )
                
                assert result is not None
                mock_create.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_generate_instances_from_template(self, mock_db_session):
        """测试从模板生成实例"""
        from app.core_business.services.swimlane_service import SwimlaneService
        from app.persistence.models.extension_model import NodeInstanceStatus
        
        service = SwimlaneService()
        
        # 模拟模板节点
        mock_template_nodes = [
            MagicMock(node_id="node_1", template_id="t1"),
            MagicMock(node_id="node_2", template_id="t1"),
        ]
        
        with patch.object(service.node_repo, 'get_by_template_id', new_callable=AsyncMock) as mock_get_nodes:
            with patch.object(service.instance_repo, 'create', new_callable=AsyncMock) as mock_create:
                mock_get_nodes.return_value = mock_template_nodes
                mock_create.return_value = MagicMock(instance_id="iter_node_1")
                
                instance_ids = await service.generate_instances_from_template(
                    template_id="t1",
                    iteration_id="iter_1"
                )
                
                assert len(instance_ids) == 2
                assert "iter_1_node_1" in instance_ids


class TestSwimlaneStatusColors:
    """泳道图状态颜色测试"""
    
    def test_status_colors_mapping(self):
        """测试状态颜色映射"""
        from app.presentation.schemas.swimlane import SWIMLANE_STATUS_COLORS
        
        assert SWIMLANE_STATUS_COLORS["planned"]["color"] == "#808080"
        assert SWIMLANE_STATUS_COLORS["active"]["color"] == "#0078D4"
        assert SWIMLANE_STATUS_COLORS["completed"]["color"] == "#107C10"
        assert SWIMLANE_STATUS_COLORS["blocked"]["color"] == "#E81123"
        assert SWIMLANE_STATUS_COLORS["error"]["color"] == "#FF8C00"
    
    def test_status_labels(self):
        """测试状态标签"""
        from app.presentation.schemas.swimlane import SWIMLANE_STATUS_COLORS
        
        assert SWIMLANE_STATUS_COLORS["planned"]["label_zh"] == "计划中"
        assert SWIMLANE_STATUS_COLORS["active"]["label_zh"] == "进行中"
        assert SWIMLANE_STATUS_COLORS["completed"]["label_zh"] == "已完成"


class TestNodeStateMachine:
    """节点状态机测试"""
    
    def test_allowed_transitions(self):
        """测试允许的状态转换"""
        from app.data_processing.rule_engine.node_state_machine import NodeStateMachine
        from app.persistence.models.core_model import NodeStatus
        
        sm = NodeStateMachine()
        
        # NOT_STARTED 可以转换到 PREPARING, IN_PROGRESS
        assert sm.can_transition(NodeStatus.NOT_STARTED, NodeStatus.IN_PROGRESS)
        assert sm.can_transition(NodeStatus.NOT_STARTED, NodeStatus.PREPARING)
        
        # COMPLETED 是终态
        assert not sm.can_transition(NodeStatus.COMPLETED, NodeStatus.IN_PROGRESS)
    
    def test_status_colors(self):
        """测试状态颜色"""
        from app.data_processing.rule_engine.node_state_machine import NodeStateMachine
        from app.persistence.models.core_model import NodeStatus
        
        sm = NodeStateMachine()
        
        assert sm.get_status_color(NodeStatus.IN_PROGRESS) == "#0078D4"
        assert sm.get_status_color(NodeStatus.COMPLETED) == "#107C10"
        assert sm.get_status_color(NodeStatus.BLOCKED) == "#E81123"
