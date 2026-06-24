# CMIT KB 泳道图可视化功能详细设计文档

> **相关文档**：
> - [产品需求文档 (PRD)](./requirements.md) - 完整的需求描述和验收标准
> - [任务清单](./tasks.md) - 开发任务和完成状态
> - [项目总结](./summary.md) - 成果总结和技术亮点
> - [架构文档](../../docs/architecture.md) - 系统五层架构详细说明

---

## 1. 功能概述

### 1.1 需求背景

根据 [产品需求文档](./requirements.md) 中的 **2.2 泳道图可视化需求**，PPM Agent Platform 需要实现一个完整的泳道图可视化功能，用于展示 CMIT 知识库更新工作流。

**核心需求**：
- ✅ 工作流可视化展示（8角色 × 7阶段网格）
- ✅ 节点详情查看（点击弹窗显示完整信息）
- ✅ 编辑模式（基础版，支持切换和悬停高亮）
- ✅ 节点搜索（实时搜索高亮匹配节点）
- ✅ SVG导出（一键下载矢量图）
- ✅ 双语支持（中文/英文切换）

### 1.2 在五层架构中的位置

本功能严格遵循 **PPM Agent Platform 五层架构** 设计：

```
┌─────────────────────────────────────────────────────────────┐
│  Presentation Layer (展示交互层)                             │
│  ├── app/presentation/api/v1/swimlane.py    # API路由        │
│  └── public/swimlane_viewer.html            # 前端可视化页面  │
├─────────────────────────────────────────────────────────────┤
│  Core Business Layer (核心业务层)                            │
│  └── app/core_business/services/swimlane_service.py         │
│      ├── get_template_with_structure()      # 查询模板结构   │
│      └── import_template_from_json()        # 导入模板数据   │
├─────────────────────────────────────────────────────────────┤
│  Data Processing Layer (数据处理层)                          │
│  └── (泳道图数据为透传，无复杂处理，预留LLM扩展接口)          │
├─────────────────────────────────────────────────────────────┤
│  Persistence Layer (数据持久化层)                            │
│  ├── app/persistence/models/swimlane_model.py  # 7张数据表   │
│  │   ├── swimlane_template    # 模板主表                     │
│  │   ├── swimlane_role        # 角色表（横向泳道）           │
│  │   ├── swimlane_stage       # 阶段表（纵向泳道）           │
│  │   ├── swimlane_branch      # 分支表                      │
│  │   ├── swimlane_node        # 节点表                      │
│  │   ├── swimlane_edge        # 边表（连接关系）             │
│  │   └── swimlane_artifact    # 产出物表                    │
│  └── app/persistence/repositories/swimlane_repo.py          │
├─────────────────────────────────────────────────────────────┤
│  Data Acquisition Layer (数据采集层)                         │
│  └── scripts/import_cmit_kb_workflow.py                     │
│      # 从04_workflow.example.json导入历史数据               │
└─────────────────────────────────────────────────────────────┘
                              ↑
┌─────────────────────────────────────────────────────────────┐
│  Security Layer (纵向安全支撑层) - 全局注入                   │
│  ├── app/security/auth_rbac.py         # 认证授权            │
│  ├── app/security/audit_log.py         # 审计日志            │
│  ├── app/security/data_security.py     # 数据加密            │
│  └── app/security/swimlane_security.py # 泳道图权限          │
└─────────────────────────────────────────────────────────────┘
```

**架构设计原则**：
1. **横向分层**：每层职责单一，上层依赖下层，禁止反向依赖
2. **纵向安全**：安全层全局可访问，无业务耦合，依赖注入获取
3. **数据流向**：数据采集 → 数据处理 → 持久化 → 业务逻辑 → 展示交互

### 1.3 技术栈

| 层级 | 技术选型 | 说明 |
|-----|---------|------|
| 展示交互层 | FastAPI + 原生HTML/JS/SVG | REST API + 纯前端渲染 |
| 核心业务层 | Python 3.10 + asyncio | 异步业务逻辑处理 |
| 数据处理层 | 预留扩展接口 | 规则引擎/LLM解析预留 |
| 数据持久化层 | SQLAlchemy 2.0 + MySQL 8.0 | 异步ORM + 连接池 |
| 数据采集层 | Python脚本 | JSON数据导入 |
| 安全支撑层 | JWT + RBAC | 统一认证授权 |

### 1.4 数据来源与渲染

