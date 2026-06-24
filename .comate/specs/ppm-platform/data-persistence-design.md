# PPM平台数据持久层设计文档

## 概述

本文档详细描述PPM平台数据持久层的设计，包括用户权限管理、泳道图管理、节点状态追踪、迭代管理等核心功能的数据表设计。

## 一、用户权限管理

### 1.1 用户表 (user)

**用途**：存储用户基本信息和权限等级

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| user_id | VARCHAR(50) | PRIMARY KEY | 用户ID |
| user_name | VARCHAR(100) | NOT NULL | 用户名 |
| email | VARCHAR(255) | UNIQUE, NOT NULL | 邮箱 |
| password_hash | VARCHAR(255) | NOT NULL | 密码哈希 |
| role_level | ENUM('admin','pm','member') | NOT NULL | 权限等级 |
| department | VARCHAR(100) | - | 部门 |
| position | VARCHAR(100) | - | 职位 |
| phone | VARCHAR(20) | - | 电话 |
| is_active | BOOLEAN | DEFAULT TRUE | 是否激活 |
| last_login_time | DATETIME | - | 最后登录时间 |
| created_at | DATETIME | DEFAULT NOW() | 创建时间 |
| updated_at | DATETIME | DEFAULT NOW() ON UPDATE NOW() | 更新时间 |

**索引**：
- INDEX idx_email (email)
- INDEX idx_role_level (role_level)
- INDEX idx_is_active (is_active)

### 1.2 项目经理关联表 (project_manager)

**用途**：记录项目的项目经理（每个项目最多3个）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PRIMARY KEY AUTO_INCREMENT | 主键ID |
| project_id | VARCHAR(50) | FOREIGN KEY(project.project_id) | 项目ID |
| user_id | VARCHAR(50) | FOREIGN KEY(user.user_id) | 用户ID |
| assigned_at | DATETIME | DEFAULT NOW() | 指派时间 |
| assigned_by | VARCHAR(50) | - | 指派人 |
| is_primary | BOOLEAN | DEFAULT FALSE | 是否主要负责人 |
| created_at | DATETIME | DEFAULT NOW() | 创建时间 |

**索引**：
- UNIQUE INDEX uk_project_user (project_id, user_id)
- INDEX idx_project_id (project_id)
- INDEX idx_user_id (user_id)

**约束**：
- 每个项目最多3个项目经理：通过应用层控制

### 1.3 项目成员表 (project_member)

**用途**：记录项目的成员及其角色

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PRIMARY KEY AUTO_INCREMENT | 主键ID |
| project_id | VARCHAR(50) | FOREIGN KEY(project.project_id) | 项目ID |
| user_id | VARCHAR(50) | FOREIGN KEY(user.user_id) | 用户ID |
| role_in_project | VARCHAR(100) | NOT NULL | 项目中的角色 |
| swimlane_role_id | VARCHAR(50) | - | 关联的泳道图角色ID |
| joined_at | DATETIME | DEFAULT NOW() | 加入时间 |
| is_active | BOOLEAN | DEFAULT TRUE | 是否激活 |
| created_at | DATETIME | DEFAULT NOW() | 创建时间 |

**索引**：
- UNIQUE INDEX uk_project_user (project_id, user_id)
- INDEX idx_project_id (project_id)
- INDEX idx_user_id (user_id)
- INDEX idx_swimlane_role_id (swimlane_role_id)

## 二、泳道图管理

### 2.1 泳道图模板表 (swimlane_template)

**用途**：存储泳道图模板（如CMIT KB默认模板）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| template_id | VARCHAR(50) | PRIMARY KEY | 模板ID |
| template_name | VARCHAR(100) | NOT NULL | 模板名称 |
| version | VARCHAR(20) | NOT NULL | 版本号 |
| description | TEXT | - | 描述 |
| is_default | BOOLEAN | DEFAULT FALSE | 是否默认模板 |
- INDEX idx_is_default (is_default)

