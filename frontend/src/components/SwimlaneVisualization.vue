<template>
  <div class="swimlane-visualization">
    <!-- 工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <span class="title">{{ currentLocale === 'zh-CN' ? '泳道图可视化' : 'Swimlane Visualization' }}</span>
        <el-tag v-if="templateData" type="info" size="small">
          {{ getLocalizedText(templateData.template_name) }}
        </el-tag>
      </div>
      <div class="toolbar-right">
        <!-- 语言切换 -->
        <el-radio-group v-model="currentLocale" size="small" style="margin-right: 12px;">
          <el-radio-button label="zh-CN">中文</el-radio-button>
          <el-radio-button label="en-US">English</el-radio-button>
        </el-radio-group>
        <el-radio-group v-model="viewMode" size="small">
          <el-radio-button label="simple">{{ currentLocale === 'zh-CN' ? '简洁视图' : 'Simple' }}</el-radio-button>
          <el-radio-button label="full">{{ currentLocale === 'zh-CN' ? '完整视图' : 'Full' }}</el-radio-button>
        </el-radio-group>
        <el-button size="small" @click="fitToScreen" :icon="FullScreen">{{ currentLocale === 'zh-CN' ? '适应屏幕' : 'Fit Screen' }}</el-button>
        <el-dropdown size="small" @command="handleExport" style="margin-left: 8px;">
          <el-button size="small" :icon="Download">
            {{ currentLocale === 'zh-CN' ? '导出' : 'Export' }}
            <el-icon class="el-icon--right"><ArrowDown /></el-icon>
          </el-button>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="image">{{ currentLocale === 'zh-CN' ? '导出为图片 (PNG)' : 'Export as Image (PNG)' }}</el-dropdown-item>
              <el-dropdown-item command="csv">{{ currentLocale === 'zh-CN' ? '导出节点信息 (CSV)' : 'Export Node Info (CSV)' }}</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
        <el-button v-if="canEdit" size="small" type="primary" @click="showBatchConfig">{{ currentLocale === 'zh-CN' ? '批量配置' : 'Batch Config' }}</el-button>
      </div>
    </div>
    
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-container">
      <div class="loading-spinner"></div>
      <p>{{ currentLocale === 'zh-CN' ? '正在加载泳道图数据...' : 'Loading swimlane data...' }}</p>
    </div>
    
    <!-- 错误状态 -->
    <div v-else-if="error" class="error-container">
      <el-icon size="48" color="#f56c6c"><CircleClose /></el-icon>
      <p>{{ error }}</p>
      <el-button type="primary" @click="loadData">{{ currentLocale === 'zh-CN' ? '重新加载' : 'Reload' }}</el-button>
    </div>
    
    <!-- 空状态 -->
    <div v-else-if="!templateData || !layout" class="empty-container">
      <el-empty :description="currentLocale === 'zh-CN' ? '暂无泳道图数据' : 'No swimlane data'">
        <template #description>
          <p>{{ currentLocale === 'zh-CN' ? '该项目尚未配置泳道图模板' : 'No swimlane template configured for this project' }}</p>
          <p v-if="canEdit" class="hint">{{ currentLocale === 'zh-CN' ? '点击下方按钮创建模板' : 'Click button below to create template' }}</p>
        </template>
        <el-button v-if="canEdit" type="primary" @click="createTemplate">{{ currentLocale === 'zh-CN' ? '创建泳道图模板' : 'Create Swimlane Template' }}</el-button>
      </el-empty>
    </div>
    
    <!-- 泳道图画布 -->
    <div v-else class="canvas-wrapper" ref="canvasRef">
      <svg 
        :width="layout.width" 
        :height="layout.height" 
        class="swimlane-svg"
        :viewBox="`0 0 ${layout.width} ${layout.height}`"
      >
        <defs>
          <!-- 箭头标记 - 参考 swimlane_viewer.html -->
          <marker
            id="arrowhead"
            markerWidth="10"
            markerHeight="10"
            refX="9"
            refY="5"
            orient="auto-start-reverse"
          >
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#3b82f6" />
          </marker>
        </defs>
        
        <!-- 背景 -->
        <rect :width="layout.width" :height="layout.height" :fill="isDark ? '#0a0e27' : '#f8fafc'" />
        
        <!-- 角色列背景 -->
        <g class="role-lanes">
          <rect
            v-for="(role, index) in layout.roles"
            :key="role.role_id"
            :x="layout.roleHeaderWidth + index * layout.laneWidth"
            :y="0"
            :width="layout.laneWidth"
            :height="layout.height"
            :fill="index % 2 === 0 ? (isDark ? 'rgba(30, 41, 59, 0.3)' : '#f1f5f9') : (isDark ? 'rgba(30, 41, 59, 0.5)' : '#ffffff')"
            :stroke="isDark ? '#283593' : '#e2e8f0'"
            stroke-width="0.5"
          />
        </g>
        
        <!-- 分支背景（同阶段不同深浅颜色） -->
        <g class="branch-backgrounds">
          <template v-for="stage in layout.stages" :key="stage.id">
            <rect
              v-for="branch in stage.branches"
              :key="branch.id + '-bg'"
              :x="layout.roleHeaderWidth"
              :y="branch.y"
              :width="layout.width - layout.roleHeaderWidth"
              :height="branch.height"
              :fill="branch.color"
              rx="2"
            />
          </template>
        </g>
        
        <!-- 阶段和分支分隔线 -->
        <g class="stage-dividers">
          <line
            v-for="stage in layout.stages"
            :key="stage.id + '-divider'"
            :x1="0"
            :y1="stage.y"
            :x2="layout.width"
            :y2="stage.y"
            :stroke="isDark ? '#283593' : '#cbd5e1'"
            stroke-width="1"
          />
          <!-- 分支分隔线（实线） -->
          <template v-for="stage in layout.stages" :key="stage.id">
            <line
              v-for="branch in stage.branches.slice(1)"
              :key="branch.id + '-divider'"
              :x1="layout.roleHeaderWidth"
              :y1="branch.y"
              :x2="layout.width"
              :y2="branch.y"
              :stroke="isDark ? '#3949ab' : '#cbd5e1'"
              stroke-width="1"
            />
          </template>
        </g>
        
        <!-- 左上角标题区域 -->
        <rect
          :x="0"
          :y="0"
          :width="layout.roleHeaderWidth"
          :height="layout.stageHeaderHeight"
          fill="#1e3a5f"
        />
        <text
          :x="layout.roleHeaderWidth / 2"
          :y="layout.stageHeaderHeight / 2"
          text-anchor="middle"
          dominant-baseline="middle"
          fill="white"
          font-size="14"
          font-weight="700"
        >{{ currentLocale === 'zh-CN' ? '阶段 / 角色' : 'Stage / Role' }}</text>
        
        <!-- 角色标题行 -->
        <g class="role-headers">
          <rect
            v-for="(role, index) in layout.roles"
            :key="role.role_id + '-header'"
            :x="layout.roleHeaderWidth + index * layout.laneWidth"
            :y="0"
            :width="layout.laneWidth"
            :height="layout.stageHeaderHeight"
            fill="#3b82f6"
          />
          <text
            v-for="(role, index) in layout.roles"
            :key="role.role_id + '-text'"
            :x="layout.roleHeaderWidth + index * layout.laneWidth + layout.laneWidth / 2"
            :y="layout.stageHeaderHeight / 2"
            text-anchor="middle"
            dominant-baseline="middle"
            fill="white"
            font-size="13"
            font-weight="600"
          >{{ getRoleName(role) }}</text>
        </g>
        
        <!-- 阶段标题列 -->
        <g class="stage-headers">
          <rect
            v-for="stage in layout.stages"
            :key="stage.id + '-header'"
            :x="0"
            :y="stage.y"
            :width="layout.roleHeaderWidth"
            :height="stage.height"
            fill="#60a5fa"
            opacity="0.9"
          />
          <foreignObject
            v-for="stage in layout.stages"
            :key="stage.id + '-title'"
            :x="8"
            :y="stage.y + 8"
            :width="layout.roleHeaderWidth - 16"
            :height="stage.height - 16"
          >
            <div class="stage-title-text">
              {{ getStageName(stage) }}
            </div>
          </foreignObject>
        </g>
        
        <!-- 分支标签 -->
        <g class="branch-labels">
          <template v-for="stage in layout.stages" :key="stage.id">
            <text
              v-for="branch in stage.branches"
              :key="branch.id + '-label'"
              :x="layout.roleHeaderWidth + 8"
              :y="branch.y + 16"
              :fill="isDark ? '#7986cb' : '#64748b'"
              font-size="11"
              font-weight="500"
            >{{ getBranchName(branch) }}</text>
          </template>
        </g>
        
        <!-- 连接线 -->
        <g class="edges">
          <path
            v-for="edge in layout.edges"
            :key="edge.id"
            :d="edge.path"
            fill="none"
            :stroke="edge.strokeColor"
            stroke-width="2"
            :stroke-dasharray="edge.dashArray"
            :marker-end="edge.markerEnd"
          />
        </g>
        
        <!-- 节点 -->
        <g class="nodes">
          <g
            v-for="node in layout.nodes"
            :key="node.id"
            :transform="`translate(${node.x}, ${node.y})`"
            class="node-group"
            @click="handleNodeClick(node)"
            @mouseenter="hoveredNode = node"
            @mouseleave="hoveredNode = null"
          >
            <!-- 节点背景 -->
            <rect
              :width="node.width"
              :height="node.height"
              :rx="node.type === 'milestone' ? 25 : 8"
              :fill="node.fillColor"
              :stroke="node.strokeColor"
              :stroke-width="hoveredNode?.id === node.id ? 3 : 2"
              class="node-rect"
              filter="drop-shadow(0 2px 4px rgba(0,0,0,0.1))"
            />
            
            <!-- 配置状态指示器 -->
            <circle
              v-if="hasTaskConfig(node.id)"
              :cx="node.width - 10"
              :cy="10"
              r="6"
              fill="#10b981"
              stroke="white"
              stroke-width="2"
            />
            <circle
              v-else-if="canEdit"
              :cx="node.width - 10"
              :cy="10"
              r="5"
              fill="#f59e0b"
              stroke="white"
              stroke-width="1"
            />
            
            <!-- 节点文本 -->
            <foreignObject
              :x="8"
              :y="4"
              :width="node.width - 16"
              :height="node.height - 8"
            >
              <div class="node-text-content">
                {{ getNodeTitle(node) }}
              </div>
            </foreignObject>
          </g>
        </g>
      </svg>
      
      <!-- 缩放控制 -->
      <div class="zoom-controls">
        <el-button size="small" circle @click="zoomOut">-</el-button>
        <span class="zoom-level">{{ Math.round(zoomLevel * 100) }}%</span>
        <el-button size="small" circle @click="zoomIn">+</el-button>
        <el-button size="small" circle @click="resetZoom"><Refresh /></el-button>
      </div>
    </div>
    
    <!-- 节点任务配置面板 -->
    <el-drawer
      v-model="drawerVisible"
      :title="selectedNode ? selectedNode.title : '节点任务配置'"
      size="70%"
    >
      <NodeTaskConfig
        v-model="drawerVisible"
        :project-id="projectId"
        :template-id="templateId"
        :template-name="templateData ? getLocalizedText(templateData.template_name) : ''"
        :nodes="templateData ? templateData.nodes || [] : []"
      />
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { FullScreen, Refresh, CircleClose, Download, ArrowDown } from '@element-plus/icons-vue'
import axios from '../api/axios'
import NodeTaskConfig from './NodeTaskConfig.vue'
import { useThemeStore } from '../stores/theme'

