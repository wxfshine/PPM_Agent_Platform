# PPM Agent Platform - 用户认证与权限系统实现总结

## 实现概述

已完成用户认证和权限系统的完整后端实现，包括数据库模型、业务服务层、API接口和数据初始化脚本。

---

## 已完成的阶段

### Stage 1: 数据持久层 - 现有表结构修改
- **文件**: `app/persistence/models/core_model.py`
- **修改内容**:
  - `ProjectModel`: 添加 `is_deleted`, `created_at`, `updated_at` 字段
  - `ProjectMemberModel`: 添加 `is_active`, `joined_at`, `swimlane_role_id` 字段
  - `ProjectManagerModel`: 添加 `assigned_by`, `is_primary` 字段

### Stage 2: 数据持久层 - 新建表模型
- **文件**: `app/persistence/models/swimlane_model.py`
  - `SwimlaneTemplateModel`: 添加 `project_id` 字段（支持项目专属模板）
  - `SwimlaneBranchModel`: 添加 `template_id` 字段
- **文件**: `app/persistence/models/core_model.py`
  - `ScheduleType` 枚举: WEEKLY, MONTHLY, YEARLY, CUSTOM
  - `IterationScheduleConfigModel`: 迭代计划配置表
- **文件**: `app/persistence/models/extension_model.py`
  - `TaskImportance` 枚举: LOW, MEDIUM, HIGH, CRITICAL
  - `CompletionSystem` 枚举: TFS, OUTLOOK, ALIYUN_UC, DEV_ENV, MANUAL_TEST, AUTO_TEST, OTHER
  - `TaskInstanceStatus` 枚举
  - `NodeTaskConfigModel`: 节点任务配置表
  - `TaskInstanceModel`: 任务实例表（数据采集层写入）
- **文件**: `app/persistence/models/__init__.py`
  - 更新模型导出

### Stage 3: 核心业务层服务实现
- **文件**: `app/core_business/services/user_service.py`
  - Argon2id 密码哈希 (`time_cost=3, memory_cost=65536, parallelism=4`)
  - 用户认证、创建、查询、更新、删除
  - `initialize_default_users()`: 初始化3个测试账号
- **文件**: `app/core_business/services/project_permission_service.py`
  - 权限检查: `is_admin()`, `is_project_manager()`, `is_project_member()`
  - 功能权限: `can_manage_project()`, `can_configure_swimlane()`, `can_manage_members()`
  - 成员管理: `add_project_manager()`, `add_project_member()`, `remove_project_manager()`, `remove_project_member()`
- **文件**: `app/core_business/services/project_config_service.py`
  - 泳道模板管理: `create_project_swimlane()`, `clone_global_swimlane_to_project()`
  - 迭代计划配置: `set_iteration_schedule()`, `get_iteration_schedule()`
  - 节点任务配置: `add_node_task_config()`, `get_node_task_configs()`, `get_nodes_without_tasks()`

### Stage 4: 展示层 API 实现
- **文件**: `app/presentation/api/v1/project_config.py`
  - 迭代计划配置 API: `POST /{project_id}/iteration-schedule`, `GET /{project_id}/iteration-schedule`
  - 泳道模板 API: `POST /{project_id}/swimlane-templates`, `GET /{project_id}/swimlane-templates`
  - 节点任务配置 API: `POST /{project_id}/node-task-configs`, `GET /{project_id}/node-task-configs`, `DELETE /{project_id}/node-task-configs/{config_id}`, `PATCH /{project_id}/node-task-configs/{config_id}`
  - 权限控制: PM 或 Admin 可操作，Member 仅可查看
- **文件**: `app/core_business/services/user_management_service.py`
  - 更新密码哈希算法为 Argon2id（向后兼容 PBKDF2）
- **文件**: `main.py`
  - 注册新的 `project_config_router`

### Stage 6: 数据初始化脚本
- **文件**: `scripts/init_data.py`
  - `init_database()`: 初始化数据库表结构
  - `create_test_users()`: 创建3个测试用户
    - wangxf/admin (密码: wxf123) - 全局管理员
    - wangxf_pm/PM (密码: wxf_pm) - 项目经理
    - wangxf_member/member (密码: wxf_member) - 项目成员
  - `create_cmit_project()`: 创建 "CMIT知识库更新项目"
  - `setup_project_permissions()`: 设置项目权限
  - `create_iteration_schedule()`: 创建月度迭代计划
  - `create_project_swimlane_template()`: 创建项目泳道模板
  - `create_sample_node_task_configs()`: 创建示例节点任务配置

---

## 权限矩阵

| 角色 | 创建项目 | 管理项目成员 | 配置泳道图 | 配置迭代方式 | 配置节点任务 | 查看项目 |
|------|---------|-------------|-----------|-------------|-------------|---------|
| Admin | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| PM | ❌ | ✅ (自己的项目) | ✅ (自己的项目) | ✅ (自己的项目) | ✅ (自己的项目) | ✅ |
| Member | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ (参与的项目) |

---

## 新增依赖

```bash
pip install argon2-cffi
```

---

## 使用方式

### 1. 初始化数据
```bash
python scripts/init_data.py
```

### 2. 登录获取 Token
```bash
curl -X POST "http://localhost:8000/api/v1/users/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "wangxf@example.com", "password": "wxf123"}'
```

### 3. 配置项目迭代计划 (Admin/PM)
```bash
curl -X POST "http://localhost:8000/api/v1/project-config/cmit_kb_update/iteration-schedule" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "config_id": "cmit_schedule_01",
    "schedule_type": "monthly",
    "start_date": "2026-01-01T00:00:00",
    "iteration_count": 12
  }'
```

### 4. 创建节点任务配置 (Admin/PM)
```bash
curl -X POST "http://localhost:8000/api/v1/project-config/cmit_kb_update/node-task-configs" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "config_id": "task_001",
    "template_id": "cmit_template_01",
    "node_id": "dev_complete",
    "task_name": "开发完成检查",
    "task_owner_role": "developer",
    "importance": "high",
    "is_required": true,
    "completion_system": "dev_env"
  }'
```

---

## 待完成

- **Stage 5**: 前端页面实现（登录页、项目管理页、权限配置页等）