**JSON字段说明**：
```json
{
  "title": {
    "zh-CN": "CMIT KB 更新研发、测试、发布完整流程",
    "en-US": "CMIT KB Update End-to-End R&D, Testing, and Release Flow"
  },
  "supported_locales": ["zh-CN", "en-US"],
  "default_locale": "zh-CN"
}
```

### 2.2 项目泳道图关联表 (project_swimlane)

**用途**：项目与泳道图模板的关联，支持多版本

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PRIMARY KEY AUTO_INCREMENT | 主键ID |
| project_id | VARCHAR(50) | FOREIGN KEY(project.project_id) | 项目ID |
| template_id | VARCHAR(50) | FOREIGN KEY(swimlane_template.template_id) | 模板ID |
| version | VARCHAR(20) | NOT NULL | 使用版本 |
- INDEX idx_project_id (project_id)
- INDEX idx_template_id (template_id)

### 2.3 泳道图角色表 (swimlane_role)

**用途**：存储泳道图中的角色信息（横向泳道）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| role_id | VARCHAR(50) | PRIMARY KEY | 角色ID |
| template_id | VARCHAR(50) | FOREIGN KEY(swimlane_template.template_id) | 模板ID |
| role_name | JSON | NOT NULL | 角色名称（国际化）
- INDEX idx_template_id (template_id)
- INDEX idx_order (template_id, order)

**JSON字段说明**：
```json
{
  "zh-CN": "CMIT 更新测试负责人",
  "en-US": "CMIT Update Test Owner"
}
```

### 2.4 泳道图阶段表 (swimlane_stage)

**用途**：存储泳道图中的阶段信息（纵向泳道）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| stage_id | VARCHAR(50) | PRIMARY KEY | 阶段ID |
| template_id | VARCHAR(50) | FOREIGN KEY(swimlane_template.template_id) | 模板ID |
- INDEX idx_template_id (template_id)
- INDEX idx_order (template_id, order)

### 2.5 泳道图分支表 (swimlane_branch)

**用途**：存储泳道图中的分支信息（子阶段）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| branch_id | VARCHAR(50) | PRIMARY KEY | 分支ID |
| stage_id | VARCHAR(50) | FOREIGN KEY(swimlane_stage.stage_id) | 阶段ID |
| branch_name | JSON | NOT NULL | 分支名称（国际化）
- INDEX idx_stage_id (stage_id)
- INDEX idx_order (stage_id, order)

### 2.6 泳道图节点表 (swimlane_node)

**用途**：存储泳道图中的节点信息（模板节点）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| node_id | VARCHAR(50) | PRIMARY KEY | 节点ID |
| template_id | VARCHAR(50) | FOREIGN KEY(swimlane_template.template_id) | 模板ID |
| role_id | VARCHAR(50) | FOREIGN KEY(swimlane_role.role_id) | 角色ID |
| stage_id | VARCHAR(50) | FOREIGN KEY(swimlane_stage.stage_id) | 阶段ID |
| branch_id | VARCHAR(50) | FOREIGN KEY(swimlane_branch.branch_id) | 分支ID |
| order | INT | NOT NULL | 顺序 |
| node_type | ENUM('task','review','decision','milestone','output') | NOT NULL | 节点类型 |
| title | JSON | NOT NULL | 节点标题（国际化）
- INDEX idx_template_id (template_id)
- INDEX idx_role_id (role_id)
- INDEX idx_stage_id (stage_id)
- INDEX idx_branch_id (branch_id)
- UNIQUE INDEX uk_position (role_id, stage_id, branch_id, order)

**节点状态颜色映射**：
- planned: 灰色
- active: 蓝色  
- completed: 绿色
- blocked: 红色
- error: 橙色

### 2.7 泳道图边表 (swimlane_edge)

