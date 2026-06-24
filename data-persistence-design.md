# 数据持久化层设计文档

## 1. 数据库表变更设计

### 1.1 修改 swimlane_template 表
**变更内容**：新增 project_id 字段，标识泳道图所属项目

```sql
ALTER TABLE swimlane_template 
ADD COLUMN project_id VARCHAR(50) NULL COMMENT '所属项目ID，NULL表示全局模板';

CREATE INDEX idx_swimlane_template_project_id ON swimlane_template(project_id);
```

**模型变更**：
- `swimlane_template.project_id` → 关联 `project.project_id`
- 为 NULL 时表示全局共享模板
- 不为 NULL 时表示项目专属模板，只能由该项目的项目经理维护

### 1.2 修改 swimlane_branch 表
**变更内容**：新增 template_id 字段

```sql
ALTER TABLE swimlane_branch 
ADD COLUMN template_id VARCHAR(50) NOT NULL COMMENT '所属泳道图模板ID';

CREATE INDEX idx_swimlane_branch_template_id ON swimlane_branch(template_id);
```

### 1.3 新建 iteration_schedule_config 表
**用途**：配置项目的迭代方式（自然周/月/年）

```sql
CREATE TABLE iteration_schedule_config (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_id VARCHAR(50) UNIQUE NOT NULL COMMENT '配置ID',
    project_id VARCHAR(50) NOT NULL COMMENT '项目ID',
    
    -- 迭代配置
    schedule_type ENUM('weekly', 'monthly', 'yearly', 'custom') NOT NULL COMMENT '迭代类型：周/月/年/自定义',
    start_date DATE NOT NULL COMMENT '迭代开始日期',
    iteration_count INT DEFAULT 12 COMMENT '迭代周期数',
    
    -- 自定义配置（当 schedule_type='custom' 时使用）
    custom_interval_days INT NULL COMMENT '自定义间隔天数',
    
    -- 状态
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    
    -- 审计字段
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE,
    
    FOREIGN KEY (project_id) REFERENCES project(project_id),
    INDEX idx_schedule_config_project_id (project_id)
) COMMENT='项目迭代周期配置表';
```

### 1.4 新建 node_task_config 表
**用途**：配置泳道图每个节点的任务模板信息

```sql
CREATE TABLE node_task_config (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_id VARCHAR(50) UNIQUE NOT NULL COMMENT '配置ID',
    
    -- 关联信息
    project_id VARCHAR(50) NOT NULL COMMENT '项目ID',
    template_id VARCHAR(50) NOT NULL COMMENT '泳道图模板ID',
    node_id VARCHAR(50) NOT NULL COMMENT '节点ID',
    
    -- 任务基本信息
    task_name VARCHAR(200) NOT NULL COMMENT '任务名称',
    task_owner_role VARCHAR(100) COMMENT '任务所有人角色（对应泳道图角色）',
    importance ENUM('low', 'medium', 'high', 'critical') DEFAULT 'medium' COMMENT '任务重要性',
    is_required BOOLEAN DEFAULT TRUE COMMENT '任务是否必须完成',
    
    -- 任务完成系统
    completion_system VARCHAR(50) COMMENT '任务完成系统：tfs/outlook/aliyun_uc/dev_env/manual_test/auto_test/other',
    
    -- 检查信息（预留字段，后期填补）
    check_location TEXT COMMENT '任务检查地点（预留）',
    check_content TEXT COMMENT '任务检查内容（预留）',
    completion_status_requirement VARCHAR(100) COMMENT '任务完成状态要求',
    
    -- 顺序
    task_order INT DEFAULT 0 COMMENT '任务顺序',
    
    -- 状态
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    
    -- 审计字段
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE,
    
    FOREIGN KEY (project_id) REFERENCES project(project_id),
    FOREIGN KEY (template_id) REFERENCES swimlane_template(template_id),
    FOREIGN KEY (node_id) REFERENCES swimlane_node(node_id),
    INDEX idx_task_config_project_template (project_id, template_id),
    INDEX idx_task_config_node (node_id)
) COMMENT='节点任务配置表';
```

### 1.5 新建 task_instance 表（数据采集层写入）
**用途**：存储从数据采集层得到的实际任务执行信息

