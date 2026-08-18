# PPM Agent Platform 架构文档

## 1. 系统概述

PPM Agent Platform（项目流程管理智能体平台）是一个通用可配置的项目流程管理平台，采用横向五层架构 + 纵向安全支撑层的设计，支持多系统数据采集、规则引擎、状态机、SLA监控、风险预警、审批流转等功能。

### 1.1 技术栈

| 层级 | 技术 | 版本 |
|------|------|------|
| 后端框架 | FastAPI | Python 3.13 |
| 数据库 | MySQL | 5.7+/8.0 |
| ORM | SQLAlchemy | 2.0+ (异步支持) |
| 密码哈希 | argon2-cffi | - |
| 数据加密 | cryptography (Fernet) | - |
| 任务调度 | APScheduler | - |
| 前端框架 | Vue.js | 3.x |
| 前端组件库 | Element Plus | - |
| 前端构建工具 | Vite | - |

### 1.2 核心特性

- **数据采集**: 多系统实时采集（Outlook邮件同步）+ 离线文件上传采集
- **数据处理**: 规则自动化检测引擎 + 结构化模板邮件解析
- **流程管理**: 节点状态机（单向推进）、SLA监控、审批流转
- **泳道图管理**: 可视化工作流设计、节点进度实时展示
- **迭代管理**: 周/月/年迭代自动创建、迭代实例管理
- **邮件解析**: 关键词匹配 + 结构化模板解析两种模式

---

## 2. 架构设计

### 2.1 整体架构（五层横向 + 纵向安全）

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          Presentation Layer (展示交互层)                     │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                        API Routes                                     │  │
│  │  (User, Project, Iteration, IterationInstance, NodeTask, Swimlane,  │  │
│  │   Board, EmailConfig, ProjectConfig)                                 │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                     Schemas & DTOs                                    │  │
│  │  (Request/Response Models, Pydantic Validation)                       │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                   Exception Handler                                   │  │
│  │  (Global Error Handling, HTTP Status Codes)                           │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↑
                                      │ 依赖注入
┌─────────────────────────────────────────────────────────────────────────────┐
│                         Core Business Layer (核心业务层)                     │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────────┐  │
│  │     Services     │  │   Email Parser   │  │    Task Scheduler        │  │
│  │  (Business Logic)│  │   (Template)     │  │    (APScheduler)         │  │
│  │                  │  │                  │  │    - SLA Monitor         │  │
│  │  - Swimlane      │  │  - Keyword       │  │    - Risk Check          │  │
│  │  - NodeTask      │  │    Matching      │  │    - Email Sync          │  │
│  │  - Iteration     │  │  - Template      │  │    - Auto Iteration      │  │
│  │  - Project       │  │    Parsing       │  │                          │  │
│  │  - User          │  │                  │  │                          │  │
│  └──────────────────┘  └──────────────────┘  └──────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↑
                                      │ 依赖注入
┌─────────────────────────────────────────────────────────────────────────────┐
│                        Data Processing Layer (数据处理层)                    │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                        Rule Engine                                    │  │
│  │  - Regex Pattern Matching                                             │  │
│  │  - Data Validation                                                    │  │
│  │  - State Machine Logic                                                │  │
│  │  - Data Transformation                                                │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                   Email Template Parser                               │  │
│  │  - Structured Email Parsing                                          │  │
│  │  - Block Separator Processing                                        │  │
│  │  - Field Extraction (label_prefix, value_type)                       │  │
│  │  - Status Mapping                                                    │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↑
                                      │ 依赖注入