**用途**：存储泳道图中节点之间的连接关系

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| edge_id | VARCHAR(50) | PRIMARY KEY | 边ID |
| template_id | VARCHAR(50) | FOREIGN KEY(swimlane_template.template_id) | 模板ID |
| from_node_id | VARCHAR(50) | FOREIGN KEY(swimlane_node.node_id) | 源节点ID |
| to_node_id | VARCHAR(50) | FOREIGN KEY(swimlane_node.node_id) | 目标节点ID |
| edge_type | ENUM('sequence','handoff','dependency','feedback') | NOT NULL | 边类型 |
| label | JSON | - | 边标签（国际化）
- INDEX idx_template_id (template_id)
- INDEX idx_from_node_id (from_node_id)
- INDEX idx_to_node_id (to_node_id)

### 2.8 泳道图产出物表 (swimlane_artifact)

**用途**：存储泳道图中的产出物信息

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| artifact_id | VARCHAR(50) | PRIMARY KEY | 产出物ID |
| template_id | VARCHAR(50) | FOREIGN KEY(swimlane_template.template_id) | 模板ID |
- INDEX idx_template_id (template_id)

## 三、节点状态追踪

### 3.1 泳道图节点实例表 (swimlane_node_instance)

**用途**：记录迭代中泳道图节点的实际状态和执行情况

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| instance_id | VARCHAR(50) | PRIMARY KEY | 实例ID |
| iteration_id | VARCHAR(50) | FOREIGN KEY(monthly_iteration.iteration_id) | 迭代ID |
| template_node_id | VARCHAR(50) | FOREIGN KEY(swimlane_node.node_id) | 模板节点ID |
- INDEX idx_iteration_id (iteration_id)
- INDEX idx_template_node_id (template_node_id)
- INDEX idx_status (iteration_id, status)
- INDEX idx_swimlane_node_id (swimlane_node_id)

### 3.2 任务表 (task)

**用途**：记录每个节点下的具体任务

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| task_id | VARCHAR(50) | PRIMARY KEY | 任务ID |
| node_instance_id | VARCHAR(50) | FOREIGN KEY(swimlane_node_instance.instance_id) | 节点实例ID |
| iteration_id | VARCHAR(50) | FOREIGN KEY(monthly_iteration.iteration_id) | 迭代ID |
| task_name | VARCHAR(200) | NOT NULL | 任务名称 |
| task_type | VARCHAR(50) | - | 任务类型 |
- INDEX idx_node_instance_id (node_instance_id)
- INDEX idx_iteration_id (iteration_id)
- INDEX idx_assignee (assignee)
- INDEX idx_status (status)
- INDEX idx_tfs_task_id (tfs_task_id)

## 四、迭代管理扩展

### 4.1 迭代周期配置表 (iteration_schedule_config)

**用途**：配置项目的迭代周期（自然周/月/年等）

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| config_id | VARCHAR(50) | PRIMARY KEY | 配置ID |
| project_id | VARCHAR(50) | FOREIGN KEY(project.project_id) | 项目ID |
| schedule_type | ENUM('weekly','monthly','yearly','custom') | NOT NULL | 迭代周期类型 |
| start_day | INT | - | 开始日期（如1表示每月1号）
- INDEX idx_project_id (project_id)
- INDEX idx_schedule_type (schedule_type)

## 五、与现有表的关联关系

### 5.1 与现有project表的关系

```sql
ALTER TABLE project 
ADD COLUMN default_template_id VARCHAR(50) 
COMMENT '默认泳道图模板ID';

ALTER TABLE project 
ADD INDEX idx_default_template_id (default_template_id);
```

### 5.2 与现有monthly_iteration表的关系

```sql
ALTER TABLE monthly_iteration 
ADD COLUMN swimlane_version VARCHAR(20) 
COMMENT '使用的泳道图版本';

ALTER TABLE monthly_iteration 
ADD INDEX idx_swimlane_version (swimlane_version);
```

### 5.3 与现有process_node表的关系

