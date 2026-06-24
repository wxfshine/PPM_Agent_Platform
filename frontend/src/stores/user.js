import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from 'axios'

const API_BASE = '/api/v1'

export const useUserStore = defineStore('user', () => {
  // State
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || '{}'))

  // Getters
  const isLoggedIn = computed(() => !!token.value)
  // 兼容 role 和 role_level 字段
  const userRole = computed(() => {
    const role = userInfo.value?.role || userInfo.value?.role_level || ''
    return typeof role === 'string' ? role.toLowerCase() : ''
  })
  const isAdmin = computed(() => userRole.value === 'admin')
  const isPM = computed(() => userRole.value === 'pm')
  const isMember = computed(() => userRole.value === 'member')
  const canManageProject = computed(() => isAdmin.value || isPM.value)
  
  // 根据项目ID判断是否是该项目的PM
  const isProjectManager = (projectId) => {
    if (isAdmin.value) return true
    if (isPM.value) {
      // 实际应该从 userInfo.managedProjects 中判断
      return true
    }
    return false
  }

  // Actions
  const login = async (email, password) => {
    try {
      const response = await axios.post(`${API_BASE}/users/login`, {
        email,
        password
      })
      
      if (response.data.success) {
        token.value = response.data.data.token
        userInfo.value = response.data.data.user
        
        localStorage.setItem('token', token.value)
        localStorage.setItem('userInfo', JSON.stringify(userInfo.value))
        
        // 设置 axios 默认 header
        axios.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
        
        return { success: true }
      }
      return { success: false, message: response.data.message }
    } catch (error) {
      return { 
        success: false, 
        message: error.response?.data?.message || '登录失败'
      }
    }
  }

  const logout = () => {
    token.value = ''
    userInfo.value = {}
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
    delete axios.defaults.headers.common['Authorization']
  }

  const initAuth = () => {
    if (token.value) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token.value}`
    }
  }

  return {
    token,
    userInfo,
    userRole,
    isLoggedIn,
    isAdmin,
    isPM,
    isMember,
    canManageProject,
    isProjectManager,
    login,
    logout,
    initAuth
  }
})
