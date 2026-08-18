# PPM Agent Platform 泳道图数据流文档

## 1. 数据流概述

泳道图数据流是 PPM Agent Platform 的核心数据流转路径，涵盖从邮件采集、模板解析、任务实例创建到泳道图可视化展示的完整流程。

**核心数据流**:
```
邮件采集 → 邮件存储 → 模板解析 → 任务实例创建 → 节点状态更新 → 进度计算 → 泳道图展示
```

**主要参与组件**:
| 组件 | 位置 | 职责 |
|------|------|------|
| EmailCollector | `app/data_processing/email_collector/` | 邮件采集与同步 |
| EmailTemplateParser | `app/core_business/services/email_template_parser.py` | 模板解析引擎 |
| NodeTaskService | `app/core_business/services/node_task_service.py` | 任务配置与进度计算 |
| SwimlaneService | `app/core_business/services/swimlane_service.py` | 泳道图模板管理 |
| ProjectProgress.vue | `frontend/src/components/ProjectProgress.vue` | 前端进度展示 |
| SwimlaneProgressDiagram.vue | `frontend/src/components/SwimlaneProgressDiagram.vue` | 泳道图渲染 |

---

## 2. 完整数据流图

### 2.1 邮件采集与解析流程

```
┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│  Outlook邮箱      │────▶│ EmailCollector   │────▶│ email_raw_message│
│  (EWS/IMAP)      │     │  (定时同步)       │     │    (数据库)      │
└──────────────────┘     └──────────────────┘     └────────┬─────────┘
                                                           │
                                                           ▼
┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│   迭代归属判定    │◀────│   邮件处理任务    │◀────│    is_processed  │
│ (received_time)  │     │   (自动匹配)      │     │      = 0         │
└────────┬─────────┘     └──────────────────┘     └──────────────────┘
         │
         ▼
┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│ iteration_instance│────▶│ EmailTemplateParser│───▶│ 解析结果(raw_data)│
│   (关联迭代)      │     │  (模板/关键词)    │     │  {received_time, │
└──────────────────┘     └──────────────────┘     │   parsed_fields}  │
                                                  └────────┬─────────┘
                                                           │
                                                           ▼
                                              ┌──────────────────┐
                                              │   task_instance  │
                                              │  (任务实例创建)  │
                                              └────────┬─────────┘
                                                       │
                                                       ▼
                                              ┌──────────────────┐
                                              │ 状态映射更新     │
                                              │ (email_status_  │
                                              │   mapping)       │
                                              └────────┬─────────┘
                                                       │
                                                       ▼
                                              ┌──────────────────┐
                                              │ 节点状态推进     │
                                              │ (pending→active  │
                                              │   →completed)    │
                                              └──────────────────┘
```

### 2.2 泳道图渲染数据流

```
用户请求项目进度页面
        │
        ▼
┌──────────────────┐
│ 获取项目信息      │
│ (project_id)     │
└────────┬─────────┘
         │
         ▼
┌──────────────────┐     ┌──────────────────┐     ┌──────────────────┐
│ 获取迭代实例列表  │────▶│ iteration_instance│────▶│ 选择当前迭代     │
│ (/project/{id})  │     │    (按时间排序)   │     │ (latest)         │
└──────────────────┘     └──────────────────┘     └────────┬─────────┘
                                                            │
                    ┌───────────────────────────────────────┴──────────────────┐
                    │                                                          │
                    ▼                                                          ▼
         ┌──────────────────┐                                      ┌──────────────────┐
         │ 获取泳道图模板结构  │                                      │ 获取邮件统计数据   │
         │ (/swimlane/template│                                      │ (/emails?skip=0) │
         │  s/{id})           │                                      │                  │
         └────────┬─────────┘                                      └────────┬─────────┘
                  │                                                          │
                  ▼                                                          ▼
         ┌──────────────────┐                                      ┌──────────────────┐
         │ 模板结构数据      │                                      │ total (邮件总数)  │
         │ - roles          │                                      │ new_count (周期内 │
         │ - stages         │                                      │   新增邮件数)     │
         │ - branches       │                                      └──────────────────┘
         │ - nodes          │
         │ - edges          │
         └────────┬─────────┘
                  │
                  ▼
         ┌──────────────────┐
         │ 获取节点进度数据   │
         │ (/node-tasks/    │
         │ progress/{iter}/ │
         │ {template})      │
         └────────┬─────────┘
                  │
                  ▼
         ┌──────────────────┐
         │ 进度计算结果      │
         │ - node_id        │
         │ - status         │
         │ - total          │
         │ - completed      │
         │ - actual_end_time│
         │ - role_name      │
         │ - stage_name     │
         │ - config_is_active│
         └────────┬─────────┘
                  │
                  ▼
         ┌──────────────────┐
         │ 前端渲染泳道图    │
         │ SwimlaneProgress │
         │ Diagram.vue      │
         └──────────────────┘
```

