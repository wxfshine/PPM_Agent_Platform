# PPM Agent Platform 架构文档

## 1. 系统概述

PPM Agent Platform（项目流程管理智能体平台）是一个通用可配置的项目流程管理平台，采用横向五层架构 + 纵向安全支撑层的设计，支持多系统数据采集、规则引擎、状态机、SLA监控、风险预警、审批流转等功能。

### 1.1 技术栈

- **后端框架**: FastAPI (Python 3.10+)
- **数据库**: MySQL 8.0
- **ORM**: SQLAlchemy 2.0 (异步支持)
- **异步框架**: asyncio + AsyncSession
- **任务调度**: APScheduler
- **WebSocket**: python-socketio (预留)
- **缓存**: Redis (预留)

### 1.2 核心特性

- **数据采集**: 多系统实时采集 + 离线文件上传采集
- **数据处理**: 规则自动化检测引擎 + LLM 解析引擎扩展
- **流程管理**: 节点状态机、SLA监控、审批流转
- **TFS同步**: 双向同步支持
- **泳道图管理**: 可视化工作流设计
- **AI智能体**: 抽象服务层，支持任务编排和自测引擎

---

## 2. 架构设计

### 2.1 整体架构（五层横向 + 纵向安全）

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          Presentation Layer (展示交互层)                     │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                        API Routes                                     │  │
│  │  (User, Project, Iteration, Task, Board, Swimlane, AI Chat)          │  │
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
│  │     Services     │  │    AI Agent      │  │    Task Scheduler        │  │
│  │  (Business Logic)│  │    Base          │  │    (APScheduler)         │  │
│  │                  │  │  - Orchestration │  │    - SLA Monitor         │  │
│  │  - Node State    │  │  - Self Test     │  │    - Risk Check          │  │
│  │  - SLA Engine    │  │  - Func Registry │  │    - TFS Sync            │  │
│  │  - Approval Flow │  │                  │  │    - Auto Iteration      │  │
│  │  - TFS Sync      │  │                  │  │                          │  │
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
│  │                      LLM Engine Base                                  │  │
│  │  (Reserved Extension Package)                                         │  │
│  │  - Natural Language Processing                                        │  │
│  │  - Document Analysis                                                  │  │
│  │  - Smart Recommendations                                              │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↑
                                      │ 依赖注入
┌─────────────────────────────────────────────────────────────────────────────┐
│                        Persistence Layer (数据持久化层)                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │    Models    │  │ Repositories │  │ DB Connect   │  │ Cache Layer  │   │
│  │ (SQLAlchemy) │  │   (CRUD)     │  │(Async Pool)  │  │ (Redis Resv) │   │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘   │
│                                                                             │
│  MySQL Table Design:                                                        │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │ Core Business Tables (核心业务表)                                  │    │
│  │ - user, project, iteration, process_node, task, monthly_iteration │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │ Offline File Index Tables (离线文件索引表)                         │    │
│  │ - file_record, knowledge_base                                     │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │ AI Dialog / Dynamic Task Tables (AI对话/动态任务扩展表)            │    │
│  │ - ai_session, ai_message, dynamic_task                           │    │
│  └────────────────────────────────────────────────────────────────────┘    │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │ Swimlane Visualization Tables (泳道图可视化表)                     │    │
│  │ - swimlane_template, role, stage, branch, node, edge, artifact   │    │
│  └────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↑
                                      │ 依赖注入
┌─────────────────────────────────────────────────────────────────────────────┐
│                       Data Acquisition Layer (数据采集层)                    │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                      System Collectors                                │  │
│  │  ┌──────────────┬──────────────┬──────────────┬──────────────┐       │  │
│  │  │ SharePoint   │ TFS          │ Outlook      │ TestLink     │       │  │
│  │  │ Collector    │ Collector    │ Collector    │ Collector    │       │  │
│  │  └──────────────┴──────────────┴──────────────┴──────────────┘       │  │
│  │  ┌──────────────┬──────────────┬──────────────┐                      │  │
│  │  │ FTP          │ Hawkeye      │ File Upload  │                      │  │
│  │  │ Collector    │ Collector    │ Handler      │                      │  │
│  │  └──────────────┴──────────────┴──────────────┘                      │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                    AI Dialog Collection (预留)                        │  │
│  │  (Reserved Extension Class for AI Conversation Collection)            │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
                              MySQL 8.0 / Redis