const themeStore = useThemeStore()

const props = defineProps({
  projectId: String,
  templateId: String,
  canEdit: Boolean
})

const emit = defineEmits(['node-click', 'config-updated'])

// 数据
const canvasRef = ref(null)
const loading = ref(false)
const error = ref(null)
const viewMode = ref('simple')
const currentLocale = ref('zh-CN') // 语言切换：zh-CN 或 en-US
const drawerVisible = ref(false)
const selectedNode = ref(null)
const hoveredNode = ref(null)
const zoomLevel = ref(1)

const templateData = ref(null)
const taskConfigs = ref([])

// 主题检测
const isDark = computed(() => themeStore.isDark)

// 布局常量（与 swimlane_viewer.html 一致）
const ROLE_HEADER_WIDTH = 170
const STAGE_HEADER_HEIGHT = 92
const LANE_WIDTH = 240
const BRANCH_BASE_HEIGHT = 136
const STAGE_GAP = 20
const CONTENT_PADDING = 24
const NODE_WIDTH = 184
const NODE_HEIGHT = 68
const INNER_VERTICAL_GAP = 36
const BRANCH_VERTICAL_PADDING = 32

// 节点类型颜色 - 浅色主题适配
const NODE_TYPE_COLORS = {
  task: { fill: '#eff6ff', stroke: '#3b82f6' },       // 浅蓝背景，蓝边框
  review: { fill: '#faf5ff', stroke: '#8b5cf6' },     // 浅紫背景，紫边框
  decision: { fill: '#fff7ed', stroke: '#f97316' },   // 浅橙背景，橙边框
  milestone: { fill: '#ecfdf5', stroke: '#10b981' }   // 浅绿背景，绿边框
}

