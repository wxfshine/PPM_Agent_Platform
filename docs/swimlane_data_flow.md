# 泳道图数据流文档

## 1. 数据持久层（Database Schema）

### 1.1 数据库表结构

泳道图功能使用8个核心数据表：

```
┌─────────────────────┐
│  swimlane_template  │ 模板主表
├─────────────────────┤
│ template_id (PK)    │
│ template_name       │
│ version             │
│ is_default          │
│ meta (JSON)         │
│ project_id (FK)     │
│ is_deleted          │
└─────────────────────┘
         │
    ┌────┴────┬────────┬────────┬────────┐
    ▼         ▼        ▼        ▼        ▼
┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────────┐
│ roles  │ │ stages │ │ nodes  │ │ edges  │ │  artifacts │
└────────┘ └────────┘ └────────┘ └────────┘ └────────────┘
                │
                ▼
          ┌──────────┐
          │ branches │
          └──────────┘
```

### 1.2 表详细定义

#### swimlane_template（模板主表）
| 字段 | 类型 | 说明 |
|------|------|------|
| template_id | VARCHAR(50) PK | 模板唯一标识 |
| template_name | VARCHAR(100) | 模板名称（多语言JSON） |
| version | VARCHAR(20) | 版本号 |
| is_default | BOOLEAN | 是否默认模板 |
| meta | JSON | 扩展元数据 |
| project_id | VARCHAR(50) FK | 关联项目ID |
| is_deleted | BOOLEAN | 软删除标记 |

#### swimlane_role（角色表）- 水平泳道
| 字段 | 类型 | 说明 |
|------|------|------|
| role_id | VARCHAR(50) PK | 角色唯一标识 |
| template_id | VARCHAR(50) FK | 所属模板 |
| role_name | JSON | 角色名称（多语言） |
| order | INT | 排序序号 |
| is_deleted | BOOLEAN | 软删除标记 |

#### swimlane_stage（阶段表）- 垂直泳道
| 字段 | 类型 | 说明 |
|------|------|------|
| stage_id | VARCHAR(50) PK | 阶段唯一标识 |
| template_id | VARCHAR(50) FK | 所属模板 |
| stage_name | JSON | 阶段名称（多语言） |
| order | INT | 排序序号 |
| is_deleted | BOOLEAN | 软删除标记 |

#### swimlane_branch（分支表）- 阶段内子分区
| 字段 | 类型 | 说明 |
|------|------|------|
| branch_id | VARCHAR(50) PK | 分支唯一标识 |
| template_id | VARCHAR(50) FK | 所属模板 |
| stage_id | VARCHAR(50) FK | 所属阶段 |
| branch_name | JSON | 分支名称（多语言） |
| order | INT | 排序序号 |
| is_deleted | BOOLEAN | 软删除标记 |

#### swimlane_node（节点表）
| 字段 | 类型 | 说明 |
|------|------|------|
| node_id | VARCHAR(50) PK | 节点唯一标识 |
| template_id | VARCHAR(50) FK | 所属模板 |
| role_id | VARCHAR(50) FK | 所属角色 |
| stage_id | VARCHAR(50) FK | 所属阶段 |
| branch_id | VARCHAR(50) FK | 所属分支 |
| node_type | VARCHAR(20) | 节点类型(task/review/decision/milestone) |
| title | JSON | 节点标题（多语言） |
| description | JSON | 节点描述（多语言） |
| order | INT | 排序序号 |
| is_deleted | BOOLEAN | 软删除标记 |

#### swimlane_edge（边表）- **关键表**
| 字段 | 类型 | 说明 |
|------|------|------|
| edge_id | VARCHAR(50) PK | 边唯一标识 |
| template_id | VARCHAR(50) FK | 所属模板 |
| from_node_id | VARCHAR(50) FK | 起始节点（外键关联swimlane_node） |
| to_node_id | VARCHAR(50) FK | 目标节点（外键关联swimlane_node） |
| edge_type | VARCHAR(20) | 边类型(sequence/dependency/feedback/handoff) |
| label | JSON | 边标签（多语言） |
| source_side | VARCHAR(10) | 起始连接边(left/right/top/bottom) |
| target_side | VARCHAR(10) | 目标连接边(left/right/top/bottom) |
| is_deleted | BOOLEAN | 软删除标记 |

**重要约束**：
- `from_node_id` 和 `to_node_id` 都有外键约束指向 `swimlane_node.node_id`
- 如果节点被删除，边会因外键约束而失败（除非使用级联删除）

### 1.3 SQLAlchemy ORM 模型定义