┌─────────────────────────────────────────────────────────────────────────────┐
│                        Persistence Layer (数据持久化层)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │    Models    │  │ Repositories │  │ DB Connect   │  │ Data Security│   │
│  │ (SQLAlchemy) │  │   (CRUD)     │  │(Async Pool)  │  │ (Fernet)     │   │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘   │
│                                                                             │
│  MySQL Table Design:                                                        │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │ Core Business Tables (核心业务表)                                  │    │
│  │ - user, project, iteration, iteration_instance, process_node      │    │
│  │ - task_instance, node_task_config                                │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │ Email Related Tables (邮件相关表)                                 │    │
│  │ - project_email_config, email_raw_message                         │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │ Swimlane Visualization Tables (泳道图可视化表)                     │    │
│  │ - swimlane_template, role, stage, branch, node, edge, artifact   │    │
│  │ - swimlane_node_instance                                         │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │ Permission Tables (权限表)                                        │    │
│  │ - user_role, permission, role_permission, project_member         │    │
│  └────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↑
                                      │ 依赖注入
┌─────────────────────────────────────────────────────────────────────────────┐
│                       Data Acquisition Layer (数据采集层)                    │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                      System Collectors                                │  │
│  │  ┌──────────────┬──────────────┬──────────────┐                      │  │
│  │  │ Outlook      │ TFS          │ File Upload  │                      │  │
│  │  │ Collector    │ Collector    │ Handler      │                      │  │
│  │  │ (EWS/IMAP)   │              │              │                      │  │
│  │  └──────────────┴──────────────┴──────────────┘                      │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                    Email Sync Scheduler                              │  │
│  │  - Periodic sync (5/15/30/60 mins)                                  │  │
│  │  - EWS protocol first, IMAP fallback                                │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
                              MySQL 5.7+/8.0

┌─────────────────────────────────────────────────────────────────────────────┐
│  ╔═══════════════════════════════════════════════════════════════════════╗   │
│  ║              Security Layer (纵向安全支撑层 - 全局注入)                  ║   │
│  ║  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                ║   │
│  ║  │ Auth RBAC    │  │  Audit Log   │  │ Data Security│                ║   │
│  ║  │ - JWT Auth   │  │  - Operation │  │ - Argon2id   │                ║   │
│  ║  │ - Role Based │  │    Tracking  │  │ - Fernet     │                ║   │
│  ║  │ - Permission │  │  - Change Log│  │   Encryption │                ║   │
│  ║  └──────────────┘  └──────────────┘  └──────────────┘                ║   │
│  ║  ┌──────────────────────────────────────────────────────────────┐    ║   │
│  ║  │              System Monitoring (系统监控)                     │    ║   │
│  ║  │  - Performance Metrics  - Health Checks  - Alert Rules       │    ║   │
│  ║  └──────────────────────────────────────────────────────────────┘    ║   │
│  ╚═══════════════════════════════════════════════════════════════════════╝   │
│                              ↑ 依赖注入 (所有层可调用)                         │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 2.2 分层详细说明

#### 2.2.1 Presentation Layer (展示交互层)
**职责**: HTTP请求处理、数据序列化、输入验证

**核心组件**:
- **API Routes**: FastAPI路由定义 (`app/presentation/api/v1/`)
  - `user.py` - 用户管理（登录、权限验证）
  - `project.py` - 项目管理（CRUD）
  - `iteration.py` - 迭代管理
  - `iteration_instance.py` - 迭代实例管理（邮件关联、统计）
  - `node_task.py` - 节点任务配置（进度查询、自动匹配）
  - `swimlane.py` - 泳道图管理（模板、节点、边）
  - `email_config.py` - 邮箱配置管理（同步设置）
  - `project_config.py` - 项目配置管理（迭代周期）
  - `board.py` - 看板视图
- **Schemas**: Pydantic数据模型 (`app/presentation/schemas/`)
- **Exception Handler**: 全局异常处理

#### 2.2.2 Core Business Layer (核心业务层)
**职责**: 业务逻辑实现、流程编排、状态管理

