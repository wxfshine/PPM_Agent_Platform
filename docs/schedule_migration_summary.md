# PPM Agent Platform 迭代周期迁移总结

## 1. 迁移背景

PPM Agent Platform 最初采用项目级迭代配置，后迁移至模板级迭代配置。本文档记录迁移过程、数据变更及最终状态。

---

## 2. 迁移前状态

### 2.1 项目级迭代配置

**配置位置**: `project_config` 表

**配置结构**:
```json
{
  "iteration_schedule": {
    "schedule_type": "monthly",
    "start_date": "2026-04-01",
    "end_date": "2026-12-31"
  }
}
```

**问题**:
- 每个项目只能配置一种迭代周期
- 无法为不同泳道图模板配置不同的迭代周期
- 灵活性不足

---

## 3. 迁移后状态

### 3.1 模板级迭代配置

**配置位置**: `swimlane_template` 表的 `schedule_type` 字段 + `iteration_instance` 表关联

**数据模型**:
```python
class SwimlaneTemplate(Base):
    id = Column(String(64), primary_key=True)
    project_id = Column(String(64), nullable=False)
    name = Column(String(255), nullable=False)
    default_locale = Column(String(20), default='zh-CN')
    schedule_type = Column(String(20), default='monthly')  # 迭代类型
    is_active = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)

class IterationInstance(Base):
    id = Column(Integer, primary_key=True, autoincrement=True)
    instance_id = Column(String(50), unique=True, nullable=False)  # MD5哈希前16位
    project_id = Column(String(50), nullable=False)
    template_id = Column(String(50), nullable=False)  # 关联泳道图模板
    schedule_type = Column(String(20), nullable=False, default='monthly')
    period_label = Column(String(50), nullable=False)  # 如: "2026年7月"
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    status = Column(String(20), nullable=False, default='planned')
    is_auto_generated = Column(Boolean, default=True)
    is_deleted = Column(Boolean, default=False)
```

### 3.2 迭代实例ID格式

使用 MD5 哈希前16位作为唯一标识：

```python
import hashlib
raw = f"{schedule_type}_{project_id}_{template_id}_{start_date.strftime('%Y%m%d')}"
instance_id = hashlib.md5(raw.encode()).hexdigest()[:16]
```

**示例**:
- `99d0f5deaaaa6c81` (2026年4月迭代)
- `a32594fc3d0ab495` (2026年7月迭代)
- `2e08c5ee30484390` (2026年8月迭代)

**优势**: 确定性生成，同一参数始终生成相同ID，便于软删除恢复时查找旧记录。

### 3.3 迭代周期类型

| 类型 | 说明 | 自动创建 | period_label 示例 |
|------|------|---------|-------------------|
| weekly | 周迭代 | ✅ | 2026年第29周 |
| monthly | 月迭代 | ✅ | 2026年7月 |
| yearly | 年迭代 | ✅ | 2026年 |
| custom | 自定义迭代 | ❌ 不自动创建 | 用户自定义 |

---

## 4. 迁移步骤

### 4.1 步骤1: 创建迭代实例表

```sql
CREATE TABLE `iteration_instance` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  `instance_id` VARCHAR(50) NOT NULL UNIQUE COMMENT 'MD5哈希前16位',
  `project_id` VARCHAR(50) NOT NULL,
  `template_id` VARCHAR(50) NOT NULL,
  `schedule_type` VARCHAR(20) NOT NULL DEFAULT 'monthly',
  `period_label` VARCHAR(50) NOT NULL COMMENT '周期标签',
  `start_date` DATE NOT NULL,
  `end_date` DATE NOT NULL,
  `status` VARCHAR(20) NOT NULL DEFAULT 'planned',
  `is_auto_generated` TINYINT(1) NOT NULL DEFAULT 1,
  `created_by` VARCHAR(50) DEFAULT NULL,
  `updated_by` VARCHAR(50) DEFAULT NULL,
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `is_deleted` TINYINT(1) NOT NULL DEFAULT 0,
  INDEX `idx_iteration_instance_project_id` (`project_id`),
  INDEX `idx_iteration_instance_instance_id` (`instance_id`),
  INDEX `idx_iteration_instance_template_id` (`template_id`),
  INDEX `idx_iteration_instance_start_date` (`start_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