**数据来源**：
- MySQL 7张泳道图表（详见第2章）
- 原始数据：`old/swimlane-reference/04_workflow.example.json`
- 数据量：1模板/8角色/7阶段/20分支/41节点/50边/14产出物

**渲染方式**：
- 纯前端 SVG 渲染，无外部库依赖（无D3.js/React/Vue）
- 智能边路由算法避免边重叠
- 响应式布局适配多设备

---

## 2. 数据模型

### 2.1 数据库表结构

位于 **Persistence Layer**，共 7 张表：

#### 2.1.1 模板表 (swimlane_template)
```sql
CREATE TABLE swimlane_template (
    id INT PRIMARY KEY AUTO_INCREMENT,
    template_id VARCHAR(64) UNIQUE NOT NULL,  -- 业务ID
    template_name VARCHAR(255) NOT NULL,
    version VARCHAR(32) DEFAULT '1.0.0',
    description TEXT,
    is_default BOOLEAN DEFAULT FALSE,
    meta JSON,  -- 多语言标题、描述等
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE
);
```

#### 2.1.2 角色表 (swimlane_role)
```sql
CREATE TABLE swimlane_role (
    id INT PRIMARY KEY AUTO_INCREMENT,
    role_id VARCHAR(64) NOT NULL,
    template_id VARCHAR(64) NOT NULL,
    role_name JSON NOT NULL,  -- {"zh-CN": "...", "en-US": "..."}
    short_name JSON,
    `order` INT DEFAULT 0,
    description JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (template_id) REFERENCES swimlane_template(template_id)
);
```

#### 2.1.3 阶段表 (swimlane_stage)
```sql
CREATE TABLE swimlane_stage (
    id INT PRIMARY KEY AUTO_INCREMENT,
    stage_id VARCHAR(64) NOT NULL,
    template_id VARCHAR(64) NOT NULL,
    stage_name JSON NOT NULL,
    `order` INT DEFAULT 0,
    description JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (template_id) REFERENCES swimlane_template(template_id)
);
```

#### 2.1.4 分支表 (swimlane_branch)
```sql
CREATE TABLE swimlane_branch (
    id INT PRIMARY KEY AUTO_INCREMENT,
    branch_id VARCHAR(64) NOT NULL,
    stage_id VARCHAR(64) NOT NULL,
    branch_name JSON,
    `order` INT DEFAULT 0,
    description JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (stage_id) REFERENCES swimlane_stage(stage_id)
);
```

#### 2.1.5 节点表 (swimlane_node)
```sql
CREATE TABLE swimlane_node (
    id INT PRIMARY KEY AUTO_INCREMENT,
    node_id VARCHAR(64) NOT NULL,
    template_id VARCHAR(64) NOT NULL,
    role_id VARCHAR(64) NOT NULL,
    stage_id VARCHAR(64) NOT NULL,
    branch_id VARCHAR(64),
    `order` INT DEFAULT 0,
    node_type ENUM('task', 'review', 'decision', 'milestone', 'output'),
    title JSON NOT NULL,
    description JSON,
    outputs JSON,  -- 产出物ID列表
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (template_id) REFERENCES swimlane_template(template_id)
);
```

#### 2.1.6 边表 (swimlane_edge)
```sql
CREATE TABLE swimlane_edge (
    id INT PRIMARY KEY AUTO_INCREMENT,
    edge_id VARCHAR(64) NOT NULL,
    template_id VARCHAR(64) NOT NULL,
    from_node_id VARCHAR(64) NOT NULL,
    to_node_id VARCHAR(64) NOT NULL,
    edge_type ENUM('sequence', 'handoff', 'dependency', 'feedback'),
    label JSON,
    source_side VARCHAR(16),  -- top/right/bottom/left
    target_side VARCHAR(16),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (template_id) REFERENCES swimlane_template(template_id)
);
```

#### 2.1.7 产出物表 (swimlane_artifact)
```sql
CREATE TABLE swimlane_artifact (
    id INT PRIMARY KEY AUTO_INCREMENT,
    artifact_id VARCHAR(64) NOT NULL,
    template_id VARCHAR(64) NOT NULL,
    artifact_name JSON NOT NULL,
    artifact_type ENUM('document', 'report', 'environment', 'data', 'record'),
    description JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_deleted BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (template_id) REFERENCES swimlane_template(template_id)
);
```

### 2.2 表关系图

