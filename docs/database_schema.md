# PPM Agent Platform 数据库文档

## 1. 数据库概览

- **数据库类型**: MySQL 8.0
- **字符集**: utf8mb4
- **排序规则**: utf8mb4_unicode_ci
- **ORM框架**: SQLAlchemy 2.0

## 2. 表清单

### 2.1 核心业务表

| 序号 | 表名 | 说明 |
|------|------|------|
| 1 | user | 用户表 |
| 2 | project | 项目表 |
| 3 | monthly_iteration | 迭代表 |
| 4 | process_node | 流程节点表 |
| 5 | node_status_history | 节点状态历史表 |
| 6 | task_progress | 任务进度表 |
| 7 | risk_record | 风险记录表 |
| 8 | approval_record | 审批记录表 |
| 9 | tfs_sync_log | TFS同步日志表 |

### 2.2 用户权限表

| 序号 | 表名 | 说明 |
|------|------|------|
| 10 | project_manager | 项目经理关联表 |
| 11 | project_member | 项目成员关联表 |

### 2.3 泳道图表

| 序号 | 表名 | 说明 |
|------|------|------|
| 12 | swimlane_template | 泳道图模板表 |
| 13 | project_swimlane | 项目泳道图关联表 |
| 14 | swimlane_role | 泳道角色表 |
| 15 | swimlane_stage | 泳道阶段表 |
| 16 | swimlane_branch | 泳道分支表 |
| 17 | swimlane_node | 泳道节点表 |
| 18 | swimlane_edge | 泳道边表 |
| 19 | swimlane_artifact | 泳道产物表 |

### 2.4 扩展表

| 序号 | 表名 | 说明 |
|------|------|------|
| 20 | swimlane_node_instance | 泳道节点实例表 |
| 21 | task | 任务表 |
| 22 | iteration_schedule_config | 迭代周期配置表 |

**总计**: 22张表

## 3. 表结构详情

### 3.1 用户表 (user)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| user_id | VARCHAR(50) | UNIQUE, NOT NULL | 用户ID |
| user_name | VARCHAR(100) | NOT NULL | 用户名 |
| email | VARCHAR(255) | UNIQUE, NOT NULL, INDEX | 邮箱 |
| password_hash | VARCHAR(255) | NOT NULL | 密码哈希 |
| role_level | ENUM('admin','pm','member') | NOT NULL, INDEX | 角色等级 |
| department | VARCHAR(100) | | 部门 |
| position | VARCHAR(100) | | 职位 |
| phone | VARCHAR(20) | | 电话 |
| is_active | BOOLEAN | DEFAULT TRUE, INDEX | 是否激活 |
| last_login_time | DATETIME | | 最后登录时间 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 3.2 项目表 (project)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| project_id | VARCHAR(50) | UNIQUE, NOT NULL | 项目ID |
| project_name | VARCHAR(200) | NOT NULL | 项目名称 |
| owner | VARCHAR(50) | NOT NULL | 负责人 |
| project_desc | TEXT | | 项目描述 |
| status | ENUM | NOT NULL | 项目状态 |
| tfs_project | VARCHAR(50) | | TFS项目标识 |
| created_by | VARCHAR(50) | | 创建人 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 3.3 迭代表 (monthly_iteration)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| iteration_id | VARCHAR(50) | UNIQUE, NOT NULL, INDEX | 迭代ID |
| project_id | VARCHAR(50) | FK, NOT NULL, INDEX | 项目ID |
| iteration_name | VARCHAR(200) | NOT NULL | 迭代名称 |
| iteration_desc | TEXT | | 迭代描述 |
| owner | VARCHAR(50) | NOT NULL | 负责人 |
| status | ENUM | NOT NULL, INDEX | 迭代状态 |
| start_date | DATE | | 开始日期 |
| end_date | DATE | | 结束日期 |
| created_by | VARCHAR(50) | | 创建人 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 3.4 流程节点表 (process_node)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| node_id | VARCHAR(50) | UNIQUE, NOT NULL | 节点ID |
| iteration_id | VARCHAR(50) | FK, INDEX | 迭代ID |
| node_name | VARCHAR(200) | NOT NULL | 节点名称 |
| node_type | VARCHAR(50) | | 节点类型 |
| status | ENUM | NOT NULL, INDEX | 节点状态 |
| assignee | VARCHAR(50) | INDEX | 负责人 |
| planned_start_date | DATE | | 计划开始日期 |
| planned_end_date | DATE | | 计划结束日期 |
| actual_start_date | DATE | | 实际开始日期 |
| actual_end_date | DATE | | 实际结束日期 |
| progress | INT | DEFAULT 0 | 进度百分比 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 3.5 节点状态历史表 (node_status_history)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| node_id | VARCHAR(50) | FK, INDEX | 节点ID |
| old_status | ENUM | | 原状态 |
| new_status | ENUM | NOT NULL | 新状态 |
| changed_by | VARCHAR(50) | | 变更人 |
| change_reason | TEXT | | 变更原因 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 变更时间 |