**核心组件**:
- **Services**: 业务服务 (`app/core_business/services/`)
  | 服务 | 文件 | 功能 |
  |------|------|------|
  | SwimlaneService | `swimlane_service.py` | 泳道图模板管理、结构获取 |
  | NodeTaskService | `node_task_service.py` | 节点任务配置、进度计算、邮件匹配 |
  | IterationService | `iteration_service.py` | 迭代管理 |
  | IterationInstanceService | `iteration_instance_service.py` | 迭代实例管理（自动创建、软删除恢复、邮件重新关联） |
  | ProjectService | `project_service.py` | 项目管理 |
  | ProjectConfigService | `project_config_service.py` | 项目配置（迭代周期） |
  | UserManagementService | `user_management_service.py` | 用户认证、权限管理 |
  | UserService | `user_service.py` | 用户CRUD |
- **Email Template Parser**: 邮件模板解析器 (`email_template_parser.py`)
  - 关键词匹配模式
  - 结构化模板解析模式
- **Task Scheduler**: 定时任务
  - 邮件同步 (5/15/30/60分钟)
  - 迭代自动创建 (每月1号)
  - SLA监控 (30分钟)
  - 风险检查 (1小时)

#### 2.2.3 Data Processing Layer (数据处理层)
**职责**: 数据验证、规则检测、智能解析

**核心组件**:
- **Rule Engine**: 规则引擎
  - 正则表达式匹配
  - 数据格式验证
  - 状态转换逻辑（单向推进：pending→active→completed）
  - 数据转换映射
- **Email Template Parser**: 邮件模板解析器
  - 块分隔符处理（block_separator）
  - 字段提取（label_prefix, value_type）
  - 状态映射（email_status_mapping）

#### 2.2.4 Persistence Layer (数据持久化层)
**职责**: 数据存储、查询优化、缓存管理

**MySQL表设计**:

| 分类 | 表名 | 说明 |
|------|------|------|
| **用户权限** | user | 用户表 |
| | user_role | 用户角色关联 |
| | permission | 权限定义 |
| | role_permission | 角色权限关联 |
| | project_member | 项目成员 |
| **核心业务** | project | 项目表 |
| | iteration | 迭代表 |
| | iteration_instance | 迭代实例表 |
| | process_node | 流程节点表 |
| | node_task_config | 节点任务配置 |
| | task_instance | 任务实例表 |
| **邮件相关** | project_email_config | 邮箱配置表 |
| | email_raw_message | 邮件原始数据表 |
| **泳道图** | swimlane_template | 泳道图模板 |
| | swimlane_role | 泳道角色 |
| | swimlane_stage | 泳道阶段 |
| | swimlane_branch | 泳道分支 |
| | swimlane_node | 泳道节点 |
| | swimlane_edge | 泳道边 |
| | swimlane_artifact | 泳道产物 |
| | swimlane_node_instance | 泳道节点实例 |

#### 2.2.5 Data Acquisition Layer (数据采集层)
**职责**: 多系统数据采集、离线文件处理

**采集器列表**:
| 系统 | 采集器类 | 采集方式 | 说明 |
|------|---------|---------|------|
| Outlook | OutlookCollector | EWS/IMAP | 邮件同步，优先EWS，失败降级IMAP |
| TFS/Azure DevOps | TFSCollector | REST API | 任务同步（预留） |
| File Upload | FileUploadHandler | HTTP Upload | 文件上传处理 |

**邮件同步特性**:
- 同步间隔：5/15/30/60分钟（可选）
- 协议优先级：EWS > IMAP
- 自动关联迭代：根据邮件received_time归属到对应迭代

#### 2.2.6 Security Layer (纵向安全支撑层)
**职责**: 全局安全保障、审计追踪、数据保护

**安全组件**:
- **Auth RBAC**: JWT认证 + 基于角色的权限控制
  - JWT Access Token: 30分钟过期
  - JWT Refresh Token: 7天过期
  - 角色映射: admin→super_admin, pm→pm, member→developer
- **Audit Log**: 操作审计日志（[AUTH]前缀）
- **Data Security**: 
  - 密码哈希: Argon2id
  - 邮箱配置密码加密: Fernet对称加密
- **System Monitoring**: 性能监控 + 健康检查 + 告警规则

---