---

## 3. 邮件采集与同步流程

### 3.1 采集触发方式

| 触发方式 | 说明 | 频率 |
|---------|------|------|
| 定时任务 | APScheduler定时执行 | 5/15/30/60分钟 |
| 手动触发 | 用户点击"同步邮件"按钮 | 按需 |

### 3.2 采集协议优先级

```
Outlook邮箱
    │
    ├─ 优先使用 EWS 协议 (Exchange Web Services)
    │       └── 成功 → 同步邮件
    │
    └─ EWS失败 → 降级使用 IMAP 协议
            └── 成功 → 同步邮件
```

### 3.3 邮件归属判定规则

邮件根据 `received_time`（接收时间）归属到对应迭代实例：

```python
def determine_iteration_instance(received_time, project_id):
    """
    根据邮件接收时间判定归属的迭代实例
    """
    # received_time 是 datetime，需转为 date 再与 date 类型字段比较
    received_date = received_time.date() if isinstance(received_time, datetime) else received_time

    # 查询项目的所有迭代实例
    instances = get_iteration_instances(project_id)

    # 匹配 received_date 在 [start_date, end_date] 范围内的迭代实例
    for instance in instances:
        if instance.start_date <= received_date <= instance.end_date:
            return instance

    return None  # 未匹配到迭代实例
```

> **类型安全**: `received_time` 是 `DATETIME` 类型，`start_date`/`end_date` 是 `DATE` 类型。
> 直接比较会抛出 `can't compare datetime.datetime to datetime.date` 异常，必须先调用 `.date()` 转换。

### 3.3.1 邮件重新关联（reassociate_emails）

当邮件同步时迭代实例尚未创建，邮件的 `iteration_instance_id` 会为 NULL 或关联到错误的实例。

**`reassociate_emails` 方法**扫描所有邮件，重新匹配到正确的迭代实例：

```
触发时机：
  1. auto_create_instances（自动创建迭代）完成后自动调用
  2. auto_match_and_update（自动匹配邮件）开始前自动调用
  3. 手动调用 API: POST /api/v1/iteration-instances/reassociate-emails

处理逻辑：
  1. 查询所有邮件（is_deleted=0，可按 project_id 过滤）
  2. 预加载所有模板对应的迭代实例（按 project_id + template_id 分组缓存）
  3. 遍历每封邮件，根据 received_time 查找正确迭代实例
  4. 若当前关联 != 正确关联 → 更新 iteration_instance_id
  5. 若已正确 → 跳过（already_correct）
  6. 若无匹配 → 保留 NULL（still_unassigned）

返回结果：
  {
    "total_scanned": 26,
    "reassociated": 15,
    "still_unassigned": 0,
    "already_correct": 11
  }
```

### 3.4 邮件存储流程

```
原始邮件数据
    │
    ├─ message_id: 邮件唯一标识
    ├─ subject: 主题
    ├─ sender: 发件人
    ├─ sender_email: 发件人邮箱
    ├─ recipient: 收件人
    ├─ received_time: 接收时间 (datetime)
    ├─ body: 纯文本正文
    ├─ body_html: HTML正文
    ├─ attachments: 附件列表 (JSON)
    └─ is_processed: 默认0 (未处理)
            │
            ▼
    插入 email_raw_message 表
```

---

## 4. 邮件解析流程

### 4.1 解析模式选择

