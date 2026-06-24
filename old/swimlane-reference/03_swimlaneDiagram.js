const SVG_NS = "http://www.w3.org/2000/svg";

/**
 * 获取本地化文本
 * @param {string|Object} value - 原始值，可能是字符串或 { "zh-CN": "...", "en-US": "..." } 格式
 * @param {string} locale - 当前语言
 * @param {string} fallbackLocale - 备用语言
 * @returns {string}
 */
function getLocalizedText(value, locale, fallbackLocale = "zh-CN") {
  if (!value) return "--";
  if (typeof value === "string") return value;
  if (typeof value === "object") {
    if (value[locale]) return value[locale];
    if (value[fallbackLocale]) return value[fallbackLocale];
    const fallbackValue = Object.values(value).find(Boolean);
    return fallbackValue || "--";
  }
  return String(value);
}

/**
 * HTML 转义
 */
function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

/**
 * 验证泳道图数据完整性
 */
function validateSwimlaneData(data) {
  if (!data || typeof data !== "object") {
    throw new Error("Invalid swimlane data.");
  }
  for (const key of ["roles", "stages", "branches", "nodes", "edges"]) {
    if (!Array.isArray(data[key])) {
      throw new Error(`Swimlane data is missing array field: ${key}`);
    }
  }
}

/**
 * 构建泳道图布局
 * 核心布局算法，计算所有元素的位置
 *
 * @param {Object} data - 泳道图数据
 * @returns {Object} - 包含所有布局信息
 */