## 3. 数据模型

### 3.1 核心实体关系

```
User (1) ───< (N) ProjectMember >─── (1) Project
                    │
                    ├── (1) SwimlaneTemplate ───< (N) SwimlaneNode
                    │                           │
                    │                           └── (N) NodeTaskConfig
                    │                                   │
                    │                                   └── (N) TaskInstance
                    │
                    ├── (N) IterationInstance
                    │                           │
                    │                           └── (N) EmailRawMessage
                    │
                    └── (N) ProjectEmailConfig
```

### 3.2 泳道图模型详解

```
SwimlaneTemplate (1)
    │
    ├──< (N) SwimlaneRole        # 水平维度 - 角色/部门
    │       - role_id, role_name (多语言), order
    │
    ├──< (N) SwimlaneStage       # 垂直维度 - 阶段
    │       - stage_id, stage_name (多语言), order
    │       │
    │       └──< (N) SwimlaneBranch   # 子阶段 - 分支
    │               - branch_id, branch_name (多语言), order
    │
    ├──< (N) SwimlaneNode        # 节点卡片
    │       - node_id, role_id, stage_id, branch_id
    │       - node_type, title (多语言), description
    │
    ├──< (N) SwimlaneEdge        # 节点连接
    │       - edge_id, from_node_id, to_node_id
    │       - edge_type, label, source_side, target_side
    │
    └──< (N) SwimlaneArtifact    # 产出物定义
            - artifact_id, artifact_name, artifact_type
```

### 3.3 节点任务模型

```
NodeTaskConfig (1) ───< (N) TaskInstance
       │
       ├── email_parsing_mode: 'keyword' | 'template'
       ├── email_keywords: []          # 关键词列表
       ├── email_template_pattern: {}  # 结构化模板规则
       └── email_status_mapping: {}    # 状态映射
```

### 3.4 迭代实例模型

```
IterationInstance (1)
    │
    ├── instance_id: iter_{type}_{period}_{project}
    ├── schedule_type: weekly | monthly | yearly | custom
    ├── start_date / end_date
    └──< (N) EmailRawMessage
```

---

## 4. API 设计

### 4.1 API 结构

```
/api/v1
├── /users                    # 用户管理
│   ├── POST /login           # 登录
│   ├── POST /refresh-token   # 刷新token
│   └── GET /me               # 当前用户信息
├── /projects                 # 项目管理
│   ├── GET /                 # 项目列表
│   ├── POST /                # 创建项目
│   ├── GET /{id}             # 项目详情
│   └── PUT /{id}             # 更新项目
├── /iterations               # 迭代管理
│   ├── GET /                 # 迭代列表
│   └── POST /                # 创建迭代
├── /iteration-instances      # 迭代实例管理
│   ├── GET /project/{id}     # 项目迭代实例列表
│   ├── POST /auto-create     # 自动创建迭代实例
│   ├── POST /reassociate-emails # 重新关联邮件到迭代实例
│   ├── GET /{id}/emails      # 迭代关联邮件列表
│   └── POST /{id}/sync-emails # 同步邮件
├── /node-tasks               # 节点任务配置
│   ├── GET /by-template/{id} # 模板任务配置列表
│   ├── POST /                # 创建任务配置
│   ├── PUT /{id}             # 更新任务配置
│   ├── DELETE /{id}          # 删除任务配置
│   ├── GET /progress/{iter}/{tpl} # 节点进度
│   └── POST /auto-match      # 自动匹配邮件
├── /swimlane                 # 泳道图管理
│   ├── /templates            # 模板管理
│   │   ├── GET /             # 模板列表
│   │   ├── GET /{id}         # 模板详情
│   │   ├── POST /            # 创建模板
│   │   ├── PUT /{id}         # 更新模板
│   │   └── DELETE /{id}      # 删除模板
│   ├── /templates/{id}/schedule # 迭代配置
│   └── /public/templates/{id} # 公开模板（无需认证）
├── /email-config             # 邮箱配置
│   ├── GET /project/{id}     # 项目邮箱配置列表
│   ├── POST /                # 创建邮箱配置
│   ├── PUT /{id}             # 更新邮箱配置
│   └── DELETE /{id}          # 删除邮箱配置
├── /project-config           # 项目配置
│   ├── GET /{id}/iteration-schedule # 迭代周期配置
│   └── PUT /{id}/iteration-schedule # 更新迭代配置
└── /board                    # 看板视图
```

