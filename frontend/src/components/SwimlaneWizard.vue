<template>
  <el-dialog
    v-model="dialogVisible"
    :title="isEditMode ? '编辑泳道图模板' : isCopyMode ? '从现有模板创建泳道图' : '创建泳道图模板向导'"
    width="90%"
    class="wizard-dialog"
    @close="handleClose"
  >
    <el-steps :active="activeStep" finish-status="success" class="wizard-steps" align-center>
      <el-step title="基本信息" />
      <el-step title="角色定义" />
      <el-step title="阶段定义" />
      <el-step title="节点定义" />
      <el-step title="连线定义" />
      <el-step :title="isEditMode ? '保存修改' : '确认创建'" />
    </el-steps>

    <div class="wizard-body">
      <!-- 左侧表单区域 60% -->
      <div class="form-section">
        <!-- 步骤1：基本信息 -->
        <div v-show="activeStep === 0" class="step-content">
          <el-form :model="form" label-width="110px" class="step-form">
            <el-form-item label="模板名称(中文)" required>
              <el-input v-model="form.template_name" placeholder="请输入模板中文名称" />
            </el-form-item>
            <el-form-item label="模板名称(英文)" required>
              <el-input v-model="form.template_name_en" placeholder="请输入模板英文名称" />
            </el-form-item>
            <el-form-item label="模板描述">
              <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入模板描述（选填）" />
            </el-form-item>
            <el-form-item label="迭代类型">
              <el-select v-model="form.schedule_type" placeholder="请选择迭代类型" style="width: 100%">
                <el-option v-for="opt in scheduleTypeOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
              </el-select>
            </el-form-item>
            <el-form-item label="迭代开始日期">
              <el-date-picker
                v-model="form.schedule_start_date"
                type="date"
                value-format="YYYY-MM-DD"
                placeholder="选择开始日期"
                style="width: 100%"
              />
            </el-form-item>
            <el-form-item label="迭代周期数">
              <el-input-number v-model="form.iteration_count" :min="1" :max="100" />
            </el-form-item>
          </el-form>
        </div>

        <!-- 步骤2：角色定义 -->
        <div v-show="activeStep === 1" class="step-content">
          <div class="step-header">
            <span class="step-title">角色定义（水平泳道）</span>
            <el-button type="primary" :icon="Plus" size="small" @click="addRole">添加角色</el-button>
          </div>
          <el-table :data="roles" border size="small" class="edit-table" row-key="role_id">
            <el-table-column label="序号" type="index" width="55" align="center" />
            <el-table-column label="角色ID" prop="role_id" width="100" />
            <el-table-column label="中文名称" min-width="140">
              <template #default="{ row }">
                <el-input v-model="row.name_cn" placeholder="必填" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="英文名称" min-width="140">
              <template #default="{ row }">
                <el-input v-model="row.name_en" placeholder="选填" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="排序号" prop="order" width="70" align="center" />
            <el-table-column label="操作" width="140" align="center">
              <template #default="{ $index }">
                <el-button :icon="ArrowUp" size="small" circle :disabled="$index === 0" @click="moveRoleUp($index)" />
                <el-button :icon="ArrowDown" size="small" circle :disabled="$index === roles.length - 1" @click="moveRoleDown($index)" />
                <el-button :icon="Delete" size="small" type="danger" circle @click="removeRole($index)" />
              </template>
            </el-table-column>
          </el-table>
        </div>

        <!-- 步骤3：阶段定义 -->
        <div v-show="activeStep === 2" class="step-content">
          <div class="step-header">
            <span class="step-title">阶段定义（垂直泳道）</span>
            <el-button type="primary" :icon="Plus" size="small" @click="addStage">添加阶段</el-button>
          </div>
          <el-table :data="stages" border size="small" class="edit-table" row-key="stage_id">
            <el-table-column type="expand">
              <template #default="{ row }">
                <div class="branch-editor">
                  <template v-if="row.has_branches">
                    <div class="branch-editor-header">
                      <span class="branch-title">分支列表</span>
                      <el-button type="primary" :icon="Plus" size="small" @click="addBranch(row)">添加分支</el-button>
                    </div>
                    <el-table :data="row.branches" border size="small" class="branch-table">
                      <el-table-column label="序号" type="index" width="55" align="center" />
                      <el-table-column label="分支ID" prop="branch_id" width="120" />
                      <el-table-column label="中文名称" min-width="120">
                        <template #default="{ row: brow }">
                          <el-input v-model="brow.name_cn" placeholder="必填" size="small" />
                        </template>
                      </el-table-column>
                      <el-table-column label="英文名称" min-width="120">
                        <template #default="{ row: brow }">
                          <el-input v-model="brow.name_en" placeholder="选填" size="small" />
                        </template>
                      </el-table-column>
                      <el-table-column label="排序" prop="order" width="60" align="center" />
                      <el-table-column label="操作" width="80" align="center">
                        <template #default="{ $index: bindex }">
                          <el-button :icon="Delete" size="small" type="danger" circle @click="removeBranch(row, bindex)" />
                        </template>
                      </el-table-column>
                    </el-table>
                  </template>
                  <el-empty v-else description="未启用分支，请开启『是否需要分支』开关" :image-size="40" />
                </div>
              </template>
            </el-table-column>
            <el-table-column label="序号" type="index" width="55" align="center" />
            <el-table-column label="阶段ID" prop="stage_id" width="100" />
            <el-table-column label="中文名称" min-width="140">
              <template #default="{ row }">
                <el-input v-model="row.name_cn" placeholder="必填" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="英文名称" min-width="140">
              <template #default="{ row }">
                <el-input v-model="row.name_en" placeholder="选填" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="排序号" prop="order" width="70" align="center" />
            <el-table-column label="需要分支" width="90" align="center">
              <template #default="{ row }">
                <el-switch v-model="row.has_branches" @change="handleBranchesToggle(row)" />
              </template>
            </el-table-column>
            <el-table-column label="操作" width="140" align="center">
              <template #default="{ $index }">
                <el-button :icon="ArrowUp" size="small" circle :disabled="$index === 0" @click="moveStageUp($index)" />
                <el-button :icon="ArrowDown" size="small" circle :disabled="$index === stages.length - 1" @click="moveStageDown($index)" />
                <el-button :icon="Delete" size="small" type="danger" circle @click="removeStage($index)" />
              </template>
            </el-table-column>
          </el-table>
        </div>

        <!-- 步骤4：节点定义 -->
        <div v-show="activeStep === 3" class="step-content">
          <div class="step-header">
            <span class="step-title">节点定义</span>
            <el-button type="primary" :icon="Plus" size="small" @click="addNode">添加节点</el-button>
          </div>
          <el-table :data="nodes" border size="small" class="edit-table" row-key="node_id">
            <el-table-column label="节点ID" prop="node_id" width="90" />
            <el-table-column label="中文名称" min-width="120">
              <template #default="{ row }">
                <el-input v-model="row.name_cn" placeholder="必填" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="英文名称" min-width="100">
              <template #default="{ row }">
                <el-input v-model="row.name_en" placeholder="选填" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="节点类型" width="110">
              <template #default="{ row }">
                <el-select v-model="row.node_type" size="small" style="width: 100%">
                  <el-option v-for="opt in nodeTypeOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="所属角色" width="120">
              <template #default="{ row }">
                <el-select v-model="row.role_id" size="small" placeholder="选择角色" style="width: 100%">
                  <el-option v-for="r in roles" :key="r.role_id" :label="r.name_cn || r.role_id" :value="r.role_id" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="所属阶段" width="120">
              <template #default="{ row }">
                <el-select v-model="row.stage_id" size="small" placeholder="选择阶段" style="width: 100%" @change="handleNodeStageChange(row)">
                  <el-option v-for="s in stages" :key="s.stage_id" :label="s.name_cn || s.stage_id" :value="s.stage_id" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="所属分支" width="120">
              <template #default="{ row }">
                <el-select
                  v-model="row.branch_id"
                  size="small"
                  placeholder="选择分支"
                  style="width: 100%"
                  :disabled="getStageBranches(row.stage_id).length === 0"
                >
                  <el-option v-for="b in getStageBranches(row.stage_id)" :key="b.branch_id" :label="b.name_cn || b.branch_id" :value="b.branch_id" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="排序号" prop="order" width="70" align="center" />
            <el-table-column label="操作" width="140" align="center">
              <template #default="{ $index }">
                <el-button :icon="ArrowUp" size="small" circle :disabled="$index === 0" @click="moveNodeUp($index)" />
                <el-button :icon="ArrowDown" size="small" circle :disabled="$index === nodes.length - 1" @click="moveNodeDown($index)" />
                <el-button :icon="Delete" size="small" type="danger" circle @click="removeNode($index)" />
              </template>
            </el-table-column>
          </el-table>
        </div>

        <!-- 步骤5：连线定义 -->
        <div v-show="activeStep === 4" class="step-content">
          <div class="step-header">
            <span class="step-title">连线定义（可跳过）</span>
            <el-button type="primary" :icon="Plus" size="small" @click="addEdge">添加连线</el-button>
          </div>
          <el-table :data="edges" border size="small" class="edit-table" row-key="edge_id">
            <el-table-column label="连线ID" prop="edge_id" width="90" />
            <el-table-column label="起始节点" min-width="130">
              <template #default="{ row }">
                <el-select v-model="row.from_node_id" size="small" placeholder="选择起始节点" style="width: 100%" filterable>
                  <el-option v-for="n in nodes" :key="n.node_id" :label="n.name_cn || n.node_id" :value="n.node_id" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="目标节点" min-width="130">
              <template #default="{ row }">
                <el-select v-model="row.to_node_id" size="small" placeholder="选择目标节点" style="width: 100%" filterable>
                  <el-option v-for="n in nodes" :key="n.node_id" :label="n.name_cn || n.node_id" :value="n.node_id" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="连线类型" width="110">
              <template #default="{ row }">
                <el-select v-model="row.edge_type" size="small" style="width: 100%">
                  <el-option v-for="opt in edgeTypeOptions" :key="opt.value" :label="opt.label" :value="opt.value" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column label="标签" min-width="100">
              <template #default="{ row }">
                <el-input v-model="row.label" placeholder="选填" size="small" />
              </template>
            </el-table-column>
            <el-table-column label="操作" width="80" align="center">
              <template #default="{ $index }">
                <el-button :icon="Delete" size="small" type="danger" circle @click="removeEdge($index)" />
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-if="edges.length === 0" description="暂无连线，可跳过此步骤" :image-size="60" />
        </div>

        <!-- 步骤6：确认并创建 -->
        <div v-show="activeStep === 5" class="step-content">
          <el-descriptions title="基本信息" :column="2" border>
            <el-descriptions-item label="模板名称">{{ form.template_name }}</el-descriptions-item>
            <el-descriptions-item label="迭代类型">{{ getScheduleTypeText(form.schedule_type) }}</el-descriptions-item>
            <el-descriptions-item label="开始日期">{{ form.schedule_start_date }}</el-descriptions-item>
            <el-descriptions-item label="迭代周期数">{{ form.iteration_count }}</el-descriptions-item>
            <el-descriptions-item label="描述" :span="2">{{ form.description || '无' }}</el-descriptions-item>
          </el-descriptions>

          <el-descriptions title="数据统计" :column="4" border style="margin-top: 16px">
            <el-descriptions-item label="角色数">{{ roles.length }}</el-descriptions-item>
            <el-descriptions-item label="阶段数">{{ stages.length }}</el-descriptions-item>
            <el-descriptions-item label="节点数">{{ nodes.length }}</el-descriptions-item>
            <el-descriptions-item label="连线数">{{ edges.length }}</el-descriptions-item>
          </el-descriptions>

          <div class="summary-section">
            <h4>角色列表</h4>
            <div class="tag-list">
              <el-tag v-for="r in roles" :key="r.role_id" class="summary-tag">{{ r.name_cn || r.role_id }}</el-tag>
            </div>
          </div>
          <div class="summary-section">
            <h4>阶段列表</h4>
            <div class="tag-list">
              <el-tag v-for="s in stages" :key="s.stage_id" type="success" class="summary-tag">
                {{ s.name_cn || s.stage_id }}
                <span v-if="s.has_branches" class="branch-count">（{{ s.branches.length }}分支）</span>
              </el-tag>
            </div>
          </div>
          <div class="summary-section">
            <h4>节点列表</h4>
            <div class="tag-list">
              <el-tag v-for="n in nodes" :key="n.node_id" :type="getNodeTypeTag(n.node_type)" class="summary-tag">
                {{ n.name_cn || n.node_id }}
              </el-tag>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧预览区域 40% -->
      <div class="preview-section">
        <div class="preview-header">实时预览</div>
        <div class="preview-canvas">
          <div v-if="previewLayout.roles.length === 0 || previewLayout.stages.length === 0" class="preview-empty">
            <el-empty description="请先添加角色和阶段" :image-size="60" />
          </div>
          <svg
            v-else
            :width="previewLayout.width"
            :height="previewLayout.height"
            :viewBox="`0 0 ${previewLayout.width} ${previewLayout.height}`"
            class="preview-svg"
          >
            <defs>
              <marker id="preview-arrow" markerWidth="10" markerHeight="10" refX="9" refY="5" orient="auto">
                <path d="M 0 0 L 10 5 L 0 10 z" fill="#64748b" />
              </marker>
            </defs>

            <!-- 背景 -->
            <rect :width="previewLayout.width" :height="previewLayout.height" fill="#f8fafc" />

            <!-- 阶段行背景（交替色） -->
            <g>
              <rect
                v-for="(stage, i) in previewLayout.stages"
                :key="stage.stage_id + '-bg'"
                :x="previewLayout.stageHeaderWidth"
                :y="stage.y"
                :width="previewLayout.width - previewLayout.stageHeaderWidth"
                :height="stage.rowHeight"
                :fill="i % 2 === 0 ? '#f1f5f9' : '#ffffff'"
                stroke="#e2e8f0"
                stroke-width="0.5"
              />
            </g>

            <!-- 角色列分隔线 -->
            <g>
              <line
                v-for="role in previewLayout.roles"
                :key="role.role_id + '-divider'"
                :x1="role.x"
                :y1="previewLayout.roleHeaderHeight"
                :x2="role.x"
                :y2="previewLayout.height"
                stroke="#cbd5e1"
                stroke-width="1"
              />
            </g>

            <!-- 阶段行分隔线 -->
            <g>
              <line
                v-for="stage in previewLayout.stages"
                :key="stage.stage_id + '-divider'"
                :x1="0"
                :y1="stage.y"
                :x2="previewLayout.width"
                :y2="stage.y"
                stroke="#cbd5e1"
                stroke-width="0.5"
              />
              <!-- 分支分隔线（水平方向） -->
              <template v-for="stage in previewLayout.stages" :key="stage.stage_id + '-branch-dividers'">
                <line
                  v-for="branch in (stage.has_branches ? stage.branches.slice(1) : [])"
                  :key="branch.branch_id + '-divider'"
                  :x1="previewLayout.stageHeaderWidth"
                  :y1="stage.y + branch.y"
                  :x2="previewLayout.width"
                  :y2="stage.y + branch.y"
                  stroke="#cbd5e1"
                  stroke-width="0.5"
                  stroke-dasharray="4 4"
                />
              </template>
            </g>

            <!-- 左上角标题区 -->
            <rect
              :x="0"
              :y="0"
              :width="previewLayout.stageHeaderWidth"
              :height="previewLayout.roleHeaderHeight"
              fill="#1e3a5f"
            />
            <text
              :x="previewLayout.stageHeaderWidth / 2"
              :y="previewLayout.roleHeaderHeight / 2"
              text-anchor="middle"
              dominant-baseline="middle"
              fill="white"
              font-size="11"
              font-weight="700"
            >阶段 / 角色</text>

            <!-- 阶段标题列（左侧） -->
            <g>
              <rect
                v-for="stage in previewLayout.stages"
                :key="stage.stage_id + '-header'"
                :x="0"
                :y="stage.y"
                :width="previewLayout.stageHeaderWidth"
                :height="stage.rowHeight"
                fill="#3b82f6"
              />
              <foreignObject
                v-for="stage in previewLayout.stages"
                :key="stage.stage_id + '-text'"
                :x="4"
                :y="stage.y + 4"
                :width="previewLayout.stageHeaderWidth - 8"
                :height="stage.rowHeight - 8"
              >
                <div class="preview-stage-text">
                  <div class="preview-stage-name">{{ stage.name_cn || stage.stage_id }}</div>
                  <div v-if="stage.has_branches" class="preview-branch-labels-vertical">
                    <span v-for="b in stage.branches" :key="b.branch_id" class="preview-branch-tag">{{ b.name_cn || b.branch_id }}</span>
                  </div>
                </div>
              </foreignObject>
            </g>

            <!-- 角色标题行（顶部） -->
            <g>
              <rect
                v-for="role in previewLayout.roles"
                :key="role.role_id + '-header'"
                :x="role.x"
                :y="0"
                :width="role.colWidth"
                :height="previewLayout.roleHeaderHeight"
                fill="#60a5fa"
              />
              <foreignObject
                v-for="role in previewLayout.roles"
                :key="role.role_id + '-text'"
                :x="role.x + 4"
                :y="4"
                :width="role.colWidth - 8"
                :height="previewLayout.roleHeaderHeight - 8"
              >
                <div class="preview-role-text">{{ role.name_cn || role.role_id }}</div>
              </foreignObject>
            </g>

            <!-- 连线 -->
            <g>
              <path
                v-for="edge in previewLayout.edges"
                :key="edge.edge_id"
                :d="edge.path"
                fill="none"
                :stroke="edge.color"
                stroke-width="1.5"
                :stroke-dasharray="edge.dashArray"
                marker-end="url(#preview-arrow)"
              />
              <template v-for="edge in previewLayout.edges" :key="edge.edge_id + '-label'">
                <text
                  v-if="edge.label"
                  :x="(edge.fromX + edge.toX) / 2"
                  :y="(edge.fromY + edge.toY) / 2 - 4"
                  text-anchor="middle"
                  font-size="9"
                  fill="#64748b"
                >{{ edge.label }}</text>
              </template>
            </g>

            <!-- 节点 -->
            <g>
              <g
                v-for="node in previewLayout.nodes"
                :key="node.node_id"
                :transform="`translate(${node.x}, ${node.y})`"
              >
                <rect
                  :width="node.width"
                  :height="node.height"
                  :rx="node.node_type === 'milestone' ? 20 : 6"
                  :fill="node.fillColor"
                  :stroke="node.strokeColor"
                  stroke-width="2"
                  filter="drop-shadow(0 1px 3px rgba(0,0,0,0.1))"
                />
                <foreignObject
                  :x="3"
                  :y="2"
                  :width="node.width - 6"
                  :height="node.height - 4"
                >
                  <div class="preview-node-text" :style="{ color: node.strokeColor }">{{ node.name_cn || node.node_id }}</div>
                </foreignObject>
              </g>
            </g>

            <!-- 空节点提示 -->
            <text
              v-if="previewLayout.nodes.length === 0"
              :x="previewLayout.width / 2"
              :y="previewLayout.height / 2"
              text-anchor="middle"
              font-size="13"
              fill="#94a3b8"
            >暂无节点</text>
          </svg>
        </div>
      </div>
    </div>

    <template #footer>
      <div class="dialog-footer">
        <el-button @click="handleClose">取消</el-button>
        <el-button v-if="activeStep > 0" @click="prevStep">上一步</el-button>
        <el-button v-if="activeStep < 5" type="primary" @click="nextStep">下一步</el-button>
        <el-button v-if="activeStep === 5" type="primary" :loading="submitting" @click="handleCreate">{{ isEditMode ? '保存修改' : '创建' }}</el-button>
      </div>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Delete, ArrowUp, ArrowDown } from '@element-plus/icons-vue'
