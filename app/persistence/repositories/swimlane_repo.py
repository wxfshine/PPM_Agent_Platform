"""
泳道图模板仓储
"""
from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from loguru import logger

from app.persistence.repositories.base_repository import BaseRepository
from app.persistence.models.swimlane_model import (
    SwimlaneTemplateModel,
    SwimlaneRoleModel,
    SwimlaneStageModel,
    SwimlaneBranchModel,
    SwimlaneNodeModel,
    SwimlaneEdgeModel,
    SwimlaneArtifactModel
)


class SwimlaneRoleRepository(BaseRepository[SwimlaneRoleModel]):
    """
    泳道图角色仓储类
    """
    
    def __init__(self):
        super().__init__(SwimlaneRoleModel)
    
    async def get_by_template_id(
        self,
        session: AsyncSession,
        template_id: str
    ) -> List[SwimlaneRoleModel]:
        """根据模板ID获取所有角色"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.template_id == template_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.order.asc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get roles by template_id {template_id}: {str(e)}")
            raise


class SwimlaneStageRepository(BaseRepository[SwimlaneStageModel]):
    """
    泳道图阶段仓储类
    """
    
    def __init__(self):
        super().__init__(SwimlaneStageModel)
    
    async def get_by_template_id(
        self,
        session: AsyncSession,
        template_id: str
    ) -> List[SwimlaneStageModel]:
        """根据模板ID获取所有阶段"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.template_id == template_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.order.asc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get stages by template_id {template_id}: {str(e)}")
            raise


class SwimlaneBranchRepository(BaseRepository[SwimlaneBranchModel]):
    """
    泳道图分支仓储类
    """
    
    def __init__(self):
        super().__init__(SwimlaneBranchModel)
    
    async def get_by_stage_id(
        self,
        session: AsyncSession,
        stage_id: str
    ) -> List[SwimlaneBranchModel]:
        """根据阶段ID获取所有分支"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.stage_id == stage_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.order.asc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get branches by stage_id {stage_id}: {str(e)}")
            raise


class SwimlaneEdgeRepository(BaseRepository[SwimlaneEdgeModel]):
    """
    泳道图边仓储类
    """
    
    def __init__(self):
        super().__init__(SwimlaneEdgeModel)
    
    async def get_by_template_id(
        self,
        session: AsyncSession,
        template_id: str
    ) -> List[SwimlaneEdgeModel]:
        """根据模板ID获取所有边"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.template_id == template_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get edges by template_id {template_id}: {str(e)}")
            raise


class SwimlaneTemplateRepository(BaseRepository[SwimlaneTemplateModel]):
    """
    泳道图模板仓储类
    """
    
    def __init__(self):
        super().__init__(SwimlaneTemplateModel)
    
    async def get_by_template_id(
        self,
        session: AsyncSession,
        template_id: str
    ) -> Optional[SwimlaneTemplateModel]:
        """根据模板ID获取模板"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.template_id == template_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get template by template_id {template_id}: {str(e)}")
            raise
    
    async def get_default_template(
        self,
        session: AsyncSession
    ) -> Optional[SwimlaneTemplateModel]:
        """获取默认模板"""
        try:
            result = await session.execute(
                select(self.model).where(
                    self.model.is_default == True,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get default template: {str(e)}")
            raise
    
    async def get_with_full_details(
        self,
        session: AsyncSession,
        template_id: str
    ) -> Optional[SwimlaneTemplateModel]:
        """获取模板完整详情（包含所有关联数据）"""
        try:
            result = await session.execute(
                select(self.model)
                .options(
                    selectinload(self.model.roles),
                    selectinload(self.model.stages).selectinload(SwimlaneStageModel.branches),
                    selectinload(self.model.nodes),
                    selectinload(self.model.edges),
                    selectinload(self.model.artifacts)
                )
                .where(
                    self.model.template_id == template_id,
                    self.model.is_deleted == False
                )
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"Failed to get template with full details {template_id}: {str(e)}")
            raise
    
    async def get_by_project_id(
        self,
        session: AsyncSession,
        project_id: str
    ) -> List[SwimlaneTemplateModel]:
        """根据项目ID获取模板列表（包含项目专属模板和全局模板）"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    (self.model.project_id == project_id) | (self.model.project_id.is_(None)),
                    self.model.is_deleted == False
                )
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get templates by project_id {project_id}: {str(e)}")
            raise

    async def get_all_with_pagination(
        self,
        session: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> List[SwimlaneTemplateModel]:
        """分页获取所有模板"""
        try:
            result = await session.execute(
                select(self.model)
                .where(self.model.is_deleted == False)
                .offset(skip)
                .limit(limit)
                .order_by(self.model.created_at.desc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get all templates: {str(e)}")
            raise


class SwimlaneNodeRepository(BaseRepository[SwimlaneNodeModel]):
    """
    泳道图节点仓储类
    """
    
    def __init__(self):
        super().__init__(SwimlaneNodeModel)
    
    async def get_by_template_id(
        self,
        session: AsyncSession,
        template_id: str
    ) -> List[SwimlaneNodeModel]:
        """根据模板ID获取所有节点"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.template_id == template_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.order.asc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get nodes by template_id {template_id}: {str(e)}")
            raise
    
    async def get_by_role_and_stage(
        self,
        session: AsyncSession,
        role_id: str,
        stage_id: str
    ) -> List[SwimlaneNodeModel]:
        """根据角色和阶段获取节点"""
        try:
            result = await session.execute(
                select(self.model)
                .where(
                    self.model.role_id == role_id,
                    self.model.stage_id == stage_id,
                    self.model.is_deleted == False
                )
                .order_by(self.model.order.asc())
            )
            return result.scalars().all()
        except Exception as e:
            logger.error(f"Failed to get nodes by role and stage: {str(e)}")
            raise
