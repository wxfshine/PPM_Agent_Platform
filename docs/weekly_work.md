# PPM Agent Platform 每周工作记录

---

## 2026年第29周（7月13日 - 7月19日）

### 更新日期：2026年7月16日

#### 新增功能

1. **泳道图节点进度筛选器**
   - 功能描述：在"泳道图节点进度"区域增加任务筛选器，支持区分当前配置和历史配置产生的任务实例
   - 相关文件：[ProjectProgress.vue](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/frontend/src/components/ProjectProgress.vue)、[node_task_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/node_task_service.py)
   - 实现细节：前端新增 `taskFilterMode` 状态（all/current/historical），后端关联配置信息返回 `config_is_deleted` 和 `config_is_active` 字段

2. **编辑任务配置数据回显**
   - 功能描述：修复用户点击"编辑任务配置"时窗口未显示已保存信息的问题，实现数据回显
   - 相关文件：[node_task_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/node_task_service.py)、[NodeTaskConfig.vue](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/frontend/src/components/NodeTaskConfig.vue)
   - 实现细节：后端接口补充返回 `email_template_pattern` 和 `email_status_mapping` 字段，前端解析JSON数据回显

3. **泳道图默认缩放优化**
   - 功能描述：将"当前运行的泳道图"默认状态从缩小调整为适应屏幕大小
   - 相关文件：[SwimlaneProgressDiagram.vue](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/frontend/src/components/SwimlaneProgressDiagram.vue)
   - 实现细节：改用SVG `viewBox` 属性实现自适应，默认 `zoomLevel = 1`（100%宽度）

4. **按钮功能与位置优化**
   - 功能描述：明确"刷新进度"和"自动匹配邮件"按钮的功能差异，并统一移至顶部操作栏
   - 相关文件：[ProjectProgress.vue](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/frontend/src/components/ProjectProgress.vue)
   - 实现细节："刷新进度"重新获取节点进度，"自动匹配邮件"触发邮件匹配任务，按钮统一移至顶部操作栏

5. **多语言切换支持**
   - 功能描述："泳道图节点进度"中的"所属角色"和"所属阶段"支持中英文语言切换
   - 相关文件：[ProjectProgress.vue](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/frontend/src/components/ProjectProgress.vue)、[node_task_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/node_task_service.py)
   - 实现细节：前端新增语言切换按钮，后端返回多语言名称数据

6. **节点完成时间显示**
   - 功能描述：在"当前运行的泳道图"中，当节点状态首次转为"已完成"时，显示该状态对应的邮件接收时间
   - 相关文件：[SwimlaneProgressDiagram.vue](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/frontend/src/components/SwimlaneProgressDiagram.vue)、[node_task_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/node_task_service.py)
   - 实现细节：从任务实例的 `raw_data` 中提取 `received_time`，优先使用邮件接收时间，取最早完成时间显示

7. **邮件统计功能**
   - 功能描述："项目实际进度"区域新增"本周/月/年新增"邮件统计，显示迭代周期内新增邮件数
   - 相关文件：[iteration_instance.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/presentation/api/v1/iteration_instance.py)、[common.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/presentation/schemas/common.py)、[ProjectProgress.vue](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/frontend/src/components/ProjectProgress.vue)
   - 实现细节：在 `PaginatedResponse` 中新增 `new_count` 字段，根据迭代类型动态显示标签

#### 修复的Bug

1. **泳道图分支显示异常**
   - 问题描述：用户设置阶段"不需要分支"后保存，刷新页面仍显示分支
   - 根因：`stage_id` 非全局唯一，ORM加载分支时跨模板匹配
   - 修复方案：后端按 `template_id` 显式查询分支，前端判断默认分支

2. **角色/阶段名称未显示**
   - 问题描述："泳道图节点进度"表格显示 `role_id` 和 `stage_id`，而非名称
   - 根因：后端未返回 `role_name` 和 `stage_name` 字段
   - 修复方案：后端关联角色和阶段信息，返回多语言名称