```sql
ALTER TABLE process_node 
ADD COLUMN template_node_id VARCHAR(50) 
COMMENT '关联的模板节点ID';

ALTER TABLE process_node 
ADD COLUMN swimlane_node_instance_id VARCHAR(50) 
COMMENT '关联的泳道节点实例ID';

ALTER TABLE process_node 
ADD INDEX idx_template_node_id (template_node_id);

ALTER TABLE process_node 
ADD INDEX idx_swimlane_node_instance_id (swimlane_node_instance_id);
```

## 六、数据字典和枚举值

### 6.1 用户权限等级 (user.role_level)
- **admin**: 超级管理员，最高权限
- **pm**: 项目经理
- **member**: 项目成员

### 6.2 节点类型 (swimlane_node.node_type)
- **task**: 任务节点
- **review**: 审核节点
- **decision**: 决策节点
- **milestone**: 里程碑节点
- **output**: 产出物节点

### 6.3 节点状态 (swimlane_node_instance.status)
- **planned**: 计划中（灰色）
- **active**: 进行中（蓝色）
- **completed**: 已完成（绿色）
- **blocked**: 已阻塞（红色）
- **error**: 异常（橙色）

### 6.4 边类型 (swimlane_edge.edge_type)
- **sequence**: 顺序连接
- **handoff**: 交接连接
- **dependency**: 依赖连接
- **feedback**: 反馈连接

### 6.5 任务状态 (task.status)
- **pending**: 待处理
- **in_progress**: 进行中
- **completed**: 已完成
- **failed**: 失败
- **cancelled**: 已取消

### 6.6 迭代周期类型 (iteration_schedule_config.schedule_type)
- **weekly**: 自然周迭代
- **monthly**: 自然月迭代（默认）
- **yearly**: 自然年迭代
- **custom**: 自定义周期

## 七、Repository设计

### 7.1 UserRepository
```python
class UserRepository(BaseRepository[UserModel]):
    async def get_user_by_email(self, email: str) -> Optional[UserModel]
    async def get_users_by_role_level(self, role_level: str) -> List[UserModel]
    async def authenticate_user(self, email: str, password: str) -> Optional[UserModel]
    async def create_user(self, user_data: dict) -> UserModel
    async def update_user_status(self, user_id: str, is_active: bool) -> bool
```

### 7.2 ProjectManagerRepository
```python
class ProjectManagerRepository(BaseRepository[ProjectManagerModel]):
    async def get_project_managers(self, project_id: str) -> List[ProjectManagerModel]
    async def add_project_manager(self, project_id: str, user_id: str) -> ProjectManagerModel
    async def remove_project_manager(self, project_id: str, user_id: str) -> bool
    async def check_manager_limit(self, project_id: str) -> bool
    async def get_primary_manager(self, project_id: str) -> Optional[ProjectManagerModel]
```

### 7.3 ProjectMemberRepository
```python
class ProjectMemberRepository(BaseRepository[ProjectMemberModel]):
    async def get_project_members(self, project_id: str) -> List[ProjectMemberModel]
    async def add_project_member(self, project_id: str, user_id: str, role: str) -> ProjectMemberModel
    async def remove_project_member(self, project_id: str, user_id: str) -> bool
    async def get_members_by_role(self, project_id: str, role: str) -> List[ProjectMemberModel]
    async def get_user_projects(self, user_id: str) -> List[ProjectMemberModel]
```

### 7.4 SwimlaneTemplateRepository
```python
class SwimlaneTemplateRepository(BaseRepository[SwimlaneTemplateModel]):
    async def get_default_template(self) -> Optional[SwimlaneTemplateModel]
    async def get_template_by_name(self, name: str) -> Optional[SwimlaneTemplateModel]
    async def get_template_versions(self, template_id: str) -> List[SwimlaneTemplateModel]
    async def create_template_from_json(self, json_data: dict) -> SwimlaneTemplateModel
    async def get_full_template_data(self, template_id: str) -> dict
```