```
swimlane_template (1)
    │
    ├──< (N) swimlane_role
    │       - role_id, role_name, order
    │
    ├──< (N) swimlane_stage
    │       - stage_id, stage_name, order
    │       │
    │       └──< (N) swimlane_branch
    │               - branch_id, branch_name, order
    │
    ├──< (N) swimlane_node
    │       - node_id, role_id, stage_id, branch_id
    │       - node_type, title, description, outputs
    │
    ├──< (N) swimlane_edge
    │       - edge_id, from_node_id, to_node_id
    │       - edge_type, label
    │
    └──< (N) swimlane_artifact
            - artifact_id, artifact_name, artifact_type
```

### 2.3 CMIT KB 工作流数据

导入的数据统计：
| 实体 | 数量 | 说明 |
|------|------|------|
| 模板 | 1 | CMIT KB 更新研发、测试、发布完整流程 |
| 角色 | 8 | MS微软、CMIT测试负责人/执行者/开发者、审核者、项目经理、文档审核者、发布者 |
| 阶段 | 7 | 研发测试准备、MS更新测试、CMIT更新测试、报告、审核、发布、发布后 |
| 分支 | 20 | 各阶段下的子流程 |
| 节点 | 41 | 任务、审核、决策、里程碑、输出节点 |
| 边 | 50 | 顺序、交接、依赖、反馈边 |
| 产出物 | 14 | 文档、报告、环境、数据、记录 |

---

## 3. API 设计

### 3.1 公开 API（无需认证）

位于 **Presentation Layer**。

#### 3.1.1 获取模板详情
```yaml
GET /api/v1/swimlane/public/templates/{template_id}

Parameters:
  template_id: string (路径参数) - 模板ID，如 "cmit-kb-update-full-flow"

Response (200 OK):
  {
    "success": true,
    "code": "SUCCESS",
    "message": "操作成功",
    "data": {
      "template_id": "cmit-kb-update-full-flow",
      "template_name": "CMIT KB 更新研发、测试、发布完整流程",
      "version": "1.1.0",
      "description": "CMIT知识库完整工作流程...",
      "is_default": true,
      "meta": {
        "id": "cmit-kb-update-full-flow",
        "title": {"zh-CN": "...", "en-US": "..."},
        "version": "1.1.0",
        "description": {"zh-CN": "...", "en-US": "..."},
        "defaultLocale": "zh-CN"
      },
      "roles": [
        {
          "role_id": "ms",
          "role_name": {"zh-CN": "MS 微软", "en-US": "Microsoft"},
          "short_name": {...},
          "order": 1
        },
        ... (共8个角色)
      ],
      "stages": [
        {
          "stage_id": "stage_prep",
          "stage_name": {"zh-CN": "研发测试准备", "en-US": "..."},
          "order": 1,
          "branches": [...]
        },
        ... (共7个阶段)
      ],
      "branches": [
        {
          "branch_id": "branch_prep_plan",
          "stage_id": "stage_prep",
          "branch_name": {"zh-CN": "测试方案编制", "en-US": "..."},
          "order": 1
        },
        ... (共20个分支)
      ],
      "nodes": [
        {
          "node_id": "node_prep_plan_casewrite",
          "role_id": "cmit_test_owner",
          "stage_id": "stage_prep",
          "branch_id": "branch_prep_plan",
          "order": 1,
          "node_type": "task",
          "title": {"zh-CN": "编制测试用例", "en-US": "..."},
          "description": {...},
          "outputs": [],
          "output_ids": ["art_prep_testplan"]
        },
        ... (共41个节点)
      ],
      "edges": [
        {
          "edge_id": "edge_prep_1",
          "from_node_id": "node_prep_plan_casewrite",
          "to_node_id": "node_ms_finalize_test_plan",
          "edge_type": "handoff",
          "label": {"zh-CN": "方案初稿进入 MS 测试阶段", "en-US": "..."},
          "source_side": "right",
          "target_side": "left"
        },
        ... (共50条边)
      ],
      "artifacts": [
        {
          "artifact_id": "art_prep_testplan",
          "artifact_name": {"zh-CN": "测试方案", "en-US": "..."},
          "artifact_type": "document"
        },
        ... (共14个产出物)
      ]
    }
  }
```

#### 3.1.2 获取模板列表
```yaml
GET /api/v1/swimlane/public/templates

Parameters:
  skip: int (查询参数, 默认0) - 跳过数量
  limit: int (查询参数, 默认20) - 返回数量

Response (200 OK):
  {
    "success": true,
    "data": [...],
    "total": 1,
    "page": 1,
    "page_size": 20
  }
```