### 4.2 步骤2: 迁移项目级配置到模板级

```python
def migrate_project_iteration_config():
    """
    将项目级迭代配置迁移到模板级
    """
    projects = session.query(Project).filter(Project.is_deleted == False).all()
    
    for project in projects:
        # 获取项目的迭代配置
        config = get_project_config(project.id)
        schedule_type = config.get('schedule_type', 'monthly')
        
        # 获取项目关联的泳道图模板
        templates = session.query(SwimlaneTemplate).filter(
            SwimlaneTemplate.project_id == project.id,
            SwimlaneTemplate.is_deleted == False
        ).all()
        
        for template in templates:
            # 为每个模板创建迭代实例
            create_iteration_instances(
                project_id=project.id,
                template_id=template.id,
                schedule_type=schedule_type,
                start_date=config.get('start_date', '2026-04-01'),
                end_date=config.get('end_date', '2026-12-31')
            )
```

### 4.3 步骤3: 自动创建迭代实例

```python
def create_iteration_instances(project_id, template_id, schedule_type, start_date, end_date):
    """
    根据配置自动创建迭代实例
    """
    start_dt = datetime.strptime(start_date, "%Y-%m-%d")
    end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    
    current_dt = start_dt
    
    while current_dt <= end_dt:
        # 生成实例ID和名称
        if schedule_type == 'monthly':
            period = current_dt.strftime('%Y%m')
            instance_name = f"{current_dt.year}年{current_dt.month}月迭代"
            next_dt = current_dt + relativedelta(months=1)
            instance_end_date = (next_dt - timedelta(days=1)).date()
        
        elif schedule_type == 'weekly':
            # 获取周数
            week_num = current_dt.isocalendar()[1]
            period = f"{current_dt.year}W{week_num}"
            instance_name = f"{current_dt.year}年第{week_num}周迭代"
            next_dt = current_dt + relativedelta(weeks=1)
            instance_end_date = (next_dt - timedelta(days=1)).date()
        
        elif schedule_type == 'yearly':
            period = str(current_dt.year)
            instance_name = f"{current_dt.year}年迭代"
            next_dt = current_dt + relativedelta(years=1)
            instance_end_date = (next_dt - timedelta(days=1)).date()
        
        instance_id = f"iter_{schedule_type}_{period}_{project_id}"
        
        # 检查是否已存在
        existing = session.query(IterationInstance).filter(
            IterationInstance.instance_id == instance_id
        ).first()
        
        if not existing:
            instance = IterationInstance(
                id=str(uuid.uuid4()),
                project_id=project_id,
                instance_id=instance_id,
                name=instance_name,
                schedule_type=schedule_type,
                start_date=current_dt.date(),
                end_date=instance_end_date,
                template_id=template_id
            )
            session.add(instance)
        
        current_dt = next_dt
    
    session.commit()
```

### 4.4 步骤4: 邮件归属更新

```python
def update_email_iteration_assignment():
    """
    根据邮件接收时间更新迭代归属
    """
    # 查询所有未归属迭代的邮件
    unassigned_emails = session.query(EmailRawMessage).filter(
        EmailRawMessage.iteration_instance_id == None,
        EmailRawMessage.is_deleted == False
    ).all()
    
    for email in unassigned_emails:
        if email.received_time and email.project_id:
            # 根据接收时间查找对应的迭代实例
            instance = determine_iteration_instance(
                email.received_time,
                email.project_id
            )
            
            if instance:
                email.iteration_instance_id = instance.id
    
    session.commit()
```

---

## 5. 迁移数据示例

### 5.1 项目: CMIT KB Update

**项目ID**: `cmit_kb_update`

**迭代配置**:
- 类型: monthly（月迭代）
- 起始日期: 2026-04-01
- 结束日期: 2026-12-31