```sql
CREATE TABLE task_instance (
    id INT PRIMARY KEY AUTO_INCREMENT,
    instance_id VARCHAR(50) UNIQUE NOT NULL COMMENT '实例ID',
    
    -- 关联信息
    project_id VARCHAR(50) NOT NULL COMMENT '项目ID',
    template_id VARCHAR(50) NOT NULL COMMENT '泳道图模板ID',
    node_id VARCHAR(50) NOT NULL COMMENT '节点ID',
    config_id VARCHAR(50) COMMENT '关联的node_task_config配置ID',
    iteration_id VARCHAR(50) COMMENT '所属迭代ID',
    
    -- 任务信息（从配置复制或采集层生成）
    task_name VARCHAR(200) NOT NULL COMMENT '任务名称',
    task_owner VARCHAR(100) COMMENT '实际任务所有人',
    
    -- 实际执行信息（数据采集层写入）
    system_source VARCHAR(50) COMMENT '数据来源系统：tfs/outlook/...',
    external_task_id VARCHAR(100) COMMENT '外部系统任务ID',
    
    -- 状态
    status ENUM('pending', 'in_progress', 'completed', 'blocked', 'cancelled') DEFAULT 'pending' COMMENT '任务状态',
    
    -- 时间
    planned_start_date DATE COMMENT '计划开始日期',
    planned_end_date DATE COMMENT '计划结束日期',
    actual_start_date DATE COMMENT '实际开始日期',
    actual_end_date DATE COMMENT '实际结束日期',
    
    -- 采集信息
    collected_at TIMESTAMP COMMENT '数据采集时间',
    collector_type VARCHAR(50) COMMENT '采集器类型',
    raw_data JSON COMMENT '原始采集数据',
    
    -- 审计字段
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE,
    
    FOREIGN KEY (project_id) REFERENCES project(project_id),
    FOREIGN KEY (template_id) REFERENCES swimlane_template(template_id),
    FOREIGN KEY (node_id) REFERENCES swimlane_node(node_id),
    FOREIGN KEY (iteration_id) REFERENCES monthly_iteration(iteration_id),
    INDEX idx_task_instance_project_iteration (project_id, iteration_id),
    INDEX idx_task_instance_node (node_id),
    INDEX idx_task_instance_status (status)
) COMMENT='任务实例表（数据采集层写入）';
```

## 2. 模型代码实现

### 2.1 修改 SwimlaneTemplateModel
```python
# app/persistence/models/swimlane_model.py

class SwimlaneTemplateModel(BaseModel):
    """泳道图模板模型（增加project_id）"""
    
    __tablename__ = "swimlane_template"
    
    # 现有字段...
    template_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    template_name: Mapped[str] = mapped_column(String(100), nullable=False)
    
    # 新增字段：所属项目ID（NULL表示全局模板）
    project_id: Mapped[Optional[str]] = mapped_column(
        String(50), 
        ForeignKey("project.project_id"),
        nullable=True,
        index=True,
        comment="所属项目ID，NULL表示全局模板"
    )
    
    # 关系
    project: Mapped[Optional["ProjectModel"]] = relationship(
        "ProjectModel",
        back_populates="swimlane_templates"
    )
    # ... 其他关系
```

### 2.2 修改 SwimlaneBranchModel
```python
# app/persistence/models/swimlane_model.py

class SwimlaneBranchModel(BaseModel):
    """泳道图分支模型（增加template_id）"""
    
    __tablename__ = "swimlane_branch"
    
    # 新增字段：所属泳道图模板ID
    template_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_template.template_id"),
        nullable=False,
        index=True,
        comment="所属泳道图模板ID"
    )
    
    # 现有字段...
    branch_id: Mapped[str] = mapped_column(String(50), nullable=False)
    stage_id: Mapped[str] = mapped_column(String(50), ForeignKey("swimlane_stage.stage_id"))
    
    # 关系
    template: Mapped["SwimlaneTemplateModel"] = relationship(
        "SwimlaneTemplateModel",
        back_populates="branches"
    )
    # ... 其他关系
```

### 2.3 新建 IterationScheduleConfigModel
```python
# app/persistence/models/core_model.py

class ScheduleType(str, enum.Enum):
    """迭代类型"""
    WEEKLY = "weekly"      # 自然周
    MONTHLY = "monthly"    # 自然月
    YEARLY = "yearly"      # 自然年
    CUSTOM = "custom"      # 自定义

class IterationScheduleConfigModel(BaseModel):
    """项目迭代周期配置模型"""
    
    __tablename__ = "iteration_schedule_config"
    
    config_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    project_id: Mapped[str] = mapped_column(String(50), ForeignKey("project.project_id"), nullable=False)
    
    # 迭代配置
    schedule_type: Mapped[ScheduleType] = mapped_column(SQLEnum(ScheduleType), nullable=False)
    start_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    iteration_count: Mapped[int] = mapped_column(Integer, default=12)
    custom_interval_days: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # 关系
    project: Mapped["ProjectModel"] = relationship("ProjectModel", back_populates="schedule_configs")
```

