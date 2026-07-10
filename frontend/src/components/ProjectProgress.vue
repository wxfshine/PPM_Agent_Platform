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
            <div class="stat-label">本周/月/年新增</div>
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

    <!-- 泳道图进度展示（简化版：节点状态列表） -->
    <el-card shadow="never" class="progress-card" v-if="currentInstance">
      <template #header>
        <div class="card-header">
          <span>泳道图节点进度</span>
          <el-tag size="small" type="info">{{ currentInstance.period_label }}</el-tag>
        </div>
      </template>
      <div v-if="nodeInstances.length === 0" class="empty-text">
        暂无节点实例数据，请先在"迭代计划配置"中配置并生成迭代。
      </div>
      <el-table v-else :data="nodeInstances" style="width: 100%">
        <el-table-column prop="node_name" label="节点名称" />
        <el-table-column prop="role_name" label="负责角色" />
        <el-table-column prop="stage_name" label="所属阶段" />
        <el-table-column prop="status" label="状态">
          <template #default="scope">
            <el-tag :type="getNodeStatusType(scope.row.status)">
              {{ getNodeStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="actual_start_time" label="实际开始">
          <template #default="scope">
            {{ formatDate(scope.row.actual_start_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="actual_end_time" label="实际结束">
          <template #default="scope">
            {{ formatDate(scope.row.actual_end_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="completed_count" label="进度">
          <template #default="scope">
            <el-progress
              :percentage="scope.row.total_count > 0 ? Math.round((scope.row.completed_count / scope.row.total_count) * 100) : 0"
              :status="scope.row.completed_count >= scope.row.total_count ? 'success' : ''"
            />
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
  </div>
</template>

<script setup>
import { ref, watch, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import axios from 'axios'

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
const emails = ref([])
const emailStats = ref({ total: 0, newCount: 0 })
const loading = ref(false)
const autoCreating = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)

// 加载迭代实例列表
const loadIterationInstances = async () => {
  if (!props.templateId) {
    console.log('[ProjectProgress] templateId is empty, skip loading')
    iterationInstances.value = []
    return
  }
  try {
    console.log('[ProjectProgress] Loading instances for:', props.projectId, 'template:', props.templateId)
    const response = await axios.get(`/api/v1/iteration-instances/project/${props.projectId}`, {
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
  await loadNodeInstances(instanceId)
  await loadEmails()
}

// 加载节点实例（简化：目前展示为空，后续可从后端获取）
const loadNodeInstances = async (instanceId) => {
  // TODO: 实现节点实例查询API
  nodeInstances.value = []
}

// 加载邮件
const loadEmails = async () => {
  if (!currentInstance.value) return
  try {
    const response = await axios.get(
      `/api/v1/iteration-instances/${currentInstance.value.instance_id}/emails`,
      { params: { skip: (currentPage.value - 1) * pageSize.value, limit: pageSize.value } }
    )
    if (response.data.success) {
      emails.value = response.data.data || []
      emailStats.value.total = response.data.total || 0
    }
  } catch (error) {
    console.error('加载邮件失败:', error)
  }
}

// 自动创建迭代实例
const autoCreateInstances = async () => {
  autoCreating.value = true
  try {
    const response = await axios.post('/api/v1/iteration-instances/auto-create', {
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
.email-card {
  margin-bottom: 16px;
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
</style>