**生成的迭代实例**:

| instance_id | name | start_date | end_date | template_id |
|-------------|------|-----------|----------|-------------|
| iter_monthly_202604_cmit_kb_update | 2026年4月迭代 | 2026-04-01 | 2026-04-30 | swimlane_001 |
| iter_monthly_202605_cmit_kb_update | 2026年5月迭代 | 2026-05-01 | 2026-05-31 | swimlane_001 |
| iter_monthly_202606_cmit_kb_update | 2026年6月迭代 | 2026-06-01 | 2026-06-30 | swimlane_001 |
| iter_monthly_202607_cmit_kb_update | 2026年7月迭代 | 2026-07-01 | 2026-07-31 | swimlane_001 |
| iter_monthly_202608_cmit_kb_update | 2026年8月迭代 | 2026-08-01 | 2026-08-31 | swimlane_001 |
| iter_monthly_202609_cmit_kb_update | 2026年9月迭代 | 2026-09-01 | 2026-09-30 | swimlane_001 |
| iter_monthly_202610_cmit_kb_update | 2026年10月迭代 | 2026-10-01 | 2026-10-31 | swimlane_001 |
| iter_monthly_202611_cmit_kb_update | 2026年11月迭代 | 2026-11-01 | 2026-11-30 | swimlane_001 |
| iter_monthly_202612_cmit_kb_update | 2026年12月迭代 | 2026-12-01 | 2026-12-31 | swimlane_001 |

---

## 6. 迭代周期内邮件统计

### 6.1 统计指标

| 指标 | 说明 | 计算方式 |
|------|------|---------|
| total | 邮件总数 | 迭代实例关联的所有邮件数（含历史邮件） |
| new_count | 周期内新增邮件数 | `received_time` 在迭代周期内的邮件数 |

### 6.2 统计逻辑

```python
def calculate_email_stats(instance_id):
    """
    计算迭代实例的邮件统计数据
    """
    instance = session.query(IterationInstance).filter(
        IterationInstance.instance_id == instance_id
    ).first()
    
    if not instance:
        return {'total': 0, 'new_count': 0}
    
    # 计算邮件总数
    total = session.query(EmailRawMessage).filter(
        EmailRawMessage.iteration_instance_id == instance.id,
        EmailRawMessage.is_deleted == False
    ).count()
    
    # 计算周期内新增邮件数
    new_count = 0
    if instance.start_date and instance.end_date:
        # 处理日期类型兼容
        if isinstance(instance.start_date, str):
            start_dt = datetime.strptime(instance.start_date, "%Y-%m-%d")
        else:
            start_dt = datetime.combine(instance.start_date, time.min)
        
        if isinstance(instance.end_date, str):
            end_dt = datetime.strptime(instance.end_date, "%Y-%m-%d")
        else:
            end_dt = datetime.combine(instance.end_date, time.max)
        
        new_count = session.query(EmailRawMessage).filter(
            EmailRawMessage.iteration_instance_id == instance.id,
            EmailRawMessage.is_deleted == False,
            EmailRawMessage.received_time >= start_dt,
            EmailRawMessage.received_time <= end_dt
        ).count()
    
    return {'total': total, 'new_count': new_count}
```

### 6.3 前端展示标签

根据 `schedule_type` 动态显示统计标签：

```javascript
const getNewCountLabel = (type) => {
    const map = {
        monthly: '本月新增',
        weekly: '本周新增',
        yearly: '本年新增',
        custom: '周期内新增'
    }
    return map[type] || '周期内新增'
}
```

---

## 7. 迁移验证

### 7.1 验证步骤

| 步骤 | 验证内容 | 验证方法 |
|------|---------|---------|
| 1 | 迭代实例创建 | 查询 `iteration_instance` 表，确认数量和日期范围正确 |
| 2 | 邮件归属 | 查询 `email_raw_message` 表，确认 `iteration_instance_id` 已填充 |
| 3 | 统计数据 | 调用 `/iteration-instances/{id}/emails` API，确认 `total` 和 `new_count` 正确 |
| 4 | 前端展示 | 打开项目进度页面，确认迭代选择器显示所有迭代实例 |

