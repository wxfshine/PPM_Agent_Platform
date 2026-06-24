# 泳道图集成指南

## 概述

本文档指导如何在新项目（PPM_Agent_Platform）中集成泳道图功能。

**新项目技术栈:**
- 后端: FastAPI + SQLAlchemy 2.0 + MySQL 8.0
- 前端: Vue 3 + TypeScript

---

## 一、推荐项目结构

```
PPM_Agent_Platform/
├── app/
│   ├── presentation/          # 展示层
│   │   └── swimlane/          # 新增: 泳道图模块
│   │       ├── __init__.py
│   │       ├── models.py      # SQLAlchemy 模型
│   │       ├── schemas.py     # Pydantic 验证模型
│   │       ├── service.py      # 业务逻辑
│   │       └── router.py      # API 路由
│   └── ...
│
├── frontend/src/
│   ├── components/
│   │   └── swimlane/          # 新增: 泳道图组件
│   │       ├── SwimlaneRenderer.vue
│   │       ├── SwimlaneView.vue
│   │       └── SwimlaneControl.vue
│   ├── api/
│   │   └── swimlane.ts
│   └── styles/
│       └── swimlane.scss
│
└── old/
    └── swimlane-reference/    # 参考文件
        └── ...
```

---

## 二、数据库模型设计

### 2.1 主表: swimlanes

```python
# app/presentation/swimlane/models.py
from sqlalchemy import Column, String, JSON, DateTime, func
from app.persistence.base import Base

class Swimlane(Base):
    __tablename__ = "swimlanes"

    id = Column(String(64), primary_key=True)
    version = Column(String(32), nullable=False, default="1.0.0")
    title = Column(JSON, nullable=False)           # {"zh-CN": "...", "en-US": "..."}
    description = Column(JSON, default={})
    default_locale = Column(String(10), default="zh-CN")
    supported_locales = Column(JSON, default=["zh-CN", "en-US"])

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
```

### 2.2 角色表: swimlane_roles

```python
class SwimlaneRole(Base):
    __tablename__ = "swimlane_roles"

    id = Column(String(64), primary_key=True)
    swimlane_id = Column(String(64), ForeignKey("swimlanes.id"), nullable=False)
    name = Column(JSON, nullable=False)            # {"zh-CN": "...", "en-US": "..."}
    short_name = Column(JSON)
    order = Column(Integer, nullable=False)
    description = Column(JSON)
```

### 2.3 阶段表: swimlane_stages

```python
class SwimlaneStage(Base):
    __tablename__ = "swimlane_stages"

    id = Column(String(64), primary_key=True)
    swimlane_id = Column(String(64), ForeignKey("swimlanes.id"), nullable=False)
    name = Column(JSON, nullable=False)
    order = Column(Integer, nullable=False)
    description = Column(JSON)
```

### 2.4 分支表: swimlane_branches

```python
class SwimlaneBranch(Base):
    __tablename__ = "swimlane_branches"

    id = Column(String(64), primary_key=True)
    stage_id = Column(String(64), ForeignKey("swimlane_stages.id"), nullable=False)
    name = Column(JSON, nullable=False)
    order = Column(Integer, nullable=False)
    description = Column(JSON)
```

### 2.5 节点表: swimlane_nodes

```python
class SwimlaneNode(Base):
    __tablename__ = "swimlane_nodes"

    id = Column(String(64), primary_key=True)
    swimlane_id = Column(String(64), ForeignKey("swimlanes.id"), nullable=False)
    role_id = Column(String(64), ForeignKey("swimlane_roles.id"), nullable=False)
    stage_id = Column(String(64), ForeignKey("swimlane_stages.id"), nullable=False)
    branch_id = Column(String(64), ForeignKey("swimlane_branches.id"), nullable=False)
    order = Column(Integer, nullable=False)
    type = Column(String(32), nullable=False)       # task/review/decision/milestone/output
    title = Column(JSON, nullable=False)
    description = Column(JSON)
    outputs = Column(JSON, default=[])             # 输出名称列表
    output_ids = Column(JSON, default=[])          # 产出物ID引用
    status = Column(String(32), default="planned")  # planned/active/completed/blocked
    links = Column(JSON, default=[])
```

