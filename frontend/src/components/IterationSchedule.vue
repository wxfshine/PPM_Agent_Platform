<template>
  <div class="iteration-schedule">
    <!-- 有配置时显示信息 -->
    <template v-if="schedule">
      <el-alert
        v-if="canEdit"
        title="您有权限编辑此配置"
        type="success"
        :closable="false"
        show-icon
        style="margin-bottom: 16px;"
      />
      <el-alert
        v-else
        title="您只能查看，没有编辑权限"
        type="info"
        :closable="false"
        show-icon
        style="margin-bottom: 16px;"
      />
      
      <el-descriptions :column="2" border>
        <el-descriptions-item label="配置ID">{{ schedule.config_id }}</el-descriptions-item>
        <el-descriptions-item label="迭代类型">
          <el-tag>{{ getScheduleTypeText(schedule.schedule_type) }}</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="开始日期">{{ formatDate(schedule.start_date) }}</el-descriptions-item>
        <el-descriptions-item label="迭代次数">{{ schedule.iteration_count }} 次</el-descriptions-item>
        <el-descriptions-item v-if="schedule.custom_interval_days" label="自定义间隔">
          {{ schedule.custom_interval_days }} 天
        </el-descriptions-item>
      </el-descriptions>
      
      <div class="actions" v-if="canEdit" style="margin-top: 20px; text-align: center;">
        <el-button type="primary" size="large" :icon="Edit" @click="showEditDialog">
          编辑迭代计划配置
        </el-button>
      </div>
    </template>
    
    <!-- 无配置时 -->
    <el-empty v-else description="暂无迭代计划配置">
      <template #description>
        <p>该项目尚未配置迭代计划</p>
        <p v-if="canEdit" class="hint">点击下方按钮创建配置</p>
      </template>
      <el-button v-if="canEdit" type="primary" @click="showCreateDialog">创建配置</el-button>
    </el-empty>

    <!-- 创建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑迭代计划' : '创建迭代计划'"
      width="500px"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="配置ID" prop="config_id">
          <el-input v-model="form.config_id" placeholder="如: schedule_001" :disabled="isEdit" />
        </el-form-item>
        
        <el-form-item label="迭代类型" prop="schedule_type">
          <el-select v-model="form.schedule_type" placeholder="选择迭代类型" style="width: 100%">
            <el-option label="每周迭代" value="weekly" />
            <el-option label="每月迭代" value="monthly" />
            <el-option label="每年迭代" value="yearly" />
            <el-option label="自定义" value="custom" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="开始日期" prop="start_date">
          <el-date-picker
            v-model="form.start_date"
            type="date"
            placeholder="选择开始日期"
            style="width: 100%"
          />
        </el-form-item>
        
        <el-form-item label="迭代次数" prop="iteration_count">
          <el-input-number v-model="form.iteration_count" :min="1" :max="100" style="width: 100%" />
        </el-form-item>
        
        <el-form-item v-if="form.schedule_type === 'custom'" label="间隔天数" prop="custom_interval_days">
          <el-input-number v-model="form.custom_interval_days" :min="1" style="width: 100%" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Edit } from '@element-plus/icons-vue'
import axios from 'axios'

const props = defineProps({
  projectId: String,
  canEdit: Boolean
})

const emit = defineEmits(['refresh'])

const schedule = ref(null)
const loading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const formRef = ref()

const form = ref({
  config_id: '',
  schedule_type: 'monthly',
  start_date: new Date(),
  iteration_count: 12,
  custom_interval_days: null
})

const rules = {
  config_id: [{ required: true, message: '请输入配置ID', trigger: 'blur' }],
  schedule_type: [{ required: true, message: '请选择迭代类型', trigger: 'change' }],
  start_date: [{ required: true, message: '请选择开始日期', trigger: 'change' }],
  iteration_count: [{ required: true, message: '请输入迭代次数', trigger: 'blur' }]
}

// 加载配置
const loadSchedule = async () => {
  loading.value = true
  try {
    const response = await axios.get(`/api/v1/project-config/${props.projectId}/iteration-schedule`)
    if (response.data.success) {
      schedule.value = response.data.data
    }
  } catch (error) {
    // 可能是 404，表示没有配置
    schedule.value = null
  } finally {
    loading.value = false
  }
}

// 获取迭代类型文本
const getScheduleTypeText = (type) => {
  const typeMap = {
    'weekly': '每周迭代',
    'monthly': '每月迭代',
    'yearly': '每年迭代',
    'custom': '自定义'
  }
  return typeMap[type] || type
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return 'N/A'
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

// 显示创建对话框
const showCreateDialog = () => {
  isEdit.value = false
  form.value = {
    config_id: `${props.projectId}_schedule_01`,
    schedule_type: 'monthly',
    start_date: new Date(),
    iteration_count: 12,
    custom_interval_days: null
  }
  dialogVisible.value = true
}

// 显示编辑对话框
const showEditDialog = () => {
  isEdit.value = true
  form.value = { ...schedule.value }
  dialogVisible.value = true
}

// 提交表单
const handleSubmit = async () => {
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        const url = `/api/v1/project-config/${props.projectId}/iteration-schedule`
        const response = await axios.post(url, form.value)
        
        if (response.data.success) {
          ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
          dialogVisible.value = false
          await loadSchedule()
          emit('refresh')
        } else {
          ElMessage.error(response.data.message)
        }
      } catch (error) {
        ElMessage.error(error.response?.data?.message || '操作失败')
      } finally {
        submitting.value = false
      }
    }
  })
}

onMounted(() => {
  loadSchedule()
})
</script>

<style scoped>
.iteration-schedule {
  padding: 20px;
  background-color: #ffffff;
}

.iteration-schedule :deep(.el-descriptions__label) {
  background-color: #f1f5f9;
  color: #475569;
  font-weight: 600;
}

.iteration-schedule :deep(.el-descriptions__content) {
  background-color: #ffffff;
  color: #1e293b;
}

.actions {
  margin-top: 20px;
  text-align: center;
}
</style>
