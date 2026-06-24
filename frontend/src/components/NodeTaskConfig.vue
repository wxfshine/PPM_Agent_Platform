<template>
  <div class="node-task-config">
    <el-alert
      v-if="canEdit"
      title="您有权限管理节点任务配置"
      type="success"
      :closable="false"
      show-icon
      style="margin-bottom: 16px;"
    />
    <el-alert
      v-else
      title="您只能查看，没有编辑权限"
      type="info"
      :closable="false"
      show-icon
      style="margin-bottom: 16px;"
    />
    
    <div class="toolbar" v-if="canEdit">
      <el-button type="primary" :icon="Plus" @click="showCreateDialog">添加任务配置</el-button>
    </div>
    
    <el-empty v-if="!configs.length" description="暂无节点任务配置">
      <template #description>
        <p>该项目尚未配置节点任务</p>
        <p v-if="canEdit" class="hint">点击上方按钮添加任务配置</p>
      </template>
    </el-empty>
    
    <el-table v-else :data="configs" border v-loading="loading">
      <el-table-column prop="task_name" label="任务名称" min-width="150" />
      
      <el-table-column prop="node_id" label="节点ID" width="150" />
      
      <el-table-column prop="task_owner_role" label="负责人角色" width="120">
        <template #default="{ row }">
          <el-tag>{{ row.task_owner_role }}</el-tag>
        </template>
      </el-table-column>
      
      <el-table-column prop="importance" label="重要性" width="100">
        <template #default="{ row }">
          <el-tag :type="getImportanceType(row.importance)">
            {{ getImportanceText(row.importance) }}
          </el-tag>
        </template>
      </el-table-column>
      
      <el-table-column prop="is_required" label="是否必须" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_required ? 'danger' : 'info'">
            {{ row.is_required ? '是' : '否' }}
          </el-tag>
        </template>
      </el-table-column>
      
      <el-table-column prop="completion_system" label="采集系统" width="120">
        <template #default="{ row }">
          <el-tag type="info">{{ getSystemText(row.completion_system) }}</el-tag>
        </template>
      </el-table-column>
      
      <el-table-column prop="completion_status_requirement" label="完成状态要求" min-width="150" />
      
      <el-table-column v-if="canEdit" label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" size="small" text @click="handleEdit(row)">编辑</el-button>
          <el-button type="danger" size="small" text @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 创建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑任务配置' : '添加任务配置'"
      width="600px"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="120px">
        <el-form-item label="配置ID" prop="config_id">
          <el-input v-model="form.config_id" placeholder="如: task_001" :disabled="isEdit" />
        </el-form-item>
        
        <el-form-item label="泳道模板" prop="template_id">
          <el-select v-model="form.template_id" placeholder="选择模板" style="width: 100%">
            <el-option
              v-for="template in templates"
              :key="template.template_id"
              :label="template.template_name"
              :value="template.template_id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="节点ID" prop="node_id">
          <el-input v-model="form.node_id" placeholder="如: requirement_analysis" />
        </el-form-item>
        
        <el-form-item label="任务名称" prop="task_name">
          <el-input v-model="form.task_name" placeholder="输入任务名称" />
        </el-form-item>
        
        <el-form-item label="负责人角色" prop="task_owner_role">
          <el-input v-model="form.task_owner_role" placeholder="如: pm, developer, tester" />
        </el-form-item>
        
        <el-form-item label="重要性" prop="importance">
          <el-select v-model="form.importance" style="width: 100%">
            <el-option label="低" value="low" />
            <el-option label="中" value="medium" />
            <el-option label="高" value="high" />
            <el-option label="紧急" value="critical" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="是否必须完成" prop="is_required">
          <el-switch v-model="form.is_required" />
        </el-form-item>
        
        <el-form-item label="采集系统" prop="completion_system">
          <el-select v-model="form.completion_system" style="width: 100%">
            <el-option label="TFS" value="tfs" />
            <el-option label="Outlook" value="outlook" />
            <el-option label="阿里云UC" value="aliyun_uc" />
            <el-option label="开发环境" value="dev_env" />
            <el-option label="手工测试" value="manual_test" />
            <el-option label="自动化测试" value="auto_test" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="完成状态要求" prop="completion_status_requirement">
          <el-input v-model="form.completion_status_requirement" placeholder="如: 评审通过, 已签入" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import axios from 'axios'

