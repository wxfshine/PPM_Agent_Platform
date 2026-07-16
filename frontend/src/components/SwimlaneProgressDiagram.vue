<template>
  <div class="swimlane-progress-diagram">
    <!-- 工具栏 -->
    <div class="toolbar">
      <div class="toolbar-left">
        <span class="title">当前运行的泳道图</span>
        <el-tag v-if="templateData" type="info" size="small">
          {{ getLocalizedText(templateData.template_name) }}
        </el-tag>
      </div>
      <div class="toolbar-right">
        <el-button size="small" @click="fitToScreen" :icon="FullScreen">适应屏幕</el-button>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-container">
      <div class="loading-spinner"></div>
      <p>正在加载泳道图数据...</p>
    </div>

    <!-- 空状态 -->
    <div v-else-if="!templateData || !layout" class="empty-container">
      <el-empty description="暂无泳道图数据" />
    </div>

    <!-- 泳道图画布 -->
    <div v-else class="canvas-wrapper" ref="canvasRef">
      <div class="svg-container" :style="{ width: `${zoomLevel * 100}%` }">
        <svg
          class="swimlane-svg"
          :viewBox="`0 0 ${layout.width} ${layout.height}`"
          preserveAspectRatio="xMidYMid meet"
        >
        <defs>
          <marker
            id="progress-arrowhead"
            markerWidth="10"
            markerHeight="10"
            refX="9"
            refY="5"
            orient="auto-start-reverse"
          >
            <path d="M 0 0 L 10 5 L 0 10 z" fill="#94a3b8" />
          </marker>
        </defs>

        <!-- 背景 -->
        <rect :width="layout.width" :height="layout.height" fill="#f8fafc" />

        <!-- 角色列背景 -->
        <g class="role-lanes">
          <rect
            v-for="(role, index) in layout.roles"
            :key="role.role_id"
            :x="layout.roleHeaderWidth + index * layout.laneWidth"
            :y="0"
            :width="layout.laneWidth"
            :height="layout.height"
            :fill="index % 2 === 0 ? '#f1f5f9' : '#ffffff'"
            stroke="#e2e8f0"
            stroke-width="0.5"
          />
        </g>

        <!-- 分支背景 -->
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
            stroke="#cbd5e1"
            stroke-width="1"
          />
          <template v-for="stage in layout.stages" :key="stage.id">
            <line
              v-for="branch in stage.branches.slice(1)"
              :key="branch.id + '-divider'"
              :x1="layout.roleHeaderWidth"
              :y1="branch.y"
              :x2="layout.width"
              :y2="branch.y"
              stroke="#cbd5e1"
              stroke-width="1"
            />
          </template>
        </g>

        <!-- 左上角标题 -->
        <rect
          :x="0" :y="0"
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
        >阶段 / 角色</text>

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
          <text
            v-for="stage in layout.stages"
            :key="stage.id + '-title'"
            :x="layout.roleHeaderWidth / 2"
            :y="stage.y + stage.height / 2"
            text-anchor="middle"
            dominant-baseline="middle"
            fill="white"
            font-size="13"
            font-weight="600"
          >{{ getStageName(stage) }}</text>
        </g>

        <!-- 分支标签 -->
        <g class="branch-labels">
          <template v-for="stage in layout.stages" :key="stage.id">
            <text
              v-for="branch in stage.branches"
              :key="branch.id + '-label'"
              :x="layout.roleHeaderWidth + 8"
              :y="branch.y + 16"
              fill="#64748b"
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
            stroke="#94a3b8"
            stroke-width="1.5"
            :stroke-dasharray="edge.dashArray"
            marker-end="url(#progress-arrowhead)"
          />
        </g>

        <!-- 节点 -->
        <g class="nodes">
          <g
            v-for="node in layout.nodes"
            :key="node.id"
            :transform="`translate(${node.x}, ${node.y})`"
            class="node-group"
          >
            <!-- 节点背景 - 根据状态着色 -->
            <rect
              :width="node.width"
              :height="node.height"
              :rx="8"
              :fill="getNodeFillColor(node)"
              :stroke="getNodeStrokeColor(node)"
              stroke-width="2"
              class="node-rect"
            />

            <!-- 状态图标 -->
            <circle
              :cx="node.width - 12"
              :cy="12"
              r="6"
              :fill="getStatusDotColor(node)"
              stroke="white"
              stroke-width="1.5"
            />

            <!-- 完成勾号 (已完成节点) -->
            <path
              v-if="getNodeStatus(node) === 'completed'"
              :d="`M${node.width - 16} 12 L${node.width - 12.5} 15.5 L${node.width - 7} 9`"
              fill="none"
              stroke="white"
              stroke-width="1.5"
              stroke-linecap="round"
              stroke-linejoin="round"
            />

            <!-- 节点标题 -->
            <text
              :x="8"
              :y="node.height / 2 - 8"
              font-size="12"
              font-weight="500"
              :fill="getNodeTextColor(node)"
            >
              <tspan v-for="(line, i) in getNodeTitleLines(node)" :key="i" :x="8" :dy="i === 0 ? 0 : 14">{{ line }}</tspan>
            </text>

            <!-- 完成时间 (已完成节点) -->
            <text
              v-if="getNodeStatus(node) === 'completed' && getNodeEndTime(node)"
              :x="8"
              :y="node.height - 18"
              font-size="10"
              :fill="getNodeTextColor(node)"
              opacity="0.8"
            >
              {{ getNodeEndTime(node) }}
            </text>

            <!-- 进度条 -->
            <rect
              :x="8"
              :y="node.height - 14"
              :width="node.width - 16"
              :height="5"
              rx="2"
              fill="rgba(0,0,0,0.1)"
            />
            <rect
              :x="8"
              :y="node.height - 14"
              :width="(node.width - 16) * getNodeProgress(node) / 100"
              :height="5"
              rx="2"
              :fill="getNodeStrokeColor(node)"
            />
          </g>
        </g>
      </svg>
      </div>

      <!-- 缩放控制 -->
      <div class="zoom-controls">
        <el-button size="small" circle @click="zoomOut">-</el-button>
        <span class="zoom-level">{{ Math.round(zoomLevel * 100) }}%</span>
        <el-button size="small" circle @click="zoomIn">+</el-button>
        <el-button size="small" circle @click="resetZoom"><Refresh /></el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { FullScreen, Refresh } from '@element-plus/icons-vue'