┌─────────────────────────────────────────────────────────────────────────────┐
│  ╔═══════════════════════════════════════════════════════════════════════╗   │
│  ║              Security Layer (纵向安全支撑层 - 全局注入)                  ║   │
│  ║  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                ║   │
│  ║  │ Auth RBAC    │  │  Audit Log   │  │ Data Security│                ║   │
│  ║  │ - JWT Auth   │  │  - Operation │  │ - Encryption │                ║   │
│  ║  │ - Role Based │  │    Tracking  │  │ - Masking    │                ║   │
│  ║  │ - Permission │  │  - Change Log│  │ - Validation │                ║   │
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
- **API Routes**: FastAPI路由定义
  - `/api/v1/users` - 用户管理
  - `/api/v1/projects` - 项目管理
  - `/api/v1/swimlane` - 泳道图管理
  - `/api/v1/ai-chat` - AI对话路由（预留）
- **Schemas**: Pydantic数据模型
- **Exception Handler**: 全局异常处理

#### 2.2.2 Core Business Layer (核心业务层)
**职责**: 业务逻辑实现、流程编排、状态管理

**核心组件**:
- **Services**: 业务服务
  - `SwimlaneService` - 泳道图管理
  - `NodeStateMachine` - 节点状态机
  - `SLAEngine` - SLA监控引擎
  - `ApprovalFlow` - 审批流引擎
  - `TFSSync` - TFS双向同步
- **AI Agent Base**: AI智能体抽象
  - `TaskOrchestrator` - 任务编排
  - `SelfTestEngine` - 自测引擎
  - `FunctionRegistry` - 动态功能注册
- **Task Scheduler**: 定时任务
  - SLA监控 (30分钟)
  - 风险检查 (1小时)
  - TFS同步 (15分钟)
  - 迭代自动创建 (每月1号)

#### 2.2.3 Data Processing Layer (数据处理层)
**职责**: 数据验证、规则检测、智能解析

**核心组件**:
- **Rule Engine**: 规则引擎
  - 正则表达式匹配
  - 数据格式验证
  - 状态转换逻辑
  - 数据转换映射
- **LLM Engine Base**: LLM解析引擎（预留扩展包）
  - 自然语言处理
  - 文档内容分析
  - 智能推荐生成

#### 2.2.4 Persistence Layer (数据持久化层)
**职责**: 数据存储、查询优化、缓存管理

**MySQL三层分表设计**:

| 层级 | 表名 | 说明 |
|-----|------|------|
| **核心业务表** | user, project, iteration | 系统核心数据 |
| | process_node, task | 流程节点和任务 |
| | monthly_iteration | 月度迭代数据 |
| **离线文件索引表** | file_record | 文件上传记录 |
| | knowledge_base | 知识库文档 |
| **AI对话/动态任务扩展表** | ai_session | AI对话会话 |
| | ai_message | AI消息记录 |
| | dynamic_task | 动态任务池 |
| **泳道图可视化表** | swimlane_template | 泳道图模板 |
| | swimlane_role/stage/branch | 泳道结构 |
| | swimlane_node/edge/artifact | 节点和连接 |

#### 2.2.5 Data Acquisition Layer (数据采集层)
**职责**: 多系统数据采集、离线文件处理

**采集器列表**:
| 系统 | 采集器类 | 采集方式 |
|------|---------|---------|
| SharePoint | SharePointCollector | REST API |
| TFS/Azure DevOps | TFSCollector | REST API + Webhook |
| Outlook | OutlookCollector | Microsoft Graph API |
| TestLink | TestLinkCollector | XML-RPC |
| FTP Server | FTPCollector | FTP/FTPS |
| Hawkeye | HawkeyeCollector | REST API |
| File Upload | FileUploadHandler | HTTP Upload |
| AI Dialog | AIChatCollector | (预留扩展类) |

#### 2.2.6 Security Layer (纵向安全支撑层)
**职责**: 全局安全保障、审计追踪、数据保护

**安全组件**:
- **Auth RBAC**: JWT认证 + 基于角色的权限控制
- **Audit Log**: 操作审计日志 + 变更历史追踪
- **Data Security**: 数据加密 + 敏感信息脱敏
- **System Monitoring**: 性能监控 + 健康检查 + 告警规则

**设计原则**:
- 全局注入，所有层可调用
- 无业务耦合，纯安全职责
- 依赖注入方式获取安全服务

---

## 3. 数据模型

### 3.1 核心实体关系

