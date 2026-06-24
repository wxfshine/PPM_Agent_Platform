import { defineStore } from 'pinia'
import { ref, watch, computed } from 'vue'

// 定义浅色主题
const lightTheme = {
  // 背景色
  '--bg-primary': '#ffffff',
  '--bg-secondary': '#f8fafc',
  '--bg-tertiary': '#f1f5f9',
  '--bg-card': '#ffffff',
  '--bg-sidebar': '#ffffff',
  '--bg-header': '#ffffff',
  '--bg-hover': '#f1f5f9',
  '--bg-active': '#eff6ff',
  
  // 文字色
  '--text-primary': '#1e293b',
  '--text-secondary': '#475569',
  '--text-muted': '#64748b',
  '--text-inverse': '#ffffff',
  
  // 边框色
  '--border-color': '#e2e8f0',
  '--border-light': '#f1f5f9',
  
  // 主题色
  '--primary': '#3b82f6',
  '--primary-light': '#60a5fa',
  '--primary-dark': '#2563eb',
  
  // 功能色
  '--success': '#10b981',
  '--warning': '#f59e0b',
  '--danger': '#ef4444',
  '--info': '#64748b',
  
  // 阴影
  '--shadow-sm': '0 1px 2px 0 rgba(0, 0, 0, 0.05)',
  '--shadow': '0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px -1px rgba(0, 0, 0, 0.1)',
  '--shadow-md': '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -2px rgba(0, 0, 0, 0.1)',
  '--shadow-lg': '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -4px rgba(0, 0, 0, 0.1)',
}

// 定义深色主题（科技感深蓝 + 橘红强调）
const darkTheme = {
  // 背景色 - 深蓝系层次，科技感
  '--bg-primary': '#050a1a',        // 最深背景 - 接近纯黑蓝
  '--bg-secondary': '#0a1128',      // 次级背景
  '--bg-tertiary': '#0f1a3a',       // 三级背景
  '--bg-card': '#14204d',           // 卡片背景
  '--bg-sidebar': '#080f24',        // 侧边栏 - 更深
  '--bg-header': '#0d1429',         // 顶部栏
  '--bg-hover': '#1a2850',          // 悬停背景
  '--bg-active': '#243b6b',         // 激活背景
  '--bg-accent': '#0d1b3a',         // 强调背景

  // 文字色
  '--text-primary': '#ffffff',          // 主文字 - 纯白
  '--text-secondary': '#a8c0ff',        // 次文字 - 浅蓝白
  '--text-muted': '#6b8cae',            // 弱化文字 - 灰蓝
  '--text-inverse': '#050a1a',          // 反色文字
  '--text-accent': '#ff6b35',           // 强调文字 - 橘红色
  '--text-glow': '#00d4ff',             // 发光文字 - 青蓝

  // 边框色 - 蓝色系
  '--border-color': '#1e3a5f',      // 主边框 - 深蓝
  '--border-light': '#2d4a6f',      // 浅边框
  '--border-accent': '#ff6b35',     // 强调边框 - 橘红
  '--border-glow': '#00d4ff',       // 发光边框 - 青蓝

  // 主题色 - 科技蓝
  '--primary': '#00d4ff',           // 主色 - 青蓝
  '--primary-light': '#4de8ff',     // 浅色
  '--primary-dark': '#0099cc',      // 深色

  // 强调色 - 橘红色系
  '--accent': '#ff6b35',            // 主强调 - 橘红
  '--accent-light': '#ff8f5c',      // 浅强调
  '--accent-dark': '#e55a2b',       // 深强调

  // 功能色
  '--success': '#00e676',           // 成功 - 亮绿
  '--warning': '#ffb300',           // 警告 - 琥珀
  '--danger': '#ff1744',            // 危险 - 亮红
  '--info': '#00d4ff',              // 信息 - 青蓝

  // 渐变背景
  '--gradient-primary': 'linear-gradient(135deg, #0a1128 0%, #14204d 50%, #0d1b3a 100%)',
  '--gradient-accent': 'linear-gradient(135deg, #ff6b35 0%, #ff8f5c 100%)',
  '--gradient-blue': 'linear-gradient(135deg, #050a1a 0%, #0f1a3a 50%, #14204d 100%)',

  // 阴影 - 蓝色/橘色光晕
  '--shadow-sm': '0 1px 2px 0 rgba(0, 212, 255, 0.15)',
  '--shadow': '0 1px 3px 0 rgba(0, 212, 255, 0.2), 0 1px 2px -1px rgba(0, 212, 255, 0.15)',
  '--shadow-md': '0 4px 6px -1px rgba(0, 212, 255, 0.25), 0 2px 4px -2px rgba(0, 212, 255, 0.2)',
  '--shadow-lg': '0 10px 15px -3px rgba(0, 212, 255, 0.3), 0 4px 6px -4px rgba(0, 212, 255, 0.25)',
  '--shadow-accent': '0 0 20px rgba(255, 107, 53, 0.4)',
  '--shadow-glow': '0 0 30px rgba(0, 212, 255, 0.3)',
}

export const useThemeStore = defineStore('theme', () => {
  // State
  const isDark = ref(false)
  
  // 从本地存储加载主题设置
  const loadThemeFromStorage = () => {
    const savedTheme = localStorage.getItem('theme')
    if (savedTheme) {
      isDark.value = savedTheme === 'dark'
    } else {
      // 默认使用浅色主题
      isDark.value = false
    }
    applyTheme()
  }
  
  // 应用主题
  const applyTheme = () => {
    const root = document.documentElement
    const theme = isDark.value ? darkTheme : lightTheme
    
    Object.entries(theme).forEach(([key, value]) => {
      root.style.setProperty(key, value)
    })
    
    // 添加/移除 dark 类名用于 Element Plus 主题
    if (isDark.value) {
      document.documentElement.classList.add('dark')
    } else {
      document.documentElement.classList.remove('dark')
    }
  }
  
  // 切换主题
  const toggleTheme = () => {
    isDark.value = !isDark.value
    localStorage.setItem('theme', isDark.value ? 'dark' : 'light')
    applyTheme()
  }
  
  // 设置为浅色主题
  const setLightTheme = () => {
    isDark.value = false
    localStorage.setItem('theme', 'light')
    applyTheme()
  }
  
  // 设置为深色主题
  const setDarkTheme = () => {
    isDark.value = true
    localStorage.setItem('theme', 'dark')
    applyTheme()
  }
  
  // 计算属性
  const themeLabel = computed(() => isDark.value ? '深色' : '浅色')
  const themeIcon = computed(() => isDark.value ? 'Moon' : 'Sunny')
  
  // 初始化时加载主题
  loadThemeFromStorage()
  
  return {
    isDark,
    themeLabel,
    themeIcon,
    toggleTheme,
    setLightTheme,
    setDarkTheme,
    loadThemeFromStorage
  }
})