import axios from '../api/axios'

const props = defineProps({
  modelValue: Boolean,
  projectId: String,
  editTemplateId: String,
  sourceTemplateId: String
})

const emit = defineEmits(['update:modelValue', 'created', 'updated'])

// 模式判断
const isEditMode = computed(() => !!props.editTemplateId)
const isCopyMode = computed(() => !!props.sourceTemplateId && !props.editTemplateId)

// 对话框显示控制
const dialogVisible = computed({
  get: () => props.modelValue,
  set: (val) => emit('update:modelValue', val)
})

// 当前步骤
const activeStep = ref(0)
const submitting = ref(false)

// 下拉选项
const scheduleTypeOptions = [
  { value: 'weekly', label: '自然周' },
  { value: 'monthly', label: '自然月' },
  { value: 'yearly', label: '自然年' },
  { value: 'custom', label: '自定义' }
]

const nodeTypeOptions = [
  { value: 'task', label: '任务' },
  { value: 'review', label: '审核' },
  { value: 'decision', label: '决策' },
  { value: 'milestone', label: '里程碑' }
]

const edgeTypeOptions = [
  { value: 'sequence', label: '顺序' },
  { value: 'dependency', label: '依赖' },
  { value: 'feedback', label: '反馈' },
  { value: 'handoff', label: '交接' }
]

