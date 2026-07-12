<template>
  <div class="swimlane-template">
    <template v-if="currentTemplate">
      <el-card shadow="hover" class="template-card">
        <template #header>
          <div class="template-header">
            <span class="template-name">{{ getTemplateName(currentTemplate) }}</span>
            <el-tag v-if="currentTemplate.is_default" type="success" size="small">默认</el-tag>
          </div>
        </template>
        
        <div class="template-info">
          <p><strong>模板ID:</strong> {{ currentTemplate.template_id }}</p>
          <p><strong>版本:</strong> {{ currentTemplate.version }}</p>
          <p><strong>描述:</strong> {{ currentTemplate.description || '暂无描述' }}</p>
          <p><strong>创建时间:</strong> {{ formatDate(currentTemplate.created_at) }}</p>
          <el-divider />
          <p><strong>迭代类型:</strong> 
            <el-tag size="small" type="info">{{ getScheduleTypeText(currentTemplate.schedule_type) }}</el-tag>
          </p>
          <p><strong>迭代周期:</strong> {{ currentTemplate.iteration_count || 12 }} 次</p>
          <p v-if="currentTemplate.schedule_start_date"><strong>开始日期:</strong> {{ formatDate(currentTemplate.schedule_start_date) }}</p>
        </div>
        
        <template #footer v-if="canEdit">
          <el-button type="primary" size="small" text @click="editTemplate(currentTemplate)">编辑</el-button>
          <el-button type="warning" size="small" text @click="editSchedule(currentTemplate)">迭代配置</el-button>
          <el-button type="success" size="small" text @click="openNodeTaskConfig(currentTemplate)">节点任务配置</el-button>
          <el-button type="danger" size="small" text @click="deleteTemplate(currentTemplate)">删除</el-button>
        </template>
      </el-card>
    </template>
    
    <el-empty v-else description="暂无选中的泳道图模板" />

    <SwimlaneWizard
      v-model="wizardVisible"
      :project-id="projectId"
      :edit-template-id="editingTemplateId"
      @updated="handleWizardUpdated"
    />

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

    <!-- 节点任务配置抽屉 -->
    <NodeTaskConfig
      v-model="nodeTaskConfigVisible"
      :project-id="projectId"
      :template-id="currentTemplateForTaskConfig?.template_id || ''"
      :template-name="currentTemplateForTaskConfig ? getTemplateName(currentTemplateForTaskConfig) : ''"
      :nodes="templateNodes"
      :iterations="templateIterations"
    />
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'
import SwimlaneWizard from './SwimlaneWizard.vue'
import NodeTaskConfig from './NodeTaskConfig.vue'

const props = defineProps({
  projectId: String,
  templateId: String,
  templates: Array,
  canEdit: Boolean
})

const emit = defineEmits(['updated', 'deleted'])

const currentTemplate = computed(() => {
  if (!props.templateId || !props.templates) return null
  return props.templates.find(t => t.template_id === props.templateId) || null
})

const wizardVisible = ref(false)
const editingTemplateId = ref('')

const scheduleDialogVisible = ref(false)
const scheduleSubmitting = ref(false)
const scheduleFormRef = ref()
const editingTemplate = ref(null)

// 节点任务配置
const nodeTaskConfigVisible = ref(false)
const currentTemplateForTaskConfig = ref(null)
const templateNodes = ref([])
const templateIterations = ref([])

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

const getTemplateName = (tpl) => {
  if (!tpl) return ''
  if (typeof tpl.template_name === 'object') {
    return tpl.template_name['zh-CN'] || tpl.template_name['zh_CN'] || tpl.template_id
  }
  if (typeof tpl.template_name === 'string') {
    try {
      const parsed = JSON.parse(tpl.template_name)
      return parsed['zh-CN'] || parsed['zh_CN'] || tpl.template_id
    } catch (e) {
      return tpl.template_name
    }
  }
  return tpl.template_id
}

const getScheduleTypeText = (type) => {
  const typeMap = {
    'weekly': '自然周',
    'monthly': '自然月',
    'yearly': '自然年',
    'custom': '自定义'
  }
  return typeMap[type] || type || '自然月'
}

const formatDate = (dateStr) => {
  if (!dateStr) return 'N/A'
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

const editTemplate = (template) => {
  editingTemplateId.value = template.template_id
  wizardVisible.value = true
}

const handleWizardUpdated = () => {
  emit('updated')
}

// 节点任务配置
const openNodeTaskConfig = async (template) => {
  currentTemplateForTaskConfig.value = template
  // 先加载模板节点和迭代，再打开抽屉
  try {
    const [nodesRes, iterRes] = await Promise.all([
      axios.get(`/api/v1/swimlane/public/templates/${template.template_id}`),
      axios.get(`/api/v1/iteration-instances/by-template/${template.template_id}`)
    ])
    if (nodesRes.data.success || nodesRes.data.data) {
      templateNodes.value = nodesRes.data.data?.nodes || []
    }
    if (iterRes.data.success || iterRes.data.data) {
      templateIterations.value = iterRes.data.data || []
    }
  } catch (error) {
    console.error('加载模板数据失败', error)
    templateNodes.value = []
    templateIterations.value = []
  }
  nodeTaskConfigVisible.value = true
}

const editSchedule = (template) => {
  editingTemplate.value = template
  scheduleForm.value = {
    schedule_type: template.schedule_type || 'monthly',
    schedule_start_date: template.schedule_start_date || null,
    iteration_count: template.iteration_count || 12,
    custom_interval_days: template.custom_interval_days || null
  }
  scheduleDialogVisible.value = true
}

const handleScheduleSubmit = async () => {
  await scheduleFormRef.value.validate(async (valid) => {
    if (valid) {
      scheduleSubmitting.value = true
      try {
        const response = await axios.put(
          `/api/v1/swimlane/templates/${editingTemplate.value.template_id}/schedule`,
          scheduleForm.value
        )
        
        if (response.data.success) {
          ElMessage.success('迭代配置更新成功')
          scheduleDialogVisible.value = false
          emit('updated')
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

const deleteTemplate = async (template) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除泳道图模板"${getTemplateName(template)}"吗？删除后不可恢复。`,
      '删除确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const response = await axios.delete(`/api/v1/swimlane/templates/${template.template_id}`)
    
    if (response.data.success) {
      ElMessage.success('模板删除成功')
      emit('deleted', template.template_id)
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error(error.response?.data?.message || '删除失败')
    }
  }
}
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