import axios from '../api/axios'

const props = defineProps({
  projectId: String,
  templateId: String,
  locale: {
    type: String,
    default: 'zh-CN'
  },
  nodeProgress: {
    type: Array,
    default: () => []
  }
})

const canvasRef = ref(null)
const loading = ref(false)
const zoomLevel = ref(1)
const templateData = ref(null)

// 布局常量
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

// 节点状态颜色
const STATUS_COLORS = {
  completed: { fill: '#dcfce7', stroke: '#16a34a', text: '#15803d', dot: '#22c55e' },
  active:    { fill: '#dbeafe', stroke: '#2563eb', text: '#1d4ed8', dot: '#3b82f6' },
  planned:   { fill: '#f1f5f9', stroke: '#94a3b8', text: '#64748b', dot: '#cbd5e1' },
  blocked:   { fill: '#fef2f2', stroke: '#dc2626', text: '#b91c1c', dot: '#ef4444' }
}

// 阶段颜色
const STAGE_BASE_COLORS = [
  { r: 59, g: 130, b: 246 },
  { r: 139, g: 92, b: 246 },
  { r: 16, g: 185, b: 129 },
  { r: 245, g: 158, b: 11 },
  { r: 236, g: 72, b: 153 },
  { r: 6, g: 182, b: 212 },
  { r: 99, g: 102, b: 241 },
]

const generateBranchColors = (stageIndex) => {
  const baseColor = STAGE_BASE_COLORS[stageIndex % STAGE_BASE_COLORS.length]
  return `rgba(${baseColor.r}, ${baseColor.g}, ${baseColor.b}, 0.08)`
}

// 构建进度映射
const progressMap = computed(() => {
  const map = new Map()
  ;(props.nodeProgress || []).forEach(p => {
    map.set(p.node_id, p)
  })
  return map
})

const getNodeStatus = (node) => {
  const progress = progressMap.value.get(node.id)
  return progress?.status || 'planned'
}

const getNodeProgress = (node) => {
  const progress = progressMap.value.get(node.id)
  return progress?.progress_percentage || 0
}

const getNodeFillColor = (node) => {
  const status = getNodeStatus(node)
  return (STATUS_COLORS[status] || STATUS_COLORS.planned).fill
}

const getNodeStrokeColor = (node) => {
  const status = getNodeStatus(node)
  return (STATUS_COLORS[status] || STATUS_COLORS.planned).stroke
}