```
User (1) ───< (N) ProjectMember >─── (1) Project
                    │
                    ├── (1) MonthlyIteration ──< (N) SwimlaneNodeInstance
                    │                           │
                    │                           └── (N) Task
                    │
                    └── (1) SwimlaneTemplate
                            │
                            ├── (N) SwimlaneRole
                            ├── (N) SwimlaneStage ──< (N) SwimlaneBranch
                            ├── (N) SwimlaneNode
                            ├── (N) SwimlaneEdge
                            └── (N) SwimlaneArtifact
```

### 3.2 泳道图模型详解

```
SwimlaneTemplate (1)
    │
    ├──< (N) SwimlaneRole        # 水平维度 - 角色/部门
    │       - role_id, role_name, order
    │
    ├──< (N) SwimlaneStage       # 垂直维度 - 阶段
    │       - stage_id, stage_name, order
    │       │
    │       └──< (N) SwimlaneBranch   # 子阶段 - 分支
    │               - branch_id, branch_name, order
    │
    ├──< (N) SwimlaneNode        # 节点卡片
    │       - node_id, role_id, stage_id, branch_id
    │       - node_type, title, description, outputs
    │
    ├──< (N) SwimlaneEdge        # 节点连接
    │       - edge_id, from_node_id, to_node_id
    │       - edge_type, label
    │
    └──< (N) SwimlaneArtifact    # 产出物定义
            - artifact_id, artifact_name, artifact_type
```

---

## 4. API 设计

### 4.1 API 结构

```
/api/v1
├── /users                    # 用户管理 (RBAC)
├── /projects                 # 项目管理
│   └── /{id}/members         # 项目成员管理
├── /iterations               # 迭代管理
│   └── /{id}/nodes           # 迭代节点实例
├── /swimlane                 # 泳道图管理
│   ├── /templates            # 模板管理
│   ├── /public/templates     # 公开模板 (无需认证)
│   └── /instances            # 节点实例管理
├── /tasks                    # 任务管理
├── /board                    # 看板视图
├── /files                    # 文件管理
└── /ai-chat                  # AI对话 (预留)
    ├── /sessions             # 会话管理
    └── /messages             # 消息管理
```

### 4.2 认证与授权

**认证方式**: JWT Bearer Token
```http
Authorization: Bearer <jwt_token>
```

**权限控制**: RBAC (Role-Based Access Control)
- 角色: Admin, PM (最多3人), Member, Viewer
- 权限粒度: API级别 + 数据级别

### 4.3 泳道图可视化 API

```yaml
# 获取泳道图模板详情
GET /api/v1/swimlane/public/templates/{template_id}
Response:
  template_id: string
  template_name: object (多语言)
  meta: object
  roles: array        # 8个角色
  stages: array       # 7个阶段
  branches: array     # 20个分支
  nodes: array        # 41个节点
  edges: array        # 50条边
  artifacts: array    # 14个产出物
```

---

## 5. 泳道图可视化设计

### 5.1 概念说明

泳道图通过两个维度组织工作流程：
- **水平维度（角色）**: 8个角色/部门的工作职责划分
- **垂直维度（阶段）**: 7个阶段的流程推进

### 5.2 前端渲染配置

**布局参数** (swimlane_viewer.html):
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

**边类型样式**:
| 类型 | 线型 | 颜色 | 用途 |
|-----|------|------|------|
| sequence | 实线 | 蓝色 | 顺序执行 |
| handoff | 虚线 | 橙色 | 交接转移 |
| dependency | 点划线 | 紫色 | 依赖关系 |
| feedback | 长虚线 | 橙色 | 反馈回路 |

### 5.3 边路由算法

使用智能路径计算避免边重叠：
- `buildPath()`: 构建L形或Z形路径
- `findClearHorizY()`: 寻找无阻碍的水平线
- `horizLineHitsNode()`: 检测与节点的碰撞

---

## 6. 定时任务调度

### 6.1 预定义任务

| 任务 | 类型 | 间隔 | 说明 |
|------|------|------|------|
| SLA监控 | SLA_MONITOR | 30分钟 | 检查SLA超时 |
| 风险检查 | RISK_CHECK | 1小时 | 识别项目风险 |
| TFS同步 | TFS_SYNC | 15分钟 | 双向同步TFS任务 |
| 迭代创建 | ITERATION_AUTO_CREATE | 每月1号 | 自动创建月度迭代 |

### 6.2 任务工厂接口

```python
# 创建采集任务
create_collection_task(task_id, name, collector, interval)

# 创建SLA监控任务  
create_sla_monitor_task()

# 创建风险检查任务
create_risk_check_task()

# 创建迭代自动创建任务
create_iteration_auto_create_task()

# 创建TFS同步任务
create_tfs_sync_task()
```

