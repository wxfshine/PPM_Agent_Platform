# 数据库初始化脚本说明

## 项目概述

PPM Agent Platform 数据库初始化脚本，包含用户、项目、泳道图模板等核心数据。

## 快速开始

### 1. 初始化数据库（首次使用）

```bash
# 创建表结构
python scripts/init_db.py

# 导入泳道图数据
mysql> SOURCE c:/Users/wangxf/source/repos/PPM_Agent_Platform/scripts/import_cmit_kb_full_workflow.sql;

# 导入基础数据（用户、项目等）
mysql> SOURCE c:/Users\wangxf\source\repos\PPM_Agent_Platform/scripts/init_core_data_final_v4.sql;

# 更新密码（Argon2id格式）
mysql> SOURCE c:/Users\wangxf\source\repos\PPM_Agent_Platform/scripts/update_passwords.sql;
```

### 2. 重置数据库

```bash
# 删除并重新创建数据库
python scripts/init_db.py --reset-db
```

## 包含的数据

### 1. 用户账号 (3个测试账号)

| 邮箱 | 密码 | 角色 |
|------|------|------|
| wangxf@example.com | wxf123 | 管理员 (admin) |
| wangxf_pm@example.com | wxf_pm | 项目经理 (pm) |
| wangxf_member@example.com | wxf_member | 成员 (member) |

**注意**：密码使用 Argon2id 算法加密

### 2. 项目

- **项目ID**: `cmit_kb_update`
- **项目名称**: CMIT KB 更新项目
- **状态**: 进行中

### 3. 泳道图模板

- **模板ID**: `cmit_kb_update_template_01`
- **名称**: CMIT KB 更新研发、测试、发布完整流程
- **数据**: 8个角色、7个阶段、21个分支、41个节点、50条边

### 4. 月度迭代

- 2024年1月迭代（进行中）
- 2024年2月迭代（规划中）

## 主要脚本说明

| 脚本 | 用途 | 执行时机 |
|------|------|----------|
| `init_db.py` | 创建/重置数据库表结构 | 首次使用或需要重置时 |
| `import_cmit_kb_full_workflow.sql` | 导入泳道图完整数据 | 表结构创建后 |
| `init_core_data_final_v4.sql` | 导入用户、项目等基础数据 | 泳道图数据导入后 |
| `update_passwords.sql` | 更新用户密码为Argon2id格式 | 基础数据导入后 |

## 验证数据

```sql
USE ppm_platform;

-- 查看用户
SELECT user_id, user_name, email, role_level FROM user;

-- 查看项目
SELECT project_id, project_name, owner, status FROM project;

-- 查看泳道图统计
SELECT 
    (SELECT COUNT(*) FROM swimlane_template) as templates,
    (SELECT COUNT(*) FROM swimlane_role) as roles,
    (SELECT COUNT(*) FROM swimlane_stage) as stages,
    (SELECT COUNT(*) FROM swimlane_node) as nodes,
    (SELECT COUNT(*) FROM swimlane_edge) as edges;

-- 查看项目成员
SELECT pm.project_id, pm.user_id, pm.role_in_project 
FROM project_member pm 
WHERE pm.project_id = 'cmit_kb_update';
```

## 注意事项

1. **密码加密**: 使用 Argon2id 算法，与系统认证模块兼容
2. **外键约束**: 注意执行顺序，先导入用户再导入项目成员
3. **字符集**: 使用 utf8mb4_unicode_ci 确保中文正常显示