### 7.5 SwimlaneNodeInstanceRepository
```python
class SwimlaneNodeInstanceRepository(BaseRepository[SwimlaneNodeInstanceModel]):
    async def create_instances_for_iteration(self, iteration_id: str, template_id: str) -> List[SwimlaneNodeInstanceModel]
    async def get_instances_by_iteration(self, iteration_id: str) -> List[SwimlaneNodeInstanceModel]
    async def update_node_status(self, instance_id: str, status: str, operator: str) -> bool
    async def get_instances_by_status(self, iteration_id: str, status: str) -> List[SwimlaneNodeInstanceModel]
    async def calculate_iteration_progress(self, iteration_id: str) -> dict
```

### 7.6 TaskRepository
```python
class TaskRepository(BaseRepository[TaskModel]):
    async def get_tasks_by_node_instance(self, node_instance_id: str) -> List[TaskModel]
    async def get_tasks_by_iteration(self, iteration_id: str) -> List[TaskModel]
    async def get_tasks_by_assignee(self, assignee: str) -> List[TaskModel]
    async def create_task(self, task_data: dict) -> TaskModel
    async def update_task_status(self, task_id: str, status: str) -> bool
    async def sync_with_tfs(self, task_id: str) -> bool
```

## 八、数据迁移脚本

### 8.1 创建CMIT KB默认泳道图模板
```python
# scripts/migrate_cmit_kb_swimlane.py
import json
import asyncio

async def create_cmit_kb_template():
    """创建CMIT KB默认泳道图模板"""
    from app.persistence.db_connect import db_manager
    from app.presentation.swimlane.models import SwimlaneTemplate, SwimlaneRole, SwimlaneStage, SwimlaneBranch, SwimlaneNode, SwimlaneEdge, SwimlaneArtifact
    
    # 读取JSON文件
    with open("old/swimlane-reference/04_workflow.example.json", "r", encoding="utf-8") as f:
        swimlane_data = json.load(f)
    
    async with db_manager.get_session() as session:
        # 创建模板
        template = SwimlaneTemplate(
            template_id="cmit-kb-update-full-flow",
            template_name="CMIT KB更新研发、测试、发布完整流程",
            version="1.0.0",
            description="依据现有流程图整理，覆盖研发测试准备、MS更新测试、CMIT更新测试、报告、审核、发布及发布后处理。",
            is_default=True,
            meta=swimlane_data["meta"]
        )
        session.add(template)
        
        # 创建角色
        for role_data in swimlane_data["roles"]:
            role = SwimlaneRole(
                template_id=template.template_id,
                **role_data
            )
            session.add(role)
        
        # 创建阶段
        for stage_data in swimlane_data["stages"]:
            stage = SwimlaneStage(
                template_id=template.template_id,
                **stage_data
            )
            session.add(stage)
        
        # ... 其他类似操作
        
        await session.commit()

if __name__ == "__main__":
    asyncio.run(create_cmit_kb_template())
```

### 8.2 为CMIT KB项目创建默认迭代配置
```python
# scripts/create_cmit_kb_project.py
async def create_cmit_kb_project():
    """创建CMIT KB项目并配置默认泳道图和迭代"""
    from datetime import datetime
    from dateutil.relativedelta import relativedelta
    
    # 创建项目
    project = Project(
        project_id="CMIT_KB",
        project_name="CMIT KB更新项目",
        project_desc="CMIT KB知识库更新项目",
        default_template_id="cmit-kb-update-full-flow"
    )
    
    # 创建当前月的迭代
    current_date = datetime.now()
    start_date = current_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    end_date = start_date + relativedelta(months=1) - relativedelta(days=1)
    end_date = end_date.replace(hour=23, minute=59, second=59)
    
    iteration = MonthlyIteration(
        iteration_id=f"CMIT_KB_{current_date.strftime('%Y%m')}",
        project_id="CMIT_KB",
        iteration_name=f"{current_date.strftime('%Y年%m月')}迭代",
        start_date=start_date,
        end_date=end_date
    )
    
    # 配置迭代周期
    schedule_config = IterationScheduleConfig(
        config_id=f"CMIT_KB_schedule",
        project_id="CMIT_KB",
        schedule_type="monthly",
        start_day=1,
        end_day=0  # 0表示月底
    )
```