3. **节点完成时间显示错误**
   - 问题描述：节点显示系统处理时间而非邮件接收时间
   - 根因：`raw_data` 为JSON字符串未解析，取最新任务时间而非最早完成时间
   - 修复方案：解析JSON字符串提取 `received_time`，取最早完成时间

4. **"本周/月/年新增"统计为0**
   - 问题描述：统计值一直为0，与"邮件总数"不符
   - 根因：前端未消费 `new_count` 字段，后端未定义该字段
   - 修复方案：在分页响应中添加 `new_count` 字段并计算返回

5. **后端接口500错误**
   - 问题描述：调用邮件列表接口时出现日期类型错误
   - 根因：`start_date` 和 `end_date` 为 `datetime.date` 类型，直接传入 `strptime`
   - 修复方案：判断日期类型，兼容 `date` 和 `str` 两种类型

#### 技术改进

1. **数据关联查询优化**：使用批量查询模式，4次查询替代N+1查询
2. **SVG自适应方案**：使用 `viewBox` 属性替代CSS `transform: scale()`
3. **日期类型兼容性处理**：统一处理 `datetime.date` 和 `str` 类型

#### 文档更新

- [architecture.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/architecture.md)：补充节点完成时间计算逻辑、邮件统计功能
- [database_schema.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/database_schema.md)：更新 `raw_data` 字段说明，新增 `new_count` 统计逻辑
- [swimlane_data_flow.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/swimlane_data_flow.md)：更新数据流图，添加节点完成时间和邮件统计流向
- [schedule_migration_summary.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/schedule_migration_summary.md)：确认模板级迭代配置最终状态

---

## 2026年第28周（7月6日 - 7月12日）

### 更新日期：2026年7月12日

#### 新增功能

1. **结构化模板解析引擎**
   - 功能描述：新增 `EmailTemplateParser` 类，支持从样例邮件中智能识别固定文本标签和变量值，自动生成模板规则
   - 相关文件：[email_template_parser.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/email_template_parser.py)
   - 实现细节：
     - `analyze_template()`：智能分析样例邮件，识别字段标签和变量
     - `_infer_field_type()`：根据标签和样例值推断字段类型（string/date/email/integer/float）
     - `parse()`：根据模板规则解析邮件内容，提取结构化数据
     - `validate_status_mapping()`：验证状态映射配置

2. **邮件解析模式扩展**
   - 功能描述：在"节点任务配置"中新增结构化模板解析模式，支持关键词匹配和模板解析两种模式
   - 相关文件：[node_task_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/node_task_service.py)、[extension_model.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/persistence/models/extension_model.py)
   - 实现细节：
     - `email_parsing_mode`：支持 'keyword' 和 'template' 两种模式
     - `email_template_pattern`：存储结构化模板规则JSON
     - `email_status_mapping`：存储状态值映射JSON

3. **状态映射功能**
   - 功能描述：支持将邮件中的中文状态（如"已完成"）映射到系统状态枚举（如"completed"）
   - 相关文件：[node_task_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/node_task_service.py)、[email_template_parser.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/email_template_parser.py)
   - 实现细节：解析 `email_status_mapping`，在邮件解析时将原始状态转换为系统状态

4. **邮件自动匹配与更新**
   - 功能描述：新增 `auto_match_and_update` 接口，支持自动匹配未处理邮件并更新节点状态
   - 相关文件：[node_task_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/node_task_service.py)、[node_task.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/presentation/api/v1/node_task.py)
   - 实现细节：遍历未处理邮件，根据配置规则匹配并更新节点状态

5. **迭代自动创建**
   - 功能描述：新增 `auto_create_iteration_instances` 接口，支持自动创建迭代实例
   - 相关文件：[iteration_instance_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/iteration_instance_service.py)、[iteration_instance.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/presentation/api/v1/iteration_instance.py)
   - 实现细节：根据项目配置自动创建周/月/年迭代实例