```
邮件正文
    │
    ├─ email_parsing_mode = 'keyword'
    │       └── 关键词匹配模式
    │               └── 遍历email_keywords列表，任意匹配即成功
    │
    └─ email_parsing_mode = 'template'
            └── 结构化模板解析模式
                    └── 按block_separator分割，提取fields字段
```

### 4.2 关键词匹配模式

**适用场景**: 简单的关键词检测，无需精确解析邮件结构

**解析流程**:
```
邮件正文
    │
    ├─ 遍历 email_keywords 列表
    │       └── ['发布准备', '进度汇报']
    │
    ├─ 匹配规则: 正文中包含任意一个关键词即匹配成功
    │
    └─ 匹配结果:
            └── success: true/false
```

### 4.3 结构化模板解析模式

**适用场景**: 需要精确提取邮件中的特定字段，如节点名称、状态等

**解析流程**:

```
邮件正文:
"==========
当前节点名称: 发布准备
当前节点状态：已完成
同步日期: 2026-07-15
汇报人: Wang Jianheng
汇报人邮箱: wangjh@cmgos.com
=========="

        │
        ▼
按 block_separator ("==========") 分割为块
        │
        ▼
遍历每个块，匹配 node_name 字段
        │
        ▼
仅处理 node_name 与当前节点标题完全匹配的块
        │
        ▼
提取 fields 中的字段值:
        │
        ├─ node_name: "发布准备"
        ├─ node_status: "已完成"
        ├─ 同步日期: "2026-07-15"
        ├─ 汇报人: "Wang Jianheng"
        └─ 汇报人邮箱: "wangjh@cmgos.com"
        │
        ▼
根据 email_status_mapping 转换状态:
        │
        └─ "已完成" → "completed"
        │
        ▼
生成解析结果 (raw_data):
        │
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

### 4.4 模板结构定义

**email_template_pattern**:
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
    },
    {
      "field_name": "sync_date",
      "label_prefix": "同步日期:",
      "value_type": "date",
      "required": false
    },
    {
      "field_name": "reporter",
      "label_prefix": "汇报人:",
      "value_type": "string",
      "required": false
    },
    {
      "field_name": "reporter_email",
      "label_prefix": "汇报人邮箱:",
      "value_type": "email",
      "required": false
    }
  ]
}
```

**email_status_mapping**:
```json
{
  "待开始": "pending",
  "进行中": "active",
  "已完成": "completed",
  "阻塞": "blocked"
}
```

---

## 5. 任务实例创建流程

### 5.1 创建条件

| 条件 | 说明 |
|------|------|
| 邮件匹配成功 | 关键词或模板解析匹配 |
| 节点配置存在 | node_task_config 已配置 |
| 状态可推进 | 当前状态可转换到新状态（单向推进） |

### 5.2 创建流程

```
邮件解析成功
        │
        ▼
检查任务实例是否已存在
        │
        ├─ 已存在 → 更新状态
        │
        └─ 不存在 → 创建新任务实例
                │
                ▼
设置字段值:
        │
        ├─ project_id: 项目ID
        ├─ template_id: 模板ID
        ├─ node_id: 节点ID
        ├─ node_task_config_id: 配置ID
        ├─ iteration_instance_id: 迭代实例ID
        ├─ email_id: 邮件ID
        ├─ status: 解析后的状态
        ├─ raw_data: 解析结果(JSON)
        └─ actual_start_date/actual_end_date: 时间戳
                │
                ▼
更新节点状态
        │
        └─ process_node.status = new_status
```

### 5.3 状态流转规则

节点状态单向推进，不允许回退：

```
pending → active → completed
     ↘         ↘
     blocked   blocked
```

| 当前状态 | 可转换到 |
|---------|---------|
| pending | active, blocked |
| active | completed, blocked |
| completed | 无（不可回退） |
| blocked | active（解除阻塞） |

---

## 6. 节点进度计算流程

### 6.1 进度数据查询