const getNodeTextColor = (node) => {
  const status = getNodeStatus(node)
  return (STATUS_COLORS[status] || STATUS_COLORS.planned).text
}

const getStatusDotColor = (node) => {
  const status = getNodeStatus(node)
  return (STATUS_COLORS[status] || STATUS_COLORS.planned).dot
}

const getNodeEndTime = (node) => {
  const progress = progressMap.value.get(node.id)
  const timeStr = progress?.actual_end_time
  if (!timeStr) return ''
  try {
    const d = new Date(timeStr)
    const y = d.getFullYear()
    const m = String(d.getMonth() + 1).padStart(2, '0')
    const day = String(d.getDate()).padStart(2, '0')
    const h = String(d.getHours()).padStart(2, '0')
    const min = String(d.getMinutes()).padStart(2, '0')
    return `${y}-${m}-${day} ${h}:${min}`
  } catch {
    return ''
  }
}

// 文本工具
const getLocalizedText = (fieldValue) => {
  if (!fieldValue) return ''
  if (typeof fieldValue === 'string') {
    if (fieldValue.startsWith('{') || fieldValue.startsWith('[')) {
      try { fieldValue = JSON.parse(fieldValue) } catch { return fieldValue }
    } else {
      return fieldValue
    }
  }
  if (props.locale === 'zh-CN') {
    return fieldValue['zh-CN'] || fieldValue['zh_CN'] || fieldValue['en-US'] || fieldValue['en_US'] || fieldValue.en || ''
  } else {
    return fieldValue['en-US'] || fieldValue['en_US'] || fieldValue['en'] || fieldValue['zh-CN'] || fieldValue['zh_CN'] || ''
  }
}

const getRoleName = (role) => getLocalizedText(role.role_name) || role.id
const getStageName = (stage) => getLocalizedText(stage.stage_name) || stage.id
const getBranchName = (branch) => getLocalizedText(branch.branch_name) || ''

const getNodeTitleLines = (node) => {
  const title = getLocalizedText(node.title) || node.id
  const maxChars = 8
  const lines = []
  let remaining = title
  while (remaining.length > 0) {
    lines.push(remaining.slice(0, maxChars))
    remaining = remaining.slice(maxChars)
  }
  return lines.length > 0 ? lines : [title]
}

// 加载模板数据
const loadData = async () => {
  if (!props.templateId) return
  loading.value = true
  try {
    const res = await axios.get(`/swimlane/templates/${props.templateId}`)
    if (res.data.success) {
      templateData.value = res.data.data
    }
  } catch (err) {
    console.error('加载泳道图模板失败:', err)
  } finally {
    loading.value = false
  }
}

// 窗口大小变化时重置缩放（默认就是适应屏幕）
const handleResize = () => {
  // SVG 自带 viewBox 自适应，无需额外处理
}