### 2.6 边表: swimlane_edges

```python
class SwimlaneEdge(Base):
    __tablename__ = "swimlane_edges"

    id = Column(String(64), primary_key=True)
    swimlane_id = Column(String(64), ForeignKey("swimlanes.id"), nullable=False)
    from_node_id = Column(String(64), ForeignKey("swimlane_nodes.id"), nullable=False)
    to_node_id = Column(String(64), ForeignKey("swimlane_nodes.id"), nullable=False)
    type = Column(String(32), nullable=False)     # sequence/handoff/dependency/feedback
    label = Column(JSON)                            # 边标签
    source_side = Column(String(16))               # left/right/top/bottom
    target_side = Column(String(16))
```

### 2.7 产出物表: swimlane_artifacts

```python
class SwimlaneArtifact(Base):
    __tablename__ = "swimlane_artifacts"

    id = Column(String(64), primary_key=True)
    swimlane_id = Column(String(64), ForeignKey("swimlanes.id"), nullable=False)
    name = Column(JSON, nullable=False)
    type = Column(String(32), nullable=False)     # document/report/environment/data/record
    description = Column(JSON)
```

---

## 三、API 设计

### 3.1 获取泳道图数据

```
GET /api/v1/swimlanes/{swimlane_id}
```

**Query Parameters:**
- `locale`: 语言代码（可选，默认 "zh-CN"）

**Response:**
```json
{
  "meta": {
    "id": "cmit-kb-update-full-flow",
    "version": "1.1.0",
    "defaultLocale": "zh-CN",
    "supportedLocales": ["zh-CN", "en-US"],
    "title": { "zh-CN": "...", "en-US": "..." }
  },
  "roles": [...],
  "stages": [...],
  "branches": [...],
  "nodes": [...],
  "edges": [...],
  "artifacts": [...]
}
```

### 3.2 列出所有泳道图

```
GET /api/v1/swimlanes
```

### 3.3 创建/更新泳道图

```
POST /api/v1/swimlanes
PUT /api/v1/swimlanes/{swimlane_id}
```

---

## 四、前端组件实现

### 4.1 Vue 3 组件封装

参考 `old/swimlane-reference/03_swimlaneDiagram.js`，创建 Vue 组件:

```vue
<!-- src/components/swimlane/SwimlaneRenderer.vue -->
<template>
  <div ref="containerRef" class="swimlane-container"></div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue';
import { renderSwimlaneDiagram } from './swimlaneDiagram';

const props = defineProps<{
  data: SwimlaneData;
  locale?: string;
}>();

const containerRef = ref<HTMLElement>();

onMounted(() => {
  if (containerRef.value && props.data) {
    renderSwimlaneDiagram(containerRef.value, props.data, {
      locale: props.locale || 'zh-CN'
    });
  }
});

watch(() => [props.data, props.locale], () => {
  if (containerRef.value && props.data) {
    renderSwimlaneDiagram(containerRef.value, props.data, {
      locale: props.locale || 'zh-CN'
    });
  }
});
</script>

<style scoped>
.swimlane-container {
  width: 100%;
  min-height: 400px;
}
</style>
```

### 4.2 TypeScript 类型定义

