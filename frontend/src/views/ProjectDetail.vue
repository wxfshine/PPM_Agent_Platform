<template>
  <div class="project-detail">
    <!-- 返回按钮 -->
    <div class="back-nav">
      <el-button text :icon="ArrowLeft" @click="goBack">返回项目列表</el-button>
    </div>

    <!-- 调试信息 -->
    <el-alert
      v-if="userStore.isAdmin"
      title="当前用户: 管理员 (Admin) - 拥有所有权限"
      type="success"
      :closable="false"
      show-icon
      style="margin-bottom: 16px;"
    />
    <el-alert
      v-else-if="userStore.isPM"
      title="当前用户: 项目经理 (PM) - 可以管理项目"
      type="warning"
      :closable="false"
      show-icon
      style="margin-bottom: 16px;"
    />
    <el-alert
      v-else
      :title="`当前用户: 成员 - 仅可查看 (角色: ${userStore.userRole || '未知'})`"
      type="info"
      :closable="false"
      show-icon
      style="margin-bottom: 16px;"
    />

    <!-- 项目基本信息 -->
    <el-card class="info-card" shadow="never" v-loading="loading">
      <template #header>
        <div class="card-header">
          <div class="header-left">
            <h2>{{ project?.project_name }}</h2>
            <el-tag :type="getStatusType(project?.status)" size="small">
              {{ getStatusText(project?.status) }}
            </el-tag>
          </div>
          <div class="header-right" v-if="canManage">
            <el-button type="primary" size="small" :icon="Edit" @click="handleEdit">
              编辑项目
            </el-button>
          </div>
        </div>
      </template>

      <el-descriptions :column="3" border>
        <el-descriptions-item label="项目ID">{{ project?.project_id }}</el-descriptions-item>
        <el-descriptions-item label="负责人">{{ project?.owner }}</el-descriptions-item>
        <el-descriptions-item label="TFS项目">{{ project?.tfs_project || 'N/A' }}</el-descriptions-item>
        <el-descriptions-item label="创建时间">{{ formatDate(project?.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="更新时间">{{ formatDate(project?.updated_at) }}</el-descriptions-item>
        <el-descriptions-item label="描述" :span="3">
          {{ project?.project_desc || project?.description || '暂无描述' }}
        </el-descriptions-item>
      </el-descriptions>

      <!-- 邮箱配置信息 -->
      <div v-if="hasEmailConfig" class="email-info-section" style="margin-top: 16px; padding-top: 16px; border-top: 1px solid #eee;">
        <div style="font-weight: 500; margin-bottom: 12px;">邮箱配置</div>
        <el-descriptions :column="3" border size="small">
          <el-descriptions-item label="邮箱地址">{{ emailConfigForm.email_address }}</el-descriptions-item>
          <el-descriptions-item label="协议类型">
            <el-tag v-if="emailConfigForm.ews_enabled" size="small" type="success" style="margin-right: 4px;">EWS</el-tag>
            <el-tag v-if="emailConfigForm.imap_enabled" size="small" type="warning">IMAP</el-tag>
            <span v-if="!emailConfigForm.ews_enabled && !emailConfigForm.imap_enabled" style="color: #909399;">未配置</span>
          </el-descriptions-item>
          <el-descriptions-item label="自动同步">
            <el-tag :type="emailConfigForm.is_auto_sync ? 'success' : 'info'" size="small">
              {{ emailConfigForm.is_auto_sync ? `每${emailConfigForm.sync_interval_minutes}分钟` : '未开启' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="同步状态">
            <el-tag :type="getSyncStatusType(emailConfigForm.sync_status)" size="small">
              {{ getSyncStatusText(emailConfigForm.sync_status) }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="最后同步">{{ formatDate(emailConfigForm.last_sync_time) }}</el-descriptions-item>
          <el-descriptions-item label="邮件服务器">
            {{ emailConfigForm.ews_enabled ? (emailConfigForm.ews_server || 'N/A') : (emailConfigForm.imap_server || 'N/A') }}
          </el-descriptions-item>
        </el-descriptions>
      </div>

      <!-- 泳道图选择器 -->
      <div class="swimlane-selector" style="margin-top: 16px; padding-top: 16px; border-top: 1px solid #eee;">
        <span class="label" style="font-weight: 500; margin-right: 12px;">当前泳道图：</span>
        <el-select v-model="selectedTemplateId" placeholder="选择泳道图" style="width: 300px;" @change="handleTemplateChange">
          <el-option
            v-for="tpl in swimlaneTemplates"
            :key="tpl.template_id"
            :label="getTemplateName(tpl)"
            :value="tpl.template_id"
          >
            <div style="display: flex; justify-content: space-between; align-items: center;">
              <span>{{ getTemplateName(tpl) }}</span>
              <el-tag size="small" type="info">{{ getScheduleTypeShort(tpl.schedule_type) }}</el-tag>
            </div>
          </el-option>
        </el-select>
        <el-button v-if="canManage" type="primary" size="small" :icon="Plus" @click="goToCreateTemplate" style="margin-left: 12px;">
          新建泳道图
        </el-button>
        <el-button v-if="canManage && selectedTemplateId" type="success" size="small" :icon="CopyDocument" @click="goToCopyTemplate" style="margin-left: 8px;">
          从现有模板创建
        </el-button>
      </div>
    </el-card>

    <!-- 功能标签页 -->
    <el-card class="tabs-card" shadow="never">
      <el-tabs v-model="activeTab">
        <!-- 泳道图可视化 -->
        <el-tab-pane label="泳道图" name="visualization">
          <swimlane-visualization
            :project-id="projectId"
            :template-id="templateId"
            :can-edit="canManage"
            @config-updated="handleConfigUpdated"
          />
        </el-tab-pane>

        <!-- 项目实际进度 -->
        <el-tab-pane label="项目实际进度" name="progress">
          <project-progress
            :project-id="projectId"
            :template-id="templateId"
            :can-edit="canManage"
          />
        </el-tab-pane>

        <!-- 迭代计划配置 -->
        <el-tab-pane label="迭代计划配置" name="iteration">
          <iteration-schedule
            :project-id="projectId"
            :can-edit="canManage"
            @refresh="loadProject"
          />
        </el-tab-pane>

        <!-- 泳道图模板配置 -->
        <el-tab-pane label="泳道图模板配置" name="swimlane">
          <swimlane-template
            :project-id="projectId"
            :template-id="templateId"
            :templates="swimlaneTemplates"
            :can-edit="canManage"
            @updated="loadSwimlaneTemplates"
            @deleted="handleTemplateDeleted"
          />
        </el-tab-pane>

        <!-- 项目成员 -->
        <el-tab-pane label="项目成员" name="members">
          <project-members
            :project-id="projectId"
            :can-manage="canManage"
          />
        </el-tab-pane>
      </el-tabs>
    </el-card>
  <!-- 编辑项目弹窗 -->
  <el-dialog
    v-model="editDialogVisible"
    title="编辑项目"
    width="600px"
    :close-on-click-modal="false"
    @close="handleEditClose"
  >
    <el-form :model="editForm" label-width="120px" :rules="editRules" ref="editFormRef">
      <!-- 基本信息 -->
      <el-form-item label="项目名称" prop="project_name">
        <el-input v-model="editForm.project_name" placeholder="请输入项目名称" />
      </el-form-item>
      <el-form-item label="负责人" prop="owner">
        <el-input v-model="editForm.owner" placeholder="请输入负责人" />
      </el-form-item>
      <el-form-item label="TFS项目">
        <el-input v-model="editForm.tfs_project" placeholder="请输入TFS项目" />
      </el-form-item>
      <el-form-item label="描述">
        <el-input v-model="editForm.description" type="textarea" :rows="3" placeholder="请输入项目描述" />
      </el-form-item>

      <!-- 邮箱配置 -->
      <el-divider content-position="left">邮箱配置</el-divider>

      <el-form-item label="邮箱地址">
        <el-input v-model="emailConfigForm.email_address" placeholder="请输入邮箱地址" />
      </el-form-item>
      <el-form-item label="邮箱密码">
        <el-input v-model="emailConfigForm.email_password" type="password" placeholder="请输入邮箱密码（留空表示不修改）" show-password />
      </el-form-item>

      <!-- IMAP 协议配置 -->
      <el-divider content-position="left">
        <el-checkbox v-model="emailConfigForm.imap_enabled">IMAP 协议</el-checkbox>
      </el-divider>

      <template v-if="emailConfigForm.imap_enabled">
        <el-form-item label="IMAP服务器">
          <el-select v-model="emailConfigForm.imap_server" @change="handleImapPresetChange" filterable>
            <el-option label="企业自建邮箱 (mail.cmgos.com, 端口143)" value="mail.cmgos.com" />
            <el-option label="Outlook (outlook.office365.com, 端口993)" value="outlook.office365.com" />
            <el-option label="QQ邮箱 (imap.qq.com, 端口993)" value="imap.qq.com" />
            <el-option label="163邮箱 (imap.163.com, 端口993)" value="imap.163.com" />
          </el-select>
        </el-form-item>
        <el-form-item label="IMAP端口">
          <el-input-number v-model="emailConfigForm.imap_port" :min="1" :max="65535" />
        </el-form-item>
        <el-form-item label="使用SSL">
          <el-switch v-model="emailConfigForm.use_ssl" />
        </el-form-item>
      </template>

      <!-- EWS 协议配置 -->
      <el-divider content-position="left">
        <el-checkbox v-model="emailConfigForm.ews_enabled">EWS 协议（Exchange Web Services）</el-checkbox>
      </el-divider>

      <template v-if="emailConfigForm.ews_enabled">
        <el-form-item label="EWS服务器">
          <el-select v-model="emailConfigForm.ews_server" filterable>
            <el-option label="企业自建邮箱 (mail.cmgos.com)" value="mail.cmgos.com" />
            <el-option label="Outlook (outlook.office365.com)" value="outlook.office365.com" />
          </el-select>
        </el-form-item>
        <div style="margin-left: 120px; color: #909399; font-size: 12px; margin-bottom: 12px;">
          EWS协议通过HTTP/HTTPS访问，适合VPN环境下使用。程序会优先尝试EWS，失败后再尝试IMAP。
        </div>
      </template>

      <!-- 自动同步设置 -->
      <el-divider content-position="left">自动同步设置</el-divider>

      <el-form-item label="开启自动同步">
        <el-switch v-model="emailConfigForm.is_auto_sync" />
      </el-form-item>
      <el-form-item label="同步间隔" v-if="emailConfigForm.is_auto_sync">
        <el-select v-model="emailConfigForm.sync_interval_minutes">
          <el-option label="每5分钟" :value="5" />
          <el-option label="每15分钟" :value="15" />
          <el-option label="每30分钟" :value="30" />
          <el-option label="每1小时" :value="60" />
        </el-select>
      </el-form-item>

      <!-- 同步状态 -->
      <div v-if="emailConfigForm.sync_status" class="sync-status">
        <el-tag :type="getSyncStatusType(emailConfigForm.sync_status)">
          {{ getSyncStatusText(emailConfigForm.sync_status) }}
        </el-tag>
        <span v-if="emailConfigForm.last_sync_time" class="sync-time">
          最后同步: {{ formatDate(emailConfigForm.last_sync_time) }}
        </span>
        <el-button v-if="canManage" type="primary" size="small" @click="triggerSync" :loading="syncing">
          立即同步
        </el-button>
      </div>
    </el-form>

    <template #footer>
      <el-button @click="handleEditClose">取消</el-button>
      <el-button type="primary" @click="handleSave" :loading="saving">保存</el-button>
    </template>
  </el-dialog>

  <!-- 泳道图创建向导 -->
  <swimlane-wizard
    v-model="wizardVisible"
    :project-id="projectId"
    @created="handleWizardCreated"
  />

  <!-- 从现有模板复制向导 -->
  <swimlane-wizard
    v-model="copyWizardVisible"
    :project-id="projectId"
    :source-template-id="selectedTemplateId"
    @created="handleWizardCreated"
  />
</div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowLeft, Edit, Plus, CopyDocument } from '@element-plus/icons-vue'
import { useUserStore } from '../stores/user'
import axios from '../api/axios'
import IterationSchedule from '../components/IterationSchedule.vue'
import SwimlaneTemplate from '../components/SwimlaneTemplate.vue'
import NodeTaskConfig from '../components/NodeTaskConfig.vue'
import ProjectMembers from '../components/ProjectMembers.vue'
import SwimlaneVisualization from '../components/SwimlaneVisualization.vue'
import ProjectProgress from '../components/ProjectProgress.vue'
import SwimlaneWizard from '../components/SwimlaneWizard.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const projectId = computed(() => route.params.id)
const project = ref(null)
const loading = ref(false)
const activeTab = ref('visualization')

// 泳道图模板列表
const swimlaneTemplates = ref([])
const selectedTemplateId = ref('')
const currentTemplate = ref(null)

// 泳道图创建向导
const wizardVisible = ref(false)
const copyWizardVisible = ref(false)

// 编辑相关
const editDialogVisible = ref(false)
const editFormRef = ref(null)
const saving = ref(false)
const syncing = ref(false)

// 编辑表单
const editForm = ref({
  project_name: '',
  owner: '',
  tfs_project: '',
  description: ''
})

// 编辑表单验证规则
const editRules = ref({
  project_name: [
    { required: true, message: '请输入项目名称', trigger: 'blur' }
  ],
  owner: [
    { required: true, message: '请输入负责人', trigger: 'blur' }
  ]
})

// 邮箱配置表单
const emailConfigForm = ref({
  email_address: '',
  email_password: '',
  // IMAP配置
  imap_enabled: false,
  imap_server: '',
  imap_port: 993,
  use_ssl: true,
  // EWS配置
  ews_enabled: false,
  ews_server: '',
  // 通用配置
  is_default: true,
  is_auto_sync: false,
  sync_interval_minutes: 5,
  sync_folders: ['INBOX'],
  sync_status: '',
  last_sync_time: null,
  last_sync_error: null
})

// 当前选中的模板ID（供子组件使用）
const templateId = computed(() => selectedTemplateId.value)

// 权限控制
const canManage = computed(() => {
  if (userStore.isAdmin) return true
  if (userStore.isPM) return true
  return false
})

// 是否已配置邮箱
const hasEmailConfig = computed(() => {
  return !!emailConfigForm.value.email_address
})

// 加载泳道图模板列表
const loadSwimlaneTemplates = async () => {
  try {
    const response = await axios.get(`/swimlane/templates/project/${projectId.value}`)
    if (response.data.success) {
      let templates = response.data.data || []
      templates = templates.map(t => {
        if (typeof t.template_name === 'string') {
          try {
            t.template_name = JSON.parse(t.template_name)
          } catch (e) {
            t.template_name = { 'zh-CN': t.template_name, 'en-US': t.template_name }
          }
        }
        if (!t.template_name || typeof t.template_name !== 'object') {
          t.template_name = { 'zh-CN': t.template_id, 'en-US': t.template_id }
        }
        return t
      })
      swimlaneTemplates.value = templates
      // 默认选中第一个
      if (swimlaneTemplates.value.length > 0 && !selectedTemplateId.value) {
        selectedTemplateId.value = swimlaneTemplates.value[0].template_id
        currentTemplate.value = swimlaneTemplates.value[0]
      }
    }
  } catch (error) {
    console.error('加载泳道图模板失败:', error)
  }
}

// 泳道图模板切换
const handleTemplateChange = (templateId) => {
  currentTemplate.value = swimlaneTemplates.value.find(t => t.template_id === templateId) || null
  console.log('[ProjectDetail] Template changed to:', templateId, 'selectedTemplateId:', selectedTemplateId.value)
}

// 跳转创建泳道图
const goToCreateTemplate = () => {
  wizardVisible.value = true
}

// 从现有模板创建
const goToCopyTemplate = () => {
  if (!selectedTemplateId.value) {
    ElMessage.warning('请先选择一个泳道图模板')
    return
  }
  copyWizardVisible.value = true
}

// 泳道图创建成功回调
const handleWizardCreated = async () => {
  wizardVisible.value = false
  copyWizardVisible.value = false
  ElMessage.success('泳道图创建成功')
  // 重新加载模板列表
  await loadSwimlaneTemplates()
}

// 泳道图模板删除回调
const handleTemplateDeleted = async (templateId) => {
  // 如果删除的是当前选中的模板，选中第一个
  if (selectedTemplateId.value === templateId) {
    selectedTemplateId.value = ''
    currentTemplate.value = null
  }
  await loadSwimlaneTemplates()
}

// 迭代类型简短显示
const getScheduleTypeShort = (type) => {
  const map = { monthly: '月度', weekly: '周度', yearly: '年度', custom: '自定义' }
  return map[type] || 'N/A'
}

// 获取模板名称（兼容 zh-CN / zh_CN 两种格式）
const getTemplateName = (tpl) => {
  if (!tpl) return ''
  const name = tpl.template_name
  if (!name) return tpl.template_id
  if (typeof name === 'string') {
    try {
      const parsed = JSON.parse(name)
      return parsed['zh-CN'] || parsed['zh_CN'] || parsed['en-US'] || parsed['en_US'] || tpl.template_id
    } catch (e) {
      return name
    }
  }
  if (typeof name === 'object') {
    return name['zh-CN'] || name['zh_CN'] || name['en-US'] || name['en_US'] || tpl.template_id
  }
  return tpl.template_id
}

// 加载项目详情
const loadProject = async () => {
  loading.value = true
  try {
    const response = await axios.get(`/projects/${projectId.value}`)
    if (response.data.success) {
      // API 返回嵌套结构 {project: {...}, iterations: [...], ...}
      project.value = response.data.data.project || response.data.data
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error) {
    ElMessage.error('获取项目详情失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 加载邮箱配置
const loadEmailConfig = async () => {
  try {
    const response = await axios.get(`/projects/${projectId.value}/email-configs/default`)
    if (response.data.success) {
      const config = response.data.data
      emailConfigForm.value = {
        config_id: config.config_id,
        email_address: config.email_address || '',
        email_password: '',
        imap_enabled: config.imap_enabled !== false,
        imap_server: config.imap_server || '',
        imap_port: config.imap_port || 993,
        use_ssl: config.use_ssl !== false,
        ews_enabled: config.ews_enabled === true,
        ews_server: config.ews_server || '',
        is_default: config.is_default || false,
        is_auto_sync: config.is_auto_sync || false,
        sync_interval_minutes: config.sync_interval_minutes || 5,
        sync_folders: config.sync_folders || ['INBOX'],
        sync_status: config.last_sync_status || '',
        last_sync_time: config.last_sync_time,
        last_sync_error: config.last_sync_error
      }
    }
  } catch (error) {
    console.log('No email config found')
  }
}

// 状态处理
const getStatusType = (status) => {
  const typeMap = {
    'active': 'success',
    'paused': 'warning',
    'closed': 'info',
    'archived': 'danger'
  }
  return typeMap[status] || 'info'
}

const getStatusText = (status) => {
  const textMap = {
    'active': '进行中',
    'paused': '已暂停',
    'closed': '已关闭',
    'archived': '已归档'
  }
  return textMap[status] || status
}

// 同步状态处理
const getSyncStatusType = (status) => {
  const typeMap = {
    'idle': 'info',
    'syncing': 'warning',
    'success': 'success',
    'failed': 'danger',
    'disabled': 'info'
  }
  return typeMap[status] || 'info'
}

const getSyncStatusText = (status) => {
  const textMap = {
    'idle': '未同步',
    'syncing': '同步中',
    'success': '同步成功',
    'failed': '同步失败',
    'disabled': '已禁用'
  }
  return textMap[status] || status
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return 'N/A'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

// 编辑项目
const handleEdit = async () => {
  await loadEmailConfig()
  const proj = project.value?.project || project.value || {}
  editForm.value = {
    project_name: proj.project_name || '',
    owner: proj.owner || '',
    tfs_project: proj.tfs_project || '',
    description: proj.project_desc || proj.description || ''
  }
  editDialogVisible.value = true
}

// 编辑关闭
const handleEditClose = () => {
  editDialogVisible.value = false
  editForm.value = {
    project_name: '',
    owner: '',
    tfs_project: '',
    description: ''
  }
  emailConfigForm.value = {
    email_address: '',
    email_password: '',
    imap_enabled: false,
    imap_server: '',
    imap_port: 993,
    use_ssl: true,
    ews_enabled: false,
    ews_server: '',
    is_default: true,
    is_auto_sync: false,
    sync_interval_minutes: 5,
    sync_folders: ['INBOX'],
    sync_status: '',
    last_sync_time: null,
    last_sync_error: null
  }
}

// IMAP预设变更
const handleImapPresetChange = (val) => {
  if (val === 'custom') return
  emailConfigForm.value.imap_server = val
  const presetMap = {
    'mail.cmgos.com': { port: 143, ssl: false },
    'outlook.office365.com': { port: 993, ssl: true },
    'imap.qq.com': { port: 993, ssl: true },
    'imap.163.com': { port: 993, ssl: true }
  }
  const preset = presetMap[val]
  if (preset) {
    emailConfigForm.value.imap_port = preset.port
    emailConfigForm.value.use_ssl = preset.ssl
  }
}

// EWS预设变更
const handleEwsPresetChange = (val) => {
  if (val === 'custom') return
  emailConfigForm.value.ews_server = val
}

// 保存
const handleSave = async () => {
  if (editFormRef.value) {
    await editFormRef.value.validate().catch(() => {})
  }

  saving.value = true
  try {
    // 保存邮箱配置
    if (emailConfigForm.value.email_address) {
      // 至少需要选择一种协议
      if (!emailConfigForm.value.imap_enabled && !emailConfigForm.value.ews_enabled) {
        ElMessage.warning('请至少选择一种邮箱读取方式（IMAP或EWS）')
        saving.value = false
        return
      }

      const payload = {
        email_address: emailConfigForm.value.email_address,
        imap_server: emailConfigForm.value.imap_enabled ? emailConfigForm.value.imap_server : null,
        imap_port: emailConfigForm.value.imap_port,
        use_ssl: emailConfigForm.value.use_ssl,
        imap_enabled: emailConfigForm.value.imap_enabled,
        ews_server: emailConfigForm.value.ews_enabled ? emailConfigForm.value.ews_server : null,
        ews_enabled: emailConfigForm.value.ews_enabled,
        is_default: emailConfigForm.value.is_default,
        is_active: true,
        is_auto_sync: emailConfigForm.value.is_auto_sync,
        sync_interval_minutes: emailConfigForm.value.sync_interval_minutes,
        sync_folders: emailConfigForm.value.sync_folders
      }

      // 仅在有密码输入时才传递密码
      if (emailConfigForm.value.email_password) {
        payload.email_password = emailConfigForm.value.email_password
      }

      // 如果已有配置则更新，否则创建
      if (emailConfigForm.value.config_id) {
        await axios.patch(
          `/projects/${projectId.value}/email-configs/${emailConfigForm.value.config_id}`,
          payload
        )
      } else {
        if (!payload.email_password) {
          ElMessage.warning('首次创建邮箱配置需要填写密码')
          saving.value = false
          return
        }
        await axios.post(
          `/projects/${projectId.value}/email-configs`,
          payload
        )
      }
    }

    ElMessage.success('保存成功')
    editDialogVisible.value = false
    await loadProject()
    await loadEmailConfig()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '保存失败')
  } finally {
    saving.value = false
  }
}

// 立即同步（编辑弹窗内：先保存配置再同步）
const triggerSync = async () => {
  syncing.value = true
  try {
    // 如果在编辑弹窗中且填写了邮箱，先保存配置
    if (editDialogVisible.value && emailConfigForm.value.email_address) {
      if (!emailConfigForm.value.imap_enabled && !emailConfigForm.value.ews_enabled) {
        ElMessage.warning('请至少选择一种邮箱读取方式（IMAP或EWS）')
        syncing.value = false
        return
      }
      if (!emailConfigForm.value.config_id && !emailConfigForm.value.email_password) {
        ElMessage.warning('首次创建邮箱配置需要填写密码并先保存')
        syncing.value = false
        return
      }

      // 先保存配置
      const payload = {
        email_address: emailConfigForm.value.email_address,
        imap_server: emailConfigForm.value.imap_enabled ? emailConfigForm.value.imap_server : null,
        imap_port: emailConfigForm.value.imap_port,
        use_ssl: emailConfigForm.value.use_ssl,
        imap_enabled: emailConfigForm.value.imap_enabled,
        ews_server: emailConfigForm.value.ews_enabled ? emailConfigForm.value.ews_server : null,
        ews_enabled: emailConfigForm.value.ews_enabled,
        is_default: emailConfigForm.value.is_default,
        is_active: true,
        is_auto_sync: emailConfigForm.value.is_auto_sync,
        sync_interval_minutes: emailConfigForm.value.sync_interval_minutes,
        sync_folders: emailConfigForm.value.sync_folders
      }
      if (emailConfigForm.value.email_password) {
        payload.email_password = emailConfigForm.value.email_password
      }
      if (emailConfigForm.value.config_id) {
        await axios.patch(
          `/projects/${projectId.value}/email-configs/${emailConfigForm.value.config_id}`,
          payload
        )
      } else {
        await axios.post(
          `/projects/${projectId.value}/email-configs`,
          payload
        )
      }
      await loadEmailConfig()
    }

    const response = await axios.post(`/projects/${projectId.value}/email-configs/default/sync`)
    if (response.data.success) {
      const data = response.data.data || {}
      const msg = response.data.message || '同步成功'
      if (data.error_count && data.error_count > 0 && data.synced_count === 0) {
        ElMessage.warning(msg)
      } else if (data.error_count && data.error_count > 0) {
        ElMessage.warning(msg)
      } else {
        ElMessage.success(msg)
      }
      await loadEmailConfig()
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '同步失败')
  } finally {
    syncing.value = false
  }
}

// 返回
const goBack = () => {
  router.push('/projects')
}

// 配置更新处理
const handleConfigUpdated = () => {
  ElMessage.success('节点任务配置已更新')
}

onMounted(() => {
  loadProject()
  loadSwimlaneTemplates()
  loadEmailConfig()
})
</script>

<style scoped>
.project-detail {
  padding: 20px;
  background: var(--gradient-blue);
  min-height: 100vh;
}

.back-nav {
  margin-bottom: 20px;
}

.back-nav :deep(.el-button) {
  color: var(--text-secondary);
}

.back-nav :deep(.el-button:hover) {
  color: var(--accent);
}

.info-card {
  margin-bottom: 20px;
  background-color: var(--bg-card);
  border: 1px solid var(--border-color);
}

.info-card :deep(.el-card__header) {
  background: linear-gradient(90deg, var(--bg-secondary) 0%, var(--bg-card) 100%);
  border-bottom: 1px solid var(--border-color);
}

.info-card :deep(.el-descriptions__label) {
  background-color: var(--bg-tertiary);
  color: var(--text-secondary);
  font-weight: 600;
}

.info-card :deep(.el-descriptions__content) {
  background-color: var(--bg-card);
  color: var(--text-primary);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.header-left h2 {
  margin: 0;
  font-size: 20px;
  color: var(--text-primary);
  font-weight: 600;
}

.tabs-card {
  min-height: 600px;
  background-color: var(--bg-card);
  border: 1px solid var(--border-color);
}

.tabs-card :deep(.el-tabs__header) {
  margin-bottom: 20px;
  border-bottom: 1px solid var(--border-color);
}

.tabs-card :deep(.el-tabs__item) {
  color: var(--text-muted);
}

.tabs-card :deep(.el-tabs__item:hover) {
  color: var(--text-secondary);
}

.tabs-card :deep(.el-tabs__item.is-active) {
  color: var(--accent);
  font-weight: 600;
}

.tabs-card :deep(.el-tabs__active-bar) {
  background-color: var(--accent);
}

.tabs-card :deep(.el-tab-pane) {
  color: var(--text-primary);
}

/* 深色主题适配 - Alert 组件 */
:deep(.el-alert--success) {
  background-color: rgba(0, 230, 118, 0.1);
  border-color: rgba(0, 230, 118, 0.3);
  color: #00e676;
}

:deep(.el-alert--warning) {
  background-color: rgba(255, 179, 0, 0.1);
  border-color: rgba(255, 179, 0, 0.3);
  color: #ffb300;
}

.sync-status {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 16px;
  padding: 12px;
  background-color: var(--bg-tertiary);
  border-radius: 8px;
}

.sync-time {
  font-size: 12px;
  color: var(--text-muted);
}

:deep(.el-alert--info) {
  background-color: rgba(0, 212, 255, 0.1);
  border-color: rgba(0, 212, 255, 0.3);
  color: #00d4ff;
}

:deep(.el-alert__title) {
  color: inherit;
}

/* 深色主题适配 - Card 组件 */
:deep(.el-card) {
  background-color: var(--bg-card);
  border-color: var(--border-color);
  color: var(--text-primary);
}

:deep(.el-card__header) {
  border-bottom-color: var(--border-color);
  color: var(--text-primary);
}

/* 深色主题适配 - Tabs 组件 */
:deep(.el-tabs__nav-wrap::after) {
  background-color: var(--border-color);
}

/* 深色主题适配 - Tag 组件 */
:deep(.el-tag--success) {
  background-color: rgba(0, 230, 118, 0.15);
  border-color: rgba(0, 230, 118, 0.4);
  color: #00e676;
}

:deep(.el-tag--warning) {
  background-color: rgba(255, 179, 0, 0.15);
  border-color: rgba(255, 179, 0, 0.4);
  color: #ffb300;
}

:deep(.el-tag--info) {
  background-color: rgba(168, 192, 255, 0.15);
  border-color: rgba(168, 192, 255, 0.4);
  color: #a8c0ff;
}

:deep(.el-tag--danger) {
  background-color: rgba(255, 23, 68, 0.15);
  border-color: rgba(255, 23, 68, 0.4);
  color: #ff1744;
}
</style>
