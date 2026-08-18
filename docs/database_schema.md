# PPM Agent Platform 数据库 Schema

## 1. 数据库概述

PPM Agent Platform 使用 MySQL 5.7+/8.0 作为数据库，采用分表设计，共包含以下几大类表：

| 分类 | 表数量 | 说明 |
|------|--------|------|
| 用户权限 | 5 | user, user_role, permission, role_permission, project_member |
| 核心业务 | 6 | project, iteration, iteration_instance, process_node, node_task_config, task_instance |
| 邮件相关 | 2 | project_email_config, email_raw_message |
| 泳道图 | 9 | swimlane_template, swimlane_role, swimlane_stage, swimlane_branch, swimlane_node, swimlane_edge, swimlane_artifact, swimlane_node_instance, swimlane_visualization |
| 权限扩展 | 2 | user_project_role, project_permission |

---

## 2. 用户权限表

### 2.1 user 表

```sql
CREATE TABLE `user` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '用户ID',
  `email` VARCHAR(255) NOT NULL UNIQUE COMMENT '邮箱（登录账号）',
  `password_hash` VARCHAR(512) NOT NULL COMMENT '密码哈希（Argon2id）',
  `username` VARCHAR(100) DEFAULT NULL COMMENT '用户名',
  `department` VARCHAR(100) DEFAULT NULL COMMENT '部门',
  `position` VARCHAR(100) DEFAULT NULL COMMENT '职位',
  `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否激活',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';
```

**字段说明**:
| 字段 | 类型 | 说明 |
|------|------|------|
| id | VARCHAR(64) | 用户唯一标识，UUID格式 |
| email | VARCHAR(255) | 邮箱地址，作为登录账号，唯一约束 |
| password_hash | VARCHAR(512) | Argon2id哈希后的密码 |
| username | VARCHAR(100) | 显示名称 |
| department | VARCHAR(100) | 所属部门 |
| position | VARCHAR(100) | 职位 |

### 2.2 user_role 表

```sql
CREATE TABLE `user_role` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '主键ID',
  `user_id` VARCHAR(64) NOT NULL COMMENT '用户ID',
  `role_id` VARCHAR(64) NOT NULL COMMENT '角色ID',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_user_role_user_id` (`user_id`),
  INDEX `idx_user_role_role_id` (`role_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户角色关联表';
```

### 2.3 permission 表

```sql
CREATE TABLE `permission` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '权限ID',
  `name` VARCHAR(100) NOT NULL COMMENT '权限名称',
  `code` VARCHAR(100) NOT NULL UNIQUE COMMENT '权限编码',
  `description` VARCHAR(500) DEFAULT NULL COMMENT '权限描述',
  `resource_type` VARCHAR(50) DEFAULT NULL COMMENT '资源类型',
  `resource_action` VARCHAR(50) DEFAULT NULL COMMENT '资源操作',
  `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否激活',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='权限定义表';
```

### 2.4 role_permission 表