### 3.2 服务层实现

位于 **Core Business Layer**。

```python
# app/core_business/services/swimlane_service.py

class SwimlaneService:
    async def get_template_with_structure(self, template_id: str) -> dict:
        """获取完整模板结构（含角色、阶段、节点、边）"""
        # 1. 查询模板基础信息
        # 2. 查询关联角色（按order排序）
        # 3. 查询关联阶段（含嵌套分支）
        # 4. 查询独立分支数组
        # 5. 查询关联节点
        # 6. 查询关联边
        # 7. 查询关联产出物
        # 8. 组装完整结构返回
        
    async def import_template_from_json(self, json_data: dict) -> str:
        """从JSON导入模板"""
        # 1. 创建模板记录
        # 2. 批量创建角色
        # 3. 批量创建阶段
        # 4. 批量创建分支
        # 5. 批量创建节点
        # 6. 批量创建边
        # 7. 批量创建产出物
        # 8. 返回template_id
```

---

## 4. 前端设计

### 4.1 文件位置

位于项目根目录 `public/swimlane_viewer.html`，不经过后端渲染。

### 4.2 技术栈

- **纯原生技术**：HTML5 + CSS3 + JavaScript (ES6+)
- **无外部依赖**：不使用 React/Vue/jQuery 等框架
- **SVG 渲染**：原生 SVG API，无需 D3.js

### 4.3 渲染流程

```
1. 加载页面
   ↓
2. 调用 API 获取数据
   GET /api/v1/swimlane/public/templates/{template_id}
   ↓
3. buildLayout() 计算布局
   - 计算角色列位置
   - 计算阶段行位置
   - 计算分支高度
   - 计算节点坐标 (x, y)
   ↓
4. renderSwimlaneDiagram() 渲染 SVG
   - 绘制网格背景
   - 绘制角色标题行
   - 绘制阶段标题列
   - 绘制节点卡片
   - 绘制边和箭头
   - 绘制产出物图标
   ↓
5. 添加交互事件
   - 节点点击 -> 显示详情弹窗
   - 语言切换 -> 重新渲染
   - 搜索过滤 -> 高亮匹配节点
```

### 4.4 布局算法

#### 4.4.1 布局配置参数
```javascript
const layoutConfig = {
    // 尺寸配置
    roleHeaderWidth: 170,      // 左上角角落宽度
    stageHeaderHeight: 92,     // 顶部角色标题行高度
    laneWidth: 240,            // 每个角色泳道宽度
    nodeWidth: 184,            // 节点卡片宽度
    nodeHeight: 68,            // 节点卡片高度
    
    // 间距配置
    stageGap: 20,              // 阶段之间间距
    innerVerticalGap: 36,      // 节点之间垂直间距
    branchBaseHeight: 136,     // 分支最小高度
    branchVerticalPadding: 32, // 分支内边距
    
    // 内容配置
    contentPadding: 24         // 画布内边距
};
```

#### 4.4.2 边路由算法

**核心函数**：
```javascript
// 计算节点连接点
function getConnectionPoint(node, edgeType, isSource, targetNode, specifiedSide) {
    // 决策节点特殊处理
    if (node.node_type === 'decision' && isSource) {
        if (edgeType === 'feedback') return { x: node.x, y: node.centerY, side: 'left' };
        return { x: node.centerX, y: node.y + node.height, side: 'bottom' };
    }
    
    // 根据目标位置确定连接点
    if (isSource) {
        if (targetNode.centerX < node.centerX - 80) {
            return { x: node.x, y: node.centerY, side: 'left' };
        }
        if (targetNode.centerX > node.centerX + 80) {
            return { x: node.x + node.width, y: node.centerY, side: 'right' };
        }
        return { x: node.centerX, y: node.y + node.height, side: 'bottom' };
    }
    
    // 目标节点默认从顶部连接
    return { x: node.centerX, y: node.y, side: 'top' };
}

// 构建路径（L形或Z形）
function buildPath(startPoint, endPoint) {
    // 同X轴直接连接
    if (Math.abs(startPoint.x - endPoint.x) < 5) {
        return `M ${startPoint.x} ${startPoint.y} L ${endPoint.x} ${endPoint.y}`;
    }
    
    // L形路径：垂直 -> 水平 -> 垂直
    const midY = findClearHorizY((startPoint.y + endPoint.y) / 2, startPoint.x, endPoint.x);
    return `M ${startPoint.x} ${startPoint.y} L ${startPoint.x} ${midY} L ${endPoint.x} ${midY} L ${endPoint.x} ${endPoint.y}`;
}

// 寻找清晰的水平线（避免与节点或边重叠）
function findClearHorizY(preferredY, startX, endX) {
    const maxAttempts = 30;
    const step = 7;
    
    for (let i = 0; i < maxAttempts; i++) {
        // 尝试上方和下方
        const candidates = [preferredY + i * step, preferredY - i * step];
        for (const y of candidates) {
            if (!isHorizYOccupied(y, startX, endX)) {
                occupyHorizY(y, startX, endX);
                return y;
            }
        }
    }
    return preferredY;
}
```