// 计算布局
const layout = computed(() => {
  if (!templateData.value) return null
  const data = templateData.value

  const roles = [...(data.roles || [])].sort((a, b) => (a.order || 0) - (b.order || 0))
  const stages = [...(data.stages || [])].sort((a, b) => (a.order || 0) - (b.order || 0))

  const branchesByStage = new Map()
  ;(data.branches || []).forEach(branch => {
    const stageId = branch.stage_id || branch.stageId
    if (!branchesByStage.has(stageId)) branchesByStage.set(stageId, [])
    branchesByStage.get(stageId).push(branch)
  })
  branchesByStage.forEach(branches => branches.sort((a, b) => (a.order || 0) - (b.order || 0)))

  const rolePositions = new Map()
  roles.forEach((role, index) => {
    const roleId = role.role_id || role.id
    rolePositions.set(roleId, { x: ROLE_HEADER_WIDTH + index * LANE_WIDTH, width: LANE_WIDTH, index })
  })

  const nodesByBranchRole = new Map()
  ;(data.nodes || []).forEach(node => {
    let branchId = node.branch_id || node.branchId
    const roleId = node.role_id || node.roleId
    if (!branchId) {
      const stageId = node.stage_id || node.stageId
      branchId = `${stageId}_default`
    }
    const key = `${branchId}::${roleId}`
    if (!nodesByBranchRole.has(key)) nodesByBranchRole.set(key, [])
    nodesByBranchRole.get(key).push(node)
  })
  nodesByBranchRole.forEach(nodes => nodes.sort((a, b) => (a.order || 0) - (b.order || 0)))

  const branchNodeCountsByRole = new Map()
  nodesByBranchRole.forEach((nodes, key) => {
    const [branchId, roleId] = key.split('::')
    if (!branchNodeCountsByRole.has(branchId)) branchNodeCountsByRole.set(branchId, new Map())
    branchNodeCountsByRole.get(branchId).set(roleId, nodes.length)
  })

  const stageLayouts = []
  let currentY = STAGE_HEADER_HEIGHT

  stages.forEach((stage, stageIndex) => {
    const stageId = stage.stage_id || stage.id
    const branches = branchesByStage.get(stageId) || []
    const branchLayouts = []
    let branchY = currentY

    if (!branches.length) {
      branchLayouts.push({ id: `${stageId}_default`, stageId, order: 1, name: null, y: branchY, height: BRANCH_BASE_HEIGHT })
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
        branchLayouts.push({ ...branch, id: branchId, y: branchY, height: branchHeight })
        branchY += branchHeight
      })
    }

    const stageHeight = branchY - currentY
    const branchColor = generateBranchColors(stageIndex)
    const branchesWithColor = branchLayouts.map(b => ({ ...b, color: branchColor }))

    stageLayouts.push({ ...stage, id: stageId, y: currentY, height: stageHeight, branches: branchesWithColor })
    currentY = branchY + STAGE_GAP
  })

  const branchPositionMap = new Map()
  stageLayouts.forEach(stage => stage.branches.forEach(branch => branchPositionMap.set(branch.id, branch)))

  const branchStartY = new Map()
  branchPositionMap.forEach(branch => {
    const roleCounts = branchNodeCountsByRole.get(branch.id)
    const maxCount = roleCounts ? Math.max(...roleCounts.values()) : 0
    if (maxCount > 0) {
      const totalHeight = maxCount * NODE_HEIGHT + Math.max(0, maxCount - 1) * INNER_VERTICAL_GAP
      branchStartY.set(branch.id, branch.y + Math.max(16, (branch.height - totalHeight) / 2))
    }
  })

  const nodeLayouts = []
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
      nodeLayouts.push({
        ...node, id: nodeId, title: node.title, x, y,
        width: NODE_WIDTH, height: NODE_HEIGHT,
        centerX: x + NODE_WIDTH / 2, centerY: y + NODE_HEIGHT / 2,
        type: node.node_type || 'task', roleId, branchId
      })
    })
  })

  // 边布局（优化版）
  const edgeLayouts = []
  const occupiedHorizY = new Map()
  const occupiedVertX = new Map()

  const horizLineHitsNode = (y, x1, x2, excludeNodes = []) => {
    const minX = Math.min(x1, x2), maxX = Math.max(x1, x2)
    return nodeLayouts.some(node => {
      if (excludeNodes.includes(node.id)) return false
      return y >= node.y - 4 && y <= node.y + node.height + 4 && minX <= node.x + node.width + 4 && maxX >= node.x - 4
    })
  }

  const vertLineHitsNode = (x, y1, y2, excludeNodes = []) => {
    const minY = Math.min(y1, y2), maxY = Math.max(y1, y2)
    return nodeLayouts.some(node => {
      if (excludeNodes.includes(node.id)) return false
      return x >= node.x - 4 && x <= node.x + node.width + 4 && minY <= node.y + node.height + 4 && maxY >= node.y - 4
    })
  }

  const isHorizYOccupied = (y, startX, endX, excludeNodes = []) => {
    const entries = occupiedHorizY.get(Math.round(y)) || []
    return entries.some(([s, e]) => !(endX + 12 < s || startX - 12 > e)) || horizLineHitsNode(y, startX, endX, excludeNodes)
  }

  const isVertXOccupied = (x, startY, endY, excludeNodes = []) => {
    const entries = occupiedVertX.get(Math.round(x)) || []
    return entries.some(([s, e]) => !(endY + 12 < s || startY - 12 > e)) || vertLineHitsNode(x, startY, endY, excludeNodes)
  }

  const occupyHorizY = (y, startX, endX) => {
    const key = Math.round(y)
    if (!occupiedHorizY.has(key)) occupiedHorizY.set(key, [])
    occupiedHorizY.get(key).push([Math.min(startX, endX), Math.max(startX, endX)])
  }

  const occupyVertX = (x, startY, endY) => {
    const key = Math.round(x)
    if (!occupiedVertX.has(key)) occupiedVertX.set(key, [])
    occupiedVertX.get(key).push([Math.min(startY, endY), Math.max(startY, endY)])
  }

  const findClearHorizY = (preferredY, startX, endX, excludeNodes = []) => {
    let y = preferredY
    for (let step = 0; step < 50; step++) {
      const candidates = [preferredY + step * 6, preferredY - step * 6]
      for (const c of candidates) {
        if (c >= STAGE_HEADER_HEIGHT && !isHorizYOccupied(c, startX, endX, excludeNodes)) {
          y = c; break
        }
      }
      if (y !== preferredY) break
    }
    occupyHorizY(y, startX, endX)
    return y
  }

  const findClearVertX = (preferredX, startY, endY, excludeNodes = []) => {
    let x = preferredX
    for (let step = 0; step < 50; step++) {
      const candidates = [preferredX + step * 6, preferredX - step * 6]
      for (const c of candidates) {
        if (!isVertXOccupied(c, startY, endY, excludeNodes)) {
          x = c; break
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

  const getConnectionPoint = (node, edgeType, isSource, targetNode, specifiedSide) => {
    const getPointForSide = (side) => {
      if (side === 'right') return { x: node.x + node.width, y: node.centerY, side: 'right' }
      if (side === 'left') return { x: node.x, y: node.centerY, side: 'left' }
      if (side === 'top') return { x: node.centerX, y: node.y, side: 'top' }
      if (side === 'bottom') return { x: node.centerX, y: node.y + node.height, side: 'bottom' }
      return { x: node.centerX, y: node.y, side: 'top' }
    }

    if (specifiedSide) {
      incrementEdgeUsage(node.id, specifiedSide)
      return getPointForSide(specifiedSide)
    }

    const isDecision = node.type === 'decision'
    if (isDecision && isSource) {
      if (edgeType === 'feedback') {
        const side = targetNode && targetNode.centerX > node.centerX ? 'right' : 'left'
        incrementEdgeUsage(node.id, side)
        return getPointForSide(side)
      }
      incrementEdgeUsage(node.id, 'bottom')
      return getPointForSide('bottom')
    }

    let sidePriority = []
    if (targetNode) {
      const dx = targetNode.centerX - node.centerX
      const dy = targetNode.centerY - node.centerY
      const absDx = Math.abs(dx)
      const absDy = Math.abs(dy)

      if (absDx > absDy * 1.2) {
        if (dx > 0) {
          sidePriority = ['right', 'top', 'bottom', 'left']
        } else {
          sidePriority = ['left', 'top', 'bottom', 'right']
        }
      } else if (absDy > absDx * 1.2) {
        if (dy > 0) {
          sidePriority = ['bottom', 'left', 'right', 'top']
        } else {
          sidePriority = ['top', 'left', 'right', 'bottom']
        }
      } else {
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
      sidePriority = isSource
        ? ['bottom', 'right', 'left', 'top']
        : ['top', 'left', 'right', 'bottom']
    }

    const bestSide = sidePriority.sort((a, b) => getEdgeUsage(node.id, a) - getEdgeUsage(node.id, b))[0]
    incrementEdgeUsage(node.id, bestSide)
    return getPointForSide(bestSide)
  }

  const EDGE_DASH = { feedback: '10 6', dependency: '7 5', default: 'none' }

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

    // 方案1: L形 - 转折在 (start.x, end.y)
    const tryPath1 = () => {
      const v1 = Math.min(start.y, end.y), v2 = Math.max(start.y, end.y)
      const h1 = Math.min(start.x, end.x), h2 = Math.max(start.x, end.x)
      const vertClear = !vertLineHitsNode(start.x, v1, v2, excludeNodes) && !isVertXOccupied(start.x, v1, v2, excludeNodes)
      const horizClear = !horizLineHitsNode(end.y, h1, h2, excludeNodes) && !isHorizYOccupied(end.y, h1, h2, excludeNodes)
      if (vertClear && horizClear) {
        occupyVertX(start.x, v1, v2)
        occupyHorizY(end.y, h1, h2)
        return { d: `M ${start.x} ${start.y} L ${start.x} ${end.y} L ${end.x} ${end.y}` }
      }
      return null
    }

    // 方案2: L形 - 转折在 (end.x, start.y)
    const tryPath2 = () => {
      const v1 = Math.min(start.y, end.y), v2 = Math.max(start.y, end.y)
      const h1 = Math.min(start.x, end.x), h2 = Math.max(start.x, end.x)
      const horizClear = !horizLineHitsNode(start.y, h1, h2, excludeNodes) && !isHorizYOccupied(start.y, h1, h2, excludeNodes)
      const vertClear = !vertLineHitsNode(end.x, v1, v2, excludeNodes) && !isVertXOccupied(end.x, v1, v2, excludeNodes)
      if (horizClear && vertClear) {
        occupyHorizY(start.y, h1, h2)
        occupyVertX(end.x, v1, v2)
        return { d: `M ${start.x} ${start.y} L ${end.x} ${start.y} L ${end.x} ${end.y}` }
      }
      return null
    }

    const path1 = tryPath1()
    if (path1) return path1
    const path2 = tryPath2()
    if (path2) return path2

    // Fallback: 3段路径
    const midY = findClearHorizY((start.y + end.y) / 2, start.x, end.x, excludeNodes)
    return { d: `M ${start.x} ${start.y} L ${start.x} ${midY} L ${end.x} ${midY} L ${end.x} ${end.y}` }
  }

  ;(data.edges || []).forEach(edge => {
    const fromId = edge.from_node_id || edge.from
    const toId = edge.to_node_id || edge.to
    const fromNode = nodeLayouts.find(n => n.id === fromId)
    const toNode = nodeLayouts.find(n => n.id === toId)
    if (!fromNode || !toNode) return

    const edgeType = edge.edge_type || edge.type || 'default'

    if (fromId === toId) {
      const node = fromNode
      const sx = node.x + node.width, sy = node.y + node.height / 2
      edgeLayouts.push({
        id: edge.edge_id || `edge-${fromId}-${toId}`,
        path: `M ${sx} ${sy} C ${sx + 50} ${sy - 40}, ${sx + 50} ${sy + 40}, ${sx} ${sy}`,
        dashArray: EDGE_DASH[edgeType] || 'none'
      })
      return
    }

    fromNode.centerX = fromNode.x + fromNode.width / 2
    fromNode.centerY = fromNode.y + fromNode.height / 2
    toNode.centerX = toNode.x + toNode.width / 2
    toNode.centerY = toNode.y + toNode.height / 2

    const start = getConnectionPoint(fromNode, edgeType, true, toNode, edge.source_side || edge.sourceSide)
    const end = getConnectionPoint(toNode, edgeType, false, fromNode, edge.target_side || edge.targetSide)
    const { d: path } = buildPath(start, end, fromNode, toNode)

    edgeLayouts.push({
      id: edge.edge_id || `edge-${fromId}-${toId}`,
      path,
      dashArray: EDGE_DASH[edgeType] || 'none'
    })
  })

  return {
    roles, stages: stageLayouts, nodes: nodeLayouts, edges: edgeLayouts,
    roleHeaderWidth: ROLE_HEADER_WIDTH, stageHeaderHeight: STAGE_HEADER_HEIGHT,
    laneWidth: LANE_WIDTH,
    width: ROLE_HEADER_WIDTH + roles.length * LANE_WIDTH,
    height: currentY + CONTENT_PADDING
  }
})

// 缩放
const zoomIn = () => { zoomLevel.value = Math.min(zoomLevel.value * 1.2, 3) }
const zoomOut = () => { zoomLevel.value = Math.max(zoomLevel.value / 1.2, 0.3) }
const resetZoom = () => { zoomLevel.value = 1 }
const fitToScreen = () => { zoomLevel.value = 1 }

onMounted(() => {
  loadData()
  window.addEventListener('resize', handleResize)
})
onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
watch(() => props.templateId, loadData)
</script>

<style scoped>
.swimlane-progress-diagram {
  width: 100%;
  display: flex;
  flex-direction: column;
  background: var(--bg-card);
  border-radius: 8px;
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

@keyframes spin { to { transform: rotate(360deg); } }

.canvas-wrapper {
  overflow: auto;
  padding: 20px;
  position: relative;
  background: var(--bg-tertiary);
}

.svg-container {
  min-width: 100%;
  transform-origin: top left;
}

.swimlane-svg {
  width: 100%;
  height: auto;
  display: block;
  background: var(--bg-card);
  border-radius: 8px;
  box-shadow: var(--shadow);
}

.node-group {
  cursor: default;
  transition: all 0.2s;
}

.node-rect {
  transition: all 0.2s;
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
</style>