// 节点类型颜色
const NODE_COLORS = {
  task: { fill: '#dbeafe', stroke: '#3b82f6' },
  review: { fill: '#fed7aa', stroke: '#f97316' },
  decision: { fill: '#e9d5ff', stroke: '#8b5cf6' },
  milestone: { fill: '#bbf7d0', stroke: '#10b981' }
}

// 边类型颜色
const EDGE_COLORS = {
  sequence: { stroke: '#3b82f6', dashArray: 'none' },
  dependency: { stroke: '#8b5cf6', dashArray: '7 5' },
  feedback: { stroke: '#f97316', dashArray: '10 6' },
  handoff: { stroke: '#10b981', dashArray: 'none' }
}

// 表单数据
const form = ref({
  template_name: '',
  template_name_en: '',
  description: '',
  schedule_type: 'monthly',
  schedule_start_date: '2026-04-01',
  iteration_count: 12
})

// 角色数据
const roles = ref([])

// 阶段数据
const stages = ref([])

// 节点数据
const nodes = ref([])

// 连线数据
const edges = ref([])

// ==================== ID 生成 ====================
const genId = (prefix, arr, idField) => {
  const maxNum = arr.value.reduce((max, item) => {
    const match = (item[idField] || '').match(new RegExp(`${prefix}_(\\d+)`))
    return match ? Math.max(max, parseInt(match[1])) : max
  }, 0)
  return `${prefix}_${maxNum + 1}`
}

