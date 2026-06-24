"""
安全中心测试
"""
import pytest
from datetime import datetime, timedelta


class TestRBACManager:
    """RBAC权限管理测试"""
    
    def test_super_admin_has_all_permissions(self):
        """测试超级管理员拥有所有权限"""
        from app.security.auth_rbac import RBACManager, Role, Permission
        
        permissions = RBACManager.get_role_permissions(Role.SUPER_ADMIN)
        
        assert Permission.PROJECT_CREATE in permissions
        assert Permission.PROJECT_DELETE in permissions
        assert Permission.USER_DELETE in permissions
    
    def test_pm_has_limited_permissions(self):
        """测试项目经理权限限制"""
        from app.security.auth_rbac import RBACManager, Role, Permission
        
        permissions = RBACManager.get_role_permissions(Role.PM)
        
        assert Permission.PROJECT_CREATE not in permissions
        assert Permission.PROJECT_DELETE not in permissions
        assert Permission.USER_DELETE not in permissions
        assert Permission.PROJECT_READ in permissions
    
    def test_check_permission(self):
        """测试权限检查"""
        from app.security.auth_rbac import RBACManager, Role, Permission
        
        assert RBACManager.check_permission(Role.SUPER_ADMIN, Permission.PROJECT_CREATE)
        assert not RBACManager.check_permission(Role.PM, Permission.PROJECT_DELETE)
    
    def test_check_any_permission(self):
        """测试任一权限检查"""
        from app.security.auth_rbac import RBACManager, Role, Permission
        
        assert RBACManager.check_any_permission(
            Role.PM, 
            [Permission.PROJECT_DELETE, Permission.PROJECT_READ]
        )
        assert not RBACManager.check_any_permission(
            Role.PM, 
            [Permission.USER_DELETE, Permission.PROJECT_DELETE]
        )


class TestSwimlaneSecurityCenter:
    """泳道图安全中心测试"""
    
    def test_admin_can_access_all(self):
        """测试管理员可访问所有泳道图"""
        from app.security.swimlane_security import SwimlaneSecurityCenter
        from app.persistence.models.user_model import UserRole
        from app.security.swimlane_security import SwimlanePermission
        
        assert SwimlaneSecurityCenter.check_swimlane_permission(
            UserRole.ADMIN, 
            SwimlanePermission.TEMPLATE_CREATE
        )
        assert SwimlaneSecurityCenter.check_swimlane_permission(
            UserRole.ADMIN, 
            SwimlanePermission.INSTANCE_DELETE
        )
    
    def test_member_limited_permissions(self):
        """测试成员权限限制"""
        from app.security.swimlane_security import SwimlaneSecurityCenter
        from app.persistence.models.user_model import UserRole
        from app.security.swimlane_security import SwimlanePermission
        
        # 成员不能创建模板
        assert not SwimlaneSecurityCenter.check_swimlane_permission(
            UserRole.MEMBER, 
            SwimlanePermission.TEMPLATE_CREATE
        )
        
        # 成员可以查看
        assert SwimlaneSecurityCenter.check_swimlane_permission(
            UserRole.MEMBER, 
            SwimlanePermission.TEMPLATE_READ
        )
    
    def test_max_pm_constraint(self):
        """测试PM最大数量约束"""
        from app.security.swimlane_security import SwimlaneSecurityCenter
        
        # 当前2个，可以添加
        assert SwimlaneSecurityCenter.check_max_pm_constraint(2, "add")
        
        # 当前3个，不能添加
        assert not SwimlaneSecurityCenter.check_max_pm_constraint(3, "add")


class TestDataSecurityCenter:
    """数据安全中心测试"""
    
    def test_hash_password(self):
        """测试密码哈希"""
        from app.security.data_security import DataSecurityCenter
        
        # 创建新的实例以避免单例
        center = object.__new__(DataSecurityCenter)
        
        password = "test_password_123"
        hashed = center.hash_password(password)
        
        assert hashed != password
        assert len(hashed) > 0
    
    def test_verify_password(self):
        """测试密码验证"""
        from app.security.data_security import DataSecurityCenter
        
        center = object.__new__(DataSecurityCenter)
        
        password = "test_password_123"
        hashed = center.hash_password(password)
        
        assert center.verify_password(password, hashed)
        assert not center.verify_password("wrong_password", hashed)
    
    def test_mask_sensitive_data(self):
        """测试敏感数据脱敏"""
        from app.security.data_security import DataSecurityCenter
        
        center = object.__new__(DataSecurityCenter)
        
        data = {
            "username": "testuser",
            "password": "secret123",
            "api_key": "key12345678"
        }
        
        masked = center.mask_sensitive_data(data)
        
        assert masked["username"] == "testuser"
        assert masked["password"] == "****"
        assert masked["api_key"] == "ke********78"