const props = defineProps({
  projectId: String,
  canEdit: Boolean
})

const configs = ref([])
const templates = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const formRef = ref()

const form = ref({
  config_id: '',
  template_id: '',
  node_id: '',
  task_name: '',
  task_owner_role: '',
  importance: 'medium',
  is_required: true,
  completion_system: 'tfs',
  completion_status_requirement: ''
})

const rules = {
  config_id: [{ required: true, message: '请输入配置ID', trigger: 'blur' }],
  template_id: [{ required: true, message: '请选择模板', trigger: 'change' }],
  node_id: [{ required: true, message: '请输入节点ID', trigger: 'blur' }],
  task_name: [{ required: true, message: '请输入任务名称', trigger: 'blur' }],
  task_owner_role: [{ required: true, message: '请输入负责人角色', trigger: 'blur' }]
}

// 加载任务配置
const loadConfigs = async () => {
  loading.value = true
  try {
    const response = await axios.get(`/api/v1/project-config/${props.projectId}/node-task-configs`)
    if (response.data.success) {
      configs.value = response.data.data || []
    }
  } catch (error) {
    ElMessage.error('获取任务配置失败')
  } finally {
    loading.value = false
  }
}

// 加载模板列表
const loadTemplates = async () => {
  try {
    const response = await axios.get(`/api/v1/project-config/${props.projectId}/swimlane-templates`)
    if (response.data.success) {
      templates.value = response.data.data || []
    }
  } catch (error) {
    console.error('获取模板列表失败', error)
  }
}

// 获取重要性类型
const getImportanceType = (importance) => {
  const typeMap = {
    'low': 'info',
    'medium': 'success',
    'high': 'warning',
    'critical': 'danger'
  }
  return typeMap[importance] || 'info'
}

// 获取重要性文本
const getImportanceText = (importance) => {
  const textMap = {
    'low': '低',
    'medium': '中',
    'high': '高',
    'critical': '紧急'
  }
  return textMap[importance] || importance
}

// 获取系统文本
const getSystemText = (system) => {
  const textMap = {
    'tfs': 'TFS',
    'outlook': 'Outlook',
    'aliyun_uc': '阿里云UC',
    'dev_env': '开发环境',
    'manual_test': '手工测试',
    'auto_test': '自动化测试',
    'other': '其他'
  }
  return textMap[system] || system
}

// 显示创建对话框
const showCreateDialog = () => {
  isEdit.value = false
  form.value = {
    config_id: `${props.projectId}_task_001`,
    template_id: templates.value[0]?.template_id || '',
    node_id: '',
    task_name: '',
    task_owner_role: '',
    importance: 'medium',
    is_required: true,
    completion_system: 'tfs',
    completion_status_requirement: ''
  }
  dialogVisible.value = true
}

// 编辑
const handleEdit = (row) => {
  isEdit.value = true
  form.value = { ...row }
  dialogVisible.value = true
}

// 删除
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该任务配置吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await axios.delete(
      `/api/v1/project-config/${props.projectId}/node-task-configs/${row.config_id}`
    )
    ElMessage.success('删除成功')
    await loadConfigs()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 提交表单
const handleSubmit = async () => {
  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        let response
        if (isEdit.value) {
          response = await axios.patch(
            `/api/v1/project-config/${props.projectId}/node-task-configs/${form.value.config_id}`,
            form.value
          )
        } else {
          response = await axios.post(
            `/api/v1/project-config/${props.projectId}/node-task-configs`,
            form.value
          )
        }
        
        if (response.data.success) {
          ElMessage.success(isEdit.value ? '更新成功' : '创建成功')
          dialogVisible.value = false
          await loadConfigs()
        } else {
          ElMessage.error(response.data.message)
        }
      } catch (error) {
        ElMessage.error(error.response?.data?.message || '操作失败')
      } finally {
        submitting.value = false
      }
    }
  })
}

onMounted(() => {
  loadConfigs()
  loadTemplates()
})
</script>

<style scoped>
.node-task-config {
  padding: 20px;
  background-color: #ffffff;
}

.toolbar {
  margin-bottom: 20px;
}
</style>