### 4.2 认证与授权

**认证方式**: JWT Bearer Token
```http
Authorization: Bearer <jwt_token>
```

**权限控制**: RBAC (Role-Based Access Control)
- 角色: Admin (super_admin), PM (pm), Member (developer)
- 权限粒度: API级别 + 数据级别
- 特殊权限: PM角色必须拥有TEMPLATE_CREATE和TEMPLATE_UPDATE权限才能创建/更新泳道图模板

### 4.3 响应格式

所有API统一响应格式：
```json
{
  "success": true,
  "code": "SUCCESS",
  "message": "操作成功",
  "data": {},
  "timestamp": "2026-07-16T10:00:00"
}
```

分页响应格式：
```json
{
  "success": true,
  "code": "SUCCESS",
  "message": "操作成功",
  "data": [],
  "total": 100,
  "new_count": 10,
  "page": 1,
  "page_size": 20,
  "timestamp": "2026-07-16T10:00:00"
}
```

---

## 5. 泳道图可视化设计

### 5.1 概念说明

泳道图通过两个维度组织工作流程：
- **水平维度（角色）**: 角色/部门的工作职责划分
- **垂直维度（阶段）**: 阶段的流程推进
- **分支**: 阶段内的子分区（无分支时自动创建默认分支）

### 5.2 前端渲染配置

**布局参数** (`SwimlaneProgressDiagram.vue`):
```javascript
const layout = {
    roleHeaderWidth: 170,      // 角色标题列宽度
    stageHeaderHeight: 92,     // 阶段标题行高度
    laneWidth: 240,            // 每个角色泳道宽度
    branchBaseHeight: 136,     // 分支最小高度
    stageGap: 20,              // 阶段间距
    nodeHeight: 68,            // 节点卡片高度
    nodeWidth: 184,            // 节点卡片宽度
    innerVerticalGap: 36       // 节点间垂直间距
};
```

**节点类型样式**:
| 类型 | 形状 | 颜色 | 用途 |
|-----|------|------|------|
| task | 矩形 | 蓝色 | 普通任务 |
| review | 矩形 | 紫色 | 审核节点 |
| decision | 菱形 | 橙色 | 决策节点 |
| milestone | 矩形 | 青色 | 里程碑 |
| output | 矩形 | 绿色 | 产出节点 |

**节点状态样式**:
| 状态 | 颜色 | 说明 |
|------|------|------|
| planned | 灰色 | 未开始 |
| active | 蓝色 | 进行中 |
| completed | 绿色 | 已完成（显示邮件接收时间） |
| blocked | 红色 | 已阻塞 |

### 5.3 边路由算法

使用智能路径计算避免边重叠：
- 连接线必须垂直于目标节点
- 优先选择未被占用的节点边连接
- 优先使用1段直线或2段L形路径，仅在有阻挡时使用3段折线
- 节点边（上/下/左/右）需独立计数占用情况，优先选择使用次数最少的边
- 连接线不得穿过第三个节点，需进行节点碰撞检测（含4px缓冲区）
- 连接线不得与节点边重复，需保持至少12px间距

---

## 6. 定时任务调度

### 6.1 预定义任务

| 任务 | 类型 | 间隔 | 说明 |
|------|------|------|------|
| 邮件同步 | EMAIL_SYNC | 5/15/30/60分钟 | 同步邮箱邮件 |
| SLA监控 | SLA_MONITOR | 30分钟 | 检查SLA超时 |
| 风险检查 | RISK_CHECK | 1小时 | 识别项目风险 |
| 迭代创建 | ITERATION_AUTO_CREATE | 每月1号 | 自动创建月度迭代 |