```python
# node_task_service.py - get_node_progress()

def get_node_progress(iteration_instance_id, template_id):
    """
    获取节点进度数据
    """
    # 1. 查询任务实例
    tasks = session.query(TaskInstance).filter(
        TaskInstance.iteration_instance_id == iteration_instance_id,
        TaskInstance.template_id == template_id,
        TaskInstance.is_deleted == False
    ).all()
    
    # 2. 关联配置信息 (批量查询)
    config_ids = {t.node_task_config_id for t in tasks}
    config_map = {c.id: c for c in session.query(NodeTaskConfig).filter(
        NodeTaskConfig.id.in_(config_ids)
    ).all()}
    
    # 3. 关联角色信息
    role_ids = {t.role_id for t in tasks}
    role_map = {r.role_id: r for r in session.query(SwimlaneRole).filter(
        SwimlaneRole.template_id == template_id,
        SwimlaneRole.role_id.in_(role_ids)
    ).all()}
    
    # 4. 关联阶段信息
    stage_ids = {t.stage_id for t in tasks}
    stage_map = {s.stage_id: s for s in session.query(SwimlaneStage).filter(
        SwimlaneStage.template_id == template_id,
        SwimlaneStage.stage_id.in_(stage_ids)
    ).all()}
    
    # 5. 按节点分组统计
    node_progress = {}
    for task in tasks:
        node_id = task.node_id
        if node_id not in node_progress:
            node_progress[node_id] = {
                'total': 0,
                'completed': 0,
                'active': 0,
                'pending': 0,
                'status': 'pending',
                'actual_end_time': None
            }
        
        node_progress[node_id]['total'] += 1
        
        # 统计各状态数量
        if task.status == 'completed':
            node_progress[node_id]['completed'] += 1
        elif task.status == 'active':
            node_progress[node_id]['active'] += 1
        elif task.status == 'pending':
            node_progress[node_id]['pending'] += 1
        
        # 计算节点完成时间
        if task.status == 'completed':
            node_progress[node_id]['actual_end_time'] = calculate_node_end_time(task)
    
    # 6. 确定节点最终状态
    for node_id, progress in node_progress.items():
        if progress['completed'] > 0:
            progress['status'] = 'completed'
        elif progress['active'] > 0:
            progress['status'] = 'active'
        else:
            progress['status'] = 'pending'
    
    return node_progress
```

### 6.2 节点完成时间计算

**核心逻辑**: 从任务实例的 `raw_data` 中提取邮件接收时间，优先于系统处理时间

```python
def calculate_node_end_time(task):
    """
    计算节点完成时间
    """
    node_end_time = None
    
    # 从 raw_data 中提取 received_time
    if task.raw_data:
        raw_data = task.raw_data
        
        # 兼容字符串格式的 JSON
        if isinstance(raw_data, str):
            try:
                raw_data = json.loads(raw_data)
            except (ValueError, TypeError):
                raw_data = None
        
        if isinstance(raw_data, dict):
            received_time_str = raw_data.get("received_time")
            if received_time_str:
                try:
                    node_end_time = datetime.fromisoformat(received_time_str)
                except (ValueError, TypeError):
                    pass
    
    # 如果邮件接收时间不存在，使用系统处理时间
    if node_end_time is None and task.actual_end_date:
        node_end_time = task.actual_end_date
    
    return node_end_time
```

**计算规则**:
1. 优先从 `raw_data.received_time` 获取邮件接收时间
2. `raw_data` 可能是字符串或字典格式，需兼容处理
3. 如果邮件接收时间不存在，回退到 `actual_end_date`（系统处理时间）
4. 取所有已完成任务中**最早**的时间作为节点完成时间

---

## 7. 邮件统计数据流

### 7.1 统计指标

| 指标 | 说明 | 计算方式 |
|------|------|---------|
| total | 邮件总数 | 迭代实例关联的所有邮件数 |
| new_count | 周期内新增邮件数 | `received_time` 在迭代周期内的邮件数 |

### 7.2 统计查询流程

```
API请求: /iteration-instances/{instance_id}/emails
        │
        ▼
获取迭代实例信息
        │
        ├─ start_date: 迭代开始日期
        ├─ end_date: 迭代结束日期
        └─ schedule_type: 迭代类型
                │
                ▼
计算统计数据:
        │
        ├─ total:
        │       SELECT COUNT(*) FROM email_raw_message
        │       WHERE iteration_instance_id = ?
        │         AND is_deleted = 0
        │
        └─ new_count:
                SELECT COUNT(*) FROM email_raw_message
                WHERE iteration_instance_id = ?
                  AND is_deleted = 0
                  AND received_time >= start_date
                  AND received_time <= end_date
                │
                ▼
返回分页响应:
        │
        {
            "success": true,
            "data": [...],
            "total": 100,
            "new_count": 10,
            "page": 1,
            "page_size": 20
        }
```