// ==================== 角色管理 ====================
const addRole = () => {
  roles.value.push({
    role_id: genId('role', roles, 'role_id'),
    name_cn: '',
    name_en: '',
    order: roles.value.length + 1
  })
}

const removeRole = (index) => {
  const removedRoleId = roles.value[index].role_id
  roles.value.splice(index, 1)
  roles.value.forEach((r, i) => { r.order = i + 1 })
  // 清除引用了该角色的节点
  nodes.value.forEach(n => {
    if (n.role_id === removedRoleId) n.role_id = ''
  })
}

const moveRoleUp = (index) => {
  if (index <= 0) return
  const [item] = roles.value.splice(index, 1)
  roles.value.splice(index - 1, 0, item)
  roles.value.forEach((r, i) => { r.order = i + 1 })
}

const moveRoleDown = (index) => {
  if (index >= roles.value.length - 1) return
  const [item] = roles.value.splice(index, 1)
  roles.value.splice(index + 1, 0, item)
  roles.value.forEach((r, i) => { r.order = i + 1 })
}

// ==================== 阶段管理 ====================
const addStage = () => {
  stages.value.push({
    stage_id: genId('stage', stages, 'stage_id'),
    name_cn: '',
    name_en: '',
    order: stages.value.length + 1,
    has_branches: false,
    branches: []
  })
}

const removeStage = (index) => {
  const removedStageId = stages.value[index].stage_id
  stages.value.splice(index, 1)
  stages.value.forEach((s, i) => { s.order = i + 1 })
  // 清除引用了该阶段的节点
  nodes.value.forEach(n => {
    if (n.stage_id === removedStageId) {
      n.stage_id = ''
      n.branch_id = ''
    }
  })
}

const moveStageUp = (index) => {
  if (index <= 0) return
  const [item] = stages.value.splice(index, 1)
  stages.value.splice(index - 1, 0, item)
  stages.value.forEach((s, i) => { s.order = i + 1 })
}

const moveStageDown = (index) => {
  if (index >= stages.value.length - 1) return
  const [item] = stages.value.splice(index, 1)
  stages.value.splice(index + 1, 0, item)
  stages.value.forEach((s, i) => { s.order = i + 1 })
}

const handleBranchesToggle = (row) => {
  if (row.has_branches && (!row.branches || row.branches.length === 0)) {
    addBranch(row)
  }
  if (!row.has_branches) {
    // 清除节点中的分支引用
    nodes.value.forEach(n => {
      if (n.stage_id === row.stage_id) n.branch_id = ''
    })
  }
}

// ==================== 分支管理 ====================
const addBranch = (stage) => {
  if (!stage.branches) stage.branches = []
  const maxNum = stage.branches.reduce((max, b) => {
    const match = (b.branch_id || '').match(/branch_(\d+)/)
    return match ? Math.max(max, parseInt(match[1])) : max
  }, 0)
  stage.branches.push({
    branch_id: `branch_${maxNum + 1}`,
    name_cn: '',
    name_en: '',
    order: stage.branches.length + 1
  })
}

const removeBranch = (stage, index) => {
  const removedBranchId = stage.branches[index].branch_id
  stage.branches.splice(index, 1)
  stage.branches.forEach((b, i) => { b.order = i + 1 })
  // 清除节点中的分支引用
  nodes.value.forEach(n => {
    if (n.branch_id === removedBranchId) n.branch_id = ''
  })
}

// ==================== 节点管理 ====================
const addNode = () => {
  nodes.value.push({
    node_id: genId('node', nodes, 'node_id'),
    name_cn: '',
    name_en: '',
    node_type: 'task',
    role_id: '',
    stage_id: '',
    branch_id: '',
    order: nodes.value.length + 1
  })
}

const removeNode = (index) => {
  nodes.value.splice(index, 1)
  nodes.value.forEach((n, i) => { n.order = i + 1 })
}

const moveNodeUp = (index) => {
  if (index <= 0) return
  const [item] = nodes.value.splice(index, 1)
  nodes.value.splice(index - 1, 0, item)
  nodes.value.forEach((n, i) => { n.order = i + 1 })
}

const moveNodeDown = (index) => {
  if (index >= nodes.value.length - 1) return
  const [item] = nodes.value.splice(index, 1)
  nodes.value.splice(index + 1, 0, item)
  nodes.value.forEach((n, i) => { n.order = i + 1 })
}

const getStageBranches = (stageId) => {
  const stage = stages.value.find(s => s.stage_id === stageId)
  if (stage && stage.has_branches) return stage.branches || []
  return []
}

const handleNodeStageChange = (node) => {
  const branches = getStageBranches(node.stage_id)
  if (branches.length === 0) {
    node.branch_id = ''
  }
}

// ==================== 连线管理 ====================
const addEdge = () => {
  edges.value.push({
    edge_id: genId('edge', edges, 'edge_id'),
    from_node_id: '',
    to_node_id: '',
    edge_type: 'sequence',
    label: ''
  })
}