### 6.2 邮件同步配置

- 同步间隔必须为以下值之一：5/15/30/60分钟
- 邮箱配置密码使用Fernet加密存储
- 默认配置通过 `is_default = True` 标识

---

## 7. 邮件解析流程

### 7.1 解析模式

**关键词模式** (`email_parsing_mode: 'keyword'`):
- 通过关键词列表匹配邮件正文
- 匹配成功则创建任务实例

**模板模式** (`email_parsing_mode: 'template'`):
- 通过结构化模板规则解析邮件
- 模板包含：block_separator, sample_email_text, fields数组
- 字段定义：field_name, label_prefix, value_type, required
- 需要配置email_status_mapping映射中文状态到系统状态枚举

### 7.2 模板解析流程

```
邮件正文
    ↓
按block_separator分割为块
    ↓
遍历每个块，匹配node_name字段
    ↓
仅处理node_name与当前节点标题完全匹配的块
    ↓
提取fields中的字段值
    ↓
根据email_status_mapping转换状态
    ↓
更新节点状态和任务实例
```

### 7.3 状态流转规则

节点状态单向推进，不允许回退：
```
pending → active → completed
     ↘         ↘
     blocked   blocked
```

---

## 8. 迭代管理

### 8.1 迭代实例ID格式

使用 MD5 哈希前16位作为唯一标识，避免过长ID：

```python
raw = f"{schedule_type}_{project_id}_{template_id}_{start_date.strftime('%Y%m%d')}"
instance_id = hashlib.md5(raw.encode()).hexdigest()[:16]
```

### 8.2 自动创建规则

- 从2026年4月开始自动创建迭代实例
- 最新迭代为当前周期（如当前7月则最新为7月迭代）
- 迭代实例关联到项目的泳道图模板
- `custom` 类型不自动创建

### 8.3 迭代实例创建/恢复逻辑

`_create_instance` 方法采用三重检查机制：

1. **检查同 `instance_id` 是否存在（含软删除记录）**:
   - 若存在且未删除 → 跳过（已存在）
   - 若存在但已软删除 → **恢复**（`is_deleted=0`, `status=planned`）
2. **检查同周期同模板是否存在** → 跳过
3. **创建新记录**

> 此逻辑解决了数据库恢复后软删除记录导致唯一键冲突（`Duplicate entry`）的问题。

### 8.4 邮件归属判定与重新关联

- 邮件根据 `received_time` 归属到对应迭代
- 跨迭代数据处理时，邮件归到received_time所在的迭代
- 未关联迭代的数据保留 `iteration_instance_id` 为null

**`reassociate_emails` 方法** - 扫描所有邮件，重新关联到正确的迭代实例：

- **触发时机**: 自动创建迭代实例后、自动匹配邮件前
- **处理范围**: 所有邮件（包括 `iteration_instance_id` 为 NULL 和关联到错误迭代实例的邮件）
- **匹配逻辑**: 根据 `received_time` 落在哪个迭代实例的 `start_date ~ end_date` 范围内
- **类型安全**: `received_time`（datetime）转为 `date` 后与 `start_date`/`end_date`（date 类型）比较
- **API 端点**: `POST /api/v1/iteration-instances/reassociate-emails`

返回结果示例：
```json
{
  "total_scanned": 26,
  "reassociated": 15,
  "still_unassigned": 0,
  "already_correct": 11
}
```

### 8.5 日期类型兼容处理

数据库中 `iteration_instance.start_date` / `end_date` 为 `DATE` 类型，而邮件的 `received_time` 为 `DATETIME` 类型。直接比较会抛出 `can't compare datetime.datetime to datetime.date` 异常。

**解决方案**: 统一将 `received_time` 转为 `date` 后再比较：