### 7.3 日期类型处理

`start_date` 和 `end_date` 可能是 `datetime.date` 或 `str` 类型，需兼容处理：

```python
def parse_date_range(start_date, end_date):
    """
    解析日期范围，兼容 date 和 str 类型
    """
    from datetime import datetime, time
    
    if isinstance(start_date, str):
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    else:
        start_dt = datetime.combine(start_date, time.min)
    
    if isinstance(end_date, str):
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    else:
        end_dt = datetime.combine(end_date, time.max)
    
    return start_dt, end_dt
```

---

## 8. 前端数据流

### 8.1 项目进度页面数据流向

```
ProjectProgress.vue
        │
        ├─ 初始化:
        │       ├─ 获取项目迭代实例列表
        │       ├─ 选择最新迭代实例
        │       └─ 设置默认语言 (zh-CN)
        │
        ├─ 迭代切换:
        │       ├─ 更新 currentInstance
        │       ├─ 重新获取邮件统计
        │       └─ 刷新节点进度
        │
        ├─ 语言切换:
        │       ├─ 更新 currentLocale
        │       ├─ 重新解析多语言名称
        │       └─ 更新表格和泳道图显示
        │
        ├─ 任务筛选:
        │       ├─ 更新 taskFilterMode
        │       └─ 过滤任务列表
        │
        └─ 操作按钮:
                ├─ "刷新进度" → 重新获取节点进度
                └─ "自动匹配邮件" → 触发邮件匹配任务
```

### 8.2 任务筛选逻辑

```python
# 前端筛选模式
taskFilterMode = ref('all')  # all | current | historical

def getFilteredTasks(tasks):
    """
    根据筛选模式过滤任务
    """
    if taskFilterMode.value == 'current':
        # 只显示当前有效配置产生的任务
        return tasks.filter(t => t.config_is_active)
    elif taskFilterMode.value == 'historical':
        # 只显示历史配置产生的任务
        return tasks.filter(t => !t.config_is_active)
    else:
        # 显示所有任务
        return tasks
```

### 8.3 多语言解析

```python
def getLocalizedText(text, locale):
    """
    解析多语言文本，兼容多种格式
    """
    if not text:
        return ""
    
    try:
        data = isinstance(text, str) ? json.loads(text) : text
        
        # 兼容多种键格式
        key_order = [
            locale,
            locale.replace('-', '_'),
            locale.split('-')[0],
            'zh-CN',
            'en-US'
        ]
        
        for key in key_order:
            if key in data:
                return data[key]
        
        return list(data.values())[0] if data else ""
    
    except:
        return str(text)
```

---

## 9. 泳道图渲染流程

### 9.1 布局计算

```
SwimlaneProgressDiagram.vue
        │
        ├─ 接收模板结构数据
        │       ├─ roles
        │       ├─ stages
        │       ├─ branches
        │       ├─ nodes
        │       └─ edges
        │
        ├─ 计算布局:
        │       ├─ 角色列宽 = roleHeaderWidth
        │       ├─ 泳道宽度 = laneWidth × roles.length
        │       ├─ 阶段高度 = stageHeaderHeight + branches高度
        │       └─ 节点位置 = 根据角色和阶段计算
        │
        ├─ 应用进度数据:
        │       └─ 根据节点状态更新样式
        │
        ├─ 渲染SVG:
        │       ├─ viewBox = "0 0 width height"
        │       └─ preserveAspectRatio = "xMidYMid meet"
        │
        └─ 显示完成时间:
                └─ 已完成节点显示 actual_end_time
```

### 9.2 SVG自适应