```sql
CREATE TABLE `role_permission` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '主键ID',
  `role_id` VARCHAR(64) NOT NULL COMMENT '角色ID',
  `permission_id` VARCHAR(64) NOT NULL COMMENT '权限ID',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_role_permission_role_id` (`role_id`),
  INDEX `idx_role_permission_permission_id` (`permission_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色权限关联表';
```

### 2.5 project_member 表

```sql
CREATE TABLE `project_member` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '主键ID',
  `project_id` VARCHAR(64) NOT NULL COMMENT '项目ID',
  `user_id` VARCHAR(64) NOT NULL COMMENT '用户ID',
  `role` VARCHAR(50) NOT NULL COMMENT '项目角色（admin/pm/member）',
  `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否激活',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_project_member_project_id` (`project_id`),
  INDEX `idx_project_member_user_id` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='项目成员表';
```

---

## 3. 核心业务表

### 3.1 project 表

```sql
CREATE TABLE `project` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '项目ID',
  `name` VARCHAR(255) NOT NULL COMMENT '项目名称',
  `description` TEXT DEFAULT NULL COMMENT '项目描述',
  `owner_id` VARCHAR(64) NOT NULL COMMENT '项目所有者ID',
  `status` VARCHAR(50) DEFAULT 'active' COMMENT '项目状态（active/archived）',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_project_owner_id` (`owner_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='项目表';
```

### 3.2 iteration 表

```sql
CREATE TABLE `iteration` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '迭代ID',
  `project_id` VARCHAR(64) NOT NULL COMMENT '项目ID',
  `name` VARCHAR(255) NOT NULL COMMENT '迭代名称',
  `description` TEXT DEFAULT NULL COMMENT '迭代描述',
  `schedule_type` VARCHAR(50) NOT NULL COMMENT '迭代类型（weekly/monthly/yearly/custom）',
  `start_date` DATE NOT NULL COMMENT '开始日期',
  `end_date` DATE NOT NULL COMMENT '结束日期',
  `status` VARCHAR(50) DEFAULT 'active' COMMENT '迭代状态（active/completed）',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_iteration_project_id` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='迭代表';
```

### 3.3 iteration_instance 表

```sql
CREATE TABLE `iteration_instance` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY COMMENT '自增主键',
  `instance_id` VARCHAR(50) NOT NULL UNIQUE COMMENT '实例标识（MD5哈希前16位）',
  `project_id` VARCHAR(50) NOT NULL COMMENT '项目ID',
  `template_id` VARCHAR(50) NOT NULL COMMENT '关联泳道图模板ID',
  `schedule_type` VARCHAR(20) NOT NULL DEFAULT 'monthly' COMMENT '调度类型（weekly/monthly/yearly/custom）',
  `period_label` VARCHAR(50) NOT NULL COMMENT '周期标签（如：2026年7月）',
  `start_date` DATE NOT NULL COMMENT '开始日期',
  `end_date` DATE NOT NULL COMMENT '结束日期',
  `status` VARCHAR(20) NOT NULL DEFAULT 'planned' COMMENT '状态（planned/in_progress/completed）',
  `is_auto_generated` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '是否自动创建',
  `created_by` VARCHAR(50) DEFAULT NULL COMMENT '创建人',
  `updated_by` VARCHAR(50) DEFAULT NULL COMMENT '更新人',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `is_deleted` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否删除（软删除）',
  INDEX `idx_iteration_instance_project_id` (`project_id`),
  INDEX `idx_iteration_instance_instance_id` (`instance_id`),
  INDEX `idx_iteration_instance_template_id` (`template_id`),
  INDEX `idx_iteration_instance_start_date` (`start_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='迭代实例表';
```

**实例ID格式**: MD5哈希前16位
```python
raw = f"{schedule_type}_{project_id}_{template_id}_{start_date.strftime('%Y%m%d')}"
instance_id = hashlib.md5(raw.encode()).hexdigest()[:16]
```
- 示例: `99d0f5deaaaa6c81`
- 说明: 确定性生成，同一参数始终生成相同ID，便于软删除恢复

**唯一约束**: `uk_instance_id` 仅约束 `instance_id`，不含 `is_deleted`。
软删除的记录仍占用该ID，因此重建时需先检查是否已存在软删除记录并恢复，否则会触发 `Duplicate entry` 错误。

**软删除恢复逻辑**: `_create_instance` 方法在创建前先通过 `get_by_instance_id(include_deleted=True)` 查询是否已有同ID记录（含软删除），若存在且已软删除，则恢复（`is_deleted=0`）而非重建。

### 3.4 process_node 表

```sql
CREATE TABLE `process_node` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '节点ID',
  `project_id` VARCHAR(64) NOT NULL COMMENT '项目ID',
  `template_id` VARCHAR(64) DEFAULT NULL COMMENT '关联泳道图模板ID',
  `node_id` VARCHAR(64) NOT NULL COMMENT '泳道图节点ID',
  `node_type` VARCHAR(50) DEFAULT 'task' COMMENT '节点类型（task/review/decision/milestone/output）',
  `title` TEXT NOT NULL COMMENT '节点标题（JSON格式，多语言）',
  `description` TEXT DEFAULT NULL COMMENT '节点描述',
  `status` VARCHAR(50) DEFAULT 'pending' COMMENT '节点状态（pending/active/completed/blocked）',
  `priority` INT DEFAULT 0 COMMENT '优先级',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_process_node_project_id` (`project_id`),
  INDEX `idx_process_node_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='流程节点表';
```

### 3.5 node_task_config 表

```sql
CREATE TABLE `node_task_config` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '配置ID',
  `project_id` VARCHAR(64) NOT NULL COMMENT '项目ID',
  `template_id` VARCHAR(64) NOT NULL COMMENT '泳道图模板ID',
  `node_id` VARCHAR(64) NOT NULL COMMENT '节点ID',
  `config_name` VARCHAR(255) NOT NULL COMMENT '配置名称',
  `email_parsing_mode` VARCHAR(50) DEFAULT 'keyword' COMMENT '邮件解析模式（keyword/template）',
  `email_keywords` TEXT DEFAULT NULL COMMENT '关键词列表（JSON数组）',
  `email_template_pattern` TEXT DEFAULT NULL COMMENT '结构化模板规则（JSON格式）',
  `email_status_mapping` TEXT DEFAULT NULL COMMENT '状态映射规则（JSON格式）',
  `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否启用',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_node_task_config_project_id` (`project_id`),
  INDEX `idx_node_task_config_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='节点任务配置表';
```

**email_template_pattern 结构**:
```json
{
  "block_separator": "==========",
  "sample_email_text": "当前节点名称: 发布准备\\n当前节点状态：已完成",
  "fields": [
    {
      "field_name": "node_name",
      "label_prefix": "当前节点名称:",
      "value_type": "string",
      "required": true
    },
    {
      "field_name": "node_status",
      "label_prefix": "当前节点状态：",
      "value_type": "string",
      "required": true
    }
  ]
}
```

**email_status_mapping 结构**:
```json
{
  "进行中": "active",
  "已完成": "completed",
  "阻塞": "blocked",
  "待开始": "pending"
}
```

### 3.6 task_instance 表

```sql
CREATE TABLE `task_instance` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '任务实例ID',
  `project_id` VARCHAR(64) NOT NULL COMMENT '项目ID',
  `template_id` VARCHAR(64) NOT NULL COMMENT '泳道图模板ID',
  `node_id` VARCHAR(64) NOT NULL COMMENT '节点ID',
  `node_task_config_id` VARCHAR(64) NOT NULL COMMENT '关联任务配置ID',
  `iteration_instance_id` VARCHAR(64) DEFAULT NULL COMMENT '关联迭代实例ID',
  `email_id` VARCHAR(64) DEFAULT NULL COMMENT '关联邮件ID',
  `status` VARCHAR(50) DEFAULT 'pending' COMMENT '任务状态（pending/active/completed/blocked）',
  `raw_data` TEXT DEFAULT NULL COMMENT '原始数据（邮件解析结果，JSON格式，包含received_time）',
  `actual_start_date` DATETIME DEFAULT NULL COMMENT '实际开始时间',
  `actual_end_date` DATETIME DEFAULT NULL COMMENT '实际结束时间（系统处理时间）',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_task_instance_project_id` (`project_id`),
  INDEX `idx_task_instance_node_id` (`node_id`),
  INDEX `idx_task_instance_node_task_config_id` (`node_task_config_id`),
  INDEX `idx_task_instance_iteration_instance_id` (`iteration_instance_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='任务实例表';
```

**raw_data 结构（邮件解析结果）**:
```json
{
  "received_time": "2026-07-15T14:30:00",
  "subject": "关于发布准备进度汇报",
  "sender": "wangjh@cmgos.com",
  "parsed_fields": {
    "node_name": "发布准备",
    "node_status": "已完成",
    "同步日期": "2026-07-15",
    "汇报人": "Wang Jianheng",
    "汇报人邮箱": "wangjh@cmgos.com"
  }
}
```

**节点完成时间计算规则**:
1. 从任务实例的 `raw_data` 中提取 `received_time`（邮件接收时间）
2. 如果 `raw_data` 为字符串格式，先解析为JSON对象
3. 如果邮件接收时间不存在，使用 `actual_end_date`（系统处理时间）
4. 取所有已完成任务中**最早**的时间作为节点完成时间

---

## 4. 邮件相关表

### 4.1 project_email_config 表

```sql
CREATE TABLE `project_email_config` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '配置ID',
  `project_id` VARCHAR(64) NOT NULL COMMENT '项目ID',
  `email_address` VARCHAR(255) NOT NULL COMMENT '邮箱地址',
  `email_password` TEXT NOT NULL COMMENT '邮箱密码（Fernet加密）',
  `imap_server` VARCHAR(100) DEFAULT NULL COMMENT 'IMAP服务器',
  `imap_port` INT DEFAULT 993 COMMENT 'IMAP端口',
  `smtp_server` VARCHAR(100) DEFAULT NULL COMMENT 'SMTP服务器',
  `smtp_port` INT DEFAULT 587 COMMENT 'SMTP端口',
  `sync_interval` INT DEFAULT 30 COMMENT '同步间隔（分钟），必须为5/15/30/60之一',
  `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否启用',
  `is_default` TINYINT(1) DEFAULT 0 COMMENT '是否默认配置',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_project_email_config_project_id` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='项目邮箱配置表';
```

### 4.2 email_raw_message 表

```sql
CREATE TABLE `email_raw_message` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '邮件ID',
  `project_id` VARCHAR(64) NOT NULL COMMENT '项目ID',
  `iteration_instance_id` VARCHAR(64) DEFAULT NULL COMMENT '关联迭代实例ID',
  `message_id` VARCHAR(500) DEFAULT NULL COMMENT '邮件原始Message-ID',
  `subject` VARCHAR(500) DEFAULT NULL COMMENT '邮件主题',
  `sender` VARCHAR(255) DEFAULT NULL COMMENT '发件人',
  `sender_email` VARCHAR(255) DEFAULT NULL COMMENT '发件人邮箱',
  `recipient` VARCHAR(255) DEFAULT NULL COMMENT '收件人',
  `received_time` DATETIME DEFAULT NULL COMMENT '邮件接收时间',
  `body` LONGTEXT DEFAULT NULL COMMENT '邮件正文',
  `body_html` LONGTEXT DEFAULT NULL COMMENT 'HTML正文',
  `attachments` TEXT DEFAULT NULL COMMENT '附件列表（JSON格式）',
  `is_processed` TINYINT(1) DEFAULT 0 COMMENT '是否已处理',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_email_raw_message_project_id` (`project_id`),
  INDEX `idx_email_raw_message_iteration_instance_id` (`iteration_instance_id`),
  INDEX `idx_email_raw_message_received_time` (`received_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='邮件原始数据表';
```

**邮件统计查询示例（new_count）**:
```sql
-- 统计迭代周期内新增邮件数
SELECT COUNT(*) AS new_count
FROM email_raw_message
WHERE iteration_instance_id = '99d0f5deaaaa6c81'
  AND is_deleted = 0
  AND received_time >= '2026-07-01 00:00:00'
  AND received_time <= '2026-07-31 23:59:59';
```

**邮件重新关联查询示例（reassociate_emails）**:
```sql
-- 查找未关联迭代实例的邮件（iteration_instance_id 为 NULL）
SELECT message_id, received_time, project_id
FROM email_raw_message
WHERE iteration_instance_id IS NULL
  AND is_deleted = 0;

-- 查找关联到已删除迭代实例的邮件
SELECT e.message_id, e.iteration_instance_id, e.received_time
FROM email_raw_message e
LEFT JOIN iteration_instance i ON e.iteration_instance_id = i.instance_id
WHERE e.is_deleted = 0
  AND (i.instance_id IS NULL OR i.is_deleted = 1);

-- 重新关联邮件到正确的迭代实例
UPDATE email_raw_message e
JOIN iteration_instance i ON e.project_id = i.project_id
SET e.iteration_instance_id = i.instance_id
WHERE e.is_deleted = 0
  AND i.is_deleted = 0
  AND DATE(e.received_time) BETWEEN i.start_date AND i.end_date;
```

**日期类型兼容说明**:
- `email_raw_message.received_time` 为 `DATETIME` 类型
- `iteration_instance.start_date` / `end_date` 为 `DATE` 类型
- Python ORM 中需将 `received_time` 调用 `.date()` 转为 `date` 类型后再比较，避免 `can't compare datetime.datetime to datetime.date` 异常

---

## 5. 泳道图相关表

### 5.1 swimlane_template 表

```sql
CREATE TABLE `swimlane_template` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '模板ID',
  `project_id` VARCHAR(64) NOT NULL COMMENT '项目ID',
  `name` VARCHAR(255) NOT NULL COMMENT '模板名称',
  `description` TEXT DEFAULT NULL COMMENT '模板描述',
  `default_locale` VARCHAR(20) DEFAULT 'zh-CN' COMMENT '默认语言',
  `is_active` TINYINT(1) DEFAULT 1 COMMENT '是否启用',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_swimlane_template_project_id` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='泳道图模板表';
```

### 5.2 swimlane_role 表

```sql
CREATE TABLE `swimlane_role` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '角色ID',
  `template_id` VARCHAR(64) NOT NULL COMMENT '模板ID',
  `role_id` VARCHAR(100) NOT NULL COMMENT '角色标识',
  `role_name` TEXT NOT NULL COMMENT '角色名称（JSON格式，多语言）',
  `order` INT DEFAULT 0 COMMENT '排序号',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_swimlane_role_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='泳道角色表';
```

**role_name 多语言格式**:
```json
{
  "zh-CN": "产品经理",
  "en-US": "Product Manager"
}
```

### 5.3 swimlane_stage 表

```sql
CREATE TABLE `swimlane_stage` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '阶段ID',
  `template_id` VARCHAR(64) NOT NULL COMMENT '模板ID',
  `stage_id` VARCHAR(100) NOT NULL COMMENT '阶段标识',
  `stage_name` TEXT NOT NULL COMMENT '阶段名称（JSON格式，多语言）',
  `order` INT DEFAULT 0 COMMENT '排序号',
  `has_branches` TINYINT(1) DEFAULT 0 COMMENT '是否有分支',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_swimlane_stage_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='泳道阶段表';
```

### 5.4 swimlane_branch 表

```sql
CREATE TABLE `swimlane_branch` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '分支ID',
  `template_id` VARCHAR(64) NOT NULL COMMENT '模板ID',
  `stage_id` VARCHAR(100) NOT NULL COMMENT '所属阶段ID',
  `branch_id` VARCHAR(100) NOT NULL COMMENT '分支标识',
  `branch_name` TEXT NOT NULL COMMENT '分支名称（JSON格式，多语言）',
  `order` INT DEFAULT 0 COMMENT '排序号',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_swimlane_branch_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='泳道分支表';
```

**默认分支规则**:
- 当阶段没有分支（`has_branches = 0`）时，系统自动创建默认分支 `${stage_id}_default`
- 默认分支名称为阶段名称 + "默认分支"

### 5.5 swimlane_node 表

```sql
CREATE TABLE `swimlane_node` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '节点ID',
  `template_id` VARCHAR(64) NOT NULL COMMENT '模板ID',
  `node_id` VARCHAR(100) NOT NULL COMMENT '节点标识',
  `role_id` VARCHAR(100) NOT NULL COMMENT '所属角色ID',
  `stage_id` VARCHAR(100) NOT NULL COMMENT '所属阶段ID',
  `branch_id` VARCHAR(100) DEFAULT NULL COMMENT '所属分支ID',
  `node_type` VARCHAR(50) DEFAULT 'task' COMMENT '节点类型（task/review/decision/milestone/output）',
  `title` TEXT NOT NULL COMMENT '节点标题（JSON格式，多语言）',
  `description` TEXT DEFAULT NULL COMMENT '节点描述',
  `priority` INT DEFAULT 0 COMMENT '优先级',
  `x` INT DEFAULT 0 COMMENT 'X坐标',
  `y` INT DEFAULT 0 COMMENT 'Y坐标',
  `width` INT DEFAULT 0 COMMENT '宽度',
  `height` INT DEFAULT 0 COMMENT '高度',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_swimlane_node_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='泳道节点表';
```

### 5.6 swimlane_edge 表

```sql
CREATE TABLE `swimlane_edge` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '边ID',
  `template_id` VARCHAR(64) NOT NULL COMMENT '模板ID',
  `edge_id` VARCHAR(100) NOT NULL COMMENT '边标识',
  `from_node_id` VARCHAR(100) NOT NULL COMMENT '起始节点ID',
  `to_node_id` VARCHAR(100) NOT NULL COMMENT '目标节点ID',
  `edge_type` VARCHAR(50) DEFAULT 'normal' COMMENT '边类型（normal/conditional/parallel）',
  `label` TEXT DEFAULT NULL COMMENT '边标签（JSON格式，多语言）',
  `source_side` VARCHAR(10) DEFAULT 'right' COMMENT '源节点连接边（top/bottom/left/right）',
  `target_side` VARCHAR(10) DEFAULT 'left' COMMENT '目标节点连接边（top/bottom/left/right）',
  `path` TEXT DEFAULT NULL COMMENT '路径坐标（SVG路径格式）',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_swimlane_edge_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='泳道边表';
```

### 5.7 swimlane_artifact 表

```sql
CREATE TABLE `swimlane_artifact` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '产物ID',
  `template_id` VARCHAR(64) NOT NULL COMMENT '模板ID',
  `artifact_id` VARCHAR(100) NOT NULL COMMENT '产物标识',
  `artifact_name` TEXT NOT NULL COMMENT '产物名称（JSON格式，多语言）',
  `artifact_type` VARCHAR(50) DEFAULT 'document' COMMENT '产物类型（document/code/test/report）',
  `node_id` VARCHAR(100) DEFAULT NULL COMMENT '关联节点ID',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_swimlane_artifact_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='泳道产物表';
```

### 5.8 swimlane_node_instance 表

```sql
CREATE TABLE `swimlane_node_instance` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '实例ID',
  `template_id` VARCHAR(64) NOT NULL COMMENT '模板ID',
  `iteration_instance_id` VARCHAR(64) NOT NULL COMMENT '迭代实例ID',
  `node_id` VARCHAR(100) NOT NULL COMMENT '节点ID',
  `status` VARCHAR(50) DEFAULT 'planned' COMMENT '节点状态（planned/active/completed/blocked）',
  `actual_start_date` DATETIME DEFAULT NULL COMMENT '实际开始时间',
  `actual_end_date` DATETIME DEFAULT NULL COMMENT '实际结束时间',
  `progress` INT DEFAULT 0 COMMENT '进度百分比',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_swimlane_node_instance_template_id` (`template_id`),
  INDEX `idx_swimlane_node_instance_iteration_instance_id` (`iteration_instance_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='泳道节点实例表';
```

### 5.9 swimlane_visualization 表

```sql
CREATE TABLE `swimlane_visualization` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '可视化ID',
  `template_id` VARCHAR(64) NOT NULL COMMENT '模板ID',
  `layout_config` TEXT DEFAULT NULL COMMENT '布局配置（JSON格式）',
  `style_config` TEXT DEFAULT NULL COMMENT '样式配置（JSON格式）',
  `is_deleted` TINYINT(1) DEFAULT 0 COMMENT '是否删除',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_swimlane_visualization_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='泳道图可视化配置表';
```

---

## 6. 权限扩展表

### 6.1 user_project_role 表

```sql
CREATE TABLE `user_project_role` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '主键ID',
  `user_id` VARCHAR(64) NOT NULL COMMENT '用户ID',
  `project_id` VARCHAR(64) NOT NULL COMMENT '项目ID',
  `role_id` VARCHAR(64) NOT NULL COMMENT '角色ID',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_user_project_role_user_id` (`user_id`),
  INDEX `idx_user_project_role_project_id` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户项目角色关联表';
```

### 6.2 project_permission 表

```sql
CREATE TABLE `project_permission` (
  `id` VARCHAR(64) NOT NULL PRIMARY KEY COMMENT '主键ID',
  `project_id` VARCHAR(64) NOT NULL COMMENT '项目ID',
  `permission_id` VARCHAR(64) NOT NULL COMMENT '权限ID',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX `idx_project_permission_project_id` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='项目权限表';
```

---

## 7. 状态枚举定义

### 7.1 节点/任务状态

| 状态值 | 说明 | 中文 | 英文 |
|--------|------|------|------|
| pending | 待开始 | pending | 待开始 |
| active | 进行中 | active | In Progress |
| completed | 已完成 | completed | Completed |
| blocked | 已阻塞 | blocked | Blocked |
| planned | 计划中 | planned | Planned |

### 7.2 项目状态

| 状态值 | 说明 |
|--------|------|
| active | 活跃 |
| archived | 归档 |

### 7.3 迭代类型

| 类型值 | 说明 |
|--------|------|
| weekly | 周迭代 |
| monthly | 月迭代 |
| yearly | 年迭代 |
| custom | 自定义迭代 |

---

## 8. 多语言字段格式

所有多语言字段采用JSON格式存储，支持以下语言键：

| 语言键 | 语言 |
|--------|------|
| zh-CN | 中文（简体） |
| zh-TW | 中文（繁体） |
| en-US | 英文（美国） |
| ja-JP | 日文 |

**通用格式**:
```json
{
  "zh-CN": "中文内容",
  "en-US": "English content"
}
```

**兼容格式**: 系统支持多种键格式（zh-CN, zh_CN, en-US, en_US），前端在解析时自动适配

---

## 9. 数据关系图

```
┌──────────┐      ┌──────────────────┐      ┌──────────────────┐
│   user   │──────│  project_member  │──────│    project       │
└──────────┘      └──────────────────┘      └─────────┬────────┘
                                                      │
         ┌────────────────────────────────────────────┼───────────────────────────────┐
         │                                            │                               │
         ▼                                            ▼                               ▼
┌──────────────────┐                    ┌──────────────────┐              ┌──────────────────────┐
│ swimlane_template│                    │ iteration        │              │ project_email_config │
└─────────┬────────┘                    └─────────┬────────┘              └──────────────────────┘
          │                                       │
    ┌─────┼─────┐                          ┌───────┴───────┐
    ▼     ▼     ▼                          ▼               ▼
┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐ ┌──────────────────┐
│role      │ │stage     │ │node      │ │iteration_instance│ │email_raw_message │
└──────────┘ └────┬─────┘ └────┬─────┘ └──────────────────┘ └──────────────────┘
                  │            │
                  ▼            ▼
             ┌──────────┐ ┌───────────────┐
             │branch    │ │node_task_config│
             └──────────┘ └───────┬───────┘
                                  │
                                  ▼
                            ┌───────────────┐
                            │ task_instance │
                            └───────────────┘
```

---

## 10. 数据库优化建议

### 10.1 索引优化

| 表名 | 建议索引 | 用途 |
|------|---------|------|
| task_instance | (project_id, node_id, status) | 节点进度查询 |
| email_raw_message | (project_id, received_time) | 迭代邮件统计 |
| email_raw_message | (iteration_instance_id) | 邮件重新关联查询 |
| iteration_instance | (project_id, schedule_type) | 迭代实例列表 |
| iteration_instance | (template_id, start_date) | 按模板和日期范围查询 |
| iteration_instance | (instance_id) UNIQUE | 软删除恢复查询（含软删除记录） |

### 10.2 查询优化

**节点进度查询优化**:
```sql
-- 使用批量查询减少数据库交互
SELECT t.* 
FROM task_instance t
JOIN node_task_config c ON t.node_task_config_id = c.id
WHERE t.project_id = ? 
  AND t.template_id = ?
  AND t.is_deleted = 0;
```

**邮件统计优化**:
```sql
-- 预计算迭代周期内邮件数
SELECT COUNT(*) AS new_count
FROM email_raw_message
WHERE iteration_instance_id = ?
  AND is_deleted = 0
  AND received_time BETWEEN ? AND ?;
```

**邮件重新关联查询优化**:
```sql
-- 批量查询所有邮件 + 预加载迭代实例，避免 N+1 查询
-- 1. 查所有邮件
SELECT * FROM email_raw_message WHERE is_deleted = 0 AND project_id = ?;
-- 2. 查该项目所有模板的迭代实例（按 template_id 分组缓存）
SELECT * FROM iteration_instance WHERE is_deleted = 0 AND template_id IN (...);
-- 3. 在内存中按 received_time 匹配到正确的迭代实例
```

**ORM 查询模式说明**:
- `get_by_instance_id`: 使用 `scalars().first()` 而非 `scalar_one_or_none()`，支持 `include_deleted` 参数查询软删除记录
- `exists_by_period`: 使用 `COUNT(*) > 0` 而非 `scalar_one_or_none() is not None`，避免同周期多条记录时 `MultipleResultsFound` 异常
- `get_by_date_range`: 使用 `scalars().first()` 而非 `scalar_one_or_none()`，同一日期范围可能匹配多条迭代实例

---

## 11. 数据安全

### 11.1 加密字段

| 表名 | 字段名 | 加密方式 | 说明 |
|------|--------|---------|------|
| user | password_hash | Argon2id | 用户密码哈希 |
| project_email_config | email_password | Fernet | 邮箱密码对称加密 |

### 11.2 脱敏字段

| 表名 | 字段名 | 说明 |
|------|--------|------|
| email_raw_message | body | 日志输出时脱敏 |
| email_raw_message | body_html | 日志输出时脱敏 |

---

## 12. 总结

PPM Agent Platform 的数据库设计遵循以下原则：

1. **分表清晰**: 按功能模块划分，职责明确
2. **多语言支持**: 使用JSON格式存储多语言字段
3. **软删除机制**: 所有业务表支持 `is_deleted` 软删除
4. **外键关联**: 通过 `_id` 字段建立实体关联
5. **索引优化**: 关键查询路径建立复合索引
6. **数据安全**: 敏感字段加密存储

**核心数据流**:
- 邮件采集 → `email_raw_message` → 模板解析 → `task_instance` → 节点状态更新 → 泳道图展示
- 迭代实例创建 → `iteration_instance` → 邮件归属判定 → 统计计算（`new_count`）→ 前端展示