// 边类型颜色
const EDGE_TYPE_COLORS = {
  feedback: { stroke: '#f97316', dashArray: '10 6' },     // 橙色，长虚线
  dependency: { stroke: '#8b5cf6', dashArray: '7 5' },    // 紫色，虚线
  default: { stroke: '#3b82f6', dashArray: 'none' }       // 蓝色，实线
}

// 阶段基础颜色 (用于同色系深浅变化)
const STAGE_BASE_COLORS = [
  { r: 59, g: 130, b: 246 },   // blue
  { r: 139, g: 92, b: 246 },   // purple
  { r: 16, g: 185, b: 129 },   // green
  { r: 245, g: 158, b: 11 },   // orange
  { r: 236, g: 72, b: 153 },   // pink
  { r: 6, g: 182, b: 212 },    // cyan
  { r: 99, g: 102, b: 241 },   // indigo
]

// 生成同阶段分支颜色（所有分支使用相同的基础色，根据主题调整透明度）
const generateBranchColors = (stageIndex, isDark) => {
  const baseColor = STAGE_BASE_COLORS[stageIndex % STAGE_BASE_COLORS.length]
  // 深色主题使用更低透明度，浅色主题使用更高透明度
  const alpha = isDark ? 0.15 : 0.08
  return `rgba(${baseColor.r}, ${baseColor.g}, ${baseColor.b}, ${alpha})`
}

// 加载数据
const loadData = async () => {
  loading.value = true
  error.value = null
  
  try {
    if (props.templateId) {
      const templateRes = await axios.get(`/swimlane/templates/${props.templateId}`)
      if (templateRes.data.success) {
        templateData.value = templateRes.data.data
      } else {
        error.value = '加载模板数据失败'
      }
    } else {
      const templateListRes = await axios.get(
        `/project-config/${props.projectId}/swimlane-templates`
      )
      
      if (templateListRes.data.success && templateListRes.data.data.length > 0) {
        const templateId = templateListRes.data.data[0].template_id
        
        const templateRes = await axios.get(`/swimlane/templates/${templateId}`)
        if (templateRes.data.success) {
          templateData.value = templateRes.data.data
        } else {
          error.value = '加载模板数据失败'
        }
      } else {
        templateData.value = null
      }
    }
    
    if (props.templateId) {
      const configRes = await axios.get(`/node-tasks/by-template/${props.templateId}`)
      if (configRes.data.success) {
        taskConfigs.value = configRes.data.data || []
      }
    }
  } catch (err) {
    console.error('加载泳道图数据失败:', err)
    error.value = err.response?.data?.message || '加载泳道图数据失败，请检查网络连接'
  } finally {
    loading.value = false
  }
}