#### 修复的Bug

1. **模板解析字段推断错误**
   - 问题描述：部分字段类型推断不准确（如日期格式识别错误）
   - 根因：正则表达式匹配规则不完善
   - 修复方案：优化 `_infer_field_type()` 方法中的正则表达式

2. **状态映射失效**
   - 问题描述：邮件中的中文状态无法正确映射到系统状态
   - 根因：状态映射解析逻辑有缺陷
   - 修复方案：完善 `status_mapping` 解析和应用逻辑

#### 技术改进

1. **模板解析性能优化**：使用正则表达式预编译，提高解析速度
2. **字段类型自动推断**：支持日期、邮箱、整数、浮点数等多种类型

#### 文档更新

- [architecture.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/architecture.md)：补充邮件模板解析引擎说明
- [swimlane_data_flow.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/swimlane_data_flow.md)：更新邮件解析流程

---

## 2026年第27周（6月29日 - 7月5日）

### 更新日期：2026年7月5日

#### 新增功能

1. **全局泳道图模板克隆**
   - 功能描述：支持从全局模板克隆到项目，创建项目级泳道图模板
   - 相关文件：[project_config_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/project_config_service.py)
   - 实现细节：`clone_global_swimlane_to_project()` 方法，复制全局模板基本信息到项目

2. **公开模板访问**
   - 功能描述：新增公开模板接口，无需认证即可访问全局模板
   - 相关文件：[swimlane.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/presentation/api/v1/swimlane.py)
   - 实现细节：`/public/templates/{template_id}` 和 `/public/templates` 接口

3. **邮件模板迁移**
   - 功能描述：执行数据库迁移，为 `node_task_config` 表新增 `email_template_pattern` 和 `email_status_mapping` 字段
   - 相关文件：[migrate_email_template.sql](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/scripts/migrate_email_template.sql)
   - 实现细节：ALTER TABLE 添加新字段

4. **节点实例批量创建**
   - 功能描述：支持从模板批量创建节点实例
   - 相关文件：[node_instance_repo.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/persistence/repositories/node_instance_repo.py)
   - 实现细节：`bulk_create_from_template()` 方法

#### 修复的Bug

1. **模板克隆不完整**
   - 问题描述：克隆模板时只复制基本信息，未复制角色、阶段、分支、节点、边等
   - 根因：克隆逻辑未完成
   - 修复方案：标记为TODO，后续完善

#### 技术改进

1. **数据库迁移脚本管理**：建立统一的迁移脚本目录

#### 文档更新

- [database_schema.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/database_schema.md)：更新 `node_task_config` 表结构

---

## 2026年第26周（6月22日 - 6月28日）

### 更新日期：2026年6月28日

#### 新增功能

1. **泳道图可视化组件**
   - 功能描述：新增 `SwimlaneVisualization.vue` 和 `SwimlaneProgressDiagram.vue` 组件，实现泳道图SVG渲染
   - 相关文件：[SwimlaneVisualization.vue](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/frontend/src/components/SwimlaneVisualization.vue)、[SwimlaneProgressDiagram.vue](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/frontend/src/components/SwimlaneProgressDiagram.vue)
   - 实现细节：支持节点、边、角色、阶段、分支的可视化渲染

2. **泳道图模板管理**
   - 功能描述：新增泳道图模板CRUD接口，支持模板创建、读取、更新、删除
   - 相关文件：[swimlane.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/presentation/api/v1/swimlane.py)、[swimlane_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/swimlane_service.py)
   - 实现细节：模板包含角色、阶段、分支、节点、边、产出物等结构

3. **项目进度页面**
   - 功能描述：新增 `ProjectProgress.vue` 组件，整合迭代选择、泳道图展示、节点进度表格
   - 相关文件：[ProjectProgress.vue](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/frontend/src/components/ProjectProgress.vue)

4. **节点任务配置**
   - 功能描述：新增 `NodeTaskConfig.vue` 组件，支持配置节点任务的邮件解析规则
   - 相关文件：[NodeTaskConfig.vue](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/frontend/src/components/NodeTaskConfig.vue)

