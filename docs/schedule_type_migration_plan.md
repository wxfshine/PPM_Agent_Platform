# Schedule Type 迁移方案

## 业务需求
将 `schedule_type` 从项目级别迁移到泳道图模板级别，实现每个泳道图模板独立配置迭代周期类型。

## 1. 数据库表结构修改

### 1.1 swimlane_template 表新增字段
```sql
ALTER TABLE swimlane_template 
ADD COLUMN schedule_type VARCHAR(20) NULL COMMENT '迭代周期类型(weekly/monthly/yearly/custom)';

-- 更新现有数据的默认值
UPDATE swimlane_template SET schedule_type = 'monthly' WHERE schedule_type IS NULL;
```

### 1.2 iteration_schedule_config 表重构

**方案A：保留配置表，改为关联 template_id（推荐）**
```sql
-- 添加 template_id 字段
ALTER TABLE iteration_schedule_config 
ADD COLUMN template_id VARCHAR(50) NULL COMMENT '泳道图模板ID';

-- 创建外键约束
ALTER TABLE iteration_schedule_config 
ADD CONSTRAINT fk_iter_schedule_template 
FOREIGN KEY (template_id) REFERENCES swimlane_template(template_id);

-- 创建索引
CREATE INDEX idx_iter_schedule_template_id ON iteration_schedule_config(template_id);

-- 迁移数据：将 project_id 映射到对应的 template_id
-- （需要根据实际情况编写迁移脚本）

-- 删除旧的 project_id 约束和数据
-- ALTER TABLE iteration_schedule_config DROP FOREIGN KEY fk_iter_schedule_project;
-- ALTER TABLE iteration_schedule_config DROP COLUMN project_id;
```

**方案B：完全合并到 swimlane_template 表**
如果 `iteration_schedule_config` 只有 `schedule_type` 和基本配置，可以直接合并到 `swimlane_template` 表。

## 2. ORM 模型修改

### 2.1 SwimlaneTemplateModel 新增字段
```python
# app/persistence/models/swimlane_model.py

class SwimlaneTemplateModel(BaseModel):
    # ... 现有字段 ...
    
    # 新增：迭代周期类型
    schedule_type: Mapped[Optional[str]] = mapped_column(
        String(20),
        nullable=True,
        default="monthly",
        comment="迭代周期类型(weekly/monthly/yearly/custom)"
    )
    
    # 新增：迭代开始日期
    schedule_start_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime,
        nullable=True,
        comment="迭代开始日期"
    )
    
    # 新增：迭代周期数
    iteration_count: Mapped[int] = mapped_column(
        Integer,
        default=12,
        comment="迭代周期数"
    )
    
    # 新增：自定义间隔天数
    custom_interval_days: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="自定义间隔天数"
    )
    
    # 关系修改：一对一到迭代配置（可选，如果保留单独配置表）
    schedule_config: Mapped[Optional["IterationScheduleConfigModel"]] = relationship(
        "IterationScheduleConfigModel",
        back_populates="template",
        uselist=False,
        cascade="all, delete-orphan"
    )
```

### 2.2 IterationScheduleConfigModel 修改
```python
# app/persistence/models/core_model.py

class IterationScheduleConfigModel(BaseModel):
    __tablename__ = "iteration_schedule_config"
    
    config_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="配置ID")
    
    # 修改：从 project_id 改为 template_id
    template_id: Mapped[str] = mapped_column(
        String(50),
        ForeignKey("swimlane_template.template_id"),
        nullable=False,
        index=True,
        comment="泳道图模板ID"
    )
    
    # 如果 schedule_type 移到 swimlane_template，这里可以删除或保留作为冗余
    schedule_type: Mapped[ScheduleType] = mapped_column(
        SQLEnum(ScheduleType),
        nullable=False,
        comment="迭代类型"
    )
    start_date: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="迭代开始日期")
    iteration_count: Mapped[int] = mapped_column(Integer, default=12, comment="迭代周期数")
    custom_interval_days: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, comment="自定义间隔天数")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, comment="是否启用")
    
    # 关系修改
    template: Mapped["SwimlaneTemplateModel"] = relationship(
        "SwimlaneTemplateModel",
        back_populates="schedule_config"
    )
```

## 3. API 接口修改