// 计算布局（参考 swimlane_viewer.html 的 buildLayout 函数）
const layout = computed(() => {
  if (!templateData.value) return null
  
  const data = templateData.value
  
  // 排序角色和阶段
  const roles = [...(data.roles || [])].sort((a, b) => (a.order || 0) - (b.order || 0))
  const stages = [...(data.stages || [])].sort((a, b) => (a.order || 0) - (b.order || 0))
  
  // 按 stage_id 分组 branches
  const branchesByStage = new Map()
  ;(data.branches || []).forEach(branch => {
    const stageId = branch.stage_id || branch.stageId
    if (!branchesByStage.has(stageId)) {
      branchesByStage.set(stageId, [])
    }
    branchesByStage.get(stageId).push(branch)
  })
  
  branchesByStage.forEach(branches => {
    branches.sort((a, b) => (a.order || 0) - (b.order || 0))
  })
  
  // 角色位置映射
  const rolePositions = new Map()
  roles.forEach((role, index) => {
    const roleId = role.role_id || role.id
    rolePositions.set(roleId, {
      x: ROLE_HEADER_WIDTH + index * LANE_WIDTH,
      width: LANE_WIDTH,
      index
    })
  })
  
  // 按 branchId::roleId 索引节点
  const nodesByBranchRole = new Map()
  ;(data.nodes || []).forEach(node => {
    let branchId = node.branch_id || node.branchId
    const roleId = node.role_id || node.roleId
    // If branch_id is empty, use the stage's default branch
    if (!branchId) {
      const stageId = node.stage_id || node.stageId
      branchId = `${stageId}_default`
    }
    const key = `${branchId}::${roleId}`
    if (!nodesByBranchRole.has(key)) {
      nodesByBranchRole.set(key, [])
    }
    nodesByBranchRole.get(key).push(node)
  })
  
  nodesByBranchRole.forEach(nodes => {
    nodes.sort((a, b) => (a.order || 0) - (b.order || 0))
  })
  
  // 计算每个分支在每个角色下的节点数量
  const branchNodeCountsByRole = new Map()
  nodesByBranchRole.forEach((nodes, key) => {
    const [branchId, roleId] = key.split('::')
    if (!branchNodeCountsByRole.has(branchId)) {
      branchNodeCountsByRole.set(branchId, new Map())
    }
    branchNodeCountsByRole.get(branchId).set(roleId, nodes.length)
  })
  
  // 计算阶段和分支布局
  const stageLayouts = []
  let currentY = STAGE_HEADER_HEIGHT
  
  stages.forEach((stage, stageIndex) => {
    const stageId = stage.stage_id || stage.id
    const branches = branchesByStage.get(stageId) || []
    const branchLayouts = []
    let branchY = currentY
    
    if (!branches.length) {
      branchLayouts.push({
        id: `${stageId}_default`,
        stageId: stageId,
        order: 1,
        name: null,
        y: branchY,
        height: BRANCH_BASE_HEIGHT
      })
      branchY += BRANCH_BASE_HEIGHT
    } else {
      branches.forEach(branch => {
        const branchId = branch.branch_id || branch.id
        const roleCounts = branchNodeCountsByRole.get(branchId)
        const maxNodesInRole = roleCounts ? Math.max(...roleCounts.values()) : 0
        const calculatedHeight = maxNodesInRole > 0
          ? maxNodesInRole * NODE_HEIGHT + Math.max(0, maxNodesInRole - 1) * INNER_VERTICAL_GAP + BRANCH_VERTICAL_PADDING
          : BRANCH_BASE_HEIGHT
        const branchHeight = Math.max(BRANCH_BASE_HEIGHT, calculatedHeight)
        
        branchLayouts.push({
          ...branch,
          id: branchId,
          y: branchY,
          height: branchHeight
        })
        branchY += branchHeight
      })
    }
    
    const stageHeight = branchY - currentY
    
    // 为每个分支添加颜色（同阶段所有分支使用相同颜色）
    const branchColor = generateBranchColors(stageIndex, isDark.value)
    const branchesWithColor = branchLayouts.map((branch) => ({
      ...branch,
      color: branchColor
    }))
    
    stageLayouts.push({
      ...stage,
      id: stageId,
      y: currentY,
      height: stageHeight,
      baseColor: STAGE_BASE_COLORS[stageIndex % STAGE_BASE_COLORS.length],
      branches: branchesWithColor
    })
    currentY = branchY + STAGE_GAP
  })
  
  // 构建分支位置映射
  const branchPositionMap = new Map()
  stageLayouts.forEach(stage => {
    stage.branches.forEach(branch => {
      branchPositionMap.set(branch.id, branch)
    })
  })
  
  // 计算节点布局
  const nodeLayouts = []
  
  // 计算每个分支的起始 Y 坐标（垂直居中）
  const branchStartY = new Map()
  branchPositionMap.forEach(branch => {
    const branchId = branch.id
    const roleCounts = branchNodeCountsByRole.get(branchId)
    const maxCount = roleCounts ? Math.max(...roleCounts.values()) : 0
    if (maxCount > 0) {
      const totalHeight = maxCount * NODE_HEIGHT + Math.max(0, maxCount - 1) * INNER_VERTICAL_GAP
      const startY = branch.y + Math.max(16, (branch.height - totalHeight) / 2)
      branchStartY.set(branchId, startY)
    }
  })
  
  // 布局每个节点
  nodesByBranchRole.forEach((nodes, key) => {
    const [branchId, roleId] = key.split('::')
    const branch = branchPositionMap.get(branchId)
    const role = rolePositions.get(roleId)
    
    if (!branch || !role) return
    
    const startY = branchStartY.get(branchId) || branch.y + 16
    
    nodes.forEach((node, index) => {
      const nodeId = node.node_id || node.id
      const x = role.x + (role.width - NODE_WIDTH) / 2
      const y = startY + index * (NODE_HEIGHT + INNER_VERTICAL_GAP)
      
      const nodeType = node.node_type || 'task'
      const colors = NODE_TYPE_COLORS[nodeType] || NODE_TYPE_COLORS.task
      
      nodeLayouts.push({
        ...node,
        id: nodeId,
        title: getLocalizedText(node.title),
        x,
        y,
        width: NODE_WIDTH,
        height: NODE_HEIGHT,
        centerX: x + NODE_WIDTH / 2,
        centerY: y + NODE_HEIGHT / 2,
        fillColor: colors.fill,
        strokeColor: colors.stroke,
        type: nodeType,
        roleId,
        branchId,
        hasConfig: hasTaskConfig(nodeId)
      })
    })
  })
  
  // 计算边布局 - 优化的正交路径算法
  const edgeLayouts = []
  const occupiedHorizY = new Map()
  const occupiedVertX = new Map()

  // 检查水平线是否与节点碰撞（增强版：检查更精确的碰撞区域）
  const horizLineHitsNode = (y, x1, x2, excludeNodes = []) => {
    const minX = Math.min(x1, x2)
    const maxX = Math.max(x1, x2)
    return nodeLayouts.some(node => {
      if (excludeNodes.includes(node.id)) return false
      const nodeTop = node.y
      const nodeBottom = node.y + node.height
      const nodeLeft = node.x
      const nodeRight = node.x + node.width
      return y >= nodeTop - 4 && y <= nodeBottom + 4 && minX <= nodeRight + 4 && maxX >= nodeLeft - 4
    })
  }

  // 检查垂直线是否与节点碰撞
  const vertLineHitsNode = (x, y1, y2, excludeNodes = []) => {
    const minY = Math.min(y1, y2)
    const maxY = Math.max(y1, y2)
    return nodeLayouts.some(node => {
      if (excludeNodes.includes(node.id)) return false
      const nodeTop = node.y
      const nodeBottom = node.y + node.height
      const nodeLeft = node.x
      const nodeRight = node.x + node.width
      return x >= nodeLeft - 4 && x <= nodeRight + 4 && minY <= nodeBottom + 4 && maxY >= nodeTop - 4
    })
  }

  // 检查水平线是否被占用（包括其他边和节点）
  const isHorizYOccupied = (y, startX, endX, excludeNodes = []) => {
    const minGap = 12
    const entries = occupiedHorizY.get(Math.round(y)) || []
    const edgeOverlap = entries.some(([s, e]) => !(endX + minGap < s || startX - minGap > e))
    return edgeOverlap || horizLineHitsNode(y, startX, endX, excludeNodes)
  }

  // 检查垂直线是否被占用
  const isVertXOccupied = (x, startY, endY, excludeNodes = []) => {
    const minGap = 12
    const entries = occupiedVertX.get(Math.round(x)) || []
    const edgeOverlap = entries.some(([s, e]) => !(endY + minGap < s || startY - minGap > e))
    return edgeOverlap || vertLineHitsNode(x, startY, endY, excludeNodes)
  }

  // 占用水平线位置
  const occupyHorizY = (y, startX, endX) => {
    const key = Math.round(y)
    if (!occupiedHorizY.has(key)) occupiedHorizY.set(key, [])
    occupiedHorizY.get(key).push([Math.min(startX, endX), Math.max(startX, endX)])
  }

  // 占用垂直线位置
  const occupyVertX = (x, startY, endY) => {
    const key = Math.round(x)
    if (!occupiedVertX.has(key)) occupiedVertX.set(key, [])
    occupiedVertX.get(key).push([Math.min(startY, endY), Math.max(startY, endY)])
  }

  // 寻找清晰的水平线位置（增强版：更大的搜索范围）
  const findClearHorizY = (preferredY, startX, endX, excludeNodes = []) => {
    let y = preferredY
    for (let step = 0; step < 50; step++) {
      const candidates = [preferredY + step * 6, preferredY - step * 6]
      for (const c of candidates) {
        if (c >= STAGE_HEADER_HEIGHT && !isHorizYOccupied(c, startX, endX, excludeNodes)) {
          y = c
          break
        }
      }
      if (y !== preferredY) break
    }
    occupyHorizY(y, startX, endX)
    return y
  }

  // 寻找清晰的垂直线位置
  const findClearVertX = (preferredX, startY, endY, excludeNodes = []) => {
    let x = preferredX
    for (let step = 0; step < 50; step++) {
      const candidates = [preferredX + step * 6, preferredX - step * 6]
      for (const c of candidates) {
        if (!isVertXOccupied(c, startY, endY, excludeNodes)) {
          x = c
          break
        }
      }
      if (x !== preferredX) break
    }
    occupyVertX(x, startY, endY)
    return x
  }

  // 节点各边占用计数器
  const nodeEdgeUsage = new Map()
  const getEdgeUsage = (nodeId, side) => nodeEdgeUsage.get(`${nodeId}::${side}`) || 0
  const incrementEdgeUsage = (nodeId, side) => {
    nodeEdgeUsage.set(`${nodeId}::${side}`, getEdgeUsage(nodeId, side) + 1)
  }

  // 获取连接点（智能版：优先选择空闲边，确保箭头垂直于目标节点）
  const getConnectionPoint = (node, edgeType, isSource, targetNode, specifiedSide) => {
    const nodeType = node.type
    const isDecision = nodeType === 'decision'

    // 辅助函数：返回指定边的连接点
    const getPointForSide = (side) => {
      if (side === 'right') return { x: node.x + node.width, y: node.centerY, side: 'right' }
      if (side === 'left') return { x: node.x, y: node.centerY, side: 'left' }
      if (side === 'top') return { x: node.centerX, y: node.y, side: 'top' }
      if (side === 'bottom') return { x: node.centerX, y: node.y + node.height, side: 'bottom' }
      return { x: node.centerX, y: node.y, side: 'top' }
    }

    // 如果指定了边，直接使用并记录占用
    if (specifiedSide) {
      incrementEdgeUsage(node.id, specifiedSide)
      return getPointForSide(specifiedSide)
    }

    // 决策节点特殊处理
    if (isDecision && isSource) {
      if (edgeType === 'feedback') {
        const side = targetNode && targetNode.centerX > node.centerX ? 'right' : 'left'
        incrementEdgeUsage(node.id, side)
        return getPointForSide(side)
      }
      incrementEdgeUsage(node.id, 'bottom')
      return getPointForSide('bottom')
    }

    // 根据目标位置确定各边的优先级（优先考虑箭头垂直于目标节点）
    let sidePriority = []
    if (targetNode) {
      const dx = targetNode.centerX - node.centerX
      const dy = targetNode.centerY - node.centerY
      const absDx = Math.abs(dx)
      const absDy = Math.abs(dy)

      if (absDx > absDy * 1.2) {
        // 目标在水平方向，优先选左右边，箭头垂直进入
        if (dx > 0) {
          sidePriority = ['right', 'top', 'bottom', 'left']
        } else {
          sidePriority = ['left', 'top', 'bottom', 'right']
        }
      } else if (absDy > absDx * 1.2) {
        // 目标在垂直方向，优先选上下边，箭头垂直进入
        if (dy > 0) {
          sidePriority = ['bottom', 'left', 'right', 'top']
        } else {
          sidePriority = ['top', 'left', 'right', 'bottom']
        }
      } else {
        // 斜向，根据主导方向判断
        if (absDx > absDy) {
          sidePriority = dx > 0
            ? ['right', 'bottom', 'top', 'left']
            : ['left', 'bottom', 'top', 'right']
        } else {
          sidePriority = dy > 0
            ? ['bottom', 'right', 'left', 'top']
            : ['top', 'right', 'left', 'bottom']
        }
      }
    } else {
      // 无目标节点时按默认优先级
      sidePriority = isSource
        ? ['bottom', 'right', 'left', 'top']
        : ['top', 'left', 'right', 'bottom']
    }

    // 优先选择使用次数最少的边
    const bestSide = sidePriority.sort((a, b) => getEdgeUsage(node.id, a) - getEdgeUsage(node.id, b))[0]
    incrementEdgeUsage(node.id, bestSide)
    return getPointForSide(bestSide)
  }

  // 构建路径（智能版：优先2段L形，必要时3段）
  const buildPath = (start, end, fromNode, toNode) => {
    const excludeNodes = [fromNode.id, toNode.id]

    // 方案0: 直接直线（1段）
    const sameX = Math.abs(start.x - end.x) < 3
    const sameY = Math.abs(start.y - end.y) < 3
    if (sameX && !vertLineHitsNode(start.x, start.y, end.y, excludeNodes)) {
      return { d: `M ${start.x} ${start.y} L ${end.x} ${end.y}` }
    }
    if (sameY && !horizLineHitsNode(start.y, start.x, end.x, excludeNodes)) {
      return { d: `M ${start.x} ${start.y} L ${end.x} ${end.y}` }
    }

    // 方案1: L形路径 - 转折点在 (start.x, end.y)
    // 即: 从start垂直走到end.y，再水平走到end
    const tryPath1 = () => {
      const v1 = Math.min(start.y, end.y), v2 = Math.max(start.y, end.y)
      const h1 = Math.min(start.x, end.x), h2 = Math.max(start.x, end.x)
      // 垂直段在start.x，从start.y到end.y
      // 水平段在end.y，从start.x到end.x
      const vertClear = !vertLineHitsNode(start.x, v1, v2, excludeNodes) && !isVertXOccupied(start.x, v1, v2, excludeNodes)
      const horizClear = !horizLineHitsNode(end.y, h1, h2, excludeNodes) && !isHorizYOccupied(end.y, h1, h2, excludeNodes)
      if (vertClear && horizClear) {
        occupyVertX(start.x, v1, v2)
        occupyHorizY(end.y, h1, h2)
        return { d: `M ${start.x} ${start.y} L ${start.x} ${end.y} L ${end.x} ${end.y}` }
      }
      return null
    }

    // 方案2: L形路径 - 转折点在 (end.x, start.y)
    // 即: 从start水平走到end.x，再垂直走到end
    const tryPath2 = () => {
      const v1 = Math.min(start.y, end.y), v2 = Math.max(start.y, end.y)
      const h1 = Math.min(start.x, end.x), h2 = Math.max(start.x, end.x)
      // 水平段在start.y，从start.x到end.x
      // 垂直段在end.x，从start.y到end.y
      const horizClear = !horizLineHitsNode(start.y, h1, h2, excludeNodes) && !isHorizYOccupied(start.y, h1, h2, excludeNodes)
      const vertClear = !vertLineHitsNode(end.x, v1, v2, excludeNodes) && !isVertXOccupied(end.x, v1, v2, excludeNodes)
      if (horizClear && vertClear) {
        occupyHorizY(start.y, h1, h2)
        occupyVertX(end.x, v1, v2)
        return { d: `M ${start.x} ${start.y} L ${end.x} ${start.y} L ${end.x} ${end.y}` }
      }
      return null
    }

    // 优先尝试L形（2段），两种方案都试一下
    const path1 = tryPath1()
    if (path1) return path1
    const path2 = tryPath2()
    if (path2) return path2

    // Fallback: 3段路径（找清晰的中转线）
    const midY = findClearHorizY((start.y + end.y) / 2, start.x, end.x, excludeNodes)
    return { d: `M ${start.x} ${start.y} L ${start.x} ${midY} L ${end.x} ${midY} L ${end.x} ${end.y}` }
  }

  // 渲染边 - 参考 swimlane_viewer.html 实现
  const edges = data.edges || []
  edges.forEach(edge => {
    const fromId = edge.from_node_id || edge.from
    const toId = edge.to_node_id || edge.to
    const fromNode = nodeLayouts.find(n => n.id === fromId)
    const toNode = nodeLayouts.find(n => n.id === toId)

    if (!fromNode || !toNode) {
      console.warn('Edge node not found:', fromId, '->', toId)
      return
    }

    const edgeType = edge.edge_type || edge.type || 'default'
    const edgeColors = EDGE_TYPE_COLORS[edgeType] || EDGE_TYPE_COLORS.default
    const markerId = 'arrowhead'

    // 自环处理
    if (fromId === toId) {
      const node = fromNode
      const loopOffset = 50
      const loopHeight = 40
      const startX = node.x + node.width
      const startY = node.y + node.height / 2
      const cp1x = startX + loopOffset
      const cp1y = startY - loopHeight
      const cp2x = startX + loopOffset
      const cp2y = startY + loopHeight
      const path = `M ${startX} ${startY} C ${cp1x} ${cp1y}, ${cp2x} ${cp2y}, ${startX} ${startY}`

      edgeLayouts.push({
        id: edge.edge_id || edge.id || `edge-${fromId}-${toId}`,
        path,
        strokeColor: edgeColors.stroke,
        dashArray: edgeColors.dashArray,
        markerEnd: `url(#${markerId})`
      })
      return
    }

    // 添加 centerX/centerY 属性供连接点计算使用
    fromNode.centerX = fromNode.x + fromNode.width / 2
    fromNode.centerY = fromNode.y + fromNode.height / 2
    toNode.centerX = toNode.x + toNode.width / 2
    toNode.centerY = toNode.y + toNode.height / 2

    const start = getConnectionPoint(fromNode, edgeType, true, toNode, edge.source_side || edge.sourceSide)
    const end = getConnectionPoint(toNode, edgeType, false, fromNode, edge.target_side || edge.targetSide)
    const { d: path, mx, my } = buildPath(start, end, fromNode, toNode)

    edgeLayouts.push({
      id: edge.edge_id || edge.id || `edge-${fromId}-${toId}`,
      path,
      strokeColor: edgeColors.stroke,
      dashArray: edgeColors.dashArray,
      markerEnd: `url(#${markerId})`
    })
  })
  
  return {
    roles,
    stages: stageLayouts,
    nodes: nodeLayouts,
    edges: edgeLayouts,
    roleHeaderWidth: ROLE_HEADER_WIDTH,
    stageHeaderHeight: STAGE_HEADER_HEIGHT,
    laneWidth: LANE_WIDTH,
    width: ROLE_HEADER_WIDTH + roles.length * LANE_WIDTH,
    height: currentY + CONTENT_PADDING
  }
})