#### 修复的Bug

1. **泳道图布局计算错误**
   - 问题描述：节点位置计算不准确，出现重叠
   - 根因：布局算法不完善
   - 修复方案：优化布局参数和计算逻辑

2. **边路由算法缺陷**
   - 问题描述：连接线穿过节点或重叠
   - 根因：边路由算法未考虑节点碰撞检测
   - 修复方案：添加节点碰撞检测逻辑

#### 技术改进

1. **SVG边路由算法**：实现智能路径计算，避免边重叠和节点穿越
2. **响应式布局**：支持窗口大小变化时自动调整

#### 文档更新

- [architecture.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/architecture.md)：补充泳道图可视化设计
- [swimlane_data_flow.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/swimlane_data_flow.md)：创建泳道图数据流文档

---

## 2026年第25周（6月15日 - 6月21日）

### 更新日期：2026年6月21日

#### 新增功能

1. **迭代实例管理**
   - 功能描述：新增迭代实例表和相关API，支持迭代实例的创建、查询、邮件关联
   - 相关文件：[iteration_instance.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/presentation/api/v1/iteration_instance.py)、[iteration_instance_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/iteration_instance_service.py)
   - 实现细节：实例ID格式为 `iter_{type}_{period}_{project}`

2. **邮件同步功能**
   - 功能描述：新增邮件采集器，支持Outlook邮箱同步（EWS/IMAP协议）
   - 相关文件：[email_collector/](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/data_processing/email_collector/)
   - 实现细节：优先使用EWS协议，失败降级IMAP

3. **节点状态机**
   - 功能描述：实现节点状态单向推进逻辑（pending→active→completed）
   - 相关文件：[node_task_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/node_task_service.py)
   - 实现细节：不允许已完成状态回退

4. **定时任务调度**
   - 功能描述：集成APScheduler，支持邮件同步、迭代创建等定时任务
   - 相关文件：[main.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/main.py)
   - 实现细节：邮件同步间隔5/15/30/60分钟，迭代创建每月1号

#### 修复的Bug

1. **邮件归属判定错误**
   - 问题描述：邮件未正确归属到对应迭代实例
   - 根因：日期匹配逻辑不完善
   - 修复方案：完善 `determine_iteration_instance()` 方法

#### 技术改进

1. **定时任务管理**：使用APScheduler统一管理定时任务
2. **邮件协议降级**：EWS失败自动降级到IMAP

#### 文档更新

- [schedule_migration_summary.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/schedule_migration_summary.md)：创建迭代周期迁移文档

---

## 2026年第24周（6月8日 - 6月14日）

### 更新日期：2026年6月14日

#### 新增功能

1. **项目管理模块**
   - 功能描述：实现项目CRUD功能，支持项目创建、查询、更新、删除
   - 相关文件：[project.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/presentation/api/v1/project.py)、[project_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/project_service.py)

2. **用户认证模块**
   - 功能描述：实现JWT认证，支持登录、token刷新、权限验证
   - 相关文件：[user.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/presentation/api/v1/user.py)、[user_management_service.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/core_business/services/user_management_service.py)
   - 实现细节：密码使用Argon2id哈希，JWT Access Token 30分钟过期

3. **RBAC权限管理**
   - 功能描述：实现基于角色的权限控制，支持角色、权限、项目成员管理
   - 相关文件：[permission_model.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/persistence/models/permission_model.py)、[project_member.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/persistence/models/permission_model.py)

4. **数据库连接与ORM**
   - 功能描述：配置SQLAlchemy异步连接池，定义核心数据模型
   - 相关文件：[db_connect.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/persistence/db_connect.py)、[core_model.py](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/app/persistence/models/core_model.py)

#### 技术改进

1. **密码安全**：使用Argon2id哈希算法
2. **数据加密**：使用Fernet对称加密存储敏感配置