const removeEdge = (index) => {
  edges.value.splice(index, 1)
}

// ==================== 辅助函数 ====================
const getScheduleTypeText = (type) => {
  const map = { weekly: '自然周', monthly: '自然月', yearly: '自然年', custom: '自定义' }
  return map[type] || type
}

const getNodeTypeTag = (type) => {
  const map = { task: '', review: 'warning', decision: 'info', milestone: 'success' }
  return map[type] || ''
}

// ==================== 步骤校验 ====================
const validateStep = (step) => {
  if (step === 0) {
    if (!form.value.template_name || !form.value.template_name.trim()) {
      ElMessage.warning('模板中文名称不能为空')
      return false
    }
    if (!form.value.template_name_en || !form.value.template_name_en.trim()) {
      ElMessage.warning('模板英文名称不能为空')
      return false
    }
  } else if (step === 1) {
    if (roles.value.length === 0) {
      ElMessage.warning('至少需要一个角色')
      return false
    }
    if (roles.value.some(r => !r.name_cn || !r.name_cn.trim())) {
      ElMessage.warning('角色中文名称不能为空')
      return false
    }
    if (roles.value.some(r => !r.name_en || !r.name_en.trim())) {
      ElMessage.warning('角色英文名称不能为空')
      return false
    }
  } else if (step === 2) {
    if (stages.value.length === 0) {
      ElMessage.warning('至少需要一个阶段')
      return false
    }
    if (stages.value.some(s => !s.name_cn || !s.name_cn.trim())) {
      ElMessage.warning('阶段中文名称不能为空')
      return false
    }
    if (stages.value.some(s => !s.name_en || !s.name_en.trim())) {
      ElMessage.warning('阶段英文名称不能为空')
      return false
    }
    if (stages.value.some(s => s.has_branches && (!s.branches || s.branches.length === 0))) {
      ElMessage.warning('已启用分支的阶段至少需要添加一个分支')
      return false
    }
    if (stages.value.some(s => s.has_branches && s.branches.some(b => !b.name_cn || !b.name_cn.trim()))) {
      ElMessage.warning('分支中文名称不能为空')
      return false
    }
    if (stages.value.some(s => s.has_branches && s.branches.some(b => !b.name_en || !b.name_en.trim()))) {
      ElMessage.warning('分支英文名称不能为空')
      return false
    }
  } else if (step === 3) {
    if (nodes.value.length === 0) {
      ElMessage.warning('至少需要一个节点')
      return false
    }
    if (nodes.value.some(n => !n.name_cn || !n.name_cn.trim())) {
      ElMessage.warning('节点中文名称不能为空')
      return false
    }
    if (nodes.value.some(n => !n.name_en || !n.name_en.trim())) {
      ElMessage.warning('节点英文名称不能为空')
      return false
    }
    if (nodes.value.some(n => !n.role_id)) {
      ElMessage.warning('请为所有节点选择所属角色')
      return false
    }
    if (nodes.value.some(n => !n.stage_id)) {
      ElMessage.warning('请为所有节点选择所属阶段')
      return false
    }
    if (nodes.value.some(n => getStageBranches(n.stage_id).length > 0 && !n.branch_id)) {
      ElMessage.warning('请为属于有分支阶段的节点选择分支')
      return false
    }
  }
  return true
}

const draftTemplateId = ref('')
const isSavingDraft = ref(false)

const buildDraftPayload = () => {
  const payload = {
    template_id: draftTemplateId.value || `${props.projectId}_template_${Date.now()}`,
    template_name: JSON.stringify({ 'zh-CN': form.value.template_name, 'en-US': form.value.template_name_en || '' }),
    project_id: props.projectId,
    version: '1.0',
    schedule_type: form.value.schedule_type,
    schedule_start_date: form.value.schedule_start_date,
    iteration_count: form.value.iteration_count,
    description: form.value.description,
    is_default: false,
    meta: { 'zh-CN': form.value.template_name, 'en-US': form.value.template_name_en || '' },
    _action: draftTemplateId.value ? 'update' : 'create'
  }
  if (roles.value.length > 0) {
    payload.roles = roles.value.map(r => ({
      role_id: r.role_id,
      role_name: { 'zh-CN': r.name_cn, 'en-US': r.name_en || '' },
      order: r.order
    }))
  }
  if (stages.value.length > 0) {
    payload.stages = stages.value.map(s => {
      const branches = s.has_branches && s.branches && s.branches.length > 0
        ? s.branches.map(b => ({
            branch_id: b.branch_id,
            branch_name: { 'zh-CN': b.name_cn, 'en-US': b.name_en || '' },
            order: b.order
          }))
        : [{
            branch_id: `${s.stage_id}_default`,
            branch_name: { 'zh-CN': '默认', 'en-US': 'Default' },
            order: 0
          }]
      return {
        stage_id: s.stage_id,
        stage_name: { 'zh-CN': s.name_cn, 'en-US': s.name_en || '' },
        order: s.order,
        branches
      }
    })
  }
  if (nodes.value.length > 0) {
    payload.nodes = nodes.value.map(n => {
      const stage = stages.value.find(s => s.stage_id === n.stage_id)
      const hasBranches = stage && stage.has_branches && stage.branches && stage.branches.length > 0
      const defaultBranchId = `${n.stage_id}_default`
      return {
        node_id: n.node_id,
        role_id: n.role_id,
        stage_id: n.stage_id,
        branch_id: n.branch_id || (hasBranches ? (stage.branches[0]?.branch_id || defaultBranchId) : defaultBranchId),
        node_type: n.node_type,
        title: { 'zh-CN': n.name_cn, 'en-US': n.name_en || '' },
        order: n.order
      }
    })
  }
  if (edges.value.length > 0) {
    payload.edges = edges.value.map(e => ({
      edge_id: e.edge_id,
      from_node_id: e.from_node_id,
      to_node_id: e.to_node_id,
      edge_type: e.edge_type,
      label: e.label ? { 'zh-CN': e.label } : null
    }))
  }
  return payload
}

const saveDraft = async (stepName = '') => {
  if (!form.value.template_name || !form.value.template_name.trim()) return true
  isSavingDraft.value = true
  try {
    const payload = buildDraftPayload()
    const response = await axios.post('/swimlane/templates/draft', payload)
    if (response.data.success) {
      draftTemplateId.value = response.data.data?.template_id || payload.template_id
      if (stepName) {
        ElMessage.success(`${stepName}保存成功`)
      }
      return true
    } else {
      ElMessage.error(response.data.message || '保存失败')
      return false
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '保存失败')
    return false
  } finally {
    isSavingDraft.value = false
  }
}

const nextStep = async () => {
  if (!validateStep(activeStep.value)) return
  const saved = await saveDraft(getStepName(activeStep.value))
  if (saved && activeStep.value < 5) activeStep.value++
}

const prevStep = async () => {
  await saveDraft(getStepName(activeStep.value))
  if (activeStep.value > 0) activeStep.value--
}