## 九、索引和性能优化

### 9.1 复合索引设计
```sql
-- 泳道图节点实例查询优化
CREATE INDEX idx_iteration_status ON swimlane_node_instance(iteration_id, status);

-- 任务查询优化
CREATE INDEX idx_iteration_assignee_status ON task(iteration_id, assignee, status);

-- 项目成员查询优化
CREATE INDEX idx_project_role_active ON project_member(project_id, role_in_project, is_active);
```

### 9.2 分区表设计（大数据量时考虑）
```sql
-- 对按月迭代的节点实例表进行分区
ALTER TABLE swimlane_node_instance 
PARTITION BY RANGE (TO_DAYS(created_at)) (
    PARTITION p_202401 VALUES LESS THAN (TO_DAYS('2024-02-01')),
    PARTITION p_202402 VALUES LESS THAN (TO_DAYS('2024-03-01')),
    -- ...
);
```

## 十、数据一致性约束

### 10.1 项目经理数量限制
```sql
-- 应用层控制，数据库层面无硬性约束
-- 在添加项目经理时检查数量
```

### 10.2 泳道图模板完整性
```sql
-- 删除模板时级联删除相关数据
ON DELETE CASCADE
```

### 10.3 迭代与泳道图节点实例的一致性
```sql
-- 删除迭代时级联删除相关节点实例
ALTER TABLE swimlane_node_instance 
ADD CONSTRAINT fk_iteration 
FOREIGN KEY (iteration_id) 
REFERENCES monthly_iteration(iteration_id) 
ON DELETE CASCADE;
```

## 十一、初始化数据

### 11.1 创建默认admin用户
```python
# scripts/init_admin_user.py
from datetime import datetime
import hashlib

admin_password = hashlib.sha256("admin123".encode()).hexdigest()
admin_user = {
    "user_id": "admin_001",
    "user_name": "System Admin",
    "email": "admin@example.com",
    "password_hash": admin_password,
    "role_level": "admin",
    "department": "IT",
    "position": "Administrator",
    "is_active": True
}
```

## 十二、API接口设计

### 12.1 用户管理接口
```
POST   /api/v1/users                # 创建用户
GET    /api/v1/users/{user_id}       # 获取用户信息
PUT    /api/v1/users/{user_id}       # 更新用户信息
GET    /api/v1/users                 # 获取用户列表（分页）
POST   /api/v1/users/{user_id}/activate   # 激活用户
POST   /api/v1/users/{user_id}/deactivate   # 停用用户
```

### 12.2 项目管理接口
```
POST   /api/v1/projects              # 创建项目（admin）
PUT    /api/v1/projects/{project_id} # 更新项目（项目经理）
GET    /api/v1/projects/{project_id}/managers    # 获取项目经理
POST   /api/v1/projects/{project_id}/managers    # 添加项目经理
DELETE /api/v1/projects/{project_id}/managers/{user_id}  # 移除项目经理
GET    /api/v1/projects/{project_id}/members     # 获取项目成员
POST   /api/v1/projects/{project_id}/members     # 添加项目成员
DELETE /api/v1/projects/{project_id}/members/{user_id}  # 移除项目成员
```

### 12.3 泳道图接口
```
GET    /api/v1/swimlane-templates             # 获取泳道图模板列表
GET    /api/v1/swimlane-templates/{template_id} # 获取泳道图模板详情
POST   /api/v1/swimlane-templates              # 创建泳道图模板（项目经理）
PUT    /api/v1/swimlane-templates/{template_id} # 更新泳道图模板
POST   /api/v1/projects/{project_id}/swimlane  # 为项目关联泳道图
GET    /api/v1/projects/{project_id}/swimlane  # 获取项目的泳道图
```