```typescript
// src/types/swimlane.ts
export interface LocalizedText {
  "zh-CN"?: string;
  "en-US"?: string;
}

export interface SwimlaneMeta {
  id: string;
  version: string;
  defaultLocale: string;
  supportedLocales: string[];
  title: LocalizedText;
  description?: LocalizedText;
}

export interface SwimlaneRole {
  id: string;
  name: LocalizedText;
  shortName?: LocalizedText;
  order: number;
  description?: LocalizedText;
}

export interface SwimlaneStage {
  id: string;
  name: LocalizedText;
  order: number;
  description?: LocalizedText;
}

export interface SwimlaneBranch {
  id: string;
  stageId: string;
  name: LocalizedText;
  order: number;
  description?: LocalizedText;
}

export interface SwimlaneNode {
  id: string;
  roleId: string;
  stageId: string;
  branchId: string;
  order: number;
  type: 'task' | 'review' | 'decision' | 'milestone' | 'output';
  title: LocalizedText;
  description?: LocalizedText;
  outputs?: (string | LocalizedText)[];
  outputIds?: string[];
  status?: 'planned' | 'active' | 'completed' | 'blocked';
  links?: Array<{ label: LocalizedText; url: string }>;
}

export interface SwimlaneEdge {
  id: string;
  from: string;
  to: string;
  type: 'sequence' | 'handoff' | 'dependency' | 'feedback';
  label?: LocalizedText;
  sourceSide?: 'left' | 'right' | 'top' | 'bottom';
  targetSide?: 'left' | 'right' | 'top' | 'bottom';
}

export interface SwimlaneArtifact {
  id: string;
  name: LocalizedText;
  type: 'document' | 'report' | 'environment' | 'data' | 'record';
  description?: LocalizedText;
}

export interface SwimlaneData {
  meta: SwimlaneMeta;
  roles: SwimlaneRole[];
  stages: SwimlaneStage[];
  branches: SwimlaneBranch[];
  nodes: SwimlaneNode[];
  edges: SwimlaneEdge[];
  artifacts?: SwimlaneArtifact[];
}
```

### 4.3 API 调用

```typescript
// src/api/swimlane.ts
import type { SwimlaneData } from '@/types/swimlane';

export async function fetchSwimlane(id: string, locale?: string): Promise<SwimlaneData> {
  const params = locale ? `?locale=${locale}` : '';
  const response = await fetch(`/api/v1/swimlanes/${id}${params}`);
  if (!response.ok) {
    throw new Error('Failed to fetch swimlane');
  }
  return response.json();
}
```

---

## 五、布局算法说明

核心算法在 `buildLayout()` 函数中，逻辑如下:

1. **角色排序** - 按 `order` 字段升序排列
2. **阶段排序** - 按 `order` 字段升序排列
3. **分支分组** - 按 `stageId` 分组，每组内按 `order` 排序
4. **节点索引** - 创建 `Map<branchId::roleId, nodes[]>` 便于快速查找
5. **高度计算** - 每个分支高度 = max(分支内最大节点数) * nodeHeight + padding
6. **节点定位** - 按 (stage, branch, role, order) 四维坐标计算 (x, y)

---

## 六、边路由算法说明

`getConnectionPoint()` 和 `buildPath()` 函数实现:

1. **连接点选择** - 根据源/目标相对位置选择最优连接边
2. **路径形状**:
   - 1段: 同列垂直
   - 2段(L形): 水平出 + 垂直
   - 3段(Z形): 垂直 + 水平 + 垂直
3. **冲突避免** - 记录已用水平线位置，动态调整避开重叠

---

## 七、数据迁移

将现有 JSON 导入 MySQL:

```python
# scripts/migrate_swimlane.py
import json
from app.presentation.swimlane.service import SwimlaneService

async def migrate():
    with open("old/swimlane-reference/04_workflow.example.json") as f:
        data = json.load(f)

    service = SwimlaneService()
    await service.create_swimlane(data)
```

---

## 八、注意事项

1. **性能** - 节点数 > 100 时考虑虚拟化渲染
2. **国际化** - 确保数据库存储 LocalizedText 格式
3. **安全** - 验证所有外部链接 (links 字段)
4. **兼容性** - SVG foreignObject 需要现代浏览器支持