const getStepName = (step) => {
  const names = ['基本信息', '角色定义', '阶段定义', '节点定义', '连线定义', '确认创建']
  return names[step] || ''
}

// ==================== 实时预览布局计算 ====================
const STAGE_HEADER_WIDTH = 120
const ROLE_HEADER_HEIGHT = 60
const STAGE_HEIGHT = 80
const ROLE_WIDTH = 150
const NODE_WIDTH = 120
const NODE_HEIGHT = 36

const previewLayout = computed(() => {
  const sortedRoles = [...roles.value].sort((a, b) => (a.order || 0) - (b.order || 0))
  const sortedStages = [...stages.value].sort((a, b) => (a.order || 0) - (b.order || 0))

  // 计算角色列布局
  const roleColumns = sortedRoles.map(role => ({
    ...role,
    colWidth: ROLE_WIDTH
  }))

  // 计算 X 坐标
  let roleX = STAGE_HEADER_WIDTH
  roleColumns.forEach(col => {
    col.x = roleX
    roleX += col.colWidth
  })

  const totalWidth = Math.max(roleX, STAGE_HEADER_WIDTH + ROLE_WIDTH)

  // 计算阶段行布局（阶段作为行）
  const CELL_PADDING = 8
  const PREVIEW_INNER_GAP = 8
  const stageRows = sortedStages.map((stage, i) => {
    let branches = []
    let rowHeight
    if (stage.has_branches && stage.branches && stage.branches.length > 0) {
      const sortedBranches = [...stage.branches].sort((a, b) => (a.order || 0) - (b.order || 0))
      // 计算每个分支的高度（基于该分支中各角色的最大节点数）
      branches = sortedBranches.map((b, j) => {
        const nodesInBranch = nodes.value.filter(n => n.branch_id === b.branch_id)
        const maxNodesInRole = sortedRoles.length > 0
          ? Math.max(...sortedRoles.map(r => nodesInBranch.filter(n => n.role_id === r.role_id).length), 1)
          : 1
        const branchHeight = Math.max(STAGE_HEIGHT, maxNodesInRole * NODE_HEIGHT + Math.max(0, maxNodesInRole - 1) * PREVIEW_INNER_GAP + CELL_PADDING * 2)
        return { ...b, y: 0, height: branchHeight }
      })
      // 设置分支的 y 坐标
      let branchY = 0
      branches.forEach(b => {
        b.y = branchY
        branchY += b.height
      })
      rowHeight = branches.reduce((sum, b) => sum + b.height, 0)
    } else {
      // 计算默认分支高度（基于各角色的最大节点数）
      const nodesInStage = nodes.value.filter(n => n.stage_id === stage.stage_id)
      const maxNodesInRole = sortedRoles.length > 0
        ? Math.max(...sortedRoles.map(r => nodesInStage.filter(n => n.role_id === r.role_id).length), 1)
        : 1
      const branchHeight = Math.max(STAGE_HEIGHT, maxNodesInRole * NODE_HEIGHT + Math.max(0, maxNodesInRole - 1) * PREVIEW_INNER_GAP + CELL_PADDING * 2)
      rowHeight = branchHeight
      branches = [{ branch_id: '_default', name_cn: '', y: 0, height: branchHeight }]
    }
    return { ...stage, branches, rowHeight, y: 0 }
  })

  // 计算 Y 坐标
  let stageY = ROLE_HEADER_HEIGHT
  stageRows.forEach(row => {
    row.y = stageY
    stageY += row.rowHeight
  })
  const totalHeight = Math.max(stageY + 20, 100)

  // 按 cellKey(branchId::roleId) 分组节点，支持同一方框内多个节点
  const nodesByCell = new Map()
  nodes.value.forEach(node => {
    const role = roleColumns.find(r => r.role_id === node.role_id)
    const stage = stageRows.find(s => s.stage_id === node.stage_id)
    if (!role || !stage) return
    let branch
    if (stage.has_branches && stage.branches.length > 0) {
      branch = stage.branches.find(b => b.branch_id === node.branch_id) || stage.branches[0]
    } else {
      branch = stage.branches[0]
    }
    if (!branch) return
    const cellKey = `${branch.branch_id || '_default'}::${role.role_id}`
    if (!nodesByCell.has(cellKey)) {
      nodesByCell.set(cellKey, { role, stage, branch, nodes: [] })
    }
    nodesByCell.get(cellKey).nodes.push(node)
  })

  // 计算每个 cell 中的节点位置（垂直排列）
  const nodePositions = []
  nodesByCell.forEach(({ role, stage, branch, nodes: cellNodes }) => {
    const cellX = role.x
    const cellY = stage.y + branch.y
    const cellWidth = role.colWidth
    const cellHeight = branch.height
    const totalNodeHeight = cellNodes.length * NODE_HEIGHT + Math.max(0, cellNodes.length - 1) * PREVIEW_INNER_GAP
    const startY = cellY + Math.max(0, (cellHeight - totalNodeHeight) / 2)

    cellNodes.forEach((node, index) => {
      const colors = NODE_COLORS[node.node_type] || NODE_COLORS.task
      const x = cellX + (cellWidth - NODE_WIDTH) / 2
      const y = startY + index * (NODE_HEIGHT + PREVIEW_INNER_GAP)
      nodePositions.push({
        ...node,
        x,
        y,
        width: NODE_WIDTH,
        height: NODE_HEIGHT,
        centerX: cellX + cellWidth / 2,
        centerY: y + NODE_HEIGHT / 2,
        fillColor: colors.fill,
        strokeColor: colors.stroke
      })
    })
  })

  // 计算边路径
  const edgeLayouts = edges.value.map(edge => {
    const fromNode = nodePositions.find(n => n.node_id === edge.from_node_id)
    const toNode = nodePositions.find(n => n.node_id === edge.to_node_id)
    if (!fromNode || !toNode) return null

    const colors = EDGE_COLORS[edge.edge_type] || EDGE_COLORS.sequence
    const dx = toNode.centerX - fromNode.centerX
    const dy = toNode.centerY - fromNode.centerY
    const absDx = Math.abs(dx)
    const absDy = Math.abs(dy)

    let startX, startY, endX, endY

    if (absDx > absDy) {
      if (dx > 0) {
        startX = fromNode.x + fromNode.width
        endX = toNode.x
      } else {
        startX = fromNode.x
        endX = toNode.x + toNode.width
      }
      startY = fromNode.centerY
      endY = toNode.centerY
      if (absDy < 5) {
        return {
          ...edge,
          path: `M ${startX} ${startY} L ${endX} ${endY}`,
          fromX: startX, fromY: startY, toX: endX, toY: endY,
          color: colors.stroke, dashArray: colors.dashArray
        }
      }
      const midX = (startX + endX) / 2
      return {
        ...edge,
        path: `M ${startX} ${startY} L ${midX} ${startY} L ${midX} ${endY} L ${endX} ${endY}`,
        fromX: startX, fromY: startY, toX: endX, toY: endY,
        color: colors.stroke, dashArray: colors.dashArray
      }
    } else {
      if (dy > 0) {
        startY = fromNode.y + fromNode.height
        endY = toNode.y
      } else {
        startY = fromNode.y
        endY = toNode.y + toNode.height
      }
      startX = fromNode.centerX
      endX = toNode.centerX
      if (absDx < 5) {
        return {
          ...edge,
          path: `M ${startX} ${startY} L ${endX} ${endY}`,
          fromX: startX, fromY: startY, toX: endX, toY: endY,
          color: colors.stroke, dashArray: colors.dashArray
        }
      }
      const midY = (startY + endY) / 2
      return {
        ...edge,
        path: `M ${startX} ${startY} L ${startX} ${midY} L ${endX} ${midY} L ${endX} ${endY}`,
        fromX: startX, fromY: startY, toX: endX, toY: endY,
        color: colors.stroke, dashArray: colors.dashArray
      }
    }
  }).filter(Boolean)

  return {
    width: totalWidth,
    height: totalHeight,
    roles: roleColumns,
    stages: stageRows,
    nodes: nodePositions,
    edges: edgeLayouts,
    stageHeaderWidth: STAGE_HEADER_WIDTH,
    roleHeaderHeight: ROLE_HEADER_HEIGHT
  }
})

