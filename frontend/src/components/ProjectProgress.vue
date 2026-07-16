<template>
  <div class="project-progress">
    <!-- 迭代选择器 -->
    <el-card shadow="never" class="selector-card">
      <div class="selector-row">
        <div class="selector-item">
          <span class="label">选择迭代周期：</span>
          <el-select v-model="selectedInstanceId" placeholder="请选择迭代" style="width: 240px" @change="handleInstanceChange">
            <el-option
              v-for="item in iterationInstances"
              :key="item.instance_id"
              :label="item.period_label"
              :value="item.instance_id"
            />
          </el-select>
        </div>
        <div class="selector-item">
          <el-tag v-if="currentInstance" :type="getStatusType(currentInstance.status)">
            {{ getStatusText(currentInstance.status) }}
          </el-tag>
          <span v-if="currentInstance" class="date-range">
            {{ formatDate(currentInstance.start_date) }} ~ {{ formatDate(currentInstance.end_date) }}
          </span>
        </div>
        <div class="selector-item" v-if="canEdit">
          <el-button type="primary" size="small" :icon="Refresh" @click="autoCreateInstances" :loading="autoCreating">
            自动创建迭代
          </el-button>
          <el-button size="small" @click="loadNodeProgress" :loading="nodeProgressLoading">
            刷新进度
          </el-button>
          <el-button type="warning" size="small" @click="showAutoMatchDialog">
            自动匹配邮件
          </el-button>
        </div>
        <div class="selector-item">
          <el-radio-group v-model="currentLocale" size="small">
            <el-radio-button value="zh-CN">中文</el-radio-button>
            <el-radio-button value="en-US">English</el-radio-button>
          </el-radio-group>
        </div>
      </div>
    </el-card>

    <!-- 迭代统计 -->
    <el-row :gutter="16" class="stats-row" v-if="currentInstance">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-label">邮件总数</div>
            <div class="stat-value">{{ emailStats.total }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-label">{{ getNewCountLabel(currentInstance.schedule_type) }}</div>
            <div class="stat-value">{{ emailStats.newCount }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-label">迭代类型</div>
            <div class="stat-value">{{ getScheduleTypeText(currentInstance.schedule_type) }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-item">
            <div class="stat-label">生成方式</div>
            <div class="stat-value">{{ currentInstance.is_auto_generated ? '自动' : '手动' }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 当前运行的泳道图 -->
    <el-card shadow="never" class="swimlane-progress-card" v-if="currentInstance && templateId">
      <template #header>
        <div class="card-header">
          <span>当前运行的泳道图</span>
          <div style="display: flex; gap: 8px; align-items: center;">
            <el-tag size="small" type="info">{{ currentInstance.period_label }}</el-tag>
            <div class="legend">
              <span class="legend-item"><span class="legend-dot" style="background: #22c55e"></span>已完成</span>
              <span class="legend-item"><span class="legend-dot" style="background: #3b82f6"></span>进行中</span>
              <span class="legend-item"><span class="legend-dot" style="background: #cbd5e1"></span>未开始</span>
              <span class="legend-item"><span class="legend-dot" style="background: #ef4444"></span>已阻塞</span>
            </div>
          </div>
        </div>
      </template>
      <SwimlaneProgressDiagram
        :project-id="projectId"
        :template-id="templateId"
        :locale="currentLocale"
        :node-progress="nodeProgress"
      />
    </el-card>

    <!-- 泳道图节点进度（表格详情） -->
    <el-card shadow="never" class="progress-card" v-if="currentInstance">
      <template #header>
        <div class="card-header">
          <span>泳道图节点进度</span>
          <el-tag size="small" type="info">{{ currentInstance.period_label }}</el-tag>
        </div>
      </template>
      <div v-if="nodeProgress.length === 0" class="empty-text">
        暂无节点进度数据。请先在"泳道图模板配置"中为节点添加任务配置，然后同步邮件并自动匹配。
      </div>
      <el-table v-else :data="nodeProgress" style="width: 100%">
        <el-table-column label="节点名称" min-width="180">
          <template #default="{ row }">
            {{ getNodeTitleText(row.node_title) || row.node_id }}
          </template>
        </el-table-column>
        <el-table-column label="所属角色" width="120">
          <template #default="{ row }">
            {{ getLocalizedText(row.role_name) || row.role_id }}
          </template>
        </el-table-column>
        <el-table-column label="所属阶段" width="120">
          <template #default="{ row }">
            {{ getLocalizedText(row.stage_name) || row.stage_id }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getNodeStatusType(row.status)" size="small">
              {{ getNodeStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="任务进度" width="120">
          <template #default="{ row }">
            <span>{{ row.completed_tasks }}/{{ row.total_tasks }}</span>
          </template>
        </el-table-column>
        <el-table-column label="完成率" width="180">
          <template #default="{ row }">
            <el-progress
              :percentage="row.progress_percentage"
              :status="row.progress_percentage === 100 ? 'success' : ''"
            />
          </template>
        </el-table-column>
        <el-table-column label="任务详情" min-width="260">
          <template #header>
            <div style="display: flex; align-items: center; justify-content: space-between; width: 100%;">
              <span>任务详情</span>
              <el-radio-group v-model="taskFilterMode" size="small">
                <el-radio-button value="all">全部</el-radio-button>
                <el-radio-button value="active">当前配置</el-radio-button>
                <el-radio-button value="historical">历史配置</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <template #default="{ row }">
            <div v-if="getFilteredTasks(row).length > 0" class="task-detail">
              <div v-for="task in getFilteredTasks(row)" :key="task.instance_id" class="task-item">
                <div class="task-main">
                  <el-tag :type="getTaskStatusType(task.status)" size="small">
                    {{ getTaskStatusText(task.status) }}
                  </el-tag>
                  <span class="task-name">{{ task.task_name }}</span>
                  <span v-if="task.actual_end_date" class="task-date">
                    {{ formatDate(task.actual_end_date) }}
                  </span>
                  <el-tag
                    v-if="task.config_is_deleted || !task.config_is_active"
                    size="small"
                    type="info"
                    effect="plain"
                  >
                    历史配置
                  </el-tag>
                  <el-button
                    v-if="canEdit && task.status !== 'completed'"
                    size="small"
                    text
                    type="success"
                    @click="markTaskComplete(task)"
                  >
                    标记完成
                  </el-button>
                </div>
                <div v-if="task.config_name" class="task-config-info">
                  来源配置：{{ task.config_name }}
                </div>
              </div>
            </div>
            <span v-else class="empty-text">无任务</span>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 邮件列表 -->
    <el-card shadow="never" class="email-card" v-if="currentInstance">
      <template #header>
        <div class="card-header">
          <span>关联邮件</span>
          <el-tag size="small" type="info">共 {{ emailStats.total }} 封</el-tag>
        </div>
      </template>
      <div v-if="emails.length === 0" class="empty-text">
        该迭代周期内暂无关联邮件。
      </div>
      <el-table v-else :data="emails" style="width: 100%" height="400">
        <el-table-column prop="subject" label="主题" show-overflow-tooltip />
        <el-table-column prop="sender" label="发件人" width="200" />
        <el-table-column prop="received_time" label="接收时间" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.received_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="collected_at" label="采集时间" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.collected_at) }}
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-if="emailStats.total > 0"
        small
        layout="prev, pager, next"
        :total="emailStats.total"
        :page-size="pageSize"
        v-model:current-page="currentPage"
        @current-change="loadEmails"
      />
    </el-card>

    <!-- 自动匹配对话框 -->
    <el-dialog v-model="autoMatchDialogVisible" title="自动匹配邮件并更新任务状态" width="500px">
      <el-alert
        title="将根据已配置的任务规则，从已采集的邮件中自动匹配并更新任务状态"
        type="info"
        :closable="false"
        style="margin-bottom: 16px"
      />
      <p v-if="currentInstance">
        当前迭代：<el-tag size="small">{{ currentInstance.period_label }}</el-tag>
      </p>
      <template #footer>
        <el-button @click="autoMatchDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="autoMatchLoading" @click="handleAutoMatch">
          开始匹配
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import axios from '../api/axios'
import SwimlaneProgressDiagram from './SwimlaneProgressDiagram.vue'

const props = defineProps({
  projectId: {
    type: String,
    required: true
  },
  templateId: {
    type: String,
    default: ''
  },
  canEdit: {
    type: Boolean,
    default: false
  }
})

const iterationInstances = ref([])
const selectedInstanceId = ref('')
const currentInstance = ref(null)
const nodeInstances = ref([])
const nodeProgress = ref([])
const nodeProgressLoading = ref(false)
const emails = ref([])
const emailStats = ref({ total: 0, newCount: 0 })
const loading = ref(false)
const autoCreating = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)

const autoMatchDialogVisible = ref(false)
const autoMatchLoading = ref(false)

// 任务筛选模式：all / active / historical
const taskFilterMode = ref('all')
const currentLocale = ref('zh-CN') // 语言切换：zh-CN 或 en-US

// 筛选后的任务列表（按节点）
const getFilteredTasks = (row) => {
  if (!row.tasks || row.tasks.length === 0) return []
  if (taskFilterMode.value === 'all') return row.tasks
  if (taskFilterMode.value === 'active') {
    return row.tasks.filter(t => !t.config_is_deleted && t.config_is_active)
  }
  if (taskFilterMode.value === 'historical') {
    return row.tasks.filter(t => t.config_is_deleted || !t.config_is_active)
  }
  return row.tasks
}

// 加载迭代实例列表
const loadIterationInstances = async () => {
  if (!props.templateId) {
    console.log('[ProjectProgress] templateId is empty, skip loading')
    iterationInstances.value = []
    return
  }
  try {
    console.log('[ProjectProgress] Loading instances for:', props.projectId, 'template:', props.templateId)
    const response = await axios.get(`/iteration-instances/project/${props.projectId}`, {
      params: { template_id: props.templateId, limit: 100 }
    })
    console.log('[ProjectProgress] API response:', response.data.success, 'count:', response.data.data?.length)
    if (response.data.success) {
      iterationInstances.value = response.data.data || []
      // 默认选中最近的迭代
      if (iterationInstances.value.length > 0 && !selectedInstanceId.value) {
        selectedInstanceId.value = iterationInstances.value[0].instance_id
        await handleInstanceChange(selectedInstanceId.value)
      }
    }
  } catch (error) {
    console.error('加载迭代实例失败:', error)
  }
}

// 迭代变更
const handleInstanceChange = async (instanceId) => {
  if (!instanceId) {
    currentInstance.value = null
    return
  }
  currentInstance.value = iterationInstances.value.find(i => i.instance_id === instanceId) || null
  await loadNodeProgress()
  await loadEmails()
}

// 加载节点进度
const loadNodeProgress = async () => {
  if (!currentInstance.value || !props.templateId) {
    nodeProgress.value = []
    return
  }
  nodeProgressLoading.value = true
  try {
    const response = await axios.get(
      `/node-tasks/progress/${currentInstance.value.instance_id}/${props.templateId}`
    )
    if (response.data.success) {
      nodeProgress.value = response.data.data || []
    } else {
      nodeProgress.value = []
    }
  } catch (error) {
    console.error('加载节点进度失败:', error)
    nodeProgress.value = []
  } finally {
    nodeProgressLoading.value = false
  }
}

// 获取多语言文本
const getLocalizedText = (fieldValue) => {
  if (!fieldValue) return ''
  let parsed = fieldValue
  if (typeof fieldValue === 'string') {
    try {
      parsed = JSON.parse(fieldValue)
    } catch {
      return fieldValue
    }
  }
  if (typeof parsed !== 'object') return String(fieldValue || '')
  if (currentLocale.value === 'zh-CN') {
    return parsed['zh-CN'] || parsed['zh_CN'] || parsed['en-US'] || parsed['en_US'] || parsed.en || ''
  } else {
    return parsed['en-US'] || parsed['en_US'] || parsed['en'] || parsed['zh-CN'] || parsed['zh_CN'] || ''
  }
}

// 获取节点标题文本
const getNodeTitleText = (title) => {
  return getLocalizedText(title)
}

// 任务状态相关
const getTaskStatusType = (status) => {
  const map = {
    pending: 'info',
    in_progress: 'warning',
    completed: 'success',
    blocked: 'danger',
    cancelled: 'info'
  }
  return map[status] || 'info'
}

const getTaskStatusText = (status) => {
  const map = {
    pending: '待处理',
    in_progress: '进行中',
    completed: '已完成',
    blocked: '已阻塞',
    cancelled: '已取消'
  }
  return map[status] || status
}

// 标记任务完成
const markTaskComplete = async (task) => {
  try {
    const response = await axios.put(
      `/node-tasks/instances/${task.instance_id}/status`,
      { status: 'completed' }
    )
    if (response.data.success) {
      ElMessage.success('任务已标记为完成')
      await loadNodeProgress()
    } else {
      ElMessage.error(response.data.message || '更新失败')
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '更新失败')
  }
}

// 自动匹配对话框
const showAutoMatchDialog = () => {
  autoMatchDialogVisible.value = true
}

const handleAutoMatch = async () => {
  autoMatchLoading.value = true
  try {
    const params = {}
    if (currentInstance.value) {
      params.iteration_id = currentInstance.value.instance_id
    }
    const response = await axios.post(
      `/node-tasks/auto-match/${props.projectId}`,
      null,
      { params }
    )
    if (response.data.success) {
      ElMessage.success(response.data.message)
      autoMatchDialogVisible.value = false
      await loadNodeProgress()
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '自动匹配失败')
  } finally {
    autoMatchLoading.value = false
  }
}

// 加载邮件
const loadEmails = async () => {
  if (!currentInstance.value) return
  try {
    const response = await axios.get(
      `/iteration-instances/${currentInstance.value.instance_id}/emails`,
      { params: { skip: (currentPage.value - 1) * pageSize.value, limit: pageSize.value } }
    )
    if (response.data.success) {
      emails.value = response.data.data || []
      emailStats.value.total = response.data.total || 0
      emailStats.value.newCount = response.data.new_count || 0
    }
  } catch (error) {
    console.error('加载邮件失败:', error)
  }
}

// 自动创建迭代实例
const autoCreateInstances = async () => {
  autoCreating.value = true
  try {
    const response = await axios.post('/iteration-instances/auto-create', {
      project_id: props.projectId,
      template_id: props.templateId || undefined
    })
    if (response.data.success) {
      ElMessage.success(response.data.message || '自动创建完成')
      await loadIterationInstances()
    } else {
      ElMessage.error(response.data.message || '自动创建失败')
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '自动创建失败')
  } finally {
    autoCreating.value = false
  }
}

// 状态映射
const getStatusType = (status) => {
  const map = { planned: 'info', in_progress: 'warning', completed: 'success' }
  return map[status] || 'info'
}

const getStatusText = (status) => {
  const map = { planned: '计划中', in_progress: '进行中', completed: '已完成' }
  return map[status] || status
}

const getNodeStatusType = (status) => {
  const map = {
    planned: 'info',
    active: 'warning',
    completed: 'success',
    blocked: 'danger',
    error: 'danger'
  }
  return map[status] || 'info'
}

const getNodeStatusText = (status) => {
  const map = {
    planned: '未开始',
    active: '进行中',
    completed: '已完成',
    blocked: '已阻塞',
    error: '异常'
  }
  return map[status] || status
}

const getScheduleTypeText = (type) => {
  const map = { monthly: '月度', weekly: '周度', yearly: '年度', custom: '自定义' }
  return map[type] || type
}

const getNewCountLabel = (type) => {
  const map = { monthly: '本月新增', weekly: '本周新增', yearly: '本年新增', custom: '周期内新增' }
  return map[type] || '周期内新增'
}

const formatDate = (dateStr) => {
  if (!dateStr) return 'N/A'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

watch(() => props.projectId, () => {
  selectedInstanceId.value = ''
  currentInstance.value = null
  loadIterationInstances()
})

watch(() => props.templateId, (newVal, oldVal) => {
  console.log('[ProjectProgress] templateId changed:', oldVal, '->', newVal)
  if (newVal !== oldVal) {
    selectedInstanceId.value = ''
    currentInstance.value = null
    iterationInstances.value = []
    emails.value = []
    emailStats.value = { total: 0, newCount: 0 }
    if (newVal) {
      loadIterationInstances()
    }
  }
})

onMounted(() => {
  console.log('[ProjectProgress] Mounted, templateId:', props.templateId, 'projectId:', props.projectId)
  if (props.templateId) {
    loadIterationInstances()
  }
})
</script>

<style scoped>
.project-progress {
  padding: 8px;
}
.selector-card {
  margin-bottom: 16px;
}
.selector-row {
  display: flex;
  align-items: center;
  gap: 24px;
  flex-wrap: wrap;
}
.selector-item {
  display: flex;
  align-items: center;
  gap: 8px;
}
.label {
  font-weight: 500;
  color: #606266;
}
.date-range {
  color: #909399;
  font-size: 13px;
}
.stats-row {
  margin-bottom: 16px;
}
.stat-item {
  text-align: center;
  padding: 8px 0;
}
.stat-label {
  font-size: 13px;
  color: #909399;
  margin-bottom: 8px;
}
.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
}
.progress-card,
.email-card,
.swimlane-progress-card {
  margin-bottom: 16px;
}

.legend {
  display: flex;
  gap: 12px;
  align-items: center;
  font-size: 12px;
  color: #606266;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.legend-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  display: inline-block;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.empty-text {
  text-align: center;
  color: #909399;
  padding: 40px 0;
}

.task-detail {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.task-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 6px 0;
  border-bottom: 1px solid #f0f0f0;
}

.task-item:last-child {
  border-bottom: none;
}

.task-main {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
}

.task-name {
  font-size: 13px;
  color: #303133;
}

.task-date {
  font-size: 12px;
  color: #909399;
}

.task-config-info {
  font-size: 11px;
  color: #909399;
  padding-left: 2px;
}
</style>
