<template>
  <div class="project-members">
    <el-alert
      v-if="canManage"
      title="您有权限管理项目成员"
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
    
    <div class="section" v-if="canManage">
      <h3>项目经理</h3>
      <el-button type="primary" size="small" :icon="Plus" @click="showAddPMDialog">
        指派PM
      </el-button>
    </div>
    
    <div v-if="managers.length === 0" class="empty-section">
      <el-empty description="暂无项目经理">
        <template #description>
          <p v-if="canManage">点击上方按钮指派PM</p>
        </template>
      </el-empty>
    </div>
    
    <el-table v-else :data="managers" border class="member-table">
      <el-table-column prop="user_id" label="用户ID" />
      <el-table-column prop="user_name" label="用户名" />
      <el-table-column prop="email" label="邮箱" />
      <el-table-column prop="is_primary" label="是否主PM" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_primary ? 'success' : 'info'">
            {{ row.is_primary ? '是' : '否' }}
          </el-tag>
        </template>
      </el-table-column>
      
      <el-table-column prop="assigned_at" label="指派时间" />
      
      <el-table-column v-if="canManage" label="操作" width="120">
        <template #default="{ row }">
          <el-button type="danger" size="small" text @click="removeManager(row)">移除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-divider />

    
    <div class="section" v-if="canManage">
      <h3>项目成员</h3>
      <el-button type="primary" size="small" :icon="Plus" @click="showAddMemberDialog">
        添加成员
      </el-button>
    </div>
    
    <div v-if="members.length === 0" class="empty-section">
      <el-empty description="暂无项目成员">
        <template #description>
          <p v-if="canManage">点击上方按钮添加成员</p>
        </template>
      </el-empty>
    </div>
    
    <el-table v-else :data="members" border class="member-table">
      <el-table-column prop="user_id" label="用户ID" />
      <el-table-column prop="user_name" label="用户名" />
      <el-table-column prop="email" label="邮箱" />
      
      <el-table-column prop="role_in_project" label="项目角色" />
      
      <el-table-column prop="joined_at" label="加入时间" />
      
      <el-table-column v-if="canManage" label="操作" width="120">
        <template #default="{ row }">
          <el-button type="danger" size="small" text @click="removeMember(row)">移除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 添加PM对话框 -->
    <el-dialog v-model="pmDialogVisible" title="指派项目经理" width="400px">
      <el-form :model="pmForm" ref="pmFormRef" label-width="100px">
        <el-form-item label="用户ID" prop="user_id">
          <el-input v-model="pmForm.user_id" placeholder="输入用户ID" />
        </el-form-item>
        
        <el-form-item label="是否主PM">
          <el-switch v-model="pmForm.is_primary" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="pmDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="addManager">确定</el-button>
      </template>
    </el-dialog>

    <!-- 添加成员对话框 -->
    <el-dialog v-model="memberDialogVisible" title="添加项目成员" width="400px">
      <el-form :model="memberForm" ref="memberFormRef" label-width="100px">
        <el-form-item label="用户ID" prop="user_id">
          <el-input v-model="memberForm.user_id" placeholder="输入用户ID" />
        </el-form-item>
        
        <el-form-item label="项目角色">
          <el-input v-model="memberForm.role_in_project" placeholder="如: developer, tester" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="memberDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="addMember">确定</el-button>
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
  canManage: Boolean
})

const managers = ref([])
const members = ref([])
const pmDialogVisible = ref(false)
const memberDialogVisible = ref(false)

const pmForm = ref({
  user_id: '',
  is_primary: false
})

const memberForm = ref({
  user_id: '',
  role_in_project: 'developer'
})

// 加载成员列表
const loadMembers = async () => {
  try {
    const response = await axios.get(`/api/v1/projects/${props.projectId}/members`)
    if (response.data.success) {
      members.value = response.data.data || []
    }
  } catch (error) {
    console.error('获取成员列表失败', error)
  }
}

// 加载PM列表
const loadManagers = async () => {
  try {
    const response = await axios.get(`/api/v1/projects/${props.projectId}/managers`)
    if (response.data.success) {
      managers.value = response.data.data || []
    }
  } catch (error) {
    console.error('获取PM列表失败', error)
  }
}

// 显示添加PM对话框
const showAddPMDialog = () => {
  pmForm.value = { user_id: '', is_primary: false }
  pmDialogVisible.value = true
}

// 显示添加成员对话框
const showAddMemberDialog = () => {
  memberForm.value = { user_id: '', role_in_project: 'developer' }
  memberDialogVisible.value = true
}

// 添加PM
const addManager = async () => {
  try {
    await axios.post(`/api/v1/projects/${props.projectId}/managers`, pmForm.value)
    ElMessage.success('指派成功')
    pmDialogVisible.value = false
    await loadManagers()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '指派失败')
  }
}

// 添加成员
const addMember = async () => {
  try {
    await axios.post(`/api/v1/projects/${props.projectId}/members`, memberForm.value)
    ElMessage.success('添加成功')
    memberDialogVisible.value = false
    await loadMembers()
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '添加失败')
  }
}

// 移除PM
const removeManager = async (row) => {
  try {
    await ElMessageBox.confirm('确定要移除该PM吗？', '提示', {
      type: 'warning'
    })
    await axios.delete(`/api/v1/projects/${props.projectId}/managers/${row.user_id}`)
    ElMessage.success('移除成功')
    await loadManagers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('移除失败')
    }
  }
}

// 移除成员
const removeMember = async (row) => {
  try {
    await ElMessageBox.confirm('确定要移除该成员吗？', '提示', {
      type: 'warning'
    })
    await axios.delete(`/api/v1/projects/${props.projectId}/members/${row.user_id}`)
    ElMessage.success('移除成功')
    await loadMembers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('移除失败')
    }
  }
}

onMounted(() => {
  loadManagers()
  loadMembers()
})
</script>

<style scoped>
.project-members {
  padding: 20px;
  background-color: #ffffff;
}

.section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.section h3 {
  margin: 0;
}

.member-table {
  margin-bottom: 20px;
}

.empty-section {
  margin: 20px 0;
}
</style>
