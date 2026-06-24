"""
项目配置服务层
处理项目级别配置：泳道图、迭代方式、节点任务
"""
from typing import Optional, List
from datetime import datetime
from loguru import logger

from app.persistence.db_connect import db_manager
from app.persistence.models import (
    ProjectModel,
    SwimlaneTemplateModel,
    IterationScheduleConfigModel, ScheduleType,
    NodeTaskConfigModel, TaskImportance, CompletionSystem,
    SwimlaneNodeModel
)


class ProjectConfigService:
    """
    项目配置服务类
    
    提供项目级别配置管理：
    - 泳道图配置
    - 迭代方式配置
    - 节点任务配置
    """
    
    # ==================== 泳道图配置 ====================
    
    @staticmethod
    async def create_project_swimlane(
        project_id: str,
        template_id: str,
        template_name: str,
        version: str = "1.0.0",
        description: str = "",
        meta: dict = None
    ) -> str:
        """
        为项目创建泳道图模板
        
        Args:
            project_id: 项目ID
            template_id: 模板ID
            template_name: 模板名称
            version: 版本号
            description: 描述
            meta: 元信息
            
        Returns:
            str: 创建的模板ID
        """
        async with db_manager.get_session_factory()() as session:
            # 检查模板ID是否已存在
            from sqlalchemy import select
            result = await session.execute(
                select(SwimlaneTemplateModel).where(
                    SwimlaneTemplateModel.template_id == template_id
                )
            )
            if result.scalar_one_or_none():
                raise ValueError(f"Template ID already exists: {template_id}")
            
            # 创建泳道图模板
            template = SwimlaneTemplateModel(
                template_id=template_id,
                template_name=template_name,
                version=version,
                description=description,
                project_id=project_id,  # 关联到项目
                is_default=False,
                meta=meta or {}
            )
            session.add(template)
            await session.commit()
            
            logger.info(f"Created swimlane template {template_id} for project {project_id}")
            return template_id
    
    @staticmethod
    async def get_project_swimlanes(project_id: str) -> List[dict]:
        """
        获取项目的所有泳道图模板
        
        Args:
            project_id: 项目ID
            
        Returns:
            List[dict]: 泳道图模板列表
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(SwimlaneTemplateModel)
                .where(
                    SwimlaneTemplateModel.project_id == project_id,
                    SwimlaneTemplateModel.is_deleted == False
                )
                .order_by(SwimlaneTemplateModel.created_at.desc())
            )
            templates = result.scalars().all()
            
            return [
                {
                    "template_id": t.template_id,
                    "template_name": t.template_name,
                    "version": t.version,
                    "description": t.description,
                    "is_default": t.is_default,
                    "meta": t.meta,
                    "created_at": t.created_at.isoformat() if t.created_at else None
                }
                for t in templates
            ]
    
    @staticmethod
    async def clone_global_swimlane_to_project(
        global_template_id: str,
        project_id: str,
        new_template_id: str
    ) -> str:
        """
        克隆全局泳道图模板到项目
        
        Args:
            global_template_id: 全局模板ID
            project_id: 项目ID
            new_template_id: 新模板ID
            
        Returns:
            str: 新模板ID
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            
            # 获取全局模板
            result = await session.execute(
                select(SwimlaneTemplateModel).where(
                    SwimlaneTemplateModel.template_id == global_template_id,
                    SwimlaneTemplateModel.project_id == None  # 全局模板
                )
            )
            global_template = result.scalar_one_or_none()
            
            if not global_template:
                raise ValueError(f"Global template not found: {global_template_id}")
            
            # 克隆模板（TODO: 需要同时克隆角色、阶段、分支、节点、边、产出物）
            # 这里简化处理，只创建模板基本信息
            new_template = SwimlaneTemplateModel(
                template_id=new_template_id,
                template_name=global_template.template_name,
                version=global_template.version,
                description=global_template.description,
                project_id=project_id,
                is_default=False,
                meta=global_template.meta
            )
            session.add(new_template)
            await session.commit()
            
            logger.info(f"Cloned template {global_template_id} to {new_template_id} for project {project_id}")
            return new_template_id
    
    # ==================== 迭代方式配置 ====================
    
    @staticmethod
    async def set_iteration_schedule(
        project_id: str,
        config_id: str,
        schedule_type: ScheduleType,
        start_date: datetime,
        iteration_count: int = 12,
        custom_interval_days: Optional[int] = None
    ) -> str:
        """
        设置项目的迭代周期配置
        
        Args:
            project_id: 项目ID
            config_id: 配置ID
            schedule_type: 迭代类型（weekly/monthly/yearly/custom）
            start_date: 开始日期
            iteration_count: 迭代周期数
            custom_interval_days: 自定义间隔天数
            
        Returns:
            str: 配置ID
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            
            # 检查是否已有配置
            result = await session.execute(
                select(IterationScheduleConfigModel).where(
                    IterationScheduleConfigModel.project_id == project_id
                )
            )
            existing = result.scalar_one_or_none()
            
            if existing:
                # 更新现有配置
                existing.schedule_type = schedule_type
                existing.start_date = start_date
                existing.iteration_count = iteration_count
                existing.custom_interval_days = custom_interval_days
                existing.is_active = True
                logger.info(f"Updated iteration schedule for project {project_id}")
            else:
                # 创建新配置
                config = IterationScheduleConfigModel(
                    config_id=config_id,
                    project_id=project_id,
                    schedule_type=schedule_type,
                    start_date=start_date,
                    iteration_count=iteration_count,
                    custom_interval_days=custom_interval_days,
                    is_active=True
                )
                session.add(config)
                logger.info(f"Created iteration schedule for project {project_id}")
            
            await session.commit()
            return config_id
    
    @staticmethod
    async def get_iteration_schedule(project_id: str) -> Optional[dict]:
        """
        获取项目的迭代周期配置
        
        Args:
            project_id: 项目ID
            
        Returns:
            Optional[dict]: 配置信息
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(IterationScheduleConfigModel).where(
                    IterationScheduleConfigModel.project_id == project_id,
                    IterationScheduleConfigModel.is_active == True
                )
            )
            config = result.scalar_one_or_none()
            
            if not config:
                return None
            
            return {
                "config_id": config.config_id,
                "project_id": config.project_id,
                "schedule_type": config.schedule_type.value,
                "start_date": config.start_date.isoformat() if config.start_date else None,
                "iteration_count": config.iteration_count,
                "custom_interval_days": config.custom_interval_days,
                "is_active": config.is_active
            }
    
    # ==================== 节点任务配置 ====================
    
    @staticmethod
    async def add_node_task_config(
        config_id: str,
        project_id: str,
        template_id: str,
        node_id: str,
        task_name: str,
        task_owner_role: Optional[str] = None,
        importance: TaskImportance = TaskImportance.MEDIUM,
        is_required: bool = True,
        completion_system: Optional[CompletionSystem] = None,
        check_location: Optional[str] = None,
        check_content: Optional[str] = None,
        completion_status_requirement: Optional[str] = None,
        task_order: int = 0
    ) -> str:
        """
        添加节点任务配置
        
        Args:
            config_id: 配置ID
            project_id: 项目ID
            template_id: 泳道图模板ID
            node_id: 节点ID
            task_name: 任务名称
            task_owner_role: 任务所有人角色
            importance: 重要性
            is_required: 是否必须
            completion_system: 完成系统
            check_location: 检查地点
            check_content: 检查内容
            completion_status_requirement: 完成状态要求
            task_order: 任务顺序
            
        Returns:
            str: 配置ID
        """
        async with db_manager.get_session_factory()() as session:
            config = NodeTaskConfigModel(
                config_id=config_id,
                project_id=project_id,
                template_id=template_id,
                node_id=node_id,
                task_name=task_name,
                task_owner_role=task_owner_role,
                importance=importance,
                is_required=is_required,
                completion_system=completion_system,
                check_location=check_location,
                check_content=check_content,
                completion_status_requirement=completion_status_requirement,
                task_order=task_order,
                is_active=True
            )
            session.add(config)
            await session.commit()
            
            logger.info(f"Added task config {config_id} for node {node_id}")
            return config_id
    
    @staticmethod
    async def get_node_task_configs(
        project_id: str,
        template_id: str,
        node_id: Optional[str] = None
    ) -> List[dict]:
        """
        获取节点任务配置列表
        
        Args:
            project_id: 项目ID
            template_id: 泳道图模板ID
            node_id: 节点ID（可选，为None时返回所有节点）
            
        Returns:
            List[dict]: 任务配置列表
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            
            query = select(NodeTaskConfigModel).where(
                NodeTaskConfigModel.project_id == project_id,
                NodeTaskConfigModel.template_id == template_id,
                NodeTaskConfigModel.is_active == True
            )
            
            if node_id:
                query = query.where(NodeTaskConfigModel.node_id == node_id)
            
            query = query.order_by(NodeTaskConfigModel.node_id, NodeTaskConfigModel.task_order)
            
            result = await session.execute(query)
            configs = result.scalars().all()
            
            return [
                {
                    "config_id": c.config_id,
                    "node_id": c.node_id,
                    "task_name": c.task_name,
                    "task_owner_role": c.task_owner_role,
                    "importance": c.importance.value,
                    "is_required": c.is_required,
                    "completion_system": c.completion_system.value if c.completion_system else None,
                    "check_location": c.check_location,
                    "check_content": c.check_content,
                    "completion_status_requirement": c.completion_status_requirement,
                    "task_order": c.task_order
                }
                for c in configs
            ]
    
    @staticmethod
    async def update_node_task_config(config_id: str, **kwargs) -> bool:
        """
        更新节点任务配置
        
        Args:
            config_id: 配置ID
            **kwargs: 要更新的字段
            
        Returns:
            bool: 是否更新成功
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(NodeTaskConfigModel).where(
                    NodeTaskConfigModel.config_id == config_id,
                    NodeTaskConfigModel.is_active == True
                )
            )
            config = result.scalar_one_or_none()
            
            if not config:
                return False
            
            # 更新字段
            for key, value in kwargs.items():
                if hasattr(config, key):
                    setattr(config, key, value)
            
            await session.commit()
            logger.info(f"Updated task config {config_id}")
            return True
    
    @staticmethod
    async def delete_node_task_config(config_id: str) -> bool:
        """
        删除节点任务配置（软删除）
        
        Args:
            config_id: 配置ID
            
        Returns:
            bool: 是否删除成功
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select
            result = await session.execute(
                select(NodeTaskConfigModel).where(
                    NodeTaskConfigModel.config_id == config_id
                )
            )
            config = result.scalar_one_or_none()
            
            if not config:
                return False
            
            config.is_active = False
            await session.commit()
            
            logger.info(f"Deleted task config {config_id}")
            return True
    
    @staticmethod
    async def get_nodes_without_tasks(project_id: str, template_id: str) -> List[dict]:
        """
        获取尚未配置任务的节点列表
        
        Args:
            project_id: 项目ID
            template_id: 泳道图模板ID
            
        Returns:
            List[dict]: 节点列表
        """
        async with db_manager.get_session_factory()() as session:
            from sqlalchemy import select, exists
            
            # 查询已配置任务的节点ID
            result = await session.execute(
                select(NodeTaskConfigModel.node_id)
                .where(
                    NodeTaskConfigModel.project_id == project_id,
                    NodeTaskConfigModel.template_id == template_id,
                    NodeTaskConfigModel.is_active == True
                )
                .distinct()
            )
            configured_nodes = {row[0] for row in result.all()}
            
            # 查询所有节点
            result = await session.execute(
                select(SwimlaneNodeModel).where(
                    SwimlaneNodeModel.template_id == template_id
                )
            )
            all_nodes = result.scalars().all()
            
            # 返回未配置的节点
            return [
                {
                    "node_id": node.node_id,
                    "title": node.title,
                    "node_type": node.node_type
                }
                for node in all_nodes
                if node.node_id not in configured_nodes
            ]


# 服务实例
project_config_service = ProjectConfigService()