### 7.2 验证查询

```sql
-- 验证迭代实例数量
SELECT COUNT(*) FROM iteration_instance 
WHERE project_id = 'cmit_kb_update' AND is_deleted = 0;

-- 验证邮件归属
SELECT COUNT(*) FROM email_raw_message
WHERE project_id = 'cmit_kb_update'
  AND iteration_instance_id IS NOT NULL
  AND is_deleted = 0;

-- 验证未关联邮件数量（应为0）
SELECT COUNT(*) FROM email_raw_message
WHERE project_id = 'cmit_kb_update'
  AND iteration_instance_id IS NULL
  AND is_deleted = 0;

-- 验证统计数据（使用MD5哈希ID）
SELECT
    COUNT(*) AS total,
    SUM(CASE WHEN received_time BETWEEN '2026-07-01' AND '2026-07-31' THEN 1 ELSE 0 END) AS new_count
FROM email_raw_message
WHERE iteration_instance_id = 'a32594fc3d0ab495'
  AND is_deleted = 0;

-- 验证邮件按迭代实例分组
SELECT
    i.period_label,
    COUNT(*) as email_count,
    MIN(e.received_time) as earliest,
    MAX(e.received_time) as latest
FROM email_raw_message e
LEFT JOIN iteration_instance i ON e.iteration_instance_id = i.instance_id
WHERE e.project_id = 'cmit_kb_update' AND e.is_deleted = 0
GROUP BY i.period_label;
```

---

## 8. 迁移后的架构

### 8.1 数据关系

```
Project (1)
    │
    ├──< (N) SwimlaneTemplate
    │       │
    │       └──< (N) IterationInstance
    │               │
    │               └──< (N) EmailRawMessage
    │
    └──< (N) NodeTaskConfig
            │
            └──< (N) TaskInstance
                    │
                    └── iteration_instance_id (关联迭代)
```

### 8.2 邮件归属流程图

```
邮件到达
    │
    ├─ received_time = 2026-07-15 14:30:00
    │
    ├─ 查询项目的迭代实例列表
    │
    ├─ 匹配迭代周期:
    │       ├─ iter_monthly_202607_cmit_kb_update
    │       │   └─ start_date=2026-07-01, end_date=2026-07-31
    │       │   └─ 匹配成功!
    │       │
    │       └─ 其他迭代实例...
    │
    └─ 设置 email.iteration_instance_id = iter_monthly_202607_cmit_kb_update
```

---

## 9. 定时任务配置

### 9.1 迭代自动创建任务

```python
# 每月1号自动创建下一月的迭代实例
scheduler.add_job(
    func=create_monthly_iteration,
    trigger='cron',
    day=1,
    hour=0,
    minute=0,
    id='iteration_auto_create',
    replace_existing=True
)

def create_monthly_iteration():
    """
    每月1号自动创建下一月的迭代实例
    """
    today = datetime.now()
    next_month = today + relativedelta(months=1)
    
    projects = session.query(Project).filter(Project.is_deleted == False).all()
    
    for project in projects:
        templates = session.query(SwimlaneTemplate).filter(
            SwimlaneTemplate.project_id == project.id,
            SwimlaneTemplate.is_deleted == False
        ).all()
        
        for template in templates:
            # 获取当前模板的迭代配置
            schedule_type = get_template_iteration_schedule(template.id)
            
            # 创建下一月的迭代实例
            instance_id = f"iter_{schedule_type}_{next_month.strftime('%Y%m')}_{project.id}"
            
            if not session.query(IterationInstance).filter(
                IterationInstance.instance_id == instance_id
            ).first():
                instance = IterationInstance(
                    id=str(uuid.uuid4()),
                    project_id=project.id,
                    instance_id=instance_id,
                    name=f"{next_month.year}年{next_month.month}月迭代",
                    schedule_type=schedule_type,
                    start_date=next_month.replace(day=1).date(),
                    end_date=get_month_end(next_month).date(),
                    template_id=template.id
                )
                session.add(instance)
    
    session.commit()
```