### 2.4 新建 NodeTaskConfigModel
```python
# app/persistence/models/core_model.py

class TaskImportance(str, enum.Enum):
    """任务重要性"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class CompletionSystem(str, enum.Enum):
    """任务完成系统"""
    TFS = "tfs"
    OUTLOOK = "outlook"
    ALIYUN_UC = "aliyun_uc"
    DEV_ENV = "dev_env"
    MANUAL_TEST = "manual_test"
    AUTO_TEST = "auto_test"
    OTHER = "other"

class NodeTaskConfigModel(BaseModel):
    """节点任务配置模型"""
    
    __tablename__ = "node_task_config"
    
    config_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    
    # 关联信息
    project_id: Mapped[str] = mapped_column(String(50), ForeignKey("project.project_id"), nullable=False)
    template_id: Mapped[str] = mapped_column(String(50), ForeignKey("swimlane_template.template_id"), nullable=False)
    node_id: Mapped[str] = mapped_column(String(50), ForeignKey("swimlane_node.node_id"), nullable=False)
    
    # 任务基本信息
    task_name: Mapped[str] = mapped_column(String(200), nullable=False)
    task_owner_role: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    importance: Mapped[TaskImportance] = mapped_column(SQLEnum(TaskImportance), default=TaskImportance.MEDIUM)
    is_required: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # 任务完成系统
    completion_system: Mapped[Optional[CompletionSystem]] = mapped_column(SQLEnum(CompletionSystem), nullable=True)
    
    # 检查信息（预留）
    check_location: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    check_content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    completion_status_requirement: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    task_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # 关系
    project: Mapped["ProjectModel"] = relationship("ProjectModel", back_populates="node_task_configs")
    template: Mapped["SwimlaneTemplateModel"] = relationship("SwimlaneTemplateModel", back_populates="task_configs")
    node: Mapped["SwimlaneNodeModel"] = relationship("SwimlaneNodeModel", back_populates="task_configs")
```

### 2.5 新建 TaskInstanceModel
```python
# app/persistence/models/extension_model.py

class TaskInstanceStatus(str, enum.Enum):
    """任务实例状态"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"

class TaskInstanceModel(BaseModel):
    """任务实例模型（数据采集层写入）"""
    
    __tablename__ = "task_instance"
    
    instance_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    
    # 关联信息
    project_id: Mapped[str] = mapped_column(String(50), ForeignKey("project.project_id"), nullable=False)
    template_id: Mapped[str] = mapped_column(String(50), ForeignKey("swimlane_template.template_id"), nullable=False)
    node_id: Mapped[str] = mapped_column(String(50), ForeignKey("swimlane_node.node_id"), nullable=False)
    config_id: Mapped[Optional[str]] = mapped_column(String(50), ForeignKey("node_task_config.config_id"), nullable=True)
    iteration_id: Mapped[Optional[str]] = mapped_column(String(50), ForeignKey("monthly_iteration.iteration_id"), nullable=True)
    
    # 任务信息
    task_name: Mapped[str] = mapped_column(String(200), nullable=False)
    task_owner: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # 采集信息
    system_source: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    external_task_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # 状态
    status: Mapped[TaskInstanceStatus] = mapped_column(SQLEnum(TaskInstanceStatus), default=TaskInstanceStatus.PENDING)
    
    # 时间
    planned_start_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    planned_end_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    actual_start_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    actual_end_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    
    # 采集元数据
    collected_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    collector_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    raw_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    # 关系
    project: Mapped["ProjectModel"] = relationship("ProjectModel", back_populates="task_instances")
    template: Mapped["SwimlaneTemplateModel"] = relationship("SwimlaneTemplateModel", back_populates="task_instances")
    node: Mapped["SwimlaneNodeModel"] = relationship("SwimlaneNodeModel", back_populates="task_instances")
    iteration: Mapped[Optional["MonthlyIterationModel"]] = relationship("MonthlyIterationModel", back_populates="tasks")
```

## 3. 权限设计

### 3.1 权限矩阵

| 角色 | 用户管理 | 项目管理 | 泳道图配置 | 迭代配置 | 任务配置 | 成员管理 | 查看 |
|------|---------|---------|-----------|---------|---------|---------|------|
| admin | ✅ 全局 | ✅ 全局 | ✅ 全局 | ✅ 全局 | ✅ 全局 | ✅ 全局 | ✅ 全局 |
| PM | ❌ | ✅ 自己的项目 | ✅ 自己的项目 | ✅ 自己的项目 | ✅ 自己的项目 | ✅ 自己的项目 | ✅ 自己的项目 |
| Member | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ 参与的项目 |

