# 泳道图模块参考说明

## 概述

本目录包含从 `UpdateLogAuditTool_Python` 项目迁移的泳道图实现参考文件，可用于在新项目中重新实现泳道图功能。

## 文件清单

| 文件 | 说明 |
|------|------|
| `01_README.md` | 本文件 - 整体说明 |
| `02_swimlane-schema.json` | 数据结构 Schema 定义 |
| `03_swimlaneDiagram.js` | 核心前端渲染引擎 |
| `04_workflow.example.json` | 完整示例数据 |
| `05_swimlane-styles.css` | 泳道图相关 CSS 样式 |
| `06_INTEGRATION_GUIDE.md` | 新项目集成指南 |

## 泳道图核心能力

1. **SVG 渲染引擎** - 纯 JavaScript 实现，无需第三方库
2. **智能布局算法** - 自动计算节点位置，支持阶段/角色/分支结构
3. **边路由算法** - 自动避开节点，避免边重叠，支持 L 形/Z 形路径
4. **国际化支持** - 内置中英文切换
5. **多种节点类型** - task / review / decision / milestone / output

## 数据结构

```
SwimlaneData
├── meta        # 元信息 (id, version, title, description)
├── roles[]     # 角色列表 (横向泳道)
├── stages[]    # 阶段列表 (纵向)
├── branches[] # 分支列表 (子阶段)
├── nodes[]     # 节点列表
├── edges[]     # 边/连线列表
└── artifacts[] # 产出物列表 (可选)
```

## 技术栈建议

- **前端**: Vue 3 + TypeScript
- **后端**: FastAPI + SQLAlchemy + MySQL
- **数据来源**: MySQL 数据库，通过 API 返回 JSON

## 参考迁移

详见 `06_INTEGRATION_GUIDE.md`