#### 文档更新

- [architecture.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/architecture.md)：创建架构文档
- [database_schema.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/database_schema.md)：创建数据库schema文档

---

## 2026年第30周（7月20日 - 7月26日）

### 更新日期：待更新

#### 新增功能

- 

#### 修复的Bug

- 

#### 技术改进

- 

#### 文档更新

- 

---

## 2026年第31周（7月27日 - 8月2日）

### 更新日期：待更新

#### 新增功能

- 

#### 修复的Bug

- 

#### 技术改进

- 

#### 文档更新

- 

---

## 2026年第32周（8月3日 - 8月9日）

### 更新日期：待更新

#### 新增功能

- 

#### 修复的Bug

- 

#### 技术改进

- 

#### 文档更新

- 

---

## 2026年第33周（8月10日 - 8月16日）

### 更新日期：2026-08-12

#### 新增功能

- 邮件重新关联功能（`reassociate_emails`）：扫描所有邮件（含未关联和错误关联），根据 `received_time` 重新匹配到正确的迭代实例
  - 新增 API 端点：`POST /api/v1/iteration-instances/reassociate-emails`
  - 自动触发时机：自动创建迭代实例后、自动匹配邮件前
  - 返回统计结果：`total_scanned`、`reassociated`、`still_unassigned`、`already_correct`
- 迭代实例软删除恢复机制：`_create_instance` 三重检查，软删除记录存在时恢复而非重建
  - `get_by_instance_id` 新增 `include_deleted` 参数
  - 避免数据库恢复后唯一键冲突（`Duplicate entry`）

#### 修复的Bug

- **`exists_by_period` MultipleResultsFound 异常**：同项目同周期有多条迭代实例记录时抛出异常
  - 修复：`scalar_one_or_none()` → `COUNT(*) > 0`
- **`datetime.datetime` vs `datetime.date` 比较错误**：`received_time`（DATETIME）与 `start_date`/`end_date`（DATE）直接比较抛异常
  - 修复：`received_time.date()` 转为 `date` 后再比较
  - 涉及文件：`iteration_instance_service.py`（`reassociate_emails`）、`iteration_instance_repo.py`（`get_by_date_range`）
- **`Duplicate entry` 唯一键冲突**：数据库恢复后软删除记录仍占用 `instance_id`，重建时冲突
  - 修复：先查 `include_deleted=True`，若存在软删除记录则恢复（`is_deleted=0`）而非重建
- **`get_by_instance_id` 多条记录异常**：`scalar_one_or_none()` 在多条记录时抛异常
  - 修复：改为 `scalars().first()`

#### 技术改进

- 迭代实例 ID 改为 MD5 哈希前16位，确定性生成，便于软删除恢复
- `reassociate_emails` 预加载所有迭代实例到内存缓存，按 `(project_id, template_id)` 分组，避免 N+1 查询
- 每封邮件独立 try-except，单封失败不影响其他

#### 文档更新

- 更新 [architecture.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/architecture.md)：新增迭代实例恢复逻辑、邮件重新关联、日期类型兼容、ORM 查询模式说明
- 更新 [database_schema.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/database_schema.md)：更新 `iteration_instance` 表结构（自增主键、MD5 哈希ID、新增字段），补充邮件重新关联 SQL 示例和 ORM 查询模式说明
- 更新 [swimlane_data_flow.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/swimlane_data_flow.md)：新增 `reassociate_emails` 数据流说明，补充日期类型兼容处理
- 更新 [schedule_migration_summary.md](file:///C:/Users/wangxf/source/repos/PPM_Agent_Platform/docs/schedule_migration_summary.md)：更新表结构、ID 格式、软删除恢复、验证查询、错误处理

---

## 后续周次（模板）

### 2026年第XX周（XXXX年XX月XX日 - XXXX年XX月XX日）

### 更新日期：待更新

#### 新增功能

- 

#### 修复的Bug

- 

#### 技术改进

- 

#### 文档更新

- 