### 4.5 样式配置

#### 4.5.1 节点类型样式
```css
/* 任务节点 */
.swimlane-node-task {
    fill: #1e293b;
    stroke: #3b82f6;
    filter: drop-shadow(0 4px 12px rgba(59, 130, 246, 0.3));
}

/* 审核节点 */
.swimlane-node-review {
    fill: #1e1b4b;
    stroke: #8b5cf6;
    filter: drop-shadow(0 4px 12px rgba(139, 92, 246, 0.3));
}

/* 决策节点（菱形） */
.swimlane-node-decision {
    fill: #431407;
    stroke: #f97316;
    filter: drop-shadow(0 4px 12px rgba(249, 115, 22, 0.3));
}

/* 里程碑节点 */
.swimlane-node-milestone {
    fill: #064e3b;
    stroke: #10b981;
    filter: drop-shadow(0 4px 12px rgba(16, 185, 129, 0.3));
}

/* 输出节点 */
.swimlane-node-output {
    fill: #14532d;
    stroke: #22c55e;
}
```

#### 4.5.2 边类型样式
```css
/* 顺序边 - 实线蓝色 */
.edge-sequence {
    stroke: #3b82f6;
    stroke-width: 2.2;
}

/* 交接边 - 虚线橙色 */
.edge-handoff {
    stroke: #f97316;
    stroke-width: 2.2;
    stroke-dasharray: 10 6;
}

/* 依赖边 - 点划线紫色 */
.edge-dependency {
    stroke: #8b5cf6;
    stroke-width: 2.2;
    stroke-dasharray: 7 5;
}

/* 反馈边 - 长虚线橙色 */
.edge-feedback {
    stroke: #f97316;
    stroke-width: 2.2;
    stroke-dasharray: 10 6;
}
```

### 4.6 交互功能

#### 4.6.1 节点点击详情弹窗
- 显示节点基本信息（ID、类型、标题、描述）
- 显示所属角色、阶段、分支
- 显示关联产出物列表
- 显示上下游节点关系（可点击跳转）
- 操作按钮：编辑节点、查看实例、删除节点

#### 4.6.2 语言切换
- 默认中文（zh-CN）
- 支持英文（en-US）
- 切换后重新渲染整个泳道图

#### 4.6.3 节点搜索
- 实时搜索过滤
- 匹配节点高亮（橙色阴影）
- 非匹配节点淡化（opacity: 0.3）
- 重置搜索按钮

#### 4.6.4 编辑模式
- 进入/退出编辑模式按钮
- 编辑状态下节点悬停高亮
- 预留拖拽编辑接口

#### 4.6.5 SVG导出
- 一键导出 SVG 源文件
- 自动下载到本地

### 4.7 响应式设计

```css
/* 桌面端 */
@media (min-width: 1200px) {
    .swimlane-diagram-wrapper { margin: 0 40px 40px; }
}

/* 平板端 */
@media (max-width: 1200px) {
    .swimlane-diagram-wrapper { margin: 0 20px 20px; }
    .controls { padding: 16px 20px; }
}

/* 移动端 */
@media (max-width: 768px) {
    .header { flex-direction: column; gap: 12px; }
    .controls { flex-direction: column; align-items: stretch; }
    .controls input, .controls button { width: 100%; }
    .modal-content { width: 95%; }
    .relation-section { grid-template-columns: 1fr; }
}
```

---

## 5. 数据结构转换

### 5.1 原始JSON -> 数据库格式

| 原始字段 (04_workflow.json) | 数据库字段 | 说明 |
|---------------------------|-----------|------|
| id | role_id/node_id/edge_id | 主键标识 |
| roleId | role_id | 角色关联 |
| stageId | stage_id | 阶段关联 |
| branchId | branch_id | 分支关联 |
| type | node_type / edge_type | 类型标识 |
| from | from_node_id | 边起点 |
| to | to_node_id | 边终点 |
| sourceSide | source_side | 起点连接边 |
| targetSide | target_side | 终点连接边 |