### 3.6 任务进度表 (task_progress)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| node_id | VARCHAR(50) | FK, INDEX | 节点ID |
| completed_count | INT | DEFAULT 0 | 完成数量 |
| total_count | INT | DEFAULT 0 | 总数量 |
| completed_items | JSON | | 完成项详情 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 3.7 风险记录表 (risk_record)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| risk_id | VARCHAR(50) | UNIQUE, NOT NULL | 风险ID |
| project_id | VARCHAR(50) | FK, INDEX | 项目ID |
| iteration_id | VARCHAR(50) | FK, INDEX | 迭代ID |
| risk_title | VARCHAR(200) | NOT NULL | 风险标题 |
| risk_level | ENUM | NOT NULL | 风险等级 |
| risk_status | ENUM | NOT NULL | 风险状态 |
| risk_desc | TEXT | | 风险描述 |
| mitigation_plan | TEXT | | 应对措施 |
| assignee | VARCHAR(50) | | 负责人 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 3.8 审批记录表 (approval_record)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| approval_id | VARCHAR(50) | UNIQUE, NOT NULL | 审批ID |
| project_id | VARCHAR(50) | FK, INDEX | 项目ID |
| approval_type | ENUM | NOT NULL | 审批类型 |
| approval_title | VARCHAR(200) | NOT NULL | 审批标题 |
| applicant | VARCHAR(50) | NOT NULL | 申请人 |
| approver | VARCHAR(50) | | 审批人 |
| status | ENUM | NOT NULL | 审批状态 |
| apply_reason | TEXT | | 申请理由 |
| approval_comment | TEXT | | 审批意见 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 3.9 TFS同步日志表 (tfs_sync_log)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| log_id | VARCHAR(50) | UNIQUE, NOT NULL | 日志ID |
| project_id | VARCHAR(50) | FK, INDEX | 项目ID |
| sync_type | ENUM | NOT NULL | 同步类型 |
| tfs_work_item_id | VARCHAR(50) | INDEX | TFS工作项ID |
| local_record_id | VARCHAR(50) | | 本地记录ID |
| sync_direction | ENUM | NOT NULL | 同步方向 |
| sync_status | ENUM | NOT NULL | 同步状态 |
| error_message | TEXT | | 错误信息 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 3.10 项目经理关联表 (project_manager)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| project_id | VARCHAR(50) | FK, NOT NULL, INDEX | 项目ID |
| user_id | VARCHAR(50) | FK, NOT NULL, INDEX | 用户ID |
| is_primary | BOOLEAN | DEFAULT FALSE | 是否主要PM |
| assigned_by | VARCHAR(50) | | 指派人 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| assigned_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 分配时间 |

### 3.11 项目成员关联表 (project_member)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| project_id | VARCHAR(50) | FK, NOT NULL, INDEX | 项目ID |
| user_id | VARCHAR(50) | FK, NOT NULL, INDEX | 用户ID |
| role_in_project | VARCHAR(50) | | 项目角色 |
| swimlane_role_id | VARCHAR(50) | | 泳道图角色ID |
| is_active | BOOLEAN | DEFAULT TRUE | 是否激活 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| joined_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 加入时间 |

### 3.12 泳道图模板表 (swimlane_template)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| template_id | VARCHAR(50) | UNIQUE, NOT NULL | 模板ID |
| template_name | VARCHAR(200) | NOT NULL | 模板名称 |
| version | VARCHAR(20) | NOT NULL | 版本号 |
| description | TEXT | | 模板描述 |
| is_default | BOOLEAN | DEFAULT FALSE | 是否默认 |
| meta | JSON | | 元数据 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 3.13 项目泳道图关联表 (project_swimlane)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| project_id | VARCHAR(50) | FK, NOT NULL, INDEX | 项目ID |
| template_id | VARCHAR(50) | FK, NOT NULL, INDEX | 模板ID |
| config | JSON | | 配置信息 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |

### 3.14 泳道角色表 (swimlane_role)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| role_id | VARCHAR(50) | NOT NULL | 角色ID |
| template_id | VARCHAR(50) | FK, INDEX | 模板ID |
| role_name | VARCHAR(100) | NOT NULL | 角色名称 |
| short_name | VARCHAR(50) | | 角色简称 |
| order | INT | DEFAULT 0 | 排序 |
| description | TEXT | | 角色描述 |

### 3.15 泳道阶段表 (swimlane_stage)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| stage_id | VARCHAR(50) | NOT NULL | 阶段ID |
| template_id | VARCHAR(50) | FK, INDEX | 模板ID |
| stage_name | VARCHAR(100) | NOT NULL | 阶段名称 |
| order | INT | DEFAULT 0 | 排序 |
| description | TEXT | | 阶段描述 |

### 3.16 泳道分支表 (swimlane_branch)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| branch_id | VARCHAR(50) | NOT NULL | 分支ID |
| stage_id | VARCHAR(50) | FK, INDEX | 阶段ID |
| branch_name | VARCHAR(100) | NOT NULL | 分支名称 |
| order | INT | DEFAULT 0 | 排序 |
| description | TEXT | | 分支描述 |

### 3.17 泳道节点表 (swimlane_node)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| node_id | VARCHAR(50) | UNIQUE, NOT NULL | 节点ID |
| template_id | VARCHAR(50) | FK, INDEX | 模板ID |
| role_id | VARCHAR(50) | FK, INDEX | 角色ID |
| stage_id | VARCHAR(50) | FK, INDEX | 阶段ID |
| branch_id | VARCHAR(50) | FK, INDEX | 分支ID |
| order | INT | DEFAULT 0 | 排序 |
| node_type | VARCHAR(50) | | 节点类型 |
| title | JSON | | 标题（多语言） |
| description | TEXT | | 节点描述 |
| outputs | JSON | | 输出产物 |
| output_ids | JSON | | 输出ID列表 |
| links | JSON | | 关联链接 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |

### 3.18 泳道边表 (swimlane_edge)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| edge_id | VARCHAR(50) | UNIQUE, NOT NULL | 边ID |
| template_id | VARCHAR(50) | FK, INDEX | 模板ID |
| from_node_id | VARCHAR(50) | FK | 起始节点ID |
| to_node_id | VARCHAR(50) | FK | 目标节点ID |
| edge_type | VARCHAR(50) | | 边类型 |
| label | VARCHAR(100) | | 边标签 |
| source_side | VARCHAR(50) | | 源边侧 |
| target_side | VARCHAR(50) | | 目标边侧 |

### 3.19 泳道产物表 (swimlane_artifact)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INT | PK, AUTO_INCREMENT | 主键 |
| artifact_id | VARCHAR(50) | UNIQUE, NOT NULL | 产物ID |
| template_id | VARCHAR(50) | FK, INDEX | 模板ID |
| artifact_name | VARCHAR(200) | NOT NULL | 产物名称 |
| artifact_type | VARCHAR(50) | | 产物类型 |
| description | TEXT | | 产物描述 |
| required | BOOLEAN | DEFAULT TRUE | 是否必需 |

### 3.20 泳道节点实例表 (swimlane_node_instance)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| instance_id | VARCHAR(50) | UNIQUE, NOT NULL | 实例ID |
| iteration_id | VARCHAR(50) | FK, INDEX | 迭代ID |
| template_node_id | VARCHAR(50) | FK, INDEX | 模板节点ID |
| swimlane_node_id | VARCHAR(50) | FK, INDEX | 泳道节点ID |
| status | ENUM | NOT NULL, INDEX | 实例状态 |
| actual_start_time | DATETIME | | 实际开始时间 |
| actual_end_time | DATETIME | | 实际结束时间 |
| assignee | VARCHAR(50) | INDEX | 负责人 |
| completed_count | INT | DEFAULT 0 | 完成数量 |
| total_count | INT | DEFAULT 0 | 总数量 |
| links | JSON | | 关联链接 |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 3.21 任务表 (task)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| task_id | VARCHAR(50) | UNIQUE, NOT NULL | 任务ID |
| node_instance_id | VARCHAR(50) | FK, INDEX | 节点实例ID |
| iteration_id | VARCHAR(50) | FK, INDEX | 迭代ID |
| task_name | VARCHAR(200) | NOT NULL | 任务名称 |
| task_type | VARCHAR(50) | | 任务类型 |
| status | ENUM | NOT NULL, INDEX | 任务状态 |
| assignee | VARCHAR(50) | INDEX | 执行人 |
| start_time | DATETIME | | 开始时间 |
| end_time | DATETIME | | 结束时间 |
| tfs_task_id | VARCHAR(50) | INDEX | TFS任务ID |
| tfs_status | VARCHAR(50) | | TFS状态 |
| description | TEXT | | 任务描述 |
| output_file_id | VARCHAR(50) | | 输出文件ID |
| is_deleted | BOOLEAN | DEFAULT FALSE | 软删除标记 |
| created_at | DATETIME | DEFAULT CURRENT_TIMESTAMP | 创建时间 |
| updated_at | DATETIME | ON UPDATE CURRENT_TIMESTAMP | 更新时间 |