```python
# app/persistence/models/swimlane_model.py

class SwimlaneEdgeModel(BaseModel):
    __tablename__ = "swimlane_edge"
    
    edge_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    template_id: Mapped[str] = mapped_column(
        String(50), 
        ForeignKey("swimlane_template.template_id"),
        nullable=False,
        index=True
    )
    from_node_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_node.node_id"),
        nullable=False,
        index=True
    )
    to_node_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_node.node_id"),
        nullable=False,
        index=True
    )
    edge_type: Mapped[str] = mapped_column(String(20), default="sequence")
    label: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    source_side: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    target_side: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    
    # 关系定义
    template: Mapped["SwimlaneTemplateModel"] = relationship(back_populates="edges")
    from_node: Mapped["SwimlaneNodeModel"] = relationship(
        foreign_keys=[from_node_id],
        back_populates="outgoing_edges"
    )
    to_node: Mapped["SwimlaneNodeModel"] = relationship(
        foreign_keys=[to_node_id],
        back_populates="incoming_edges"
    )
```

---

## 2. 核心业务层（Core Business Layer）

### 2.1 服务层架构

```
┌─────────────────────────────────────────┐
│      SwimlaneService                    │
│  ┌─────────────────────────────────┐   │
│  │  get_template_with_structure()  │   │ ← 核心方法
│  │  import_template_from_json()    │   │
│  │  get_template_by_project_id()   │   │
│  └─────────────────────────────────┘   │
└─────────────────────────────────────────┘
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
┌──────────┐ ┌──────────┐ ┌──────────┐
│ Template │ │   Node   │ │   Edge   │
│   Repo   │ │   Repo   │ │   Repo   │
└──────────┘ └──────────┘ └──────────┘
```

### 2.2 核心服务方法

#### get_template_with_structure(template_id)

**功能**：获取完整的模板数据结构，包括所有关联数据

**实现**（`app/core_business/services/swimlane_service.py` 第125-200行）：

```python
async def get_template_with_structure(self, template_id: str) -> Optional[dict]:
    async with async_session_maker() as session:
        template = await template_repo.get_with_full_details(session, template_id)
        if not template:
            return None
        
        # 构建返回结构
        structure = {
            "template_id": template.template_id,
            "template_name": template.template_name,
            "version": template.version,
            "meta": template.meta,
            "roles": [],
            "stages": [],
            "branches": [],
            "nodes": [],
            "edges": []  # ← 边数据在这里
        }
        
        # 处理边（第175-183行）
        for edge in template.edges:
            structure["edges"].append({
                "edge_id": edge.edge_id,
                "from_node_id": edge.from_node_id,
                "to_node_id": edge.to_node_id,
                "edge_type": edge.edge_type,
                "label": edge.label,
                "source_side": edge.source_side,
                "target_side": edge.target_side
            })
        
        return structure
```

**关键问题**：`template.edges` 是通过 ORM relationship 加载的，如果边的 `is_deleted=True`，则不会包含在关系中。

#### import_template_from_json(template_data)

**功能**：从JSON数据导入模板

**边创建逻辑**（第400-450行）：

```python
# 创建边
for edge_data in template_data.get("edges", []):
    edge = SwimlaneEdgeModel(
        edge_id=edge_data.get("edge_id") or f"edge_{uuid.uuid4().hex[:8]}",
        template_id=template_id,
        from_node_id=edge_data.get("from_node_id") or edge_data.get("from"),
        to_node_id=edge_data.get("to_node_id") or edge_data.get("to"),
        edge_type=edge_data.get("edge_type", "sequence"),
        label=edge_data.get("label"),
        source_side=edge_data.get("source_side"),
        target_side=edge_data.get("target_side")
    )
    session.add(edge)
```

**注意**：支持两种字段格式：
- 标准格式：`from_node_id`, `to_node_id`
- 简写格式：`from`, `to`

---

## 3. 展示交互层（Presentation Layer）

### 3.1 API 端点

#### GET /api/v1/swimlane/templates/{template_id}

**文件**：`app/presentation/api/v1/swimlane.py`

```python
@router.get("/templates/{template_id}", response_model=SwimlaneTemplateDetailResponse)
async def get_template_detail(template_id: str):
    """获取泳道图模板详情（包含完整结构）"""
    template = await swimlane_service.get_template_with_structure(template_id)
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在")
    return {"success": True, "data": template}
```

**响应示例**：

```json
{
  "success": true,
  "data": {
    "template_id": "cmit_kb_update_template_01",
    "template_name": "CMIT KB 更新流程",
    "version": "1.0",
    "meta": {...},
    "roles": [...],
    "stages": [...],
    "nodes": [
      {"node_id": "node_req", "role_id": "role_pm", "title": {"zh_CN": "需求分析"}, ...}
    ],
    "edges": [
      {
        "edge_id": "edge_1",
        "from_node_id": "node_req",
        "to_node_id": "node_arch",
        "edge_type": "sequence",
        "label": null
      }
    ]
  }
}
```

### 3.2 数据仓储层（Repository）

#### SwimlaneTemplateRepository.get_with_full_details()

**文件**：`app/persistence/repositories/swimlane_repo.py` 第180-204行