### 5.2 数据库 -> API响应

```json
{
  "template_id": "cmit-kb-update-full-flow",
  "template_name": "CMIT KB 更新研发、测试、发布完整流程",
  "version": "1.1.0",
  "description": "...",
  "is_default": true,
  "meta": {
    "id": "cmit-kb-update-full-flow",
    "title": {"zh-CN": "...", "en-US": "..."},
    "description": {"zh-CN": "...", "en-US": "..."},
    "defaultLocale": "zh-CN",
    "supportedLocales": ["zh-CN", "en-US"]
  },
  "roles": [...],
  "stages": [...],
  "branches": [...],
  "nodes": [...],
  "edges": [...],
  "artifacts": [...]
}
```

---

## 6. 关键实现细节

### 6.1 多语言处理

```javascript
function getLocalizedText(value, locale, fallbackLocale = 'zh-CN') {
    if (!value) return '--';
    if (typeof value === 'string') return value;
    if (typeof value === 'object') {
        if (value[locale]) return value[locale];
        if (value[fallbackLocale]) return value[fallbackLocale];
        return Object.values(value).find(Boolean) || '--';
    }
    return String(value);
}
```

### 6.2 产出物图标

```javascript
function getArtifactIconPath(type) {
    const icons = {
        document: 'M14 2H6a2 2 0 0 0-2 2v16...',  // 文档图标路径
        report: 'M14 2H6a2 2 0 0 0-2 2v16...',     // 报告图标路径
        environment: 'M4 22h16a2 2 0 0 0 2-2...', // 环境图标路径
        data: 'M12 2C7 2 3 4 3 7v10...',          // 数据图标路径
        record: 'M9 12l2 2 4-4m6 2a9 9 0 1 1...'  // 记录图标路径
    };
    return icons[type] || icons.document;
}
```

### 6.3 泳道图渲染性能优化

- **分层渲染**：先渲染背景和网格，再渲染节点，最后渲染边
- **事件委托**：使用 SVG group 的事件冒泡减少监听器数量
- **虚拟滚动**：预留接口，大数据量时可启用

---

## 7. 问题修复记录

| 序号 | 问题 | 原因 | 解决方案 |
|-----|------|------|---------|
| 1 | 数据库密码未加载 | main.py 未显式加载 .env | 在 main.py 开头添加 `load_dotenv()` |
| 2 | SQLAlchemy 枚举错误 | SQLAlchemy 2.0 要求使用 SQLEnum | 创建 SQLEnum 包装器类型 |
| 3 | 循环导入问题 | 模型间相互引用 | 使用 TYPE_CHECKING 延迟导入 |
| 4 | API 403 认证错误 | 泳道图 API 需要 JWT Token | 创建公开 API 端点 `/public/templates/{id}` |
| 5 | branches 数组为空 | API 只返回嵌套在 stages 中的 branches | 同时返回独立的 branches 数组 |
| 6 | 边显示混乱 | 缺少专业边路由算法 | 实现 `buildPath()` 和 `findClearHorizY()` |
| 7 | 页面显示英文 | 默认 locale 为 en-US | 设置默认 `currentLocale = 'zh-CN'` |
| 8 | JavaScript 错误 | 重复声明 const API_BASE | 删除重复代码 |
| 9 | 边连接点不准 | 连接点计算逻辑有误 | 修复 `getConnectionPoint()` 函数 |
| 10 | 节点不显示 | branches 数据为空导致布局失败 | 修复 API 返回数据结构 |

---

## 8. 文件清单

### 后端文件（五层架构）

```
app/
├── presentation/                    # 展示交互层
│   ├── api/v1/
│   │   └── swimlane.py             # 泳道图API路由
│   ├── schemas/
│   │   └── swimlane.py             # Pydantic数据模型
│   └── exception_handler.py
│
├── core_business/                   # 核心业务层
│   └── services/
│       └── swimlane_service.py     # 泳道图业务服务
│
├── data_processing/                 # 数据处理层
│   └── (泳道图数据无需复杂处理，直接透传)
│
├── persistence/                     # 数据持久化层
│   ├── models/
│   │   ├── swimlane_model.py       # 泳道图模型（7张表）
│   │   ├── extension_model.py      # 扩展模型
│   │   └── core_model.py           # 核心模型
│   ├── repositories/
│   │   └── swimlane_repo.py        # 泳道图数据访问层
│   └── db_connect.py               # 数据库连接管理
│
├── data_acquisition/                # 数据采集层
│   └── (泳道图数据来自JSON导入，非实时采集)
│
└── security/                        # 纵向安全支撑层
    ├── auth_rbac.py                # 认证授权（公开API除外）
    ├── audit_log.py                # 审计日志
    └── data_security.py            # 数据安全
```