// 获取本地化的文本
const getLocalizedText = (fieldValue) => {
  if (!fieldValue) return ''
  
  // 如果是字符串，尝试解析为 JSON
  if (typeof fieldValue === 'string') {
    // 检查是否是 JSON 字符串
    if (fieldValue.startsWith('{') || fieldValue.startsWith('[')) {
      try {
        fieldValue = JSON.parse(fieldValue)
      } catch (e) {
        // 解析失败，返回原字符串
        return fieldValue
      }
    } else {
      // 普通字符串，直接返回
      return fieldValue
    }
  }
  
  // 根据当前语言返回对应的值
  if (currentLocale.value === 'zh-CN') {
    return fieldValue['zh-CN'] || fieldValue['zh_CN'] || fieldValue['en-US'] || fieldValue['en_US'] || fieldValue.en || ''
  } else {
    return fieldValue['en-US'] || fieldValue['en_US'] || fieldValue['en'] || fieldValue['zh-CN'] || fieldValue['zh_CN'] || ''
  }
}

// 辅助函数
const getRoleName = (role) => {
  return getLocalizedText(role.role_name) || role.id
}

const getStageName = (stage) => {
  return getLocalizedText(stage.stage_name) || stage.id
}

const getBranchName = (branch) => {
  return getLocalizedText(branch.branch_name) || ''
}