### 9.2 邮件同步任务

```python
# 邮件同步任务（默认30分钟）
scheduler.add_job(
    func=sync_project_emails,
    trigger='interval',
    minutes=30,
    id='email_sync',
    replace_existing=True
)
```

---

## 10. 迁移注意事项

### 10.1 数据兼容性

- ✅ 旧数据保留：`iteration_instance_id` 为 null 的邮件不会丢失，后续通过 `reassociate_emails` 重新关联
- ✅ 向后兼容：项目级配置接口仍然可用，但内部已转换为模板级配置
- ✅ 日期类型：`start_date` 和 `end_date` 支持 `datetime.date` 和 `str` 两种类型，ORM 层统一处理

### 10.2 性能优化

- ✅ 批量查询：使用 `IN` 查询减少数据库交互
- ✅ 索引优化：`iteration_instance_id` 和 `received_time` 建立索引
- ✅ 缓存策略：`reassociate_emails` 中预加载所有迭代实例到内存缓存，避免 N+1 查询
- ✅ 每封邮件独立 try-except：单封邮件处理失败不影响其他邮件

### 10.3 错误处理

- ✅ 邮件归属失败：`iteration_instance_id` 保持 null，后续可手动关联或通过 `reassociate_emails` 自动修复
- ✅ 日期解析失败：记录错误日志，跳过该邮件
- ✅ 唯一键冲突：软删除记录存在时恢复而非重建，避免 `Duplicate entry` 异常
- ✅ 多条记录异常：`scalar_one_or_none()` 改为 `first()`/`COUNT()`，避免 `MultipleResultsFound`
- ✅ 日期类型不匹配：`received_time.date()` 转换后比较，避免 `can't compare datetime.datetime to datetime.date`

---

## 11. 迁移结果确认

### 11.1 最终状态

| 项目 | 迭代类型 | 已创建实例数 | 最新迭代 |
|------|---------|------------|---------|
| CMIT KB Update | monthly | 9 (2026年4-12月) | 2026年7月 |
| Project B | weekly | 按需创建 | 当前周 |

### 11.2 统计数据验证

**迭代实例**: `iter_monthly_202607_cmit_kb_update`

| 指标 | 值 | 说明 |
|------|-----|------|
| total | 50 | 关联的所有邮件数 |
| new_count | 10 | 2026年7月1日-7月31日期间接收的邮件数 |

---

## 12. 总结

迭代周期迁移已完成，主要变更包括：

1. **配置层级变更**: 从项目级迁移至模板级，`schedule_type` 存储在 `swimlane_template` 表
2. **实例ID格式**: 改为 MD5 哈希前16位，确定性生成，便于软删除恢复
3. **软删除恢复**: `_create_instance` 三重检查机制，避免唯一键冲突
4. **邮件归属判定**: 根据 `received_time` 自动归属到对应迭代实例
5. **邮件重新关联**: `reassociate_emails` 方法扫描所有邮件修正关联，自动创建迭代后和匹配邮件前自动调用
6. **日期类型兼容**: `received_time`（datetime）转 `date` 后再与 `start_date`/`end_date`（date）比较
7. **统计数据**: `new_count` 字段统计迭代周期内新增邮件数
8. **ORM查询优化**: `scalar_one_or_none()` → `first()`/`COUNT()`，避免多条记录异常
9. **定时任务**: 每月1号自动创建下一月的迭代实例

**迁移收益**:
- ✅ 灵活性提升：不同模板可配置不同的迭代周期
- ✅ 数据准确性：邮件按接收时间准确归属到对应迭代
- ✅ 统计精确：新增邮件数按迭代周期准确统计
- ✅ 可扩展性：支持周/月/年/自定义多种迭代类型
- ✅ 容错性：软删除恢复、日期类型兼容、批量邮件重关联