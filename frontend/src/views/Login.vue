<template>
  <div class="login-container">
    <el-card class="login-box" shadow="hover">
      <template #header>
        <div class="login-header">
          <el-icon size="48" color="#409EFF"><Platform /></el-icon>
          <h2>PPM Agent Platform</h2>
          <p>项目流程管理平台</p>
        </div>
      </template>
      
      <el-form 
        :model="loginForm" 
        :rules="rules" 
        ref="loginFormRef"
        @keyup.enter="handleLogin"
      >
        <el-form-item prop="email">
          <el-input 
            v-model="loginForm.email" 
            placeholder="请输入邮箱"
            size="large"
            :prefix-icon="Message"
            clearable
          />
        </el-form-item>
        
        <el-form-item prop="password">
          <el-input 
            v-model="loginForm.password" 
            type="password" 
            placeholder="请输入密码"
            size="large"
            :prefix-icon="Lock"
            show-password
            clearable
          />
        </el-form-item>
        
        <el-form-item>
          <el-button 
            type="primary" 
            size="large" 
            style="width: 100%;"
            :loading="loading"
            @click="handleLogin"
          >
            登录
          </el-button>
        </el-form-item>
      </el-form>
      
      <div class="test-accounts">
        <el-divider>测试账号（使用邮箱登录）</el-divider>
        <div class="account-item">
          <el-tag size="small" type="danger">管理员</el-tag>
          <span class="account-detail">wangxf@example.com / wxf123</span>
        </div>
        <div class="account-item">
          <el-tag size="small" type="warning">项目经理</el-tag>
          <span class="account-detail">wangxf_pm@example.com / wxf_pm</span>
        </div>
        <div class="account-item">
          <el-tag size="small" type="info">项目成员</el-tag>
          <span class="account-detail">wangxf_member@example.com / wxf_member</span>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Platform, Message, Lock } from '@element-plus/icons-vue'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()
const loginFormRef = ref()
const loading = ref(false)

const loginForm = reactive({
  email: '',
  password: ''
})

const rules = {
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入正确的邮箱格式', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 4, message: '密码至少4位', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!loginFormRef.value) return
  
  await loginFormRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      const result = await userStore.login(loginForm.email, loginForm.password)
      loading.value = false
      
      if (result.success) {
        ElMessage.success('登录成功')
        router.push('/')
      } else {
        ElMessage.error(result.message)
      }
    }
  })
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #e0f2fe 0%, #dbeafe 100%);
}

.login-box {
  width: 420px;
  border-radius: 8px;
}

.login-header {
  text-align: center;
  padding: 10px 0;
}

.login-header h2 {
  margin: 15px 0 5px;
  color: #303133;
}

.login-header p {
  color: #909399;
  font-size: 14px;
}

.test-accounts {
  margin-top: 20px;
}

.account-item {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  gap: 10px;
}

.account-item .el-tag {
  flex-shrink: 0;
  min-width: 70px;
  justify-content: center;
}

.account-detail {
  font-size: 13px;
  color: #606266;
  font-family: Consolas, Monaco, monospace;
}
</style>