function buildLayout(data) {
  const roles = [...data.roles].sort((a, b) => a.order - b.order);
  const stages = [...data.stages].sort((a, b) => a.order - b.order);
  const branchesByStage = new Map();

  // 按 stageId 分组 branches
  data.branches.forEach(branch => {
    if (!branchesByStage.has(branch.stageId)) {
      branchesByStage.set(branch.stageId, []);
    }
    branchesByStage.get(branch.stageId).push(branch);
  });

  // 排序每个阶段的 branches
  branchesByStage.forEach(branches => {
    branches.sort((a, b) => a.order - b.order);
  });

  // 布局常量
  const roleHeaderWidth = 170;
  const stageHeaderHeight = 92;
  const laneWidth = 240;
  const branchBaseHeight = 136;
  const stageGap = 20;
  const contentPadding = 24;
  const nodeHeight = 68;
  const innerVerticalGap = 36;
  const branchVerticalPadding = 32;

  // 计算角色位置
  const rolePositions = new Map();
  roles.forEach((role, index) => {
    rolePositions.set(role.id, {
      x: roleHeaderWidth + index * laneWidth,
      width: laneWidth
    });
  });

  // 按 branchId::roleId 索引节点
  const nodesByBranchRole = new Map();
  data.nodes.forEach(node => {
    const key = `${node.branchId}::${node.roleId}`;
    if (!nodesByBranchRole.has(key)) {
      nodesByBranchRole.set(key, []);
    }
    nodesByBranchRole.get(key).push(node);
  });

  // 排序每个角色的节点
  nodesByBranchRole.forEach(nodes => {
    nodes.sort((a, b) => a.order - b.order);
  });

  // 计算每个分支每个角色的节点数
  const branchNodeCountsByRole = new Map();
  nodesByBranchRole.forEach((nodes, key) => {
    const [branchId, roleId] = key.split("::");
    if (!branchNodeCountsByRole.has(branchId)) {
      branchNodeCountsByRole.set(branchId, new Map());
    }
    branchNodeCountsByRole.get(branchId).set(roleId, nodes.length);
  });

  // 计算阶段布局
  const stageLayouts = [];
  let currentY = stageHeaderHeight;

  stages.forEach(stage => {
    const branches = branchesByStage.get(stage.id) || [];
    const branchLayouts = [];
    let branchY = currentY;

    if (!branches.length) {
      // 无分支，创建默认分支
      branchLayouts.push({
        id: `${stage.id}__default_branch`,
        stageId: stage.id,
        order: 1,
        name: null,
        y: branchY,
        height: branchBaseHeight
      });
      branchY += branchBaseHeight;
    } else {
      branches.forEach(branch => {
        const roleCounts = branchNodeCountsByRole.get(branch.id);
        const maxNodesInRole = roleCounts ? Math.max(...roleCounts.values()) : 0;
        const calculatedHeight = maxNodesInRole > 0
          ? maxNodesInRole * nodeHeight + Math.max(0, maxNodesInRole - 1) * innerVerticalGap + branchVerticalPadding
          : branchBaseHeight;
        const branchHeight = Math.max(branchBaseHeight, calculatedHeight);

        branchLayouts.push({
          ...branch,
          y: branchY,
          height: branchHeight
        });
        branchY += branchHeight;
      });
    }

    const stageHeight = branchY - currentY;
    stageLayouts.push({
      ...stage,
      y: currentY,
      height: stageHeight,
      branches: branchLayouts
    });
    currentY = branchY + stageGap;
  });

  // 创建分支位置映射
  const branchPositionMap = new Map();
  stageLayouts.forEach(stage => {
    stage.branches.forEach(branch => {
      branchPositionMap.set(branch.id, branch);
    });
  });

  // 计算节点布局
  const nodeWidth = 184;
  const nodeLayouts = new Map();

  // 按分支计算最大节点数
  const branchMaxNodes = new Map();
  nodesByBranchRole.forEach((nodes, key) => {
    const [branchId] = key.split("::");
    if (!branchMaxNodes.has(branchId)) branchMaxNodes.set(branchId, 0);
    if (nodes.length > branchMaxNodes.get(branchId)) branchMaxNodes.set(branchId, nodes.length);
  });

  // 计算每个分支的起始 Y（统一对齐）
  const branchStartY = new Map();
  branchMaxNodes.forEach((maxCount, branchId) => {
    const branch = branchPositionMap.get(branchId);
    if (!branch) return;
    const totalHeight = maxCount * nodeHeight + Math.max(0, maxCount - 1) * innerVerticalGap;
    const startY = branch.y + Math.max(16, (branch.height - totalHeight) / 2);
    branchStartY.set(branchId, startY);
  });

  // 分配节点位置
  nodesByBranchRole.forEach((nodes, key) => {
    const [branchId, roleId] = key.split("::");
    const branch = branchPositionMap.get(branchId);
    const role = rolePositions.get(roleId);
    if (!branch || !role) return;

    const startY = branchStartY.get(branchId) || branch.y + 16;

    nodes.forEach((node, index) => {
      const x = role.x + (role.width - nodeWidth) / 2;
      const y = startY + index * (nodeHeight + innerVerticalGap);
      nodeLayouts.set(node.id, {
        ...node,
        x,
        y,
        width: nodeWidth,
        height: nodeHeight,
        centerX: x + nodeWidth / 2,
        centerY: y + nodeHeight / 2
      });
    });
  });

  return {
    roles,
    stages: stageLayouts,
    roleHeaderWidth,
    stageHeaderHeight,
    laneWidth,
    width: roleHeaderWidth + roles.length * laneWidth,
    height: currentY + contentPadding,
    nodeLayouts
  };
}

/**
 * 创建 SVG 元素
 */
function createSvgElement(tagName, attributes = {}) {
  const element = document.createElementNS(SVG_NS, tagName);
  Object.entries(attributes).forEach(([key, value]) => {
    if (value !== undefined && value !== null) {
      element.setAttribute(key, String(value));
    }
  });
  return element;
}

/**
 * 创建 ForeignObject（SVG 内嵌 HTML）
 */
function createForeignText(x, y, width, height, className, html) {
  const foreignObject = createSvgElement("foreignObject", { x, y, width, height });
  const div = document.createElement("div");
  div.setAttribute("xmlns", "http://www.w3.org/1999/xhtml");
  div.className = className;
  div.innerHTML = html;
  foreignObject.appendChild(div);
  return foreignObject;
}

/**
 * 构建节点 CSS 类名
 */
function buildNodeClass(type) {
  return `swimlane-node swimlane-node-${type || "task"}`;
}

/**
 * 获取产出物图标路径
 */
function getArtifactIconPath(type) {
  const icons = {
    document: "M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6z M14 3v5h5 M16 13H8 M16 17H8 M10 9H8",
    report: "M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6z M14 3v5h5 M9 13l2 2 4-4",
    environment: "M4 22h16a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v16a2 2 0 0 1-2 2z M9 2v16 M15 10l-2 2-2-2",
    data: "M12 2C7 2 3 4 3 7v10c0 3 4 5 9 5s9-2 9-5V7c0-3-4-5-9-5z M3 7c0 3 4 5 9 5s9-2 9-5 M3 12c0 3 4 5 9 5s9-2 9-5",
    record: "M9 12l2 2 4-4m6 2a9 9 0 1 1-18 0 9 9 0 0 1 18 0z"
  };
  return icons[type] || icons.document;
}

