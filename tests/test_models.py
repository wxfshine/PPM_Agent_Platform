"""
数据模型测试
"""
import pytest
from datetime import datetime


class TestProjectModel:
    """项目模型测试"""
    
    def test_project_model_creation(self):
        """测试项目模型创建"""
        from app.persistence.models.core_model import ProjectModel, ProjectStatus
        
        project = ProjectModel(
            project_id="proj_001",
            project_name="测试项目",
            owner="admin",
            status=ProjectStatus.NOT_STARTED
        )
        
        assert project.project_id == "proj_001"
        assert project.project_name == "测试项目"
        assert project.owner == "admin"
        assert project.status == ProjectStatus.NOT_STARTED
    
    def test_project_status_enum(self):
        """测试项目状态枚举"""
        from app.persistence.models.core_model import ProjectStatus
        
        assert ProjectStatus.NOT_STARTED.value == "not_started"
        assert ProjectStatus.IN_PROGRESS.value == "in_progress"
        assert ProjectStatus.COMPLETED.value == "completed"


class TestNodeInstanceModel:
    """泳道图节点实例模型测试"""
    
    def test_node_instance_creation(self):
        """测试节点实例创建"""
        from app.persistence.models.extension_model import (
            SwimlaneNodeInstanceModel, 
            NodeInstanceStatus
        )
        
        instance = SwimlaneNodeInstanceModel(
            instance_id="inst_001",
            iteration_id="iter_001",
            template_node_id="tnode_001",
            swimlane_node_id="snode_001",
            status=NodeInstanceStatus.PLANNED
        )
        
        assert instance.instance_id == "inst_001"
        assert instance.status == NodeInstanceStatus.PLANNED
    
    def test_node_instance_status_colors(self):
        """测试节点实例状态"""
        from app.persistence.models.extension_model import NodeInstanceStatus
        
        assert NodeInstanceStatus.PLANNED.value == "planned"
        assert NodeInstanceStatus.ACTIVE.value == "active"
        assert NodeInstanceStatus.COMPLETED.value == "completed"
        assert NodeInstanceStatus.BLOCKED.value == "blocked"
        assert NodeInstanceStatus.ERROR.value == "error"


class TestIterationScheduleConfig:
    """迭代周期配置测试"""
    
    def test_schedule_type_enum(self):
        """测试周期类型枚举"""
        from app.persistence.models.extension_model import ScheduleType
        
        assert ScheduleType.WEEKLY.value == "weekly"
        assert ScheduleType.MONTHLY.value == "monthly"
        assert ScheduleType.YEARLY.value == "yearly"
        assert ScheduleType.CUSTOM.value == "custom"


class TestUserRole:
    """用户角色测试"""
    
    def test_user_role_enum(self):
        """测试用户角色枚举"""
        from app.persistence.models.user_model import UserRole
        
        assert UserRole.ADMIN.value == "admin"
        assert UserRole.PM.value == "pm"
        assert UserRole.MEMBER.value == "member"


class TestBaseModel:
    """基础模型测试"""
    
    def test_to_dict(self):
        """测试模型转字典"""
        from app.persistence.models.core_model import ProjectModel, ProjectStatus
        
        project = ProjectModel(
            project_id="proj_001",
            project_name="测试项目",
            owner="admin",
            status=ProjectStatus.NOT_STARTED
        )
        
        data = project.to_dict()
        
        assert "project_id" in data
        assert "project_name" in data
        assert data["project_id"] == "proj_001"
    
    def test_soft_delete_flag(self):
        """测试软删除标记"""
        from app.persistence.models.core_model import ProjectModel
        
        project = ProjectModel(
            project_id="proj_001",
            project_name="测试项目",
            owner="admin"
        )
        
        assert project.is_deleted == False
        
        project.is_deleted = True
        assert project.is_deleted == True