### 前端文件

```
public/
├── swimlane_viewer.html            # 泳道图可视化页面（完整功能）
└── api_test.html                   # API测试页面（调试用）
```

### 脚本文件

```
scripts/
├── init_db.py                      # 数据库初始化（27张表）
├── import_cmit_kb_workflow.py      # CMIT工作流导入
└── init_swimlane_templates.py      # 默认模板初始化
```

### 文档文件

```
docs/
├── architecture.md                 # 系统架构文档（五层架构详细描述）
└── database_schema.md              # 数据库表结构文档

.comate/specs/ppm-platform/
├── doc.md                          # 本文件（泳道图功能详细设计）
├── requirements.md                 # 产品需求文档 (PRD)
├── tasks.md                        # 任务清单
├── tasks-optimization.md           # 优化任务清单
└── summary.md                      # 项目总结
```

---

## 9. 需求追溯矩阵

本章节对齐 [产品需求文档 (PRD)](./requirements.md) 中的需求与代码实现。

### 9.1 数据库需求追溯

| PRD需求 | 需求描述 | 实现文件 | 实现状态 |
|---------|---------|---------|---------|
| 2.1.1 数据库连接 | MySQL 8.0 + SQLAlchemy 2.0 异步连接 | `app/persistence/db_connect.py` | ✅ 已实现 |
| 2.1.2 数据表创建 | 27张表创建，含软删除和审计字段 | `app/persistence/models/*.py` | ✅ 已实现 |
| - | 泳道图7张表 | `app/persistence/models/swimlane_model.py` | ✅ 已实现 |
| - | 枚举类型处理 | 使用 SQLEnum 包装器 | ✅ 已实现 |
| - | 循环导入解决 | 使用 TYPE_CHECKING | ✅ 已实现 |

### 9.2 数据导入需求追溯

| PRD需求 | 需求描述 | 实现文件 | 实现状态 |
|---------|---------|---------|---------|
| 2.2.1 数据导入 | 从JSON导入工作流数据 | `scripts/import_cmit_kb_workflow.py` | ✅ 已实现 |
| - | 字段名转换(roleId→role_id) | `convert_workflow_to_template()` | ✅ 已实现 |
| - | 8角色/7阶段/20分支/41节点/50边 | 全部导入成功 | ✅ 已验证 |
| - | 创建示例项目 | `cmit_kb_project_001` | ✅ 已创建 |

### 9.3 API接口需求追溯

| PRD需求 | 需求描述 | 实现文件 | 实现状态 |
|---------|---------|---------|---------|
| 2.2.2 API接口 | 公开API无需认证 | `app/presentation/api/v1/swimlane.py` | ✅ 已实现 |
| - | 获取模板详情 | `GET /api/v1/swimlane/public/templates/{id}` | ✅ 已实现 |
| - | 获取模板列表 | `GET /api/v1/swimlane/public/templates` | ✅ 已实现 |
| - | 返回完整结构 | roles/stages/branches/nodes/edges/artifacts | ✅ 已实现 |
| - | CORS跨域配置 | `main.py` 中配置 | ✅ 已实现 |

### 9.4 前端可视化需求追溯