/**
 * 创建产出物图标组
 */
function createArtifactIconGroup(artifacts, x, y, locale, fallbackLocale) {
  const group = createSvgElement("g", { class: "swimlane-artifact-group" });
  const iconSize = 20;
  const spacing = 24;

  artifacts.forEach((artifact, index) => {
    const iconX = x + index * spacing;
    const iconY = y;

    const bg = createSvgElement("circle", {
      cx: iconX + iconSize / 2,
      cy: iconY + iconSize / 2,
      r: iconSize / 2 + 2,
      class: "swimlane-artifact-bg"
    });
    group.appendChild(bg);

    const icon = createSvgElement("path", {
      d: getArtifactIconPath(artifact.type),
      class: `swimlane-artifact-icon swimlane-artifact-icon-${artifact.type || "document"}`,
      transform: `translate(${iconX}, ${iconY}) scale(0.8)`
    });
    group.appendChild(icon);

    const title = createSvgElement("title", {});
    title.textContent = getLocalizedText(artifact.name, locale, fallbackLocale);
    group.appendChild(title);
  });

  return group;
}

/**
 * 渲染泳道图
 * @param {HTMLElement} container - 容器元素
 * @param {Object} data - 泳道图数据
 * @param {Object} options - 配置选项 { locale }
 * @returns {Object} - { locale, width, height }
 */
