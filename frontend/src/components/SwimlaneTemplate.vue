<template>
  <div class="swimlane-template">
    <!-- 有模板时显示列表 -->
    <template v-if="templates.length > 0">
      <el-row :gutter="20">
        <el-col v-for="template in templates" :key="template.template_id" :span="12">
          <el-card shadow="hover" class="template-card">
            <template #header>
              <div class="template-header">
                <span class="template-name">{{ template.template_name }}</span>
                <el-tag v-if="template.is_default" type="success" size="small">默认</el-tag>
              </div>
            </template>
            
            <div class="template-info">
              <p><strong>版本:</strong> {{ template.version }}</p>
              <p><strong>描述:</strong> {{ template.description || '暂无描述' }}</p>
              <p><strong>创建时间:</strong> {{ formatDate(template.created_at) }}</p>
              <!-- 新增：迭代配置信息 -->
              <el-divider />
              <p><strong>迭代类型:</strong> 
                <el-tag size="small" type="info">{{ getScheduleTypeText(template.schedule_type) }}</el-tag>
              </p>
              <p><strong>迭代周期:</strong> {{ template.iteration_count || 12 }} 次</p>
              <p v-if="template.schedule_start_date"><strong>开始日期:</strong> {{ formatDate(template.schedule_start_date) }}</p>
            </div>
            
            <template #footer v-if="canEdit">
              <el-button type="primary" size="small" text @click="editTemplate(template)">编辑</el-button>
              <el-button type="warning" size="small" text @click="editSchedule(template)">迭代配置</el-button>
              <el-button type="danger" size="small" text>删除</el-button>
            </template>
          </el-card>
        </el-col>
      </el-row>
      
      <div class="actions" v-if="canEdit">
        <el-button type="primary" :icon="Plus" @click="showCreateDialog">创建模板</el-button>
      </div>
    </template>
    
    <!-- 无模板但能编辑 -->
    <el-empty v-else-if="canEdit" description="暂无泳道图模板">
      <el-button type="primary" :icon="Plus" @click="showCreateDialog">创建模板</el-button>
    </el-empty>
    
    <!-- 无模板且不能编辑 -->
    <el-empty v-else description="暂无泳道图模板" />

    <!-- 创建对话框 -->
    <el-dialog v-model="dialogVisible" title="创建泳道图模板" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="模板ID" prop="template_id">
          <el-input v-model="form.template_id" placeholder="如: template_001" />
        </el-form-item>
        <el-form-item label="模板名称" prop="template_name">
          <el-input v-model="form.template_name" placeholder="输入模板名称" />
        </el-form-item>
        <el-form-item label="版本" prop="version">
          <el-input v-model="form.version" placeholder="如: 1.0" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="form.description" type="textarea" rows="3" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">创建</el-button>
      </template>
    </el-dialog>

    <!-- 迭代配置对话框 -->
    <el-dialog v-model="scheduleDialogVisible" title="配置迭代计划" width="500px">
      <el-form :model="scheduleForm" :rules="scheduleRules" ref="scheduleFormRef" label-width="100px">
        <el-form-item label="迭代类型" prop="schedule_type">
          <el-select v-model="scheduleForm.schedule_type" placeholder="选择迭代类型" style="width: 100%">
            <el-option label="自然周" value="weekly" />
            <el-option label="自然月" value="monthly" />
            <el-option label="自然年" value="yearly" />
            <el-option label="自定义" value="custom" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="开始日期" prop="schedule_start_date">
          <el-date-picker
            v-model="scheduleForm.schedule_start_date"
            type="date"
            placeholder="选择开始日期"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="迭代次数" prop="iteration_count">
          <el-input-number v-model="scheduleForm.iteration_count" :min="1" :max="100" style="width: 100%" />
        </el-form-item>
        
        <el-form-item v-if="scheduleForm.schedule_type === 'custom'" label="间隔天数" prop="custom_interval_days">
          <el-input-number v-model="scheduleForm.custom_interval_days" :min="1" style="width: 100%" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="scheduleDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="scheduleSubmitting" @click="handleScheduleSubmit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import axios from 'axios'