### 3.1 泳道图模板 API
```python
# app/presentation/api/v1/swimlane.py

# 新增/修改：创建/更新模板时包含 schedule_type
@router.post("/templates")
async def create_template(template_data: SwimlaneTemplateCreate):
    """
    创建泳道图模板（包含迭代周期配置）
    """
    template_dict = {
        "template_id": template_data.template_id,
        "template_name": template_data.template_name,
        "version": template_data.version,
        "schedule_type": template_data.schedule_type,  # 新增
        "schedule_start_date": template_data.schedule_start_date,  # 新增
        "iteration_count": template_data.iteration_count,  # 新增
        "custom_interval_days": template_data.custom_interval_days,  # 新增
        # ... 其他字段
    }
    return await swimlane_service.create_template_with_schedule(template_dict)

# 新增：获取模板的迭代配置
@router.get("/templates/{template_id}/schedule")
async def get_template_schedule(template_id: str):
    """获取泳道图模板的迭代周期配置"""
    template = await swimlane_service.get_template_with_schedule(template_id)
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在")
    return {
        "success": True,
        "data": {
            "template_id": template.template_id,
            "template_name": template.template_name,
            "schedule_type": template.schedule_type,
            "schedule_start_date": template.schedule_start_date,
            "iteration_count": template.iteration_count,
            "custom_interval_days": template.custom_interval_days
        }
    }

# 新增：更新模板的迭代配置
@router.put("/templates/{template_id}/schedule")
async def update_template_schedule(template_id: str, schedule_data: ScheduleConfigUpdate):
    """更新泳道图模板的迭代周期配置"""
    updated = await swimlane_service.update_template_schedule(template_id, schedule_data)
    return {"success": True, "data": updated}
```

### 3.2 项目配置 API 调整
```python
# app/presentation/api/v1/project_config.py

# 修改：获取项目配置时返回当前激活模板的 schedule_type
@router.get("/projects/{project_id}/config")
async def get_project_config(project_id: str):
    project = await project_service.get_by_id(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    
    # 获取项目关联的泳道图模板
    active_template = await swimlane_service.get_active_template_for_project(project_id)
    
    return {
        "success": True,
        "data": {
            "project_id": project_id,
            "project_name": project.project_name,
            "active_template_id": active_template.template_id if active_template else None,
            "schedule_type": active_template.schedule_type if active_template else None,
            "schedule_start_date": active_template.schedule_start_date if active_template else None,
            # ... 其他配置
        }
    }
```

## 4. 前端界面修改

### 4.1 泳道图模板配置页面
```vue
<!-- frontend/src/views/SwimlaneTemplateConfig.vue -->

<template>
  <div class="template-config">
    <el-form :model="templateForm" label-width="120px">
      <!-- 基本信息 -->
      <el-form-item label="模板名称">
        <el-input v-model="templateForm.template_name" />
      </el-form-item>
      
      <!-- 新增：迭代周期配置 -->
      <el-divider>迭代周期配置</el-divider>
      
      <el-form-item label="迭代类型">
        <el-select v-model="templateForm.schedule_type" placeholder="选择迭代类型">
          <el-option label="自然周" value="weekly" />
          <el-option label="自然月" value="monthly" />
          <el-option label="自然年" value="yearly" />
          <el-option label="自定义" value="custom" />
        </el-select>
      </el-form-item>
      
      <el-form-item label="开始日期">
        <el-date-picker 
          v-model="templateForm.schedule_start_date" 
          type="date" 
          placeholder="选择开始日期" 
        />
      </el-form-item>
      
      <el-form-item label="迭代周期数">
        <el-input-number v-model="templateForm.iteration_count" :min="1" :max="100" />
      </el-form-item>
      
      <el-form-item label="自定义间隔" v-if="templateForm.schedule_type === 'custom'">
        <el-input-number v-model="templateForm.custom_interval_days" :min="1" />
        <span class="unit">天</span>
      </el-form-item>
    </el-form>
  </div>
</template>
```

### 4.2 项目配置页面调整
```vue
<!-- frontend/src/views/ProjectConfig.vue -->

<template>
  <div class="project-config">
    <!-- 泳道图模板选择 -->
    <el-form-item label="泳道图模板">
      <el-select 
        v-model="projectConfig.template_id" 
        @change="onTemplateChange"
        placeholder="选择泳道图模板"
      >
        <el-option 
          v-for="template in availableTemplates" 
          :key="template.template_id"
          :label="template.template_name" 
          :value="template.template_id" 
        />
      </el-select>
    </el-form-item>
    
    <!-- 显示当前模板的迭代配置（只读） -->
    <el-card v-if="selectedTemplate" class="schedule-info">
      <template #header>
        <span>当前模板迭代配置</span>
        <el-button 
          type="primary" 
          size="small" 
          @click="goToTemplateConfig"
        >
          修改配置
        </el-button>
      </template>
      <p>迭代类型: {{ scheduleTypeLabel[selectedTemplate.schedule_type] }}</p>
      <p>开始日期: {{ selectedTemplate.schedule_start_date }}</p>
      <p>周期数: {{ selectedTemplate.iteration_count }}</p>
    </el-card>
  </div>
</template>

<script setup>
const onTemplateChange = async (templateId) => {
  // 切换模板时，迭代配置自动跟随
  selectedTemplate.value = await fetchTemplateSchedule(templateId)
}
</script>
```

## 5. 核心业务层修改

