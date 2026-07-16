"""
泳道图服务
泳道图模板管理、实例生成
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from loguru import logger
import json

from sqlalchemy import select

from app.persistence.db_connect import db_manager
from app.persistence.repositories.swimlane_repo import SwimlaneTemplateRepository, SwimlaneNodeRepository
from app.persistence.repositories.node_instance_repo import NodeInstanceRepository
from app.persistence.models.swimlane_model import SwimlaneTemplateModel
from app.persistence.models.extension_model import NodeInstanceStatus


class SwimlaneService:
    """
    泳道图服务
    提供泳道图相关的业务逻辑
    """
    
    def __init__(self):
        self.template_repo = SwimlaneTemplateRepository()
        self.node_repo = SwimlaneNodeRepository()
        self.instance_repo = NodeInstanceRepository()
    
    async def create_template(
        self,
        template_id: str,
        template_name: str,
        version: str,
        meta: Dict[str, Any],
        description: str = None,
        is_default: bool = False
    ) -> SwimlaneTemplateModel:
        """创建泳道图模板"""
        async with db_manager.get_session_factory()() as session:
            # 检查是否已存在
            existing = await self.template_repo.get_by_template_id(session, template_id)
            if existing:
                raise ValueError(f"Template {template_id} already exists")
            
            # 如果设为默认，先取消其他默认
            if is_default:
                await self._clear_default_templates(session)
            
            template = await self.template_repo.create(
                session,
                template_id=template_id,
                template_name=template_name,
                version=version,
                description=description,
                is_default=is_default,
                meta=meta
            )
            
            await session.commit()
            logger.info(f"Swimlane template created: {template_id}")
            
            return template
    
    async def generate_instances_from_template(
        self,
        template_id: str,
        iteration_id: str
    ) -> List[str]:
        """
        从模板生成迭代实例
        
        Args:
            template_id: 模板ID
            iteration_id: 迭代ID
            
        Returns:
            List[str]: 生成的实例ID列表
        """
        async with db_manager.get_session_factory()() as session:
            # 获取模板节点
            template_nodes = await self.node_repo.get_by_template_id(session, template_id)
            
            if not template_nodes:
                raise ValueError(f"No nodes found in template {template_id}")
            
            instance_ids = []
            
            # 为每个模板节点创建实例
            for i, template_node in enumerate(template_nodes):
                instance_id = f"{iteration_id}_{template_node.node_id}"
                
                instance = await self.instance_repo.create(
                    session,
                    instance_id=instance_id,
                    iteration_id=iteration_id,
                    template_node_id=template_node.node_id,
                    swimlane_node_id=template_node.node_id,
                    status=NodeInstanceStatus.PLANNED
                )
                
                instance_ids.append(instance_id)
            
            await session.commit()
            logger.info(f"Generated {len(instance_ids)} instances from template {template_id}")
            
            return instance_ids
    
    async def get_template_with_structure(self, template_id: str) -> Optional[Dict[str, Any]]:
        """获取模板完整结构"""
        async with db_manager.get_session_factory()() as session:
            template = await self.template_repo.get_with_full_details(session, template_id)
            
            if not template:
                return None
            
            # 构建结构化数据
            structure = {
                "template_id": template.template_id,
                "template_name": template.template_name,
                "version": template.version,
                "description": template.description,
                "is_default": template.is_default,
                "meta": template.meta,
                # 新增：迭代配置字段
                "schedule_type": template.schedule_type,
                "schedule_start_date": template.schedule_start_date,
                "iteration_count": template.iteration_count,
                "custom_interval_days": template.custom_interval_days,
                "roles": [],
                "stages": [],
                "branches": [],  # 添加独立的 branches 数组
                "nodes": [],
                "edges": []
            }
            
            # 角色
            for role in template.roles:
                structure["roles"].append({
                    "role_id": role.role_id,
                    "role_name": role.role_name,
                    "short_name": role.short_name,
                    "order": role.order
                })
            
            # 阶段和分支
            # 显式查询该模板的所有分支（按template_id过滤，避免ORM关系跨模板加载）
            from app.persistence.models.swimlane_model import SwimlaneBranchModel
            from sqlalchemy import select as sa_select
            branch_result = await session.execute(
                sa_select(SwimlaneBranchModel)
                .where(SwimlaneBranchModel.template_id == template_id)
                .order_by(SwimlaneBranchModel.stage_id, SwimlaneBranchModel.order)
            )
            all_branches = branch_result.scalars().all()

            # 按stage_id分组
            branches_by_stage = {}
            for b in all_branches:
                if b.stage_id not in branches_by_stage:
                    branches_by_stage[b.stage_id] = []
                branches_by_stage[b.stage_id].append(b)

            for stage in template.stages:
                stage_data = {
                    "stage_id": stage.stage_id,
                    "stage_name": stage.stage_name,
                    "order": stage.order,
                    "branches": []
                }
                
                for branch in branches_by_stage.get(stage.stage_id, []):
                    branch_data = {
                        "branch_id": branch.branch_id,
                        "stage_id": stage.stage_id,  # 添加 stage_id 关联
                        "branch_name": branch.branch_name,
                        "order": branch.order
                    }
                    stage_data["branches"].append(branch_data)
                    structure["branches"].append(branch_data)  # 同时添加到独立数组
                
                structure["stages"].append(stage_data)
            
            # 节点
            for node in template.nodes:
                structure["nodes"].append({
                    "node_id": node.node_id,
                    "role_id": node.role_id,
                    "stage_id": node.stage_id,
                    "branch_id": node.branch_id,
                    "order": node.order,
                    "node_type": node.node_type,
                    "title": node.title,
                    "description": node.description,
                    "outputs": node.outputs,
                    "output_ids": node.output_ids
                })
            
            # 边
            for edge in template.edges:
                structure["edges"].append({
                    "edge_id": edge.edge_id,
                    "from_node_id": edge.from_node_id,
                    "to_node_id": edge.to_node_id,
                    "edge_type": edge.edge_type,
                    "label": edge.label
                })
            
            return structure
    
    async def _clear_default_templates(self, session) -> None:
        """清除所有默认模板标记"""
        templates = await self.template_repo.get_all_with_pagination(session, skip=0, limit=100)
        for template in templates:
            if template.is_default:
                template.is_default = False
        await session.flush()
    
    async def import_template_from_json(
        self,
        template_data: Dict[str, Any]
    ) -> SwimlaneTemplateModel:
        """从JSON数据导入模板"""
        from app.persistence.repositories.swimlane_repo import (
            SwimlaneRoleRepository,
            SwimlaneStageRepository,
            SwimlaneBranchRepository,
            SwimlaneNodeRepository,
            SwimlaneEdgeRepository
        )
        
        async with db_manager.get_session_factory()() as session:
            template_id = template_data["template_id"]
            
            # 创建模板
            template = await self.create_template(
                template_id=template_id,
                template_name=template_data.get("template_name", template_id),
                version=template_data.get("version", "1.0"),
                meta=template_data.get("meta", {"zh_CN": template_data.get("template_name", ""), "en": ""}),
                description=template_data.get("description"),
                is_default=template_data.get("is_default", False)
            )
            
            # 创建角色
            role_map = {}
            for role_data in template_data.get("roles", []):
                role = await SwimlaneRoleRepository().create(
                    session,
                    role_id=role_data["role_id"],
                    template_id=template_id,
                    role_name=role_data["role_name"],
                    short_name=role_data.get("short_name"),
                    order=role_data.get("order", 0),
                    description=role_data.get("description")
                )
                role_map[role_data["role_id"]] = role.role_id
            
            # 创建阶段
            stage_map = {}
            for stage_data in template_data.get("stages", []):
                stage = await SwimlaneStageRepository().create(
                    session,
                    stage_id=stage_data["stage_id"],
                    template_id=template_id,
                    stage_name=stage_data["stage_name"],
                    order=stage_data.get("order", 0),
                    description=stage_data.get("description")
                )
                stage_map[stage_data["stage_id"]] = stage.stage_id
            
            # 创建分支
            branch_map = {}
            stage_default_branch = {}  # stage_id -> default branch_id
            for stage_data in template_data.get("stages", []):
                stage_id = stage_data["stage_id"]
                stage_branches = stage_data.get("branches", [])
                if not stage_branches:
                    # Auto-create a default branch for stages without branches
                    default_branch_id = f"{stage_id}_default"
                    branch = await SwimlaneBranchRepository().create(
                        session,
                        branch_id=default_branch_id,
                        template_id=template_id,
                        stage_id=stage_map[stage_id],
                        branch_name={"zh-CN": "默认", "en-US": "Default"},
                        order=0,
                        description=None
                    )
                    branch_map[default_branch_id] = branch.branch_id
                    stage_default_branch[stage_id] = default_branch_id
                else:
                    for branch_data in stage_branches:
                        branch = await SwimlaneBranchRepository().create(
                            session,
                            branch_id=branch_data["branch_id"],
                            template_id=template_id,
                            stage_id=stage_map[stage_id],
                            branch_name=branch_data["branch_name"],
                            order=branch_data.get("order", 0),
                            description=branch_data.get("description")
                        )
                        branch_map[branch_data["branch_id"]] = branch.branch_id

            # 创建节点
            for node_data in template_data.get("nodes", []):
                # Resolve branch_id: use branch_map if available, else default branch for the stage
                raw_branch_id = node_data.get("branch_id", "")
                node_stage_id = stage_map.get(node_data["stage_id"], node_data["stage_id"])
                if raw_branch_id and raw_branch_id in branch_map:
                    resolved_branch_id = branch_map[raw_branch_id]
                else:
                    # Use the stage's default branch
                    resolved_branch_id = stage_default_branch.get(
                        node_data["stage_id"],
                        f"{node_stage_id}_default"
                    )
                    # Ensure the default branch exists in branch_map
                    if resolved_branch_id not in branch_map:
                        branch = await SwimlaneBranchRepository().create(
                            session,
                            branch_id=resolved_branch_id,
                            template_id=template_id,
                            stage_id=node_stage_id,
                            branch_name={"zh-CN": "默认", "en-US": "Default"},
                            order=0,
                            description=None
                        )
                        branch_map[resolved_branch_id] = branch.branch_id

                await SwimlaneNodeRepository().create(
                    session,
                    node_id=node_data["node_id"],
                    template_id=template_id,
                    role_id=role_map.get(node_data["role_id"], node_data["role_id"]),
                    stage_id=node_stage_id,
                    branch_id=resolved_branch_id,
                    order=node_data.get("order", 0),
                    node_type=node_data.get("node_type", "task"),
                    title=node_data.get("title", {}),
                    description=node_data.get("description"),
                    outputs=node_data.get("outputs", []),
                    output_ids=node_data.get("output_ids", []),
                    links=node_data.get("links", [])
                )
            
            # 创建边
            for edge_data in template_data.get("edges", []):
                await SwimlaneEdgeRepository().create(
                    session,
                    edge_id=edge_data["edge_id"],
                    template_id=template_id,
                    from_node_id=edge_data["from_node_id"],
                    to_node_id=edge_data["to_node_id"],
                    edge_type=edge_data.get("edge_type", "sequence"),
                    label=edge_data.get("label"),
                    source_side=edge_data.get("source_side"),
                    target_side=edge_data.get("target_side")
                )
            
            await session.commit()
            logger.info(f"Template imported from JSON: {template_id}")
            
            return template
    
    async def create_template_with_schedule(
        self,
        template_data: Dict[str, Any]
    ) -> SwimlaneTemplateModel:
        """
        创建泳道图模板（包含迭代周期配置）
        
        Args:
            template_data: 包含迭代配置的字典
                - template_id: 模板ID
                - template_name: 模板名称
                - version: 版本
                - schedule_type: 迭代周期类型 (weekly/monthly/yearly/custom)
                - schedule_start_date: 迭代开始日期
                - iteration_count: 迭代周期数
                - custom_interval_days: 自定义间隔天数
                - meta: 元信息
                - description: 描述
                - is_default: 是否默认
        """
        async with db_manager.get_session_factory()() as session:
            # 检查是否已存在
            existing = await self.template_repo.get_by_template_id(session, template_data["template_id"])
            if existing:
                raise ValueError(f"Template {template_data['template_id']} already exists")
            
            # 如果设为默认，先取消其他默认
            if template_data.get("is_default"):
                await self._clear_default_templates(session)
            
            # 创建模板（包含迭代配置字段）
            template = await self.template_repo.create(
                session,
                template_id=template_data["template_id"],
                template_name=template_data.get("template_name", template_data["template_id"]),
                version=template_data.get("version", "1.0"),
                description=template_data.get("description"),
                is_default=template_data.get("is_default", False),
                meta=template_data.get("meta", {}),
                # 新增迭代配置字段
                schedule_type=template_data.get("schedule_type", "monthly"),
                schedule_start_date=template_data.get("schedule_start_date"),
                iteration_count=template_data.get("iteration_count", 12),
                custom_interval_days=template_data.get("custom_interval_days")
            )
            
            await session.commit()
            logger.info(f"Swimlane template created with schedule: {template_data['template_id']}")
            
            return template
    
    async def update_template_schedule(
        self,
        template_id: str,
        schedule_data: Dict[str, Any]
    ) -> SwimlaneTemplateModel:
        """
        更新泳道图模板的迭代周期配置
        
        Args:
            template_id: 模板ID
            schedule_data: 迭代配置数据
                - schedule_type: 迭代周期类型
                - schedule_start_date: 迭代开始日期
                - iteration_count: 迭代周期数
                - custom_interval_days: 自定义间隔天数
        """
        async with db_manager.get_session_factory()() as session:
            template = await self.template_repo.get_by_template_id(session, template_id)
            if not template:
                raise ValueError(f"Template {template_id} not found")
            
            # 更新迭代配置字段
            if "schedule_type" in schedule_data:
                template.schedule_type = schedule_data["schedule_type"]
            if "schedule_start_date" in schedule_data:
                template.schedule_start_date = schedule_data["schedule_start_date"]
            if "iteration_count" in schedule_data:
                template.iteration_count = schedule_data["iteration_count"]
            if "custom_interval_days" in schedule_data:
                template.custom_interval_days = schedule_data["custom_interval_days"]
            
            await session.commit()
            logger.info(f"Template schedule updated: {template_id}")
            
            return template
    
    async def get_template_with_schedule(self, template_id: str) -> Optional[Dict[str, Any]]:
        """
        获取泳道图模板（包含迭代配置）
        
        Args:
            template_id: 模板ID
            
        Returns:
            包含迭代配置的字典
        """
        async with db_manager.get_session_factory()() as session:
            template = await self.template_repo.get_by_template_id(session, template_id)
            if not template:
                return None
            
            return {
                "template_id": template.template_id,
                "template_name": template.template_name,
                "version": template.version,
                "description": template.description,
                "is_default": template.is_default,
                "meta": template.meta,
                # 迭代配置字段
                "schedule_type": template.schedule_type,
                "schedule_start_date": template.schedule_start_date,
                "iteration_count": template.iteration_count,
                "custom_interval_days": template.custom_interval_days
            }
    
    async def get_active_template_for_project(self, project_id: str) -> Optional[SwimlaneTemplateModel]:
        """
        获取项目当前激活的泳道图模板
        
        Args:
            project_id: 项目ID
            
        Returns:
            激活的泳道图模板
        """
        from app.persistence.models.swimlane_model import ProjectSwimlaneModel
        
        async with db_manager.get_session_factory()() as session:
            result = await session.execute(
                select(SwimlaneTemplateModel)
                .join(ProjectSwimlaneModel, SwimlaneTemplateModel.template_id == ProjectSwimlaneModel.template_id)
                .where(
                    ProjectSwimlaneModel.project_id == project_id,
                    ProjectSwimlaneModel.is_active == True
                )
            )
            return result.scalar_one_or_none()


# 全局服务实例
swimlane_service = SwimlaneService()
