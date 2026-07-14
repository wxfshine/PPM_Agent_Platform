import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import axios from '../api/axios'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const refreshToken = ref(localStorage.getItem('refresh_token') || '')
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

  const login = async (email, password) => {
    try {
      console.log(`[DEBUG] Login attempt: email=${email}, password_len=${password.length}`)
      const response = await axios.post('/users/login', {
        email,
        password
      })
      console.log(`[DEBUG] Response status: ${response.status}`)
      console.log(`[DEBUG] Response data:`, response.data)
      
      if (response.data.success) {
        token.value = response.data.data.token
        refreshToken.value = response.data.data.refresh_token
        userInfo.value = response.data.data.user
        
        localStorage.setItem('token', token.value)
        localStorage.setItem('refresh_token', refreshToken.value)
        localStorage.setItem('userInfo', JSON.stringify(userInfo.value))
        
        return { success: true }
      }
      return { success: false, message: response.data.message }
    } catch (error) {
      console.error(`[DEBUG] Login error:`, error)
      return { 
        success: false, 
        message: error.response?.data?.message || '登录失败'
      }
    }
  }

  const logout = () => {
    token.value = ''
    refreshToken.value = ''
    userInfo.value = {}
    localStorage.removeItem('token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('userInfo')
  }

  return {
    token,
    refreshToken,
    userInfo,
    userRole,
    isLoggedIn,
    isAdmin,
    isPM,
    isMember,
    canManageProject,
    isProjectManager,
    login,
    logout
  }
})