### 5.1 SwimlaneService 新增方法
```python
# app/core_business/services/swimlane_service.py

class SwimlaneService:
    
    async def create_template_with_schedule(self, template_data: dict) -> SwimlaneTemplateModel:
        """创建泳道图模板（包含迭代配置）"""
        async with async_session_maker() as session:
            # 创建模板
            template = SwimlaneTemplateModel(
                template_id=template_data["template_id"],
                template_name=template_data["template_name"],
                version=template_data["version"],
                # 新增字段
                schedule_type=template_data.get("schedule_type", "monthly"),
                schedule_start_date=template_data.get("schedule_start_date"),
                iteration_count=template_data.get("iteration_count", 12),
                custom_interval_days=template_data.get("custom_interval_days"),
            )
            session.add(template)
            await session.commit()
            return template
    
    async def update_template_schedule(
        self, 
        template_id: str, 
        schedule_data: ScheduleConfigUpdate
    ) -> SwimlaneTemplateModel:
        """更新泳道图模板的迭代配置"""
        async with async_session_maker() as session:
            template = await template_repo.get_by_template_id(session, template_id)
            if not template:
                raise ValueError(f"Template {template_id} not found")
            
            # 更新配置字段
            template.schedule_type = schedule_data.schedule_type
            template.schedule_start_date = schedule_data.schedule_start_date
            template.iteration_count = schedule_data.iteration_count
            template.custom_interval_days = schedule_data.custom_interval_days
            
            await session.commit()
            return template
    
    async def get_active_template_for_project(self, project_id: str) -> Optional[SwimlaneTemplateModel]:
        """获取项目当前激活的泳道图模板"""
        async with async_session_maker() as session:
            # 通过 project_swimlane 关联表查询
            result = await session.execute(
                select(SwimlaneTemplateModel)
                .join(ProjectSwimlaneModel, SwimlaneTemplateModel.template_id == ProjectSwimlaneModel.template_id)
                .where(
                    ProjectSwimlaneModel.project_id == project_id,
                    ProjectSwimlaneModel.is_active == True
                )
            )
            return result.scalar_one_or_none()
```

## 6. 数据迁移脚本

```python
# scripts/migrate_schedule_to_template.py

async def migrate_schedule_config():
    """将项目级别的 schedule_type 迁移到泳道图模板级别"""
    async with async_session_maker() as session:
        # 1. 查询所有项目的迭代配置
        result = await session.execute(
            select(IterationScheduleConfigModel)
        )
        project_configs = result.scalars().all()
        
        for config in project_configs:
            # 2. 查找项目关联的泳道图模板
            project_swimlane = await session.execute(
                select(ProjectSwimlaneModel)
                .where(
                    ProjectSwimlaneModel.project_id == config.project_id,
                    ProjectSwimlaneModel.is_active == True
                )
            )
            project_swimlane = project_swimlane.scalar_one_or_none()
            
            if project_swimlane:
                # 3. 更新模板的 schedule_type
                template = await session.get(
                    SwimlaneTemplateModel, 
                    project_swimlane.template_id
                )
                if template:
                    template.schedule_type = config.schedule_type.value
                    template.schedule_start_date = config.start_date
                    template.iteration_count = config.iteration_count
                    template.custom_interval_days = config.custom_interval_days
                    print(f"Migrated config for project {config.project_id} to template {template.template_id}")
        
        await session.commit()
        print("Migration completed!")
```

## 7. 修改清单

### 后端修改
- [ ] `app/persistence/models/swimlane_model.py` - SwimlaneTemplateModel 新增字段
- [ ] `app/persistence/models/core_model.py` - IterationScheduleConfigModel 修改关联
- [ ] `app/core_business/services/swimlane_service.py` - 新增业务方法
- [ ] `app/presentation/api/v1/swimlane.py` - 新增/修改 API 端点
- [ ] `app/presentation/api/v1/project_config.py` - 修改项目配置 API
- [ ] `scripts/migrate_schedule_to_template.py` - 数据迁移脚本

### 前端修改
- [ ] `frontend/src/views/SwimlaneTemplateConfig.vue` - 模板配置页面
- [ ] `frontend/src/views/ProjectConfig.vue` - 项目配置页面调整
- [ ] `frontend/src/views/ProjectDetail.vue` - 项目详情页面调整
- [ ] `frontend/src/api/swimlane.js` - API 调用方法

### 数据库修改
- [ ] `ALTER TABLE swimlane_template ADD COLUMN schedule_type ...`
- [ ] `ALTER TABLE iteration_schedule_config ADD COLUMN template_id ...`
- [ ] 运行数据迁移脚本

## 8. 注意事项

1. **数据一致性**：迁移前备份数据库
2. **向前兼容**：保留旧 API 一段时间，添加 deprecation 警告
3. **默认行为**：未设置 schedule_type 的模板默认使用 "monthly"
4. **事务处理**：模板和配置的更新应在同一事务中
5. **权限控制**：只有项目管理员可以修改模板的迭代配置