const getNodeTitle = (node) => {
  return getLocalizedText(node.title) || node.id
}

const hasTaskConfig = (nodeId) => {
  return taskConfigs.value.some(config => config.node_id === nodeId)
}

const handleNodeClick = (node) => {
  selectedNode.value = node
  drawerVisible.value = true
  emit('node-click', node)
}

const handleConfigSave = (config) => {
  emit('config-updated', config)
  drawerVisible.value = false
  loadData()
}

// 缩放控制
const zoomIn = () => {
  zoomLevel.value = Math.min(zoomLevel.value * 1.2, 3)
  applyZoom()
}

const zoomOut = () => {
  zoomLevel.value = Math.max(zoomLevel.value / 1.2, 0.3)
  applyZoom()
}

const resetZoom = () => {
  zoomLevel.value = 1
  applyZoom()
}

const applyZoom = () => {
  if (canvasRef.value) {
    const svg = canvasRef.value.querySelector('svg')
    if (svg) {
      svg.style.transform = `scale(${zoomLevel.value})`
      svg.style.transformOrigin = 'top left'
    }
  }
}

const fitToScreen = () => {
  if (canvasRef.value && layout.value) {
    const container = canvasRef.value
    const containerWidth = container.clientWidth - 40
    const scale = containerWidth / layout.value.width
    zoomLevel.value = Math.min(scale, 1)
    applyZoom()
  }
}