```python
received_date = received_time.date() if isinstance(received_time, datetime) else received_time
# date vs date 比较，避免类型错误
if inst.start_date <= received_date <= inst.end_date:
    ...
```

---

## 9. 安全架构详解

### 9.1 认证流程

```
User Login
    ↓
Email + Password
    ↓
Argon2id Password Verification
    ↓
JWT Token Generation
    ↓
Token Validation (Middleware)
    ↓
RBAC Permission Check
    ↓
API Access
```

### 9.2 数据安全

- **传输加密**: HTTPS/TLS
- **存储加密**: 
  - 密码: Argon2id哈希
  - 邮箱配置密码: Fernet对称加密
- **数据脱敏**: 日志和展示时脱敏处理
- **审计日志**: [AUTH]前缀记录用户操作

### 9.3 JWT配置

- Access Token: 30分钟过期
- Refresh Token: 7天过期
- Token刷新端点: `/api/v1/users/refresh-token`

---

## 10. 部署架构

### 10.1 容器化部署

```yaml
# docker-compose.yml
services:
  app:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DB_HOST=mysql
      - DB_PORT=3306
      - DB_USER=root
      - DB_PASSWORD=******
      - DB_NAME=ppm_platform
      - JWT_SECRET_KEY=******
      - FERNET_KEY=******
    depends_on:
      - mysql

  mysql:
    image: mysql:5.7
    volumes:
      - mysql_data:/var/lib/mysql
    environment:
      - MYSQL_ROOT_PASSWORD=******
      - MYSQL_DATABASE=ppm_platform
```

### 10.2 环境变量配置

详见 `.env` 文件：
- `DB_*` - 数据库配置
- `JWT_*` - JWT密钥配置
- `FERNET_KEY` - 加密密钥
- `EMAIL_*` - 邮件同步配置

---

## 11. 扩展性设计

### 11.1 新增采集器

1. 继承 `BaseCollector` 基类
2. 实现 `collect()` 方法
3. 注册到采集器工厂

### 11.2 新增业务服务

1. 在 `app/core_business/services/` 创建服务类
2. 实现业务逻辑方法
3. 通过依赖注入使用

### 11.3 新增API路由

1. 在 `app/presentation/api/v1/` 创建路由文件
2. 定义Pydantic Schema
3. 在 `main.py` 注册路由

---

## 12. 项目文件结构

```
PPM_Agent_Platform/
├── app/
│   ├── presentation/           # 展示交互层
│   │   ├── api/v1/            # API路由
│   │   │   ├── user.py
│   │   │   ├── project.py
│   │   │   ├── iteration.py
│   │   │   ├── iteration_instance.py
│   │   │   ├── node_task.py
│   │   │   ├── swimlane.py
│   │   │   ├── email_config.py
│   │   │   ├── project_config.py
│   │   │   └── board.py
│   │   ├── schemas/           # Pydantic模型
│   │   │   └── common.py
│   │   └── exception_handler.py
│   ├── core_business/          # 核心业务层
│   │   ├── services/          # 业务服务
│   │   │   ├── swimlane_service.py
│   │   │   ├── node_task_service.py
│   │   │   ├── iteration_service.py
│   │   │   ├── iteration_instance_service.py
│   │   │   ├── project_service.py
│   │   │   ├── project_config_service.py
│   │   │   ├── user_management_service.py
│   │   │   ├── user_service.py
│   │   │   └── email_template_parser.py
│   │   └── base_service/
│   ├── data_processing/        # 数据处理层
│   │   └── email_collector/   # 邮件采集器
│   ├── persistence/            # 数据持久化层
│   │   ├── models/            # SQLAlchemy模型
│   │   │   ├── user_model.py
│   │   │   ├── core_model.py
│   │   │   ├── swimlane_model.py
│   │   │   ├── extension_model.py
│   │   │   ├── permission_model.py
│   │   │   └── file_and_ai_model.py
│   │   ├── repositories/      # 数据访问层
│   │   └── db_connect.py      # 数据库连接
│   ├── security/               # 安全支撑层(纵向)
│   │   ├── auth_rbac.py       # 认证授权
│   │   ├── audit_log.py       # 审计日志
│   │   └── data_security.py   # 数据安全
│   ├── common/                 # 公共工具
│   └── config.py              # 配置管理
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── components/        # Vue组件
│   │   │   ├── SwimlaneVisualization.vue
│   │   │   ├── SwimlaneProgressDiagram.vue
│   │   │   ├── SwimlaneTemplate.vue
│   │   │   ├── SwimlaneWizard.vue
│   │   │   ├── ProjectProgress.vue
│   │   │   ├── NodeTaskConfig.vue
│   │   │   ├── NodeConfigPanel.vue
│   │   │   ├── IterationSchedule.vue
│   │   │   └── ProjectMembers.vue
│   │   ├── views/             # 页面视图
│   │   ├── api/               # API封装
│   │   └── router/            # 路由配置
│   ├── vite.config.js
│   └── package.json
├── docs/                       # 文档
├── scripts/                    # 脚本工具
├── tests/                      # 测试代码
├── .env                       # 环境变量
├── main.py                    # 应用入口
└── requirements.txt           # 依赖包
```

