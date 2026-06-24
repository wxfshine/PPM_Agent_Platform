<template>
  <div class="node-config-panel">
    <el-empty v-if="!existingConfig && !canEdit" description="暂无任务配置" />
    
    <template v-else>
      <!-- 现有配置显示 -->
      <el-descriptions v-if="existingConfig" :column="1" border>
        <el-descriptions-item label="任务名称">{{ existingConfig.task_name }}</el-descriptions-item>
        <el-descriptions-item label="负责人角色">{{ existingConfig.task_owner_role }}</el-descriptions-item>
        <el-descriptions-item label="重要性">
          <el-tag :type="getImportanceType(existingConfig.importance)">
            {{ getImportanceText(existingConfig.importance) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="是否必须">
          {{ existingConfig.is_required ? '是' : '否' }}
        </el-descriptions-item>
        <el-descriptions-item label="采集系统">{{ getSystemText(existingConfig.completion_system) }}</el-descriptions-item>
        <el-descriptions-item label="完成状态要求">{{ existingConfig.completion_status_requirement }}</el-descriptions-item>
      </el-descriptions>
      
      <!-- 编辑/创建表单 -->
      <el-form v-if="canEdit" :model="form" :rules="rules" ref="formRef" label-width="120px" class="config-form">
        <el-divider v-if="existingConfig">编辑配置</el-divider>
        
        <el-form-item label="任务名称" prop="task_name">
          <el-input v-model="form.task_name" placeholder="输入任务名称" />
        </el-form-item>
        
        <el-form-item label="负责人角色" prop="task_owner_role">
          <el-select v-model="form.task_owner_role" style="width: 100%">
            <el-option label="项目经理 (PM)" value="pm" />
            <el-option label="开发者" value="developer" />
            <el-option label="测试者" value="tester" />
            <el-option label="审核者" value="reviewer" />
            <el-option label="发布者" value="publisher" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="重要性" prop="importance">
          <el-select v-model="form.importance" style="width: 100%">
            <el-option label="低" value="low" />
            <el-option label="中" value="medium" />
            <el-option label="高" value="high" />
            <el-option label="紧急" value="critical" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="是否必须完成" prop="is_required">
          <el-switch v-model="form.is_required" />
        </el-form-item>
        
        <el-form-item label="采集系统" prop="completion_system">
          <el-select v-model="form.completion_system" style="width: 100%">
            <el-option label="TFS" value="tfs" />
            <el-option label="Outlook" value="outlook" />
            <el-option label="阿里云UC" value="aliyun_uc" />
            <el-option label="开发环境" value="dev_env" />
            <el-option label="手工测试" value="manual_test" />
            <el-option label="自动化测试" value="auto_test" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="完成状态要求" prop="completion_status_requirement">
          <el-input v-model="form.completion_status_requirement" placeholder="如: 评审通过, 已签入" />
        </el-form-item>
      </el-form>
      
      <!-- 操作按钮 -->
      <div class="actions" v-if="canEdit">
        <el-button v-if="existingConfig" type="danger" @click="handleDelete">删除配置</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">{{ existingConfig ? '更新' : '创建' }}</el-button>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

const props = defineProps({
  node: Object,
  projectId: String,
  templateId: String,
  canEdit: Boolean
})

const emit = defineEmits(['save'])

const formRef = ref()
const saving = ref(false)
const existingConfig = ref(null)

const form = ref({
  config_id: '',
  task_name: '',
  task_owner_role: '',
  importance: 'medium',
  is_required: true,
  completion_system: 'tfs',
  completion_status_requirement: ''
})

const rules = {
  task_name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  task_owner_role: [{ required: true, message: '请选择负责人角色', trigger: 'change' }],
  completion_system: [{ required: true, message: '请选择采集系统', trigger: 'change' }]
}

// 加载现有配置
const loadConfig = async () => {
  try {
    const response = await axios.get(
      `/api/v1/project-config/${props.projectId}/node-task-configs?node_id=${props.node.id}`
    )
    if (response.data.success && response.data.data.length > 0) {
      existingConfig.value = response.data.data[0]
      // 填充表单
      Object.assign(form.value, existingConfig.value)
    } else {
      existingConfig.value = null
      // 重置表单
      form.value = {
        config_id: `${props.projectId}_${props.node.id}_config`,
        task_name: props.node.title,
        task_owner_role: 'pm',
        importance: 'medium',
        is_required: true,
        completion_system: 'tfs',
        completion_status_requirement: ''
      }
    }
  } catch (error) {
    console.error('加载配置失败', error)
  }
}

// 辅助函数
const getImportanceType = (importance) => {
  const typeMap = { low: 'info', medium: 'success', high: 'warning', critical: 'danger' }
  return typeMap[importance] || 'info'
}

const getImportanceText = (importance) => {
  const textMap = { low: '低', medium: '中', high: '高', critical: '紧急' }
  return textMap[importance] || importance
}

const getSystemText = (system) => {
  const textMap = {
    tfs: 'TFS', outlook: 'Outlook', aliyun_uc: '阿里云UC',
    dev_env: '开发环境', manual_test: '手工测试', auto_test: '自动化测试', other: '其他'
  }
  return textMap[system] || system
}

// 保存配置
const handleSave = async () => {
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    saving.value = true
    try {
      const data = {
        ...form.value,
        project_id: props.projectId,
        template_id: props.templateId,
        node_id: props.node.id
      }
      
      let response
      if (existingConfig.value) {
        response = await axios.patch(
          `/api/v1/project-config/${props.projectId}/node-task-configs/${existingConfig.value.config_id}`,
          data
        )
      } else {
        response = await axios.post(
          `/api/v1/project-config/${props.projectId}/node-task-configs`,
          data
        )
      }
      
      if (response.data.success) {
        ElMessage.success(existingConfig.value ? '更新成功' : '创建成功')
        emit('save', response.data.data)
      }
    } catch (error) {
      ElMessage.error(error.response?.data?.message || '保存失败')
    } finally {
      saving.value = false
    }
  })
}

// 删除配置
const handleDelete = async () => {
  try {
    await ElMessageBox.confirm('确定要删除该任务配置吗？', '提示', { type: 'warning' })
    
    await axios.delete(
      `/api/v1/project-config/${props.projectId}/node-task-configs/${existingConfig.value.config_id}`
    )
    
    ElMessage.success('删除成功')
    emit('save', null)
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  loadConfig()
})
</script>

<style scoped>
.node-config-panel {
  padding: 20px;
  background-color: #ffffff;
}

.node-config-panel :deep(.el-descriptions__label) {
  background-color: #f1f5f9;
  color: #475569;
  font-weight: 600;
}

.node-config-panel :deep(.el-descriptions__content) {
  background-color: #ffffff;
  color: #1e293b;
}

.config-form {
  margin-top: 20px;
}

.actions {
  margin-top: 30px;
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}
</style>
