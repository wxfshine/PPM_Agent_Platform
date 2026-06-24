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
          {{ project?.description || '暂无描述' }}
        </el-descriptions-item>
      </el-descriptions>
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

        <!-- 迭代计划配置 -->
        <el-tab-pane label="迭代计划配置" name="iteration">
          <iteration-schedule 
            :project-id="projectId" 
            :can-edit="canManage"
            @refresh="loadProject"
          />
        </el-tab-pane>

        <!-- 泳道图模板列表 -->
        <el-tab-pane label="泳道图模板" name="swimlane">
          <swimlane-template
            :project-id="projectId"
            :can-edit="canManage"
          />
        </el-tab-pane>

        <!-- 节点任务列表 -->
        <el-tab-pane label="节点任务列表" name="tasks">
          <node-task-config
            :project-id="projectId"
            :can-edit="canManage"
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
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Edit } from '@element-plus/icons-vue'
import { useUserStore } from '../stores/user'
import axios from 'axios'
import IterationSchedule from '../components/IterationSchedule.vue'
import SwimlaneTemplate from '../components/SwimlaneTemplate.vue'
import NodeTaskConfig from '../components/NodeTaskConfig.vue'
import ProjectMembers from '../components/ProjectMembers.vue'
import SwimlaneVisualization from '../components/SwimlaneVisualization.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const projectId = computed(() => route.params.id)
const project = ref(null)
const loading = ref(false)
const activeTab = ref('visualization')

// 模板ID（默认使用项目第一个模板）
const templateId = computed(() => {
  // 这里简化处理，实际应该从后端获取
  return `${projectId.value}_template_01`
})

// 权限控制 - 所有登录用户都能查看，但只有Admin/PM能编辑
const canManage = computed(() => {
  console.log('Permission check:', {
    userRole: userStore.userRole,
    isAdmin: userStore.isAdmin,
    isPM: userStore.isPM,
    role: userStore.userInfo?.role,
    role_level: userStore.userInfo?.role_level
  })
  // Admin 可以管理所有项目
  if (userStore.isAdmin) return true
  // PM 可以管理自己的项目
  if (userStore.isPM) return true
  // 其他用户只能查看
  return false
})

// 加载项目详情
const loadProject = async () => {
  loading.value = true
  try {
    const response = await axios.get(`/api/v1/projects/${projectId.value}`)
    if (response.data.success) {
      project.value = response.data.data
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

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return 'N/A'
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN')
}

// 编辑项目
const handleEdit = () => {
  ElMessage.info('编辑项目功能开发中')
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
