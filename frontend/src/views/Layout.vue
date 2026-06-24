<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside width="220px" class="sidebar">
      <div class="logo">
        <el-icon size="28" color="#3b82f6"><Platform /></el-icon>
        <span>PPM平台</span>
      </div>
      
      <el-menu
        :default-active="activeMenu"
        router
        :background-color="themeStore.isDark ? '#080f24' : '#ffffff'"
        :text-color="themeStore.isDark ? '#a8c0ff' : '#475569'"
        :active-text-color="themeStore.isDark ? '#00d4ff' : '#3b82f6'"
        active-background-color="transparent"
      >
        <el-menu-item index="/projects">
          <el-icon><Folder /></el-icon>
          <span>项目列表</span>
        </el-menu-item>
        
        <el-menu-item v-if="userStore.isAdmin" index="/admin">
          <el-icon><Setting /></el-icon>
          <span>系统管理</span>
        </el-menu-item>
      </el-menu>
    </el-aside>
    
    <!-- 主内容区 -->
    <el-container>
      <!-- 顶部导航 -->
      <el-header class="header">
        <div class="header-left">
          <breadcrumb />
        </div>
        
        <div class="header-right">
          <!-- 主题切换按钮 -->
          <el-button
            class="theme-toggle-btn"
            :icon="themeStore.isDark ? Moon : Sunny"
            circle
            @click="themeStore.toggleTheme"
            :title="themeStore.isDark ? '切换到浅色主题' : '切换到深色主题'"
          />
          
          <!-- 用户信息 -->
          <el-dropdown @command="handleCommand">
            <span class="user-info">
              <el-avatar :size="32" :icon="UserFilled" />
              <span class="username">{{ userStore.userInfo?.user_name || '用户' }}</span>
              <el-tag :type="roleTagType" size="small">{{ roleText }}</el-tag>
              <el-icon class="el-icon--right"><ArrowDown /></el-icon>
            </span>
            
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人信息</el-dropdown-item>
                <el-dropdown-item command="settings">系统设置</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <!-- 内容区 -->
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Platform, 
  Folder, 
  Setting, 
  UserFilled, 
  ArrowDown 
} from '@element-plus/icons-vue'
import { useUserStore } from '../stores/user'
import { useThemeStore } from '../stores/theme'
import { Moon, Sunny } from '@element-plus/icons-vue'

const route = useRoute()
const themeStore = useThemeStore()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

const roleText = computed(() => {
  const role = userStore.userInfo?.role_level || userStore.userInfo?.role
  const roleMap = {
    'admin': '管理员',
    'pm': 'PM',
    'member': '成员'
  }
  return roleMap[role] || role
})

const roleTagType = computed(() => {
  const role = userStore.userInfo?.role_level || userStore.userInfo?.role
  const typeMap = {
    'admin': 'danger',
    'pm': 'warning',
    'member': 'info'
  }
  return typeMap[role] || 'info'
})

const handleCommand = (command) => {
  switch (command) {
    case 'profile':
      ElMessage.info('个人信息功能开发中')
      break
    case 'settings':
      ElMessage.info('系统设置功能开发中')
      break
    case 'logout':
      ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        userStore.logout()
        ElMessage.success('已退出登录')
        router.push('/login')
      })
      break
  }
}
</script>

<style scoped>
.layout-container {
  min-height: 100vh;
  background-color: var(--bg-secondary);
}

.sidebar {
  background-color: var(--bg-sidebar);
  color: var(--text-primary);
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.06);
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  font-size: 18px;
  font-weight: bold;
  border-bottom: 1px solid var(--border-color);
  background: linear-gradient(135deg, var(--primary-dark) 0%, var(--bg-card) 100%);
}

.logo span {
  color: var(--text-primary);
  text-shadow: 0 0 10px var(--primary);
}

:deep(.el-menu) {
  border-right: none;
}

:deep(.el-menu-item.is-active) {
  background: linear-gradient(90deg, var(--bg-active) 0%, transparent 100%);
  border-right: 3px solid var(--accent);
  box-shadow: -2px 0 8px var(--shadow-accent);
}

:deep(.el-menu-item:hover) {
  background-color: var(--bg-hover);
  color: var(--text-accent) !important;
}

.header {
  background: linear-gradient(180deg, var(--bg-header) 0%, var(--bg-secondary) 100%);
  box-shadow: var(--shadow-sm);
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--border-color);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.theme-toggle-btn {
  border: 1px solid var(--border-color);
  background: var(--bg-card);
  color: var(--text-secondary);
  font-size: 18px;
  transition: all 0.3s;
}

.theme-toggle-btn:hover {
  color: var(--accent);
  border-color: var(--accent);
  background: var(--bg-hover);
  box-shadow: var(--shadow-accent);
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 5px 10px;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.user-info:hover {
  background-color: var(--bg-hover);
}

.username {
  font-size: 14px;
  color: var(--text-primary);
  font-weight: 600;
}

.main-content {
  background: var(--gradient-blue);
  padding: 20px;
}

/* 页面切换动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>

