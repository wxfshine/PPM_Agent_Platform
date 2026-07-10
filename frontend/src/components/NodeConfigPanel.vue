<template>
  <div class="node-config-panel">
    <!-- 任务列表 -->
    <div class="config-list">
      <div class="list-header">
        <h4>已配置任务 ({{ configs.length }})</h4>
        <el-button type="primary" size="small" @click="showAddModal = true">+ 添加任务</el-button>
      </div>
      
      <div v-if="configs.length === 0" class="empty-state">
        <el-empty description="暂无任务配置，点击上方按钮添加" />
      </div>
      
      <div v-for="config in configs" :key="config.config_id" class="config-card">
        <div class="config-header">
          <span class="config-title">{{ config.task_name }}</span>
          <div class="config-actions">
            <el-button size="small" @click="editConfig(config)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteConfig(config)">删除</el-button>
          </div>
        </div>
        <div class="config-details">
          <div class="detail-item">
            <span class="detail-label">负责人:</span>
            <span class="detail-value">{{ getRoleText(config.task_owner_role) }}</span>
          </div>
          <div class="detail-item">
            <span class="detail-label">重要性:</span>
            <el-tag :type="getImportanceType(config.importance)" size="small">
              {{ getImportanceText(config.importance) }}
            </el-tag>
          </div>
          <div class="detail-item">
            <span class="detail-label">采集系统:</span>
            <span class="detail-value">{{ getSystemText(config.completion_system) }}</span>
            <span v-if="config.completion_system === 'email_imap'" class="email-badge">
              {{ config.email_use_default ? '默认邮箱' : '自定义邮箱' }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- 添加/编辑弹窗 -->
    <el-dialog
      v-model="showAddModal"
      :title="editingConfig ? '编辑任务配置' : '添加任务配置'"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <!-- 基本信息 -->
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
          <el-select v-model="form.completion_system" style="width: 100%" @change="handleSystemChange">
            <el-option label="TFS" value="tfs" />
            <el-option label="企业邮箱 (IMAP)" value="email_imap" />
            <el-option label="阿里云UC" value="aliyun_uc" />
            <el-option label="开发环境" value="dev_env" />
            <el-option label="手工测试" value="manual_test" />
            <el-option label="自动化测试" value="auto_test" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        
        <!-- 企业邮箱配置 -->
        <el-divider v-if="form.completion_system === 'email_imap'" content-position="left">企业邮箱配置</el-divider>
        
        <el-form-item v-if="form.completion_system === 'email_imap'" label="使用默认邮箱">
          <el-switch v-model="form.email_use_default" @change="handleEmailUseDefaultChange" />
        </el-form-item>
        
        <el-form-item v-if="form.completion_system === 'email_imap' && !form.email_use_default" label="自定义邮箱">
          <el-select v-model="form.email_config_id" style="width: 100%" placeholder="选择邮箱配置">
            <el-option 
              v-for="emailConfig in emailConfigs" 
              :key="emailConfig.config_id" 
              :label="emailConfig.email_address" 
              :value="emailConfig.config_id" 
            />
          </el-select>
        </el-form-item>
        
        <el-form-item v-if="form.completion_system === 'email_imap'" label="邮件过滤关键词">
          <el-input v-model="form.email_filter_keywords" placeholder="多个关键词用逗号分隔，如: 用例,方案,初稿" />
        </el-form-item>
        
        <el-form-item v-if="form.completion_system === 'email_imap'" label="邮件文件夹">
          <el-select v-model="form.email_folder" style="width: 100%">
            <el-option label="收件箱" value="INBOX" />
            <el-option label="已发送" value="Sent" />
            <el-option label="草稿箱" value="Drafts" />
            <el-option label="已删除" value="Trash" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="完成状态要求" prop="completion_status_requirement">
          <el-input v-model="form.completion_status_requirement" placeholder="如: 评审通过, 已签入" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="showAddModal = false">取消</el-button>
        <el-button type="primary" @click="handleSave" :loading="saving">
          {{ editingConfig ? '更新' : '创建' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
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
const showAddModal = ref(false)
const editingConfig = ref(null)
const configs = ref([])
const emailConfigs = ref([])

const form = ref({
  config_id: '',
  task_name: '',
  task_owner_role: 'pm',
  importance: 'medium',
  is_required: true,
  completion_system: 'tfs',
  completion_status_requirement: '',
  email_use_default: true,
  email_config_id: '',
  email_filter_keywords: '',
  email_folder: 'INBOX'
})

const rules = {
  task_name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  task_owner_role: [{ required: true, message: '请选择负责人角色', trigger: 'change' }],
  completion_system: [{ required: true, message: '请选择采集系统', trigger: 'change' }]
}

// 加载配置列表
const loadConfigs = async () => {
  try {
    const response = await axios.get(
      `/api/v1/project-config/${props.projectId}/node-task-configs?node_id=${props.node.id}`
    )
    if (response.data.success) {
      configs.value = response.data.data || []
    } else {
      configs.value = []
    }
  } catch (error) {
    console.error('加载配置失败', error)
    configs.value = []
  }
}

// 加载邮箱配置列表
const loadEmailConfigs = async () => {
  try {
    const response = await axios.get(`/api/v1/projects/${props.projectId}/email-configs`)
    if (response.data.success) {
      emailConfigs.value = response.data.data.items || []
    } else {
      emailConfigs.value = []
    }
  } catch (error) {
    emailConfigs.value = []
  }
}

// 辅助函数
const getRoleText = (role) => {
  const textMap = { pm: '项目经理', developer: '开发者', tester: '测试者', reviewer: '审核者', publisher: '发布者' }
  return textMap[role] || role
}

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
    tfs: 'TFS', email_imap: '企业邮箱', aliyun_uc: '阿里云UC',
    dev_env: '开发环境', manual_test: '手工测试', auto_test: '自动化测试', other: '其他'
  }
  return textMap[system] || system
}

// 采集系统变更处理
const handleSystemChange = () => {
  if (form.value.completion_system !== 'email_imap') {
    form.value.email_use_default = true
    form.value.email_config_id = ''
    form.value.email_filter_keywords = ''
    form.value.email_folder = 'INBOX'
  }
}

// 使用默认邮箱变更处理
const handleEmailUseDefaultChange = () => {
  if (form.value.email_use_default) {
    form.value.email_config_id = ''
  }
}

// 编辑配置
const editConfig = (config) => {
  editingConfig.value = config
  form.value = {
    config_id: config.config_id,
    task_name: config.task_name,
    task_owner_role: config.task_owner_role,
    importance: config.importance,
    is_required: config.is_required,
    completion_system: config.completion_system || 'tfs',
    completion_status_requirement: config.completion_status_requirement || '',
    email_use_default: config.email_use_default !== false,
    email_config_id: config.email_config_id || '',
    email_filter_keywords: config.email_filter_keywords || '',
    email_folder: config.email_folder || 'INBOX'
  }
  showAddModal.value = true
}

// 删除配置
const deleteConfig = async (config) => {
  try {
    await ElMessageBox.confirm('确定要删除该任务配置吗？', '提示', { type: 'warning' })
    
    await axios.delete(
      `/api/v1/project-config/${props.projectId}/node-task-configs/${config.config_id}`
    )
    
    ElMessage.success('删除成功')
    await loadConfigs()
    emit('save', null)
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 保存配置
const handleSave = async () => {
  if (formRef.value) {
    await formRef.value.validate().catch(() => {})
  }
  
  saving.value = true
  try {
    const data = {
      ...form.value,
      project_id: props.projectId,
      template_id: props.templateId,
      node_id: props.node.id
    }
    
    let response
    if (editingConfig.value) {
      response = await axios.patch(
        `/api/v1/project-config/${props.projectId}/node-task-configs/${editingConfig.value.config_id}`,
        data
      )
    } else {
      response = await axios.post(
        `/api/v1/project-config/${props.projectId}/node-task-configs`,
        data
      )
    }
    
    if (response.data.success) {
      ElMessage.success(editingConfig.value ? '更新成功' : '创建成功')
      showAddModal.value = false
      editingConfig.value = null
      await loadConfigs()
      emit('save', response.data.data)
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '保存失败')
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  loadConfigs()
  loadEmailConfigs()
})
</script>

<style scoped>
.node-config-panel {
  padding: 20px;
  background-color: #ffffff;
}

.config-list {
  max-height: 500px;
  overflow-y: auto;
}

.list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.list-header h4 {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
  color: #1e293b;
}

.empty-state {
  padding: 40px 0;
}

.config-card {
  background-color: #f8fafc;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 12px;
  border: 1px solid #e2e8f0;
}

.config-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.config-title {
  font-size: 14px;
  font-weight: 600;
  color: #1e293b;
}

.config-actions {
  display: flex;
  gap: 8px;
}

.config-details {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.detail-item {
  display: flex;
  align-items: center;
  gap: 6px;
}

.detail-label {
  font-size: 12px;
  color: #64748b;
}

.detail-value {
  font-size: 12px;
  color: #334155;
}

.email-badge {
  font-size: 10px;
  color: #0891b2;
  background-color: #ecfeff;
  padding: 2px 6px;
  border-radius: 4px;
}
</style>