---

## 13. 关键设计决策

| 决策 | 说明 | 原因 |
|------|------|------|
| 节点状态单向推进 | pending→active→completed，不允许回退 | 保证数据一致性，避免状态混乱 |
| 邮件归属使用received_time | 根据邮件接收时间判定归属迭代 | 符合业务逻辑，邮件属于接收时的周期 |
| 默认分支自动创建 | 阶段无分支时创建${stageId}_default | 简化用户操作，保持数据完整性 |
| 节点完成时间取最早邮件时间 | 首次转为completed时的邮件接收时间 | 用户需要知道节点何时完成 |
| 模板名称兼容多种key格式 | zh-CN, zh_CN, en-US, en_US | 兼容不同前端组件的格式差异 |
| SQLAlchemy SQLEnum使用值 | values_callable=lambda e: [x.value for x in e] | MySQL兼容性 |
| 迭代实例软删除恢复 | 软删除记录存在时恢复而非重建 | 避免唯一键冲突（Duplicate entry） |
| 邮件重新关联扫描全部邮件 | 不仅修NULL，也修错误关联 | 邮件可能关联到已删除的旧迭代实例 |
| 日期比较统一转date类型 | received_time.date()后再与date字段比较 | 避免datetime vs date类型异常 |
| exists_by_period使用COUNT | 用COUNT(*)>0替代scalar_one_or_none | 避免同周期多条记录时MultipleResultsFound |
| get_by_instance_id使用first() | 用first()替代scalar_one_or_none | 避免多条记录时异常，include_deleted支持软删除查询 |
| get_by_date_range使用first() | 用first()替代scalar_one_or_none | 同一日期范围可能匹配多条迭代实例 |
| instance_id用MD5哈希前16位 | MD5(schedule_type+project_id+template_id+start_date)[:16] | 确定性生成，短ID，避免过长 |

---

## 14. 总结

PPM Agent Platform 采用**横向五层架构 + 纵向安全支撑层**的设计：

1. **数据采集层** - Outlook邮件同步（EWS/IMAP）+ 离线文件上传
2. **数据处理层** - 规则引擎 + 邮件模板解析器
3. **数据持久化层** - MySQL分表设计 + Fernet加密
4. **核心业务层** - 泳道图管理 + 节点任务 + 迭代管理
5. **展示交互层** - FastAPI REST + Vue3泳道图可视化

**纵向安全层**贯穿所有层级，提供统一的认证（JWT）、审计、加密（Argon2id/Fernet）、监控能力。

这种架构确保了：
- ✅ 职责清晰分离
- ✅ 单向依赖（上层依赖下层）
- ✅ 横向可扩展（每层独立扩展）
- ✅ 纵向安全保障（全局注入）
- ✅ 状态一致性（单向状态流转）