### 12.4 节点实例接口
```
POST   /api/v1/iterations/{iteration_id}/node-instances  # 创建节点实例
GET    /api/v1/iterations/{iteration_id}/node-instances  # 获取节点实例列表
PUT    /api/v1/node-instances/{instance_id}     # 更新节点状态
GET    /api/v1/node-instances/{instance_id}     # 获取节点实例详情
```

### 12.5 任务接口
```
POST   /api/v1/node-instances/{instance_id}/tasks  # 创建任务
GET    /api/v1/node-instances/{instance_id}/tasks  # 获取任务列表
PUT    /api/v1/tasks/{task_id}                   # 更新任务
GET    /api/v1/tasks/{task_id}                   # 获取任务详情
POST   /api/v1/tasks/{task_id}/sync-tfs          # 同步到TFS
```

## 十三、与现有Repository的整合

### 13.1 扩展现有ProjectRepository
```python
class ProjectRepository(BaseRepository[ProjectModel]):
    # 现有方法保持不变
    
    # 新增方法
    async def get_project_managers(self, project_id: str) -> List[ProjectManagerModel]
    async def get_project_members(self, project_id: str) -> List[ProjectMemberModel]
    async def get_project_swimlane(self, project_id: str) -> dict
    async def get_active_iteration_with_swimlane(self, project_id: str) -> dict
```

### 13.2 扩展现有IterationRepository
```python
class IterationRepository(BaseRepository[MonthlyIterationModel]):
    # 现有方法保持不变
    
    # 新增方法
    async def create_iteration_with_swimlane_nodes(self, project_id: str, iteration_data: dict) -> MonthlyIterationModel
    async def get_iteration_swimlane_nodes(self, iteration_id: str) -> List[dict]
    async def get_iteration_progress_details(self, iteration_id: str) -> dict
```

## 十四、总结

### 14.1 新增表清单
1. 用户管理：user, project_manager, project_member
2. 泳道图管理：swimlane_template, project_swimlane, swimlane_role, swimlane_stage, swimlane_branch, swimlane_node, swimlane_edge, swimlane_artifact
3. 节点状态追踪：swimlane_node_instance, task
4. 迭代管理：iteration_schedule_config

### 14.2 表关系总结
- user → project_manager (1:N)
- user → project_member (1:N)
- project → project_manager (1:N, max 3)
- project → project_member (1:N)
- project → project_swimlane (1:N)
- project_swimlane → swimlane_template (N:1)
- swimlane_template → swimlane_role (1:N)
- swimlane_template → swimlane_stage (1:N)
- swimlane_stage → swimlane_branch (1:N)
- swimlane_template → swimlane_node (1:N)
- swimlane_template → swimlane_edge (1:N)
- swimlane_template → swimlane_artifact (1:N)
- monthly_iteration → swimlane_node_instance (1:N)
- swimlane_node_instance → task (1:N)

### 14.3 数据流向
```
用户请求 → 权限验证 → 业务逻辑 → Repository操作 → MySQL数据库
```

### 14.4 扩展性设计
- 泳道图模板可以灵活扩展
- 支持多种迭代周期
- 节点状态可扩展
- 支持多语言
- 为二期AI预留接口

### 14.5 性能考虑
- 适当的索引设计
- 复杂查询的优化
- 大数据量时的分区策略
- 缓存机制预留

### 14.6 安全考虑
- 用户权限等级控制
- 项目成员管理权限
- 泳道图编辑权限
- 操作审计日志
- 数据加密存储

### 14.7 兼容性考虑
- 与现有13张表的兼容
- 现有Repository的扩展
- 现有API的兼容
- 数据迁移路径

### 14.8 后续工作
1. 实现新增表的SQLAlchemy模型
2. 实现新增Repository类
3. 实现数据迁移脚本
4. 实现相关的API接口
5. 编写单元测试
6. 性能测试和优化

---

**文档版本**: v1.0  
**创建时间**: 2024-06-18  
**最后更新**: 2024-06-18  
**作者**: PPM开发团队