// ==================== 创建提交 ====================
const handleCreate = async () => {
  submitting.value = true
  try {
    await saveDraft('')

    const payload = {
      template_id: draftTemplateId.value || `${props.projectId}_template_${Date.now()}`,
      template_name: form.value.template_name,
      project_id: props.projectId,
      version: '1.0',
      schedule_type: form.value.schedule_type,
      schedule_start_date: form.value.schedule_start_date,
      iteration_count: form.value.iteration_count,
      description: form.value.description,
      is_default: false,
      meta: { 'zh-CN': form.value.template_name, 'en-US': '' },
      roles: roles.value.map(r => ({
        role_id: r.role_id,
        role_name: { 'zh-CN': r.name_cn, 'en-US': r.name_en || '' },
        order: r.order
      })),
      stages: stages.value.map(s => {
        const branches = s.has_branches && s.branches && s.branches.length > 0
          ? s.branches.map(b => ({
              branch_id: b.branch_id,
              branch_name: { 'zh-CN': b.name_cn, 'en-US': b.name_en || '' },
              order: b.order
            }))
          : [{
              branch_id: `${s.stage_id}_default`,
              branch_name: { 'zh-CN': '默认', 'en-US': 'Default' },
              order: 0
            }]
        return {
          stage_id: s.stage_id,
          stage_name: { 'zh-CN': s.name_cn, 'en-US': s.name_en || '' },
          order: s.order,
          branches
        }
      }),
      nodes: nodes.value.map(n => {
        const stage = stages.value.find(s => s.stage_id === n.stage_id)
        const hasBranches = stage && stage.has_branches && stage.branches && stage.branches.length > 0
        const defaultBranchId = `${n.stage_id}_default`
        return {
          node_id: n.node_id,
          role_id: n.role_id,
          stage_id: n.stage_id,
          branch_id: n.branch_id || (hasBranches ? (stage.branches[0]?.branch_id || defaultBranchId) : defaultBranchId),
          node_type: n.node_type,
          title: { 'zh-CN': n.name_cn, 'en-US': n.name_en || '' },
          order: n.order
        }
      }),
      edges: edges.value.map(e => ({
        edge_id: e.edge_id,
        from_node_id: e.from_node_id,
        to_node_id: e.to_node_id,
        edge_type: e.edge_type,
        label: e.label ? { 'zh-CN': e.label } : null
      }))
    }

    const response = await axios.post('/swimlane/templates/draft', {
      ...payload,
      _action: draftTemplateId.value ? 'update' : 'create'
    })

    if (response.data && response.data.success === false) {
      ElMessage.error(response.data.message || '操作失败')
    } else {
      if (isEditMode.value) {
        ElMessage.success('泳道图模板更新成功')
        emit('updated', response.data?.data || payload)
      } else {
        ElMessage.success('泳道图模板创建成功')
        emit('created', response.data?.data || payload)
      }
      dialogVisible.value = false
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '创建失败')
  } finally {
    submitting.value = false
  }
}

// ==================== 对话框关闭 ====================
const handleClose = async () => {
  await saveDraft('')
  dialogVisible.value = false
}

// ==================== 初始化 ====================
const initWizard = async () => {
  activeStep.value = 0
  submitting.value = false
  draftTemplateId.value = ''
  form.value = {
    template_name: '',
    template_name_en: '',
    description: '',
    schedule_type: 'monthly',
    schedule_start_date: '2026-04-01',
    iteration_count: 12
  }
  roles.value = [{
    role_id: 'role_1',
    name_cn: '',
    name_en: '',
    order: 1
  }]
  stages.value = [{
    stage_id: 'stage_1',
    name_cn: '',
    name_en: '',
    order: 1,
    has_branches: false,
    branches: []
  }]
  nodes.value = []
  edges.value = []

  if (isEditMode.value && props.editTemplateId) {
    await loadTemplateForEdit(props.editTemplateId)
  } else if (isCopyMode.value && props.sourceTemplateId) {
    await loadTemplateForCopy(props.sourceTemplateId)
  }
}

