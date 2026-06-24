<template>
  <div class="project-list">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>项目列表</h2>
      <el-button
        v-if="userStore.canManageProject"
        type="primary"
        :icon="Plus"
        @click="handleCreate"
      >
        创建项目
      </el-button>
    </div>

    <!-- 搜索和筛选 -->
    <el-card class="search-card" shadow="never">
      <el-row :gutter="20">
        <el-col :span="8">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索项目名称"
            clearable
            :prefix-icon="Search"
            @keyup.enter="handleSearch"
          />
        </el-col>
        <el-col :span="8">
          <el-select
            v-model="filterStatus"
            placeholder="项目状态"
            clearable
            style="width: 100%"
          >
            <el-option label="进行中" value="active" />
            <el-option label="已暂停" value="paused" />
            <el-option label="已关闭" value="closed" />
          </el-select>
        </el-col>
        <el-col :span="8">
          <el-button type="primary" :icon="Search" @click="handleSearch">
            搜索
          </el-button>
          <el-button :icon="Refresh" @click="handleReset">重置</el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- 项目列表 -->
    <el-card class="list-card" shadow="never" v-loading="loading">
      <el-empty v-if="projects.length === 0" description="暂无项目" />
      
      <el-row v-else :gutter="20">
        <el-col
          v-for="project in projects"
          :key="project.project_id"
          :xs="24"
          :sm="12"
          :md="8"
          :lg="8"
        >
          <el-card
            class="project-card"
            shadow="hover"
            @click="goToDetail(project.project_id)"
          >
            <template #header>
              <div class="project-header">
                <span class="project-name">{{ project.project_name }}</span>
                <el-tag :type="getStatusType(project.status)" size="small">
                  {{ getStatusText(project.status) }}
                </el-tag>
              </div>
            </template>

            <div class="project-info">
              <p class="project-desc" :title="project.description">
                {{ project.description || '暂无描述' }}
              </p>
              
              <div class="project-meta">
                <div class="meta-item">
                  <el-icon><User /></el-icon>
                  <span>负责人: {{ project.owner }}</span>
                </div>
                <div class="meta-item">
                  <el-icon><Calendar /></el-icon>
                  <span>创建: {{ formatDate(project.created_at) }}</span>
                </div>
              </div>

              <div class="project-stats">
                <el-tag type="info" size="small">
                  TFS: {{ project.tfs_project || 'N/A' }}
                </el-tag>
              </div>
            </div>

            <template #footer>
              <div class="project-actions">
                <el-button
                  type="primary"
                  size="small"
                  text
                  @click.stop="goToDetail(project.project_id)"
                >
                  查看详情
                </el-button>
                <el-button
                  v-if="canManage(project)"
                  type="warning"
                  size="small"
                  text
                  @click.stop="handleEdit(project)"
                >
                  编辑
                </el-button>
              </div>
            </template>
          </el-card>
        </el-col>
      </el-row>

      <!-- 分页 -->
      <div class="pagination" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="handleSizeChange"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Plus,
  Search,
  Refresh,
  User,
  Calendar
} from '@element-plus/icons-vue'
import { useUserStore } from '../stores/user'
import axios from 'axios'

const router = useRouter()
const userStore = useUserStore()

// 数据
const projects = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const searchKeyword = ref('')
const filterStatus = ref('')

// 获取项目列表
const fetchProjects = async () => {
  loading.value = true
  try {
    const response = await axios.get('/api/v1/projects', {
      params: {
        skip: (currentPage.value - 1) * pageSize.value,
        limit: pageSize.value,
        keyword: searchKeyword.value,
        status: filterStatus.value
      }
    })
    
    if (response.data.success) {
      projects.value = response.data.data || []
      total.value = response.data.total || 0
    } else {
      ElMessage.error(response.data.message)
    }
  } catch (error) {
    ElMessage.error('获取项目列表失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 判断是否有管理权限
const canManage = (project) => {
  if (userStore.isAdmin) return true
  if (userStore.isPM && project.owner === userStore.userInfo?.user_id) return true
  return false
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
  return date.toLocaleDateString('zh-CN')
}

// 搜索和筛选
const handleSearch = () => {
  currentPage.value = 1
  fetchProjects()
}

const handleReset = () => {
  searchKeyword.value = ''
  filterStatus.value = ''
  currentPage.value = 1
  fetchProjects()
}

// 分页
const handleSizeChange = (val) => {
  pageSize.value = val
  fetchProjects()
}

const handlePageChange = (val) => {
  currentPage.value = val
  fetchProjects()
}

// 创建项目
const handleCreate = () => {
  ElMessage.info('创建项目功能开发中')
}

// 编辑项目
const handleEdit = (project) => {
  ElMessage.info('编辑项目功能开发中')
}

// 查看详情
const goToDetail = (projectId) => {
  router.push(`/projects/${projectId}`)
}

onMounted(() => {
  fetchProjects()
})
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0;
  font-size: 20px;
  color: var(--text-primary);
}

.search-card {
  margin-bottom: 20px;
  background-color: var(--bg-card);
  border-color: var(--border-color);
}

.list-card {
  min-height: 400px;
  background-color: var(--bg-card);
  border-color: var(--border-color);
}

.project-card {
  margin-bottom: 20px;
  cursor: pointer;
  transition: all 0.3s;
  background-color: var(--bg-card);
  border-color: var(--border-color);
}

.project-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
  border-color: var(--border-accent);
}

.project-card {
  margin-bottom: 20px;
  cursor: pointer;
  transition: all 0.3s;
}

.project-card:hover {
  transform: translateY(-2px);
}

.project-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.project-name {
  font-size: 16px;
  font-weight: 500;
  color: var(--text-primary);
}

.project-desc {
  color: var(--text-secondary);
  font-size: 14px;
  line-height: 1.5;
  margin-bottom: 15px;
  height: 42px;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.project-meta {
  margin-bottom: 15px;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 5px;
  color: var(--text-muted);
  font-size: 13px;
  margin-bottom: 8px;
}

.project-stats {
  display: flex;
  gap: 10px;
}

.project-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

/* 深色主题适配 */
:deep(.el-card) {
  background-color: var(--bg-card);
  border-color: var(--border-color);
  color: var(--text-primary);
}

:deep(.el-card__header) {
  border-bottom-color: var(--border-color);
  color: var(--text-primary);
}

:deep(.el-input__wrapper) {
  background-color: var(--bg-tertiary);
  box-shadow: 0 0 0 1px var(--border-color) inset;
}

:deep(.el-input__inner) {
  color: var(--text-primary);
  background-color: transparent;
}

:deep(.el-input__inner::placeholder) {
  color: var(--text-muted);
}

:deep(.el-select .el-input__wrapper) {
  background-color: var(--bg-tertiary);
}

:deep(.el-tag) {
  background-color: var(--bg-tertiary);
  border-color: var(--border-color);
  color: var(--text-secondary);
}

:deep(.el-tag--info) {
  background-color: var(--bg-tertiary);
  border-color: var(--border-color);
  color: var(--text-muted);
}

:deep(.el-empty__description) {
  color: var(--text-secondary);
}

:deep(.el-pagination) {
  color: var(--text-secondary);
}

:deep(.el-pagination .el-select .el-input__wrapper) {
  background-color: var(--bg-tertiary);
}
</style>