| PRD需求 | 需求描述 | 实现文件/函数 | 实现状态 |
|---------|---------|--------------|---------|
| 2.2.3 基础展示 | 渲染泳道网格 | `renderSwimlaneDiagram()` | ✅ 已实现 |
| - | 8角色×7阶段 | `buildLayout()` 计算布局 | ✅ 已实现 |
| - | 41节点卡片 | SVG `<g>` 元素渲染 | ✅ 已实现 |
| - | 50条边连接 | `buildPath()` 路径计算 | ✅ 已实现 |
| - | 产出物图标 | `createArtifactIconGroup()` | ✅ 已实现 |
| 样式设计 | 深色科技感主题 | CSS 样式定义 | ✅ 已实现 |
| - | 5种节点类型样式 | `.swimlane-node-{type}` | ✅ 已实现 |
| - | 4种边类型样式 | `.edge-{type}` | ✅ 已实现 |
| 双语支持 | 默认中文显示 | `currentLocale = 'zh-CN'` | ✅ 已实现 |
| - | 中英文切换按钮 | `setLocale()` 函数 | ✅ 已实现 |
| - | 多语言文本获取 | `getLocalizedText()` | ✅ 已实现 |
| 智能边路由 | 边不重叠 | `findClearHorizY()` 算法 | ✅ 已实现 |
| - | L形/Z形路径 | `buildPath()` 函数 | ✅ 已实现 |
| - | 自动避障 | `horizLineHitsNode()` 检测 | ✅ 已实现 |
| 交互功能 | 节点详情弹窗 | `showNodeDetailModal()` | ✅ 已实现 |
| - | 显示上下游节点 | 弹窗中关系列表 | ✅ 已实现 |
| - | 点击跳转高亮 | `highlightNode()` | ✅ 已实现 |
| 编辑功能 | 编辑模式切换 | `toggleEditMode()` | ✅ 已实现 |
| - | 节点悬停高亮 | CSS `.edit-mode` 样式 | ✅ 已实现 |
| 搜索功能 | 实时搜索过滤 | `searchNodes()` | ✅ 已实现 |
| - | 匹配节点高亮 | 橙色阴影效果 | ✅ 已实现 |
| - | 重置搜索 | `resetSearch()` | ✅ 已实现 |
| 导出功能 | SVG导出下载 | `exportSVG()` | ✅ 已实现 |
| 响应式布局 | 适配1200px | `@media (max-width: 1200px)` | ✅ 已实现 |
| - | 适配768px | `@media (max-width: 768px)` | ✅ 已实现 |

### 9.5 问题修复追溯

| 问题 | PRD章节 | 解决方案 | 实现状态 |
|-----|---------|---------|---------|
| 数据库密码未加载 | - | `main.py` 显式 `load_dotenv()` | ✅ 已修复 |
| SQLAlchemy枚举错误 | - | SQLEnum包装器 | ✅ 已修复 |
| 循环导入 | - | TYPE_CHECKING延迟导入 | ✅ 已修复 |
| API 403错误 | - | 创建公开API端点 | ✅ 已修复 |
| branches为空 | - | 返回独立branches数组 | ✅ 已修复 |
| 边显示混乱 | - | 智能边路由算法 | ✅ 已修复 |
| 页面显示英文 | - | 默认locale设为zh-CN | ✅ 已修复 |
| JS重复声明 | - | 删除重复代码 | ✅ 已修复 |

---

## 10. 运行方式

### 9.1 环境准备

1. **MySQL 8.0** - 端口 3306
2. **Python 3.10+**
3. **依赖包** - `pip install -r requirements.txt`

### 9.2 配置环境变量

创建 `.env` 文件：
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=ppm_platform
```

### 9.3 初始化数据

```bash
# 1. 创建数据库表
python scripts/init_db.py

# 2. 导入 CMIT KB 工作流数据
python scripts/import_cmit_kb_workflow.py
```

### 9.4 启动服务

```bash
# 启动 FastAPI 服务
uvicorn main:app --host 0.0.0.0 --port 8091
```

### 9.5 访问页面

```
浏览器打开: public/swimlane_viewer.html
或访问: http://localhost:8091（如配置了静态文件服务）
```

---

## 10. 注意事项

1. **跨域问题** - 确保 FastAPI CORS 配置允许前端页面访问
2. **环境变量** - 确保 `.env` 文件包含正确的数据库密码
3. **数据量** - 泳道图数据量较大（41节点/50边），首次加载可能需要 1-2 秒
4. **浏览器兼容性** - 支持 Chrome/Firefox/Edge 现代浏览器
5. **安全** - 公开 API 无需认证，内部 API 需要 JWT Token

---

## 11. 总结

CMIT KB 泳道图可视化功能是 PPM Agent Platform **五层架构**中的**展示交互层**功能，完整实现了：

- ✅ **数据层** - 7张数据库表设计，支持完整工作流数据
- ✅ **API层** - 公开 API 端点，无需认证即可访问
- ✅ **前端层** - 纯原生技术栈，SVG 渲染，双语支持
- ✅ **功能** - 节点详情、搜索、编辑模式、SVG导出
- ✅ **性能** - 智能边路由算法，避免重叠，流畅渲染

该功能严格遵循五层架构设计，横向分层清晰，纵向安全注入，与原有系统无缝集成。