function renderSwimlaneDiagram(container, data, options = {}) {
  validateSwimlaneData(data);
  const locale = options.locale || data.meta?.defaultLocale || "zh-CN";
  const fallbackLocale = data.meta?.defaultLocale || "zh-CN";
  const layout = buildLayout(data);

  container.innerHTML = "";

  // 创建包装器
  const wrapper = document.createElement("div");
  wrapper.className = "swimlane-diagram-wrapper";

  // 创建头部
  const header = document.createElement("div");
  header.className = "swimlane-diagram-header";
  header.innerHTML = `
    <div>
      <h3>${escapeHtml(getLocalizedText(data.meta?.title, locale, fallbackLocale))}</h3>
      <p>${escapeHtml(getLocalizedText(data.meta?.description, locale, fallbackLocale))}</p>
    </div>
  `;
  wrapper.appendChild(header);

  // 创建滚动容器
  const scroller = document.createElement("div");
  scroller.className = "swimlane-diagram-scroller";

  // 创建 SVG
  const svg = createSvgElement("svg", {
    class: "swimlane-diagram-svg",
    viewBox: `0 0 ${layout.width} ${layout.height}`,
    width: layout.width,
    height: layout.height,
    role: "img",
    "aria-label": getLocalizedText(data.meta?.title, locale, fallbackLocale)
  });

  // 定义箭头 marker
  const defs = createSvgElement("defs");
  const marker = createSvgElement("marker", {
    id: `arrow-${locale.replace(/[^a-zA-Z0-9]/g, "-")}`,
    markerWidth: 10,
    markerHeight: 10,
    refX: 9,
    refY: 5,
    orient: "auto-start-reverse"
  });
  marker.appendChild(createSvgElement("path", {
    d: "M 0 0 L 10 5 L 0 10 z",
    fill: "#3b82f6"
  }));
  defs.appendChild(marker);
  svg.appendChild(defs);

  // 背景
  svg.appendChild(createSvgElement("rect", {
    x: 0, y: 0, width: layout.width, height: layout.height,
    fill: "#f8fbff", rx: 20
  }));

  // 渲染泳道
  const rolePositions = new Map();
  layout.roles.forEach((role, index) => {
    const x = layout.roleHeaderWidth + index * layout.laneWidth;
    rolePositions.set(role.id, { x, width: layout.laneWidth });

    svg.appendChild(createSvgElement("rect", {
      x, y: 0, width: layout.laneWidth, height: layout.height,
      fill: index % 2 === 0 ? "#f5f9ff" : "#eef5ff"
    }));

    svg.appendChild(createSvgElement("rect", {
      x, y: 0, width: layout.laneWidth, height: layout.stageHeaderHeight,
      fill: "#dbeafe", stroke: "#bfdbfe"
    }));

    svg.appendChild(createForeignText(
      x + 16, 16, layout.laneWidth - 32, layout.stageHeaderHeight - 24,
      "swimlane-role-label",
      `<div>${escapeHtml(getLocalizedText(role.name, locale, fallbackLocale))}</div>`
    ));
  });

  // 角落标签
  svg.appendChild(createSvgElement("rect", {
    x: 0, y: 0, width: layout.roleHeaderWidth, height: layout.stageHeaderHeight,
    fill: "#1d4ed8"
  }));
  svg.appendChild(createForeignText(
    12, 12, layout.roleHeaderWidth - 24, layout.stageHeaderHeight - 24,
    "swimlane-corner-label",
    `<div>${escapeHtml(locale === "en-US" ? "Stages / Roles" : "阶段 / 角色")}</div>`
  ));

  // 渲染阶段
  layout.stages.forEach((stage, stageIndex) => {
    svg.appendChild(createSvgElement("rect", {
      x: 0, y: stage.y, width: layout.roleHeaderWidth, height: stage.height,
      fill: stageIndex % 2 === 0 ? "#eff6ff" : "#e0edff", stroke: "#bfdbfe"
    }));

    svg.appendChild(createForeignText(
      14, stage.y + 12, layout.roleHeaderWidth - 28, stage.height - 24,
      "swimlane-stage-label",
      `<div>${escapeHtml(getLocalizedText(stage.name, locale, fallbackLocale))}</div>`
    ));

    // 渲染分支分隔线
    stage.branches.forEach((branch, branchIndex) => {
      svg.appendChild(createSvgElement("line", {
        x1: layout.roleHeaderWidth, y1: branch.y,
        x2: layout.width, y2: branch.y,
        stroke: branchIndex === 0 ? "#cbd5e1" : "#dbe3f0", "stroke-width": 1
      }));

      if (branch.name) {
        svg.appendChild(createForeignText(
          layout.roleHeaderWidth + 8, branch.y + 6, 180, 18,
          "swimlane-branch-label",
          `<div>${escapeHtml(getLocalizedText(branch.name, locale, fallbackLocale))}</div>`
        ));
      }
    });
  });

  // === 边路由算法 ===
  const occupiedHorizY = new Map();
  const nodeRect = [];

  layout.nodeLayouts.forEach(nl => {
    nodeRect.push({ x: nl.x, y: nl.y, w: nl.width, h: nl.height });
  });

  function getConnectionPoint(node, edgeType, isSource, targetNode, specifiedSide) {
    const isDecision = node.type === "decision";

    if (specifiedSide) {
      if (specifiedSide === "right") return { x: node.x + node.width, y: node.centerY, side: "right" };
      if (specifiedSide === "left") return { x: node.x, y: node.centerY, side: "left" };
      if (specifiedSide === "top") return { x: node.centerX, y: node.y, side: "top" };
      if (specifiedSide === "bottom") return { x: node.centerX, y: node.y + node.height, side: "bottom" };
    }

    if (isDecision && isSource) {
      if (edgeType === "feedback") {
        if (targetNode && targetNode.centerX < node.centerX) return { x: node.x, y: node.centerY, side: "left" };
        if (targetNode && targetNode.centerX > node.centerX) return { x: node.x + node.width, y: node.centerY, side: "right" };
        return { x: node.x, y: node.centerY, side: "left" };
      }
      return { x: node.centerX, y: node.y + node.height, side: "bottom" };
    }

    if (isSource) {
      if (targetNode) {
        const dx = targetNode.centerX - node.centerX;
        if (dx < -80) return { x: node.x, y: node.centerY, side: "left" };
        if (dx > 80) return { x: node.x + node.width, y: node.centerY, side: "right" };
      }
      return { x: node.centerX, y: node.y + node.height, side: "bottom" };
    }

    if (targetNode) {
      const dx = targetNode.centerX - node.centerX;
      if (dx < -60) return { x: node.x, y: node.centerY, side: "left" };
      if (dx > 60) return { x: node.x + node.width, y: node.centerY, side: "right" };
    }
    return { x: node.centerX, y: node.y, side: "top" };
  }

  function horizLineHitsNode(y, x1, x2) {
    const minX = Math.min(x1, x2);
    const maxX = Math.max(x1, x2);
    return nodeRect.some(r => y > r.y && y < r.y + r.h && minX < r.x + r.w && maxX > r.x);
  }

  function isHorizYOccupied(y, startX, endX) {
    const minGap = 12;
    const entries = occupiedHorizY.get(Math.round(y)) || [];
    const edgeOverlap = entries.some(([s, e]) => !(endX + minGap < s || startX - minGap > e));
    const nodeHit = horizLineHitsNode(y, startX, endX);
    return edgeOverlap || nodeHit;
  }

  function occupyHorizY(y, startX, endX) {
    const key = Math.round(y);
    if (!occupiedHorizY.has(key)) occupiedHorizY.set(key, []);
    occupiedHorizY.get(key).push([Math.min(startX, endX), Math.max(startX, endX)]);
  }

  function findClearHorizY(preferredY, startX, endX) {
    let y = preferredY;
    for (let step = 0; step < 30; step++) {
      const candidates = [preferredY + step * 7, preferredY - step * 7];
      for (const c of candidates) {
        if (!isHorizYOccupied(c, startX, endX)) { y = c; break; }
      }
      if (y !== preferredY) break;
    }
    occupyHorizY(y, startX, endX);
    return y;
  }

  function buildPath(start, end) {
    const sameX = Math.abs(start.x - end.x) < 5;
    const goingDown = start.y < end.y;

    if (sameX && (end.side === "top" || end.side === "bottom")) {
      return { d: `M ${start.x} ${start.y} L ${end.x} ${end.y}`, mx: start.x, my: (start.y + end.y) / 2 };
    }

    // L 形路径
    if (start.side === "bottom" && end.side === "left" && start.x < end.x) {
      const horY = findClearHorizY(end.y, start.x, end.x);
      return { d: `M ${start.x} ${start.y} L ${start.x} ${horY} L ${end.x} ${horY}`, mx: (start.x + end.x) / 2, my: horY };
    }
    if (start.side === "bottom" && end.side === "right" && start.x > end.x) {
      const horY = findClearHorizY(end.y, start.x, end.x);
      return { d: `M ${start.x} ${start.y} L ${start.x} ${horY} L ${end.x} ${horY}`, mx: (start.x + end.x) / 2, my: horY };
    }

    // Z 形路径
    if (start.side === "bottom" && end.side === "left") {
      const horY = findClearHorizY(end.y, start.x, end.x);
      return { d: `M ${start.x} ${start.y} L ${start.x} ${horY} L ${end.x} ${horY} L ${end.x} ${end.y}`, mx: (start.x + end.x) / 2, my: horY };
    }
    if (start.side === "bottom" && end.side === "right") {
      const horY = findClearHorizY(end.y, start.x, end.x);
      return { d: `M ${start.x} ${start.y} L ${start.x} ${horY} L ${end.x} ${horY} L ${end.x} ${end.y}`, mx: (start.x + end.x) / 2, my: horY };
    }

    // 通用路径
    const horY = findClearHorizY((start.y + end.y) / 2, start.x, end.x);
    return { d: `M ${start.x} ${start.y} L ${start.x} ${horY} L ${end.x} ${horY} L ${end.x} ${end.y}`, mx: (start.x + end.x) / 2, my: horY };
  }

  // 渲染边
  data.edges.forEach(edge => {
    const fromNode = layout.nodeLayouts.get(edge.from);
    const toNode = layout.nodeLayouts.get(edge.to);
    if (!fromNode || !toNode) return;

    const markerId = `arrow-${locale.replace(/[^a-zA-Z0-9]/g, "-")}`;

    // 自环
    if (edge.from === edge.to) {
      const node = fromNode;
      const loopOffset = 50;
      const loopHeight = 40;
      const startX = node.x + node.width;
      const startY = node.centerY;
      const cp1x = startX + loopOffset;
      const cp1y = startY - loopHeight;
      const cp2x = startX + loopOffset;
      const cp2y = startY + loopHeight;
      const pathData = `M ${startX} ${startY} C ${cp1x} ${cp1y}, ${cp2x} ${cp2y}, ${startX} ${startY}`;

      svg.appendChild(createSvgElement("path", {
        d: pathData, fill: "none",
        stroke: edge.type === "feedback" ? "#f97316" : edge.type === "dependency" ? "#8b5cf6" : "#3b82f6",
        "stroke-width": 2.2,
        "stroke-dasharray": edge.type === "dependency" ? "7 5" : edge.type === "feedback" ? "10 6" : "none",
        "marker-end": `url(#${markerId})`
      }));

      if (edge.label) {
        const label = getLocalizedText(edge.label, locale, fallbackLocale);
        svg.appendChild(createForeignText(startX + loopOffset - 35, startY - loopHeight - 22, 70, 20, "swimlane-edge-label",
          `<div>${escapeHtml(label)}</div>`));
      }
      return;
    }

    const start = getConnectionPoint(fromNode, edge.type, true, toNode, edge.sourceSide);
    const end = getConnectionPoint(toNode, edge.type, false, fromNode, edge.targetSide);
    const { d: pathData, mx: midX, my: midY } = buildPath(start, end);

    svg.appendChild(createSvgElement("path", {
      d: pathData, fill: "none",
      stroke: edge.type === "feedback" ? "#f97316" : edge.type === "dependency" ? "#8b5cf6" : "#3b82f6",
      "stroke-width": 2.2,
      "stroke-dasharray": edge.type === "dependency" ? "7 5" : edge.type === "feedback" ? "10 6" : "none",
      "marker-end": `url(#${markerId})`
    }));

    if (edge.label) {
      const label = getLocalizedText(edge.label, locale, fallbackLocale);
      svg.appendChild(createForeignText(midX - 70, midY - 14, 140, 28, "swimlane-edge-label",
        `<div>${escapeHtml(label)}</div>`));
    }
  });

  // 渲染节点
  data.nodes.forEach(node => {
    const nodeLayout = layout.nodeLayouts.get(node.id);
    if (!nodeLayout) return;

    if (node.type === "decision") {
      const cx = nodeLayout.x + nodeLayout.width / 2;
      const cy = nodeLayout.y + nodeLayout.height / 2;
      const points = `${cx},${nodeLayout.y} ${nodeLayout.x + nodeLayout.width},${cy} ${cx},${nodeLayout.y + nodeLayout.height} ${nodeLayout.x},${cy}`;
      svg.appendChild(createSvgElement("polygon", {
        points, class: buildNodeClass(node.type)
      }));
    } else {
      svg.appendChild(createSvgElement("rect", {
        x: nodeLayout.x, y: nodeLayout.y,
        width: nodeLayout.width, height: nodeLayout.height,
        rx: 16, class: buildNodeClass(node.type)
      }));
    }

    // 节点内容
    const outputText = [];
    const nodeArtifacts = [];
    if (Array.isArray(node.outputIds) && Array.isArray(data.artifacts)) {
      node.outputIds.forEach(outputId => {
        const artifact = data.artifacts.find(item => item.id === outputId);
        if (artifact) {
          outputText.push(getLocalizedText(artifact.name, locale, fallbackLocale));
          nodeArtifacts.push(artifact);
        }
      });
    }

    if (Array.isArray(node.outputs)) {
      node.outputs.forEach(output => {
        outputText.push(getLocalizedText(output, locale, fallbackLocale));
      });
    }

    svg.appendChild(createForeignText(
      nodeLayout.x + 12, nodeLayout.y + 10,
      nodeLayout.width - 24, nodeLayout.height - 20,
      "swimlane-node-content",
      `
        <div class="swimlane-node-title">${escapeHtml(getLocalizedText(node.title, locale, fallbackLocale))}</div>
        ${outputText.length ? `<div class="swimlane-node-output">${escapeHtml(outputText.join(" / "))}</div>` : ""}
      `
    ));

    // 产出物图标
    if (nodeArtifacts.length > 0) {
      const iconGroupX = nodeLayout.x + nodeLayout.width - 8;
      const iconGroupY = nodeLayout.y + nodeLayout.height / 2 - 10;
      const iconGroup = createArtifactIconGroup(nodeArtifacts, iconGroupX, iconGroupY, locale, fallbackLocale);
      svg.appendChild(iconGroup);
    }
  });

  scroller.appendChild(svg);
  wrapper.appendChild(scroller);
  container.appendChild(wrapper);

  return { locale, width: layout.width, height: layout.height };
}

export { renderSwimlaneDiagram, getLocalizedText };