```python
async def get_with_full_details(self, session, template_id):
    result = await session.execute(
        select(self.model)
        .options(
            selectinload(self.model.roles),
            selectinload(self.model.stages).selectinload(SwimlaneStageModel.branches),
            selectinload(self.model.nodes),
            selectinload(self.model.edges),  # ← 关键：加载边数据
            selectinload(self.model.artifacts)
        )
        .where(
            self.model.template_id == template_id,
            self.model.is_deleted == False  # ← 只查询未删除的模板
        )
    )
    return result.scalar_one_or_none()
```

**关键点**：
- 使用 `selectinload` 进行贪婪加载，避免N+1查询问题
- 边的过滤条件：**只有模板的 `is_deleted=False` 才会被查询**
- 边的 `is_deleted` 状态不影响加载（通过relationship的默认行为）

---

## 4. 前端渲染层

### 4.1 数据获取

**文件**：`frontend/src/components/SwimlaneVisualization.vue`

```javascript
// 加载模板数据
const templateRes = await axios.get(`/api/v1/swimlane/templates/${templateId}`)
if (templateRes.data.success) {
    templateData.value = templateRes.data.data
}
```

### 4.2 边渲染逻辑

**文件**：`frontend/src/components/SwimlaneVisualization.vue` 第721-778行

```javascript
// 渲染边
const edges = data.edges || []
edges.forEach(edge => {
    // 支持两种字段格式
    const fromId = edge.from_node_id || edge.from
    const toId = edge.to_node_id || edge.to
    
    // 查找节点
    const fromNode = nodeLayouts.find(n => n.id === fromId)
    const toNode = nodeLayouts.find(n => n.id === toId)
    
    // ⚠️ 关键：如果节点不存在，边会被静默跳过
    if (!fromNode || !toNode) {
        console.warn('Edge node not found:', fromId, '->', toId)
        return
    }
    
    // 计算连接点和路径...
    const start = getConnectionPoint(fromNode, edgeType, true, toNode)
    const end = getConnectionPoint(toNode, edgeType, false, fromNode)
    const { d: path } = buildPath(start, end)
    
    // 添加箭头标记
    edgeLayouts.push({
        id: edge.edge_id,
        path,
        strokeColor: edgeColors.stroke,
        dashArray: edgeColors.dashArray,
        markerEnd: 'url(#arrowhead)'
    })
})
```

---

## 5. 常见问题排查

### 5.1 边不显示的可能原因

| 问题 | 排查方法 | 解决方案 |
|------|----------|----------|
| 边未导入 | 检查 `swimlane_edge` 表 | 重新导入模板数据 |
| 节点ID不匹配 | 对比 `from_node_id` 和 `node_id` | 修正导入脚本中的ID映射 |
| 软删除 | 检查 `is_deleted` 字段 | 恢复或重新创建数据 |
| 外键约束失败 | 检查导入顺序 | 先导入节点，再导入边 |
| ORM关系未加载 | 检查 `selectinload` | 确保正确配置relationship |

### 5.2 调试命令

```bash
# 检查模板是否存在
SELECT * FROM swimlane_template WHERE template_id = 'cmit_kb_update_template_01';

# 检查边数量
SELECT COUNT(*) FROM swimlane_edge WHERE template_id = 'cmit_kb_update_template_01' AND is_deleted = 0;

# 检查边引用的节点是否存在
SELECT e.*, fn.node_id as from_exists, tn.node_id as to_exists
FROM swimlane_edge e
LEFT JOIN swimlane_node fn ON e.from_node_id = fn.node_id
LEFT JOIN swimlane_node tn ON e.to_node_id = tn.node_id
WHERE e.template_id = 'cmit_kb_update_template_01';

# 检查节点列表
SELECT node_id, title FROM swimlane_node WHERE template_id = 'cmit_kb_update_template_01';
```

---

## 6. 数据流总结

```
数据库 (MySQL)
    ↓
ORM Model (SQLAlchemy) ←→ Repository (CRUD操作)
    ↓
Service (业务逻辑处理)
    ↓
API (FastAPI Endpoint)
    ↓
Frontend (Vue3 + Axios)
    ↓
SVG 渲染
```

**关键路径**：
1. 前端请求 `/api/v1/swimlane/templates/{template_id}`
2. API 调用 `swimlane_service.get_template_with_structure()`
3. Service 调用 `template_repo.get_with_full_details()`
4. Repository 使用 `selectinload` 加载所有关联数据（包括edges）
5. ORM 从数据库查询并组装对象
6. Service 将 ORM 对象转换为字典格式
7. API 返回 JSON 响应
8. 前端解析并渲染 SVG

**潜在断点**：
- 边的 `is_deleted` 标记（Repository层）
- 节点ID不匹配（Service/Import层）
- 外键约束失败（Database层）
- 节点未找到导致边被跳过（Frontend层）
