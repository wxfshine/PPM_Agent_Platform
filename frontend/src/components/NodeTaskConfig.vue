<template>
  <el-drawer
    v-model="drawerVisible"
    :title="`节点任务配置 - ${templateName}`"
    direction="rtl"
    size="70%"
    @open="loadConfigs"
  >
    <div class="node-task-config">
      <!-- 工具栏 -->
      <div class="toolbar">
        <el-button type="primary" size="small" @click="showAddDialog" :disabled="!nodes.length">
          添加任务配置
        </el-button>
        <el-button size="small" @click="loadConfigs">刷新</el-button>
        <el-button type="success" size="small" @click="showAutoMatchDialog">
          自动匹配邮件
        </el-button>
      </div>

      <!-- 配置列表 -->
      <el-table
        :data="configList"
        v-loading="loading"
        border
        size="small"
        style="margin-top: 12px"
      >
        <el-table-column label="序号" type="index" width="55" align="center" />
        <el-table-column label="任务名称" prop="task_name" min-width="140" />
        <el-table-column label="所属节点" min-width="120">
          <template #default="{ row }">
            {{ getNodeTitle(row.node_id) || row.node_id }}
          </template>
        </el-table-column>
        <el-table-column label="采集系统" width="120">
          <template #default="{ row }">
            {{ getSystemText(row.completion_system) }}
          </template>
        </el-table-column>
        <el-table-column label="邮件关键词" prop="email_filter_keywords" min-width="120">
          <template #default="{ row }">
            {{ row.email_filter_keywords || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="必须" width="60" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_required ? 'danger' : 'info'" size="small">
              {{ row.is_required ? '是' : '否' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="启用" width="60" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
              {{ row.is_active ? '是' : '否' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" align="center">
          <template #default="{ row }">
            <el-button size="small" text type="primary" @click="showTestMatch(row)">测试匹配</el-button>
            <el-button size="small" text type="warning" @click="showEditDialog(row)">编辑</el-button>
            <el-button size="small" text type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 添加/编辑对话框 -->
      <el-dialog
        v-model="configDialogVisible"
        :title="editingConfig ? '编辑任务配置' : '添加任务配置'"
        width="600px"
        append-to-body
      >
        <el-form :model="configForm" :rules="configRules" ref="configFormRef" label-width="120px">
          <el-form-item label="任务名称" prop="task_name">
            <el-input v-model="configForm.task_name" placeholder="请输入任务名称" />
          </el-form-item>
          <el-form-item label="所属节点" prop="node_id">
            <el-select v-model="configForm.node_id" placeholder="选择节点" style="width: 100%" filterable>
              <el-option
                v-for="node in nodes"
                :key="node.node_id"
                :label="getNodeTitle(node.node_id) || node.node_id"
                :value="node.node_id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="任务完成系统" prop="completion_system">
            <el-select v-model="configForm.completion_system" placeholder="选择完成系统" style="width: 100%">
              <el-option v-for="opt in systemOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
            </el-select>
          </el-form-item>
          <el-form-item label="任务重要性">
            <el-select v-model="configForm.importance" style="width: 100%">
              <el-option label="低" value="low" />
              <el-option label="中" value="medium" />
              <el-option label="高" value="high" />
              <el-option label="关键" value="critical" />
            </el-select>
          </el-form-item>
          <el-form-item label="是否必须完成">
            <el-switch v-model="configForm.is_required" />
          </el-form-item>
          <el-form-item label="完成状态要求">
            <el-input v-model="configForm.completion_status_requirement" placeholder="如：已完成、100%、done" />
          </el-form-item>

          <!-- 邮箱配置区域 -->
          <el-divider content-position="left">企业邮箱配置</el-divider>
          <el-form-item label="使用项目默认邮箱">
            <el-switch v-model="configForm.email_use_default" @change="handleDefaultEmailToggle" />
          </el-form-item>
          <el-form-item v-if="!configForm.email_use_default" label="选择邮箱配置">
            <el-select v-model="configForm.email_config_id" placeholder="选择邮箱配置" style="width: 100%">
              <el-option
                v-for="ec in emailConfigs"
                :key="ec.config_id"
                :label="ec.email_address"
                :value="ec.config_id"
              />
            </el-select>
          </el-form-item>
          <el-form-item label="邮件过滤关键词">
            <el-input
              v-model="configForm.email_filter_keywords"
              type="textarea"
              :rows="2"
              placeholder="多个关键词用英文逗号分隔，如：周报,完成,100%"
            />
          </el-form-item>
          <el-form-item label="邮件文件夹">
            <el-input v-model="configForm.email_folder" placeholder="默认 INBOX" />
          </el-form-item>

          <!-- 预留字段 -->
          <el-divider content-position="left">其他配置（预留）</el-divider>
          <el-form-item label="检查地点">
            <el-input v-model="configForm.check_location" placeholder="预留字段" />
          </el-form-item>
          <el-form-item label="检查内容">
            <el-input v-model="configForm.check_content" placeholder="预留字段" />
          </el-form-item>
          <el-form-item label="任务顺序">
            <el-input-number v-model="configForm.task_order" :min="0" />
          </el-form-item>
          <el-form-item label="启用">
            <el-switch v-model="configForm.is_active" />
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="configDialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitting" @click="handleSubmit">保存</el-button>
        </template>
      </el-dialog>

      <!-- 测试匹配对话框 -->
      <el-dialog
        v-model="testMatchDialogVisible"
        title="邮件匹配预览"
        width="700px"
        append-to-body
      >
        <div v-loading="testMatchLoading">
          <el-alert
            v-if="testMatchResult && testMatchResult.total_matched > 0"
            :title="`共匹配到 ${testMatchResult.total_matched} 封邮件`"
            type="success"
            :closable="false"
            style="margin-bottom: 12px"
          />
          <el-alert
            v-else-if="testMatchResult && testMatchResult.total_matched === 0"
            :title="testMatchResult.message || '未匹配到任何邮件'"
            type="warning"
            :closable="false"
            style="margin-bottom: 12px"
          />
          <el-table :data="testMatchResult?.matched_emails || []" border size="small" max-height="400">
            <el-table-column label="主题" prop="subject" min-width="200" show-overflow-tooltip />
            <el-table-column label="发件人" prop="sender" min-width="150" show-overflow-tooltip />
            <el-table-column label="接收时间" width="160">
              <template #default="{ row }">
                {{ row.received_time ? new Date(row.received_time).toLocaleString('zh-CN') : '-' }}
              </template>
            </el-table-column>
            <el-table-column label="匹配关键词" min-width="120">
              <template #default="{ row }">
                <el-tag v-for="kw in row.matched_keywords" :key="kw" size="small" style="margin: 2px">
                  {{ kw }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="正文预览" prop="body_preview" min-width="200" show-overflow-tooltip />
          </el-table>
        </div>
      </el-dialog>

      <!-- 自动匹配对话框 -->
      <el-dialog
        v-model="autoMatchDialogVisible"
        title="自动匹配邮件并更新任务状态"
        width="500px"
        append-to-body
      >
        <el-form label-width="120px">
          <el-form-item label="限定迭代">
            <el-select v-model="autoMatchIterationId" placeholder="不限定（处理所有邮件）" clearable style="width: 100%">
              <el-option
                v-for="iter in iterations"
                :key="iter.instance_id"
                :label="iter.period_label"
                :value="iter.instance_id"
              />
            </el-select>
          </el-form-item>
        </el-form>
        <template #footer>
          <el-button @click="autoMatchDialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="autoMatchLoading" @click="handleAutoMatch">
            开始匹配
          </el-button>
        </template>
      </el-dialog>
    </div>
  </el-drawer>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import axios from 'axios'

const props = defineProps({
  modelValue: Boolean,
  projectId: String,
  templateId: String,
  templateName: { type: String, default: '' },
  nodes: { type: Array, default: () => [] },
  iterations: { type: Array, default: () => [] }
})

const emit = defineEmits(['update:modelValue'])

const drawerVisible = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v)
})

const loading = ref(false)
const submitting = ref(false)
const configList = ref([])
const emailConfigs = ref([])

const configDialogVisible = ref(false)
const editingConfig = ref(null)
const configFormRef = ref()

const configForm = ref({
  task_name: '',
  node_id: '',
  completion_system: 'email_imap',
  importance: 'medium',
  is_required: true,
  completion_status_requirement: '',
  email_use_default: true,
  email_config_id: '',
  email_filter_keywords: '',
  email_folder: 'INBOX',
  check_location: '',
  check_content: '',
  task_order: 0,
  is_active: true
})

const configRules = {
  task_name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  node_id: [{ required: true, message: '请选择节点', trigger: 'change' }],
  completion_system: [{ required: true, message: '请选择完成系统', trigger: 'change' }]
}

const systemOptions = [
  { label: '企业邮箱(IMAP/EWS)', value: 'email_imap' },
  { label: 'TFS', value: 'tfs' },
  { label: 'Outlook', value: 'outlook' },
  { label: '阿里云UC', value: 'aliyun_uc' },
  { label: '开发环境', value: 'dev_env' },
  { label: '手工测试', value: 'manual_test' },
  { label: '自动化测试', value: 'auto_test' },
  { label: '其他', value: 'other' }
]

const testMatchDialogVisible = ref(false)
const testMatchLoading = ref(false)
const testMatchResult = ref(null)
const testMatchConfigId = ref('')

const autoMatchDialogVisible = ref(false)
const autoMatchLoading = ref(false)
const autoMatchIterationId = ref('')

// 工具函数
const getNodeTitle = (nodeId) => {
  const node = props.nodes.find(n => n.node_id === nodeId)
  if (!node) return ''
  const title = node.title
  if (typeof title === 'object') {
    return title['zh-CN'] || title['zh_CN'] || title['en-US'] || ''
  }
  if (typeof title === 'string') {
    try {
      const parsed = JSON.parse(title)
      return parsed['zh-CN'] || parsed['zh_CN'] || parsed['en-US'] || ''
    } catch {
      return title
    }
  }
  return ''
}

const getSystemText = (sys) => {
  const opt = systemOptions.find(o => o.value === sys)
  return opt ? opt.label : sys || '-'
}

const handleDefaultEmailToggle = (val) => {
  if (val) {
    configForm.value.email_config_id = ''
  }
}

// 加载数据
const loadConfigs = async () => {
  if (!props.templateId) return
  loading.value = true
  try {
    const response = await axios.get(`/api/v1/node-tasks/by-template/${props.templateId}`)
    configList.value = response.data.data || []
  } catch (error) {
    ElMessage.error('加载配置失败')
  } finally {
    loading.value = false
  }
}

const loadEmailConfigs = async () => {
  if (!props.projectId) return
  try {
    const response = await axios.get(`/api/v1/email-configs/project/${props.projectId}`)
    emailConfigs.value = response.data.data || []
  } catch (error) {
    console.error('加载邮箱配置失败', error)
  }
}

// 添加/编辑
const showAddDialog = () => {
  editingConfig.value = null
  configForm.value = {
    task_name: '',
    node_id: '',
    completion_system: 'email_imap',
    importance: 'medium',
    is_required: true,
    completion_status_requirement: '',
    email_use_default: true,
    email_config_id: '',
    email_filter_keywords: '',
    email_folder: 'INBOX',
    check_location: '',
    check_content: '',
    task_order: 0,
    is_active: true
  }
  loadEmailConfigs()
  configDialogVisible.value = true
}

const showEditDialog = (config) => {
  editingConfig.value = config
  configForm.value = {
    task_name: config.task_name,
    node_id: config.node_id,
    completion_system: config.completion_system || 'email_imap',
    importance: config.importance || 'medium',
    is_required: config.is_required,
    completion_status_requirement: config.completion_status_requirement || '',
    email_use_default: config.email_use_default,
    email_config_id: config.email_config_id || '',
    email_filter_keywords: config.email_filter_keywords || '',
    email_folder: config.email_folder || 'INBOX',
    check_location: config.check_location || '',
    check_content: config.check_content || '',
    task_order: config.task_order || 0,
    is_active: config.is_active
  }
  loadEmailConfigs()
  configDialogVisible.value = true
}

const handleSubmit = async () => {
  await configFormRef.value.validate(async (valid) => {
    if (!valid) return
    submitting.value = true
    try {
      if (editingConfig.value) {
        // 更新
        const response = await axios.put(
          `/api/v1/node-tasks/configs/${editingConfig.value.config_id}`,
          configForm.value
        )
        if (response.data.success) {
          ElMessage.success('更新成功')
          configDialogVisible.value = false
          loadConfigs()
        } else {
          ElMessage.error(response.data.message)
        }
      } else {
        // 创建
        const response = await axios.post('/api/v1/node-tasks/configs', {
          ...configForm.value,
          project_id: props.projectId,
          template_id: props.templateId
        })
        if (response.data.success) {
          ElMessage.success('创建成功')
          configDialogVisible.value = false
          loadConfigs()
        } else {
          ElMessage.error(response.data.message)
        }
      }
    } catch (error) {
      ElMessage.error(error.response?.data?.message || '操作失败')
    } finally {
      submitting.value = false
    }
  })
}

const handleDelete = async (config) => {
  try {
    await ElMessageBox.confirm(
      `确定删除任务配置"${config.task_name}"吗？`,
      '删除确认',
      { type: 'warning' }
    )
    const response = await axios.delete(`/api/v1/node-tasks/configs/${config.config_id}`)
    if (response.data.success) {
      ElMessage.success('删除成功')
      loadConfigs()
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 测试匹配
const showTestMatch = async (config) => {
  testMatchConfigId.value = config.config_id
  testMatchDialogVisible.value = true
  testMatchLoading.value = true
  testMatchResult.value = null
  try {
    const response = await axios.post('/api/v1/node-tasks/test-match', {
      config_id: config.config_id,
      limit: 20
    })
    testMatchResult.value = response.data.data
  } catch (error) {
    ElMessage.error('测试匹配失败')
  } finally {
    testMatchLoading.value = false
  }
}

// 自动匹配
const showAutoMatchDialog = () => {
  autoMatchIterationId.value = ''
  autoMatchDialogVisible.value = true
}

const handleAutoMatch = async () => {
  autoMatchLoading.value = true
  try {
    const url = `/api/v1/node-tasks/auto-match/${props.projectId}`
    const params = {}
    if (autoMatchIterationId.value) {
      params.iteration_id = autoMatchIterationId.value
    }
    const response = await axios.post(url, null, { params })
    if (response.data.success) {
      ElMessage.success(response.data.message)
      autoMatchDialogVisible.value = false
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '自动匹配失败')
  } finally {
    autoMatchLoading.value = false
  }
}
</script>

<style scoped>
.node-task-config {
  padding: 0 4px;
}

.toolbar {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}
</style>