const props = defineProps({
  projectId: String,
  canEdit: Boolean
})

const templates = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const submitting = ref(false)
const formRef = ref()

const form = ref({
  template_id: '',
  template_name: '',
  version: '1.0',
  description: ''
})

const rules = {
  template_id: [{ required: true, message: '请输入模板ID', trigger: 'blur' }],
  template_name: [{ required: true, message: '请输入模板名称', trigger: 'blur' }],
  version: [{ required: true, message: '请输入版本', trigger: 'blur' }]
}

// 迭代配置对话框
const scheduleDialogVisible = ref(false)
const scheduleSubmitting = ref(false)
const scheduleFormRef = ref()
const currentTemplate = ref(null)

const scheduleForm = ref({
  schedule_type: 'monthly',
  schedule_start_date: null,
  iteration_count: 12,
  custom_interval_days: null
})

const scheduleRules = {
  schedule_type: [{ required: true, message: '请选择迭代类型', trigger: 'change' }],
  iteration_count: [{ required: true, message: '请输入迭代次数', trigger: 'blur' }]
}

// 获取迭代类型文本
const getScheduleTypeText = (type) => {
  const typeMap = {
    'weekly': '自然周',
    'monthly': '自然月',
    'yearly': '自然年',
    'custom': '自定义'
  }
  return typeMap[type] || type || '自然月'
}

// 加载模板列表
const loadTemplates = async () => {
  loading.value = true
  try {
    const response = await axios.get(`/api/v1/project-config/${props.projectId}/swimlane-templates`)
    if (response.data.success) {
      templates.value = response.data.data || []
    }
  } catch (error) {
    ElMessage.error('获取泳道图模板失败')
  } finally {
    loading.value = false
  }
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return 'N/A'
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

// 显示创建对话框
const showCreateDialog = () => {
  form.value = {
    template_id: `${props.projectId}_template_01`,
    template_name: '',
    version: '1.0',
    description: ''
  }
  dialogVisible.value = true
}

// 编辑模板
const editTemplate = (template) => {
  ElMessage.info('模板编辑功能开发中')
}

// 编辑迭代配置
const editSchedule = (template) => {
  currentTemplate.value = template
  scheduleForm.value = {
    schedule_type: template.schedule_type || 'monthly',
    schedule_start_date: template.schedule_start_date || null,
    iteration_count: template.iteration_count || 12,
    custom_interval_days: template.custom_interval_days || null
  }
  scheduleDialogVisible.value = true
}

// 提交迭代配置
const handleScheduleSubmit = async () => {
  await scheduleFormRef.value.validate(async (valid) => {
    if (valid) {
      scheduleSubmitting.value = true
      try {
        const response = await axios.put(
          `/api/v1/swimlane/templates/${currentTemplate.value.template_id}/schedule`,
          scheduleForm.value
        )
        
        if (response.data.success) {
          ElMessage.success('迭代配置更新成功')
          scheduleDialogVisible.value = false
          await loadTemplates()
        } else {
          ElMessage.error(response.data.message)
        }
      } catch (error) {
        ElMessage.error(error.response?.data?.message || '更新失败')
      } finally {
        scheduleSubmitting.value = false
      }
    }
  })
}

// 提交表单
const handleSubmit = async () => {
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        const response = await axios.post(
          `/api/v1/project-config/${props.projectId}/swimlane-templates`,
          form.value
        )
        
        if (response.data.success) {
          ElMessage.success('创建成功')
          dialogVisible.value = false
          await loadTemplates()
        } else {
          ElMessage.error(response.data.message)
        }
      } catch (error) {
        ElMessage.error(error.response?.data?.message || '创建失败')
      } finally {
        submitting.value = false
      }
    }
  })
}

onMounted(() => {
  loadTemplates()
})
</script>

<style scoped>
.swimlane-template {
  padding: 20px;
  background-color: #ffffff;
}

.template-card {
  margin-bottom: 20px;
}

.template-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.template-name {
  font-size: 16px;
  font-weight: 500;
}

.template-info p {
  margin: 8px 0;
  color: #606266;
}

.actions {
  margin-top: 20px;
  text-align: center;
}
</style>