const createTemplate = () => {
  ElMessage.info('请使用"泳道图模板"标签页创建模板')
}

// ==================== 导出功能 ====================
const handleExport = (command) => {
  if (command === 'image') {
    exportAsImage()
  } else if (command === 'csv') {
    exportAsCSV()
  }
}

const exportAsImage = () => {
  if (!canvasRef.value || !layout.value) return

  const svgEl = canvasRef.value.querySelector('svg')
  if (!svgEl) {
    ElMessage.error('未找到泳道图SVG元素')
    return
  }

  try {
    // 克隆SVG
    const clonedSvg = svgEl.cloneNode(true)
    clonedSvg.style.transform = 'none'

    // 移除transform属性，确保完整尺寸
    clonedSvg.removeAttribute('transform')
    clonedSvg.setAttribute('xmlns', 'http://www.w3.org/2000/svg')
    clonedSvg.setAttribute('xmlns:xlink', 'http://www.w3.org/1999/xlink')
    clonedSvg.setAttribute('width', layout.value.width)
    clonedSvg.setAttribute('height', layout.value.height)
    clonedSvg.setAttribute('viewBox', `0 0 ${layout.value.width} ${layout.value.height}`)

    // 将 foreignObject 替换为 SVG text 元素
    const foreignObjects = clonedSvg.querySelectorAll('foreignObject')
    const svgNS = 'http://www.w3.org/2000/svg'

    foreignObjects.forEach(fo => {
      const x = parseFloat(fo.getAttribute('x') || 0)
      const y = parseFloat(fo.getAttribute('y') || 0)
      const width = parseFloat(fo.getAttribute('width') || 0)
      const height = parseFloat(fo.getAttribute('height') || 0)
      const div = fo.querySelector('div')
      const text = div ? div.textContent.trim() : ''
      if (!text) {
        fo.parentNode.removeChild(fo)
        return
      }

      // 判断是阶段标题还是节点标题
      const isStageTitle = fo.parentNode.classList.contains('stage-labels')
      const isBranchLabel = fo.parentNode.classList.contains('branch-labels')
      const isNodeText = !isStageTitle && !isBranchLabel

      // 创建 text 元素
      const textEl = document.createElementNS(svgNS, 'text')
      textEl.setAttribute('x', x + width / 2)
      textEl.setAttribute('text-anchor', 'middle')
      textEl.setAttribute('pointer-events', 'none')

      if (isStageTitle) {
        textEl.setAttribute('y', y + height / 2 + 6)
        textEl.setAttribute('font-size', '14')
        textEl.setAttribute('font-weight', '600')
        textEl.setAttribute('fill', '#ffffff')
        textEl.textContent = text
      } else if (isBranchLabel) {
        textEl.setAttribute('y', y + height / 2 + 5)
        textEl.setAttribute('font-size', '12')
        textEl.setAttribute('font-weight', '500')
        textEl.setAttribute('fill', '#ffffff')
        textEl.textContent = text
      } else {
        // 节点标题：支持多行文本
        textEl.setAttribute('font-size', '12')
        textEl.setAttribute('font-weight', '500')
        textEl.setAttribute('fill', '#1f2937')

        // 简单的文本换行（按字符数切分）
        const maxChars = 8
        const lines = []
        let remaining = text
        while (remaining.length > 0) {
          lines.push(remaining.slice(0, maxChars))
          remaining = remaining.slice(maxChars)
        }
        if (lines.length === 0) lines.push(text)

        const lineHeight = 16
        const totalHeight = lines.length * lineHeight
        const startY = y + (height - totalHeight) / 2 + lineHeight - 2

        lines.forEach((line, i) => {
          const tspan = document.createElementNS(svgNS, 'tspan')
          tspan.setAttribute('x', x + width / 2)
          tspan.setAttribute('y', startY + i * lineHeight)
          tspan.textContent = line
          textEl.appendChild(tspan)
        })
      }

      fo.parentNode.replaceChild(textEl, fo)
    })

    // 内联样式：为元素设置明确的填充色
    const nodeRects = clonedSvg.querySelectorAll('.node-shape')
    nodeRects.forEach(rect => {
      // 保留原有 fill 和 stroke 属性（SVG属性在序列化时会保留）
    })

    // 序列化SVG
    const serializer = new XMLSerializer()
    let svgString = serializer.serializeToString(clonedSvg)

    // 在 SVG 开始标签之后、第一个子元素之前插入白色背景
    // 找到第一个 < 的位置（即 SVG 开始标签之后）
    const firstChildIndex = svgString.indexOf('>', svgString.indexOf('<svg')) + 1
    const bgRect = `<rect x="0" y="0" width="${layout.value.width}" height="${layout.value.height}" fill="#ffffff"/>`
    svgString = svgString.slice(0, firstChildIndex) + bgRect + svgString.slice(firstChildIndex)

    const svgBlob = new Blob([svgString], { type: 'image/svg+xml;charset=utf-8' })
    const url = URL.createObjectURL(svgBlob)

    const img = new Image()
    img.crossOrigin = 'anonymous'

    const timeoutId = setTimeout(() => {
      ElMessage.error('图片导出超时，请尝试使用浏览器截图功能')
      URL.revokeObjectURL(url)
    }, 10000)

    img.onload = () => {
      clearTimeout(timeoutId)
      try {
        const scale = 2
        const canvas = document.createElement('canvas')
        canvas.width = layout.value.width * scale
        canvas.height = layout.value.height * scale
        const ctx = canvas.getContext('2d')
        ctx.fillStyle = '#ffffff'
        ctx.fillRect(0, 0, canvas.width, canvas.height)
        ctx.scale(scale, scale)
        ctx.drawImage(img, 0, 0, layout.value.width, layout.value.height)

        canvas.toBlob((blob) => {
          if (blob) {
            const templateName = templateData.value ? getLocalizedText(templateData.value.template_name) : 'swimlane'
            const a = document.createElement('a')
            a.href = URL.createObjectURL(blob)
            a.download = `${templateName}.png`
            a.click()
            URL.revokeObjectURL(a.href)
            ElMessage.success('泳道图图片已导出')
          } else {
            ElMessage.error('图片生成失败')
          }
        }, 'image/png')
      } catch (e) {
        console.error('canvas绘制失败:', e)
        ElMessage.error('图片导出失败: ' + e.message)
      }
      URL.revokeObjectURL(url)
    }
    img.onerror = (e) => {
      clearTimeout(timeoutId)
      console.error('SVG图片加载失败:', e)
      ElMessage.error('SVG渲染失败，请尝试使用浏览器截图功能')
      URL.revokeObjectURL(url)
    }
    img.src = url
  } catch (e) {
    console.error('导出图片失败:', e)
    ElMessage.error('导出图片失败: ' + e.message)
  }
}