const loadTemplateForEdit = async (templateId) => {
  try {
    const response = await axios.get(`/swimlane/templates/${templateId}`)
    if (response.data.success) {
      const data = response.data.data
      draftTemplateId.value = templateId

      // 解析模板名称
      let nameCn = ''
      let nameEn = ''
      if (typeof data.template_name === 'string') {
        try {
          const parsed = JSON.parse(data.template_name)
          nameCn = parsed['zh-CN'] || parsed['zh_CN'] || ''
          nameEn = parsed['en-US'] || parsed['en_US'] || ''
        } catch (e) {
          nameCn = data.template_name
        }
      } else if (typeof data.template_name === 'object') {
        nameCn = data.template_name['zh-CN'] || data.template_name['zh_CN'] || ''
        nameEn = data.template_name['en-US'] || data.template_name['en_US'] || ''
      }

      form.value = {
        template_name: nameCn,
        template_name_en: nameEn,
        description: data.description || '',
        schedule_type: data.schedule_type || 'monthly',
        schedule_start_date: data.schedule_start_date
          ? new Date(data.schedule_start_date).toISOString().split('T')[0]
          : '2026-04-01',
        iteration_count: data.iteration_count || 12
      }

      // 加载角色
      roles.value = (data.roles || []).map((r, i) => {
        let rnCn = ''
        let rnEn = ''
        if (typeof r.role_name === 'string') {
          try {
            const p = JSON.parse(r.role_name)
            rnCn = p['zh-CN'] || p['zh_CN'] || ''
            rnEn = p['en-US'] || p['en_US'] || ''
          } catch (e) { rnCn = r.role_name }
        } else if (typeof r.role_name === 'object') {
          rnCn = r.role_name['zh-CN'] || r.role_name['zh_CN'] || ''
          rnEn = r.role_name['en-US'] || r.role_name['en_US'] || ''
        }
        return {
          role_id: r.role_id,
          name_cn: rnCn,
          name_en: rnEn,
          short_name: r.short_name,
          order: r.order || i + 1
        }
      })

      // 加载阶段和分支
      stages.value = (data.stages || []).map((s, si) => {
        const branches = (s.branches || []).map((b, bi) => {
          let bnCn = ''
          let bnEn = ''
          if (typeof b.branch_name === 'string') {
            try {
              const p = JSON.parse(b.branch_name)
              bnCn = p['zh-CN'] || p['zh_CN'] || ''
              bnEn = p['en-US'] || p['en_US'] || ''
            } catch (e) { bnCn = b.branch_name }
          } else if (typeof b.branch_name === 'object') {
            bnCn = b.branch_name['zh-CN'] || b.branch_name['zh_CN'] || ''
            bnEn = b.branch_name['en-US'] || b.branch_name['en_US'] || ''
          }
          return {
            branch_id: b.branch_id,
            name_cn: bnCn,
            name_en: bnEn,
            order: b.order || bi + 1
          }
        })
        let snCn = ''
        let snEn = ''
        if (typeof s.stage_name === 'string') {
          try {
            const p = JSON.parse(s.stage_name)
            snCn = p['zh-CN'] || p['zh_CN'] || ''
            snEn = p['en-US'] || p['en_US'] || ''
          } catch (e) { snCn = s.stage_name }
        } else if (typeof s.stage_name === 'object') {
          snCn = s.stage_name['zh-CN'] || s.stage_name['zh_CN'] || ''
          snEn = s.stage_name['en-US'] || s.stage_name['en_US'] || ''
        }
        // 判断是否全部为默认分支：所有分支的branch_id都为${stage_id}_default
        const isAllDefault = branches.length > 0 && branches.every(b => b.branch_id === `${s.stage_id}_default`)
        return {
          stage_id: s.stage_id,
          name_cn: snCn,
          name_en: snEn,
          order: s.order || si + 1,
          has_branches: branches.length > 0 && !isAllDefault,
          branches
        }
      })

      // 加载节点
      nodes.value = (data.nodes || []).map((n, i) => {
        let titleCn = ''
        let titleEn = ''
        if (typeof n.title === 'string') {
          try {
            const p = JSON.parse(n.title)
            titleCn = p['zh-CN'] || p['zh_CN'] || ''
            titleEn = p['en-US'] || p['en_US'] || ''
          } catch (e) { titleCn = n.title }
        } else if (typeof n.title === 'object') {
          titleCn = n.title['zh-CN'] || n.title['zh_CN'] || ''
          titleEn = n.title['en-US'] || n.title['en_US'] || ''
        }
        return {
          node_id: n.node_id,
          role_id: n.role_id,
          stage_id: n.stage_id,
          branch_id: n.branch_id || '',
          name_cn: titleCn,
          name_en: titleEn,
          node_type: n.node_type || 'task',
          order: n.order || i + 1,
          description: n.description,
          outputs: n.outputs || [],
          output_ids: n.output_ids || [],
          links: n.links || []
        }
      })

      // 加载边
      edges.value = (data.edges || []).map((e, i) => ({
        edge_id: e.edge_id,
        from_node_id: e.from_node_id,
        to_node_id: e.to_node_id,
        edge_type: e.edge_type || 'sequence',
        label: e.label || '',
        order: i + 1,
        source_side: e.source_side || 'bottom',
        target_side: e.target_side || 'top'
      }))
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.message || '加载模板失败')
  }
}

const loadTemplateForCopy = async (sourceTemplateId) => {
  // 复用编辑加载逻辑
  await loadTemplateForEdit(sourceTemplateId)
  // 清除模板ID，强制生成新ID
  draftTemplateId.value = ''
  // 在名称后添加"（副本）"提示用户
  form.value.template_name = form.value.template_name + '（副本）'
  if (form.value.template_name_en) {
    form.value.template_name_en = form.value.template_name_en + ' (Copy)'
  }
  ElMessage.success('已加载现有模板数据，请按需修改后保存')
}

watch(() => props.modelValue, (val) => {
  if (val) {
    initWizard()
  }
})
</script>

<style scoped>
.wizard-dialog {
  max-width: 1400px;
}

:deep(.wizard-dialog .el-dialog__body) {
  padding: 16px 20px;
  height: 70vh;
  overflow: hidden;
}

.wizard-steps {
  margin-bottom: 16px;
  flex-shrink: 0;
}

.wizard-body {
  display: flex;
  gap: 16px;
  height: calc(100% - 60px);
}

.form-section {
  width: 60%;
  overflow-y: auto;
  padding-right: 8px;
}

.preview-section {
  width: 40%;
  display: flex;
  flex-direction: column;
  border-left: 1px solid #e4e7ed;
  padding-left: 16px;
}

.preview-header {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 12px;
  flex-shrink: 0;
}

.preview-canvas {
  flex: 1;
  overflow: auto;
  background: #f8fafc;
  border-radius: 6px;
  border: 1px solid #e2e8f0;
  padding: 12px;
}

.preview-empty {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.preview-svg {
  background: #f8fafc;
  border-radius: 4px;
}

.step-content {
  min-height: 200px;
}

.step-form {
  max-width: 500px;
}

.step-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.step-title {
  font-size: 14px;
  font-weight: 600;
  color: #303133;
}

.edit-table {
  width: 100%;
}

.branch-editor {
  padding: 12px 20px;
  background: #f5f7fa;
}

.branch-editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.branch-title {
  font-size: 13px;
  font-weight: 600;
  color: #606266;
}

.branch-table {
  width: 100%;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}

.summary-section {
  margin-top: 16px;
}

.summary-section h4 {
  margin: 0 0 8px 0;
  color: #303133;
  font-size: 14px;
}

.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.summary-tag {
  margin: 0;
}

.branch-count {
  font-size: 12px;
  opacity: 0.8;
}

.preview-role-text {
  font-size: 12px;
  color: white;
  font-weight: 600;
  text-align: center;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  word-break: break-word;
}

.preview-stage-text {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.preview-stage-name {
  font-size: 12px;
  color: white;
  font-weight: 600;
  text-align: center;
}

.preview-branch-labels {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
  justify-content: center;
  margin-top: 2px;
}

.preview-branch-labels-vertical {
  display: flex;
  flex-direction: column;
  gap: 2px;
  margin-top: 4px;
  align-items: center;
}

.preview-branch-tag {
  font-size: 9px;
  color: #e0f2fe;
  background: rgba(255, 255, 255, 0.2);
  padding: 0 4px;
  border-radius: 2px;
}

.preview-node-text {
  font-size: 11px;
  font-weight: 500;
  text-align: center;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  overflow: hidden;
  text-overflow: ellipsis;
  word-break: break-word;
  line-height: 1.2;
}
</style>