```html
<div class="svg-container" :style="{ width: `${zoomLevel * 100}%` }">
    <svg
        class="swimlane-svg"
        :viewBox="`0 0 ${layout.width} ${layout.height}`"
        preserveAspectRatio="xMidYMid meet"
    >
        <!-- 节点完成时间显示 -->
        <text v-if="node.status === 'completed' && getNodeEndTime(node)" 
              :x="node.x + node.width/2" 
              :y="node.y + 20" 
              class="node-end-time"
              text-anchor="middle">
            {{ getNodeEndTime(node) }}
        </text>
    </svg>
</div>
```

### 9.3 节点完成时间显示

```javascript
const getNodeEndTime = (node) => {
    const progress = nodeProgress.value.find(p => p.node_id === node.id)
    if (progress?.actual_end_time) {
        const date = new Date(progress.actual_end_time)
        return date.toLocaleString('zh-CN', { 
            year: 'numeric', 
            month: '2-digit', 
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit'
        })
    }
    return null
}
```

---

## 10. 数据关联查询优化

### 10.1 批量查询策略

为减少数据库交互次数，使用批量查询模式：

```python
# 批量查询配置信息
config_ids = {t.node_task_config_id for t in tasks}
config_map = {c.id: c for c in session.query(NodeTaskConfig).filter(
    NodeTaskConfig.id.in_(config_ids)
).all()}

# 批量查询角色信息
role_ids = {t.role_id for t in tasks}
role_map = {r.role_id: r for r in session.query(SwimlaneRole).filter(
    SwimlaneRole.template_id == template_id,
    SwimlaneRole.role_id.in_(role_ids)
).all()}

# 批量查询阶段信息
stage_ids = {t.stage_id for t in tasks}
stage_map = {s.stage_id: s for s in session.query(SwimlaneStage).filter(
    SwimlaneStage.template_id == template_id,
    SwimlaneStage.stage_id.in_(stage_ids)
).all()}
```

### 10.2 查询优化效果

| 优化前 | 优化后 |
|--------|--------|
| N+1 查询问题 | 4次查询（任务+配置+角色+阶段） |
| 每任务1次关联查询 | 批量查询后内存关联 |
| 性能随任务数线性下降 | 性能稳定 |

---

## 11. 错误处理与重试机制

### 11.1 邮件解析错误

| 错误类型 | 处理方式 |
|---------|---------|
| 模板格式错误 | 记录错误日志，跳过该邮件 |
| 字段缺失 | 根据 required 字段判定，可选字段缺失不影响解析 |
| JSON解析失败 | `raw_data` 保持字符串格式，后续处理时再尝试解析 |

### 11.2 数据库操作错误

| 错误类型 | 处理方式 |
|---------|---------|
| 连接超时 | 重试机制（最多3次） |
| 事务冲突 | 回滚并重试 |
| 数据验证失败 | 返回错误信息，前端提示用户 |

### 11.3 状态转换错误

```python
def validate_status_transition(current_status, new_status):
    """
    验证状态转换是否合法
    """
    allowed_transitions = {
        'pending': ['active', 'blocked'],
        'active': ['completed', 'blocked'],
        'completed': [],
        'blocked': ['active']
    }
    
    return new_status in allowed_transitions.get(current_status, [])
```

---

## 12. 总结

泳道图数据流涵盖以下核心环节：

1. **邮件采集**: Outlook邮箱同步（EWS/IMAP），按 `received_time` 归属迭代
2. **邮件解析**: 关键词匹配 + 结构化模板解析两种模式
3. **任务实例**: 根据解析结果创建/更新任务实例，记录 `raw_data`
4. **状态流转**: 单向状态推进（pending→active→completed），不可回退
5. **进度计算**: 批量查询任务实例，关联配置/角色/阶段信息，计算完成时间
6. **统计数据**: 计算邮件总数和周期内新增邮件数（`new_count`）
7. **前端展示**: 泳道图SVG渲染，支持多语言切换和任务筛选

**关键设计要点**:
- ✅ `raw_data` 存储邮件完整解析结果，包含 `received_time`
- ✅ 节点完成时间优先取邮件接收时间，而非系统处理时间
- ✅ 批量查询优化，减少数据库交互次数
- ✅ 多语言支持，兼容多种语言键格式
- ✅ 任务筛选区分当前配置和历史配置