const exportAsCSV = () => {
  if (!templateData.value || !layout.value) return

  const data = templateData.value
  const nodes = data.nodes || []
  const roles = data.roles || []
  const stages = data.stages || []

  // 构建角色和阶段的映射
  const roleMap = new Map()
  roles.forEach(r => roleMap.set(r.role_id, r))
  const stageMap = new Map()
  stages.forEach(s => stageMap.set(s.stage_id, s))

  // CSV表头
  const headers = ['序号', '节点ID', '节点名称', '节点类型', '所属角色ID', '所属角色名称', '所属阶段ID', '所属阶段名称', '分支ID', '排序号']
  const rows = [headers]

  // 按order排序节点
  const sortedNodes = [...nodes].sort((a, b) => (a.order || 0) - (b.order || 0))

  sortedNodes.forEach((node, index) => {
    const role = roleMap.get(node.role_id)
    const stage = stageMap.get(node.stage_id)
    const nodeTitle = getLocalizedText(node.title) || node.node_id
    const roleName = role ? (getLocalizedText(role.role_name) || role.role_id) : node.role_id
    const stageName = stage ? (getLocalizedText(stage.stage_name) || stage.stage_id) : node.stage_id

    rows.push([
      index + 1,
      node.node_id,
      nodeTitle,
      node.node_type || 'task',
      node.role_id,
      roleName,
      node.stage_id,
      stageName,
      node.branch_id || '',
      node.order || 0
    ])
  })

  // 生成CSV字符串（使用BOM头确保Excel正确识别中文）
  const csvContent = '\uFEFF' + rows.map(row =>
    row.map(cell => {
      const str = String(cell)
      // 包含逗号、引号或换行时需要用引号包裹
      if (str.includes(',') || str.includes('"') || str.includes('\n')) {
        return '"' + str.replace(/"/g, '""') + '"'
      }
      return str
    }).join(',')
  ).join('\n')

  // 下载
  const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8' })
  const templateName = getLocalizedText(data.template_name) || 'swimlane'
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `${templateName}_节点信息.csv`
  a.click()
  URL.revokeObjectURL(a.href)
  ElMessage.success(`已导出 ${sortedNodes.length} 个节点信息`)
}

const showBatchConfig = () => {
  ElMessage.info('批量配置功能开发中')
}

onMounted(() => {
  loadData()
})

watch(() => props.templateId, loadData)
</script>

<style scoped>
.swimlane-visualization {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--bg-card);
  border-radius: 8px;
  overflow: hidden;
}

.toolbar {
  padding: 12px 20px;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.toolbar-left .title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.loading-container,
.error-container,
.empty-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px;
  color: var(--text-muted);
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border-color);
  border-top-color: var(--primary);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.error-container {
  color: #ef4444;
}

.error-container p {
  margin: 12px 0;
}

.empty-container .hint {
  color: var(--text-muted);
  font-size: 14px;
  margin-top: 8px;
}

.canvas-wrapper {
  flex: 1;
  overflow: auto;
  padding: 20px;
  position: relative;
  background: var(--bg-tertiary);
}

.swimlane-svg {
  background: var(--bg-card);
  border-radius: 8px;
  box-shadow: var(--shadow);
  transition: transform 0.2s ease;
}

.stage-title-text {
  font-size: 13px;
  font-weight: 600;
  fill: var(--text-primary);
  line-height: 1.4;
  word-break: break-word;
}

.node-group {
  cursor: pointer;
  transition: all 0.2s;
}

.node-rect {
  transition: all 0.2s;
}

.node-group:hover .node-rect {
  filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.15));
  stroke-width: 3;
}

.node-text-content {
  font-size: 12px;
  color: #1e3a5f;
  font-weight: 500;
  line-height: 1.3;
  text-align: center;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.zoom-controls {
  position: absolute;
  bottom: 30px;
  right: 30px;
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--bg-card);
  padding: 8px 12px;
  border-radius: 8px;
  box-shadow: var(--shadow);
}

.zoom-level {
  color: var(--text-secondary);
  font-size: 13px;
  min-width: 50px;
  text-align: center;
}

:deep(.el-drawer__header) {
  margin-bottom: 0;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
}

:deep(.el-drawer__body) {
  padding: 0;
}

/* 深色主题适配 - Element Plus 组件 */
:deep(.el-radio-button__inner) {
  background-color: var(--bg-tertiary);
  border-color: var(--border-color);
  color: var(--text-secondary);
}

:deep(.el-radio-button__orig-radio:checked + .el-radio-button__inner) {
  background-color: var(--primary);
  border-color: var(--primary);
  color: #ffffff;
  box-shadow: var(--shadow-accent);
}

:deep(.el-button--default) {
  background-color: var(--bg-tertiary);
  border-color: var(--border-color);
  color: var(--text-secondary);
}

:deep(.el-button--default:hover) {
  background-color: var(--bg-hover);
  border-color: var(--border-accent);
  color: var(--accent);
}

:deep(.el-button--primary) {
  background-color: var(--primary);
  border-color: var(--primary);
  color: #ffffff;
}

:deep(.el-button--primary:hover) {
  background-color: var(--primary-light);
  border-color: var(--primary-light);
  box-shadow: var(--shadow-glow);
}

:deep(.el-tag) {
  background-color: var(--bg-tertiary);
  border-color: var(--border-color);
  color: var(--text-secondary);
}

:deep(.el-empty) {
  color: var(--text-secondary);
}

:deep(.el-empty__description) {
  color: var(--text-muted);
}
</style>