---

## 7. 系统集成

### 7.1 外部系统集成

| 系统 | 集成方式 | 功能 |
|------|---------|------|
| SharePoint | REST API | 文档采集 |
| TFS/Azure DevOps | REST API + Webhook | 任务同步 |
| Outlook | Microsoft Graph | 邮件采集 |
| TestLink | XML-RPC | 测试用例同步 |
| FTP/FTPS | FTP Client | 文件传输 |
| Hawkeye | REST API | 监控数据采集 |

### 7.2 TFS双向同步

支持的功能：
- 任务创建/更新同步
- 状态变更同步
- 进度更新同步
- 评论同步

---

## 8. AI智能体服务

### 8.1 服务组件

- **Task Orchestrator**: 任务编排服务
  - 支持多类型任务
  - 任务依赖管理
  - 执行状态跟踪
  - 结果聚合

- **Self Test Engine**: 自测引擎
  - 测试用例自动生成
  - 测试执行
  - 结果分析
  - 报告生成

- **Function Registry**: 动态功能注册
  - 功能注册/注销
  - 功能查找匹配
  - 执行统计
  - 版本管理

### 8.2 扩展预留

- **LLM Engine**: 大语言模型解析引擎
- **AI Dialog**: AI对话交互接口
- **Smart Recommendation**: 智能推荐服务

---

## 9. 安全架构详解

### 9.1 认证流程

```
User Login
    ↓
Username + Password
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
- **存储加密**: 敏感字段AES加密
- **密码安全**: PBKDF2 + Salt
- **数据脱敏**: 日志和展示时脱敏处理

### 9.3 审计日志

记录内容：
- 用户操作 (Who)
- 操作时间 (When)
- 操作对象 (What)
- 变更内容 (Change)
- 操作结果 (Result)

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
      - REDIS_HOST=redis
    depends_on:
      - mysql
      - redis

  mysql:
    image: mysql:8.0
    volumes:
      - mysql_data:/var/lib/mysql

  redis:
    image: redis:7-alpine
```

### 10.2 环境变量配置

详见 `.env.example` 文件：
- `DB_*` - 数据库配置
- `JWT_*` - JWT密钥配置
- `TFS_*` - TFS集成配置
- `SECURITY_*` - 安全配置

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
│   │   ├── schemas/           # Pydantic模型
│   │   └── exception_handler.py
│   ├── core_business/          # 核心业务层
│   │   ├── services/          # 业务服务
│   │   ├── ai_agent_base/     # AI智能体基类
│   │   └── base_service/
│   ├── data_processing/        # 数据处理层
│   │   ├── rule_engine/       # 规则引擎
│   │   └── llm_engine_base/   # LLM引擎基类(预留)
│   ├── persistence/            # 数据持久化层
│   │   ├── models/            # SQLAlchemy模型
│   │   ├── repositories/      # 数据访问层
│   │   └── db_connect.py      # 数据库连接
│   ├── data_acquisition/       # 数据采集层
│   │   ├── system_collectors/ # 系统采集器
│   │   └── base_collector.py  # 采集器基类
│   ├── security/               # 安全支撑层(纵向)
│   │   ├── auth_rbac.py       # 认证授权
│   │   ├── audit_log.py       # 审计日志
│   │   └── data_security.py   # 数据安全
│   ├── common/                 # 公共工具
│   └── config.py              # 配置管理
├── docs/                       # 文档
├── scripts/                    # 脚本工具
├── public/                     # 前端静态文件
├── tests/                      # 测试代码
├── .env.example               # 环境变量模板
├── main.py                    # 应用入口
└── requirements.txt           # 依赖包
```

---

## 13. 总结

PPM Agent Platform 采用**横向五层架构 + 纵向安全支撑层**的设计：

1. **数据采集层** - 多系统实时采集 + 离线文件上传
2. **数据处理层** - 规则引擎 + LLM扩展预留
3. **数据持久化层** - MySQL三层分表设计
4. **核心业务层** - 流程引擎 + AI智能体调度
5. **展示交互层** - FastAPI REST + 泳道图可视化

**纵向安全层**贯穿所有层级，提供统一的认证、审计、加密、监控能力。

这种架构确保了：
- ✅ 职责清晰分离
- ✅ 单向依赖（上层依赖下层）
- ✅ 横向可扩展（每层独立扩展）
- ✅ 纵向安全保障（全局注入）