### 3.22 迭代周期配置表 (iteration_schedule_config)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| config_id | VARCHAR(50) | UNIQUE, NOT NULL | 配置ID |
| project_id | VARCHAR(50) | FK, UNIQUE | 项目ID |
| schedule_type | ENUM | NOT NULL, INDEX | 周期类型 |
| start_day | INT | | 开始日期 |
| end_day | INT | | 结束日期 |
| custom_config | JSON | | 自定义配置 |

## 4. 索引设计

### 4.1 主键索引
所有表都有主键索引 `id`

### 4.2 唯一索引
- user: user_id, email
- project: project_id
- iteration: iteration_id
- task: task_id
- swimlane_template: template_id
- swimlane_node: node_id
- swimlane_edge: edge_id
- swimlane_node_instance: instance_id

### 4.3 外键索引
- iteration: project_id
- process_node: iteration_id
- task: node_instance_id, iteration_id
- swimlane_node: template_id, role_id, stage_id
- project_manager: project_id, user_id
- project_member: project_id, user_id

## 5. 关系图

```
User (1) ────── (N) ProjectManager ────── (N) Project
  │                                              │
  │                                              │
  └──────── (N) ProjectMember ───────────────────┘
                            │
                            ▼
                      MonthlyIteration (1)
                            │
                            ▼
                      ProcessNode (N)
                            │
                            ▼
                      Task (N)
```

```
SwimlaneTemplate (1)
       │
       ├──── (N) SwimlaneRole
       ├──── (N) SwimlaneStage ─── (N) SwimlaneBranch
       ├──── (N) SwimlaneNode ─── (N) SwimlaneEdge
       └──── (N) SwimlaneArtifact
```

## 6. 枚举值

### 6.1 项目状态 (ProjectStatus)
- NOT_STARTED: 未开始
- IN_PROGRESS: 进行中
- ON_HOLD: 暂停
- COMPLETED: 已完成
- CANCELLED: 已取消

### 6.2 迭代状态 (IterationStatus)
- NOT_STARTED: 未开始
- IN_PROGRESS: 进行中
- COMPLETED: 已完成
- CANCELLED: 已取消

### 6.3 节点状态 (NodeStatus)
- NOT_STARTED: 未开始
- IN_PROGRESS: 进行中
- COMPLETED: 已完成
- BLOCKED: 已阻塞
- CANCELLED: 已取消
- ERROR: 异常

### 6.4 节点实例状态 (NodeInstanceStatus)
- PLANNED: 计划中（灰色）
- ACTIVE: 进行中（蓝色）
- COMPLETED: 已完成（绿色）
- BLOCKED: 已阻塞（红色）
- ERROR: 异常（橙色）

### 6.5 任务状态 (ExtensionTaskStatus)
- PENDING: 待处理
- IN_PROGRESS: 进行中
- COMPLETED: 已完成
- FAILED: 失败
- CANCELLED: 已取消

### 6.6 风险等级 (RiskLevel)
- LOW: 低
- MEDIUM: 中
- HIGH: 高
- CRITICAL: 严重

### 6.7 审批类型 (ApprovalType)
- LEAVE: 请假
- EXPENSE: 报销
- OVERTIME: 加班
- PURCHASE: 采购
- CUSTOM: 自定义

### 6.8 迭代周期类型 (ScheduleType)
- WEEKLY: 周迭代
- MONTHLY: 月迭代
- YEARLY: 年迭代
- CUSTOM: 自定义

## 7. 软删除

所有业务表都包含 `is_deleted` 字段，默认值为 `FALSE`。删除操作执行软删除，仅更新此字段为 `TRUE`。

## 8. 时间戳

所有表都包含 `created_at` 字段，部分表还包含 `updated_at` 字段用于跟踪最后修改时间。