### 3.2 权限检查逻辑

```python
# 检查是否为 admin
if user.role_level == UserRole.ADMIN:
    return True  # admin 拥有所有权限

# 检查是否为项目的 PM
if user.role_level == UserRole.PM:
    is_manager = await check_project_manager(user.user_id, project_id)
    return is_manager  # 只能操作自己管理的项目

# 检查是否为项目的 Member
if user.role_level == UserRole.MEMBER:
    is_member = await check_project_member(user.user_id, project_id)
    return is_member and action == "view"  # 只能查看参与的项目
```

## 4. API 设计

### 4.1 认证 API
```
POST /api/v1/auth/login
Request: { username, password }
Response: { access_token, token_type, user_info }
```

### 4.2 用户管理 API（admin）
```
POST /api/v1/users                    # 创建用户
GET /api/v1/users                     # 查询用户列表
PUT /api/v1/users/{user_id}          # 修改用户
DELETE /api/v1/users/{user_id}       # 删除用户
```

### 4.3 项目管理 API
```
# admin - 可创建项目并指定 PM
POST /api/v1/projects
GET /api/v1/projects                  # 根据权限返回不同列表
PUT /api/v1/projects/{project_id}    # admin 可修改，PM 只能修改自己的

# PM - 项目管理
GET /api/v1/projects/{project_id}/members          # 查看项目成员
POST /api/v1/projects/{project_id}/members         # 添加成员（PM）
DELETE /api/v1/projects/{project_id}/members/{id}  # 删除成员（PM）

# PM - 泳道图配置
GET /api/v1/projects/{project_id}/swimlanes        # 查看项目泳道图
POST /api/v1/projects/{project_id}/swimlanes       # 创建泳道图（PM）
PUT /api/v1/projects/{project_id}/swimlanes/{id}   # 修改泳道图（PM）
DELETE /api/v1/projects/{project_id}/swimlanes/{id} # 删除泳道图（PM）

# PM - 迭代配置
GET /api/v1/projects/{project_id}/schedule-config
POST /api/v1/projects/{project_id}/schedule-config    # 创建/修改迭代配置（PM）

# PM - 节点任务配置
GET /api/v1/projects/{project_id}/swimlanes/{tid}/nodes/{nid}/tasks
POST /api/v1/projects/{project_id}/swimlanes/{tid}/nodes/{nid}/tasks      # 添加任务配置（PM）
PUT /api/v1/projects/{project_id}/swimlanes/{tid}/nodes/{nid}/tasks/{id}  # 修改任务配置（PM）
DELETE /api/v1/projects/{project_id}/swimlanes/{tid}/nodes/{nid}/tasks/{id} # 删除任务配置（PM）
```

## 5. 初始化数据

### 5.1 用户初始化
```python
users = [
    {
        "user_id": "wangxf",
        "user_name": "管理员",
        "email": "wangxf@example.com",
        "password": "wxf123",  # Argon2id 哈希
        "role_level": UserRole.ADMIN
    },
    {
        "user_id": "wangxf_pm",
        "user_name": "项目经理",
        "email": "wangxf_pm@example.com",
        "password": "wxf_pm",
        "role_level": UserRole.PM
    },
    {
        "user_id": "wangxf_member",
        "user_name": "项目成员",
        "email": "wangxf_member@example.com",
        "password": "wxf_member",
        "role_level": UserRole.MEMBER
    }
]
```

### 5.2 CMIT 项目权限初始化
```python
# 将 wangxf_pm 设置为 cmit_kb_project_001 的 PM
project_manager = {
    "project_id": "cmit_kb_project_001",
    "user_id": "wangxf_pm",
    "is_primary": True
}

# 将 wangxf_member 设置为 cmit_kb_project_001 的 Member
project_member = {
    "project_id": "cmit_kb_project_001",
    "user_id": "wangxf_member",
    "role_in_project": "developer"
}
```

## 6. 实施计划

1. **阶段1**：修改 swimlane_template 和 swimlane_branch 表
2. **阶段2**：新建 iteration_schedule_config、node_task_config、task_instance 表
3. **阶段3**：实现核心业务层（UserService、ProjectPermissionService、ProjectConfigService）
4. **阶段4**：实现展示交互层（Auth API、User API、Project Config API）
5. **阶段5**：实现前端页面（登录页、项目管理页、配置页）
6. **阶段6**：数据初始化脚本
