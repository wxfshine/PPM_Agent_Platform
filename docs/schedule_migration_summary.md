# Schedule Type 迁移完成总结

## 迁移概述

已将 `schedule_type` 从**项目级别**成功迁移到**泳道图模板级别**。

## 修改的文件清单

### 后端修改

| 文件 | 修改内容 |
|------|----------|
| `app/persistence/models/swimlane_model.py` | SwimlaneTemplateModel 新增 schedule_type, schedule_start_date, iteration_count, custom_interval_days 字段 |
| `app/persistence/models/core_model.py` | IterationScheduleConfigModel 添加 template_id 字段，project_id 改为可选 |
| `app/core_business/services/swimlane_service.py` | 新增模板迭代配置相关方法 |
| `app/presentation/api/v1/swimlane.py` | 新增模板迭代配置 API 端点 |
| `app/presentation/api/v1/project_config.py` | 修改迭代配置 API，从模板获取配置 |

### 前端修改

| 文件 | 修改内容 |
|------|----------|
| `frontend/src/components/SwimlaneTemplate.vue` | 显示迭代配置，添加配置按钮和对话框 |

### 数据库脚本

| 文件 | 说明 |
|------|------|
| `scripts/migrate_add_schedule_to_template.sql` | 数据库表结构变更 SQL |
| `scripts/migrate_schedule_to_template.py` | 数据迁移脚本 |

## 新的数据关系

```
project (1) → (N) swimlane_template (1) → (1) schedule_config
```

- 一个项目可以有多个泳道图模板
- 每个泳道图模板有自己的迭代周期配置
- 项目当前激活的模板决定其迭代配置

## API 变更

### 新增 API

```
GET  /api/v1/swimlane/templates/{template_id}/schedule
PUT  /api/v1/swimlane/templates/{template_id}/schedule
POST /api/v1/swimlane/templates/with-schedule
GET  /api/v1/project-config/{project_id}/active-template-schedule
```

### 修改的 API

```
GET  /api/v1/project-config/{project_id}/iteration-schedule
     - 现在返回项目激活模板的迭代配置
     
POST /api/v1/project-config/{project_id}/iteration-schedule
     - 现在更新到项目激活的模板
```

## 前端使用方式

### 查看模板迭代配置

```javascript
const response = await axios.get(`/api/v1/swimlane/templates/${templateId}/schedule`)
const { schedule_type, schedule_start_date, iteration_count } = response.data.data
```

### 更新模板迭代配置

```javascript
await axios.put(`/api/v1/swimlane/templates/${templateId}/schedule`, {
  schedule_type: 'monthly',
  schedule_start_date: '2024-01-01',
  iteration_count: 12,
  custom_interval_days: null
})
```

### 获取项目当前迭代配置（从激活模板）

```javascript
const response = await axios.get(`/api/v1/project-config/${projectId}/iteration-schedule`)
// 返回项目激活模板的配置
```

## 数据库变更

### swimlane_template 表新增字段

```sql
schedule_type VARCHAR(20)      -- 迭代周期类型
schedule_start_date DATETIME   -- 迭代开始日期
iteration_count INT            -- 迭代周期数
custom_interval_days INT       -- 自定义间隔天数
```

### iteration_schedule_config 表变更

```sql
-- 新增字段
template_id VARCHAR(50)        -- 关联的泳道图模板ID

-- project_id 改为可选（向后兼容）
project_id VARCHAR(50) NULL
```

## 下一步操作

1. **重启后端服务** - 使代码修改生效
2. **检查数据迁移结果** - 查看迁移日志确认数据正确迁移
3. **刷新前端页面** - 查看新的迭代配置界面

## 注意事项

1. **向后兼容** - `iteration_schedule_config` 表保留，项目级配置仍可查询
2. **默认行为** - 未设置 schedule_type 的模板默认使用 "monthly"
3. **权限控制** - 只有项目管理员可以修改模板的迭代配置
