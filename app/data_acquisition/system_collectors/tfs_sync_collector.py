"""
TFS同步采集器
与TFS/Azure DevOps同步工作项数据
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from loguru import logger

from app.common.base_collector import BaseDataCollector, CollectorConfig, CollectorResult
from app.common.http_client import HttpClient
from app.config import settings


class TFSSyncCollector(BaseDataCollector):
    """
    TFS同步采集器
    从TFS拉取工作项数据、同步状态变更、更新节点信息
    """
    
    def __init__(self, config: CollectorConfig = None):
        if config is None:
            config = CollectorConfig(
                collector_name="tfs_sync_collector",
                enabled=True,
                collect_interval=settings.tfs.sync_interval if hasattr(settings, 'tfs') else 600,
                max_retries=3,
                timeout=60
            )
        super().__init__(config)
        self.tfs_config = getattr(settings, 'tfs', None)
    
    async def collect(self) -> CollectorResult:
        """
        执行TFS同步采集
        
        Returns:
            CollectorResult: 采集结果
        """
        try:
            if not self.tfs_config:
                return CollectorResult(
                    success=False,
                    data=[],
                    error_message="TFS configuration not found"
                )
            
            # 拉取TFS数据
            tfs_data = await self._pull_from_tfs()
            
            # 同步到本地数据库
            sync_results = await self._sync_to_local(tfs_data)
            
            # 记录同步日志
            await self._log_sync_results(sync_results)
            
            return CollectorResult(
                success=True,
                data=sync_results
            )
            
        except Exception as e:
            logger.error(f"TFS sync collection failed: {str(e)}")
            return CollectorResult(
                success=False,
                data=[],
                error_message=str(e)
            )
    
    async def _pull_from_tfs(self) -> List[Dict[str, Any]]:
        """从TFS拉取数据"""
        try:
            async with HttpClient() as client:
                # 构建TFS查询URL
                tfs_url = f"{self.tfs_config.server_url}/_apis/wit/workitems"
                params = {
                    "api-version": "6.0",
                    "$top": 100
                }
                
                response = await client.get(
                    url=tfs_url,
                    params=params,
                    headers={
                        "Authorization": f"Bearer {self.tfs_config.access_token}"
                    }
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return data.get("value", [])
                else:
                    logger.warning(f"TFS pull returned status {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.error(f"Failed to pull from TFS: {str(e)}")
            return []
    
    async def _sync_to_local(self, tfs_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """同步到本地数据库"""
        sync_results = []
        
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.process_node_repo import ProcessNodeRepository
            
            async with db_manager.get_session_factory()() as session:
                repo = ProcessNodeRepository()
                
                for item in tfs_data:
                    try:
                        tfs_id = str(item.get("id"))
                        
                        # 查找对应的本地节点
                        node = await repo.get_one_by_filters(
                            session,
                            tfs_work_item_id=tfs_id
                        )
                        
                        if node:
                            # 更新节点信息
                            await self._update_node_from_tfs(session, node, item)
                            sync_results.append({
                                "tfs_id": tfs_id,
                                "node_id": node.node_id,
                                "status": "updated"
                            })
                        else:
                            sync_results.append({
                                "tfs_id": tfs_id,
                                "node_id": None,
                                "status": "not_found"
                            })
                            
                    except Exception as e:
                        logger.error(f"Failed to sync TFS item: {str(e)}")
                        sync_results.append({
                            "tfs_id": item.get("id"),
                            "error": str(e),
                            "status": "error"
                        })
                
                await session.commit()
                
        except Exception as e:
            logger.error(f"Failed to sync to local: {str(e)}")
        
        return sync_results
    
    async def _update_node_from_tfs(self, session, node, tfs_item: Dict[str, Any]) -> None:
        """从TFS数据更新节点"""
        try:
            from app.persistence.models.core_model import NodeStatus
            
            # 获取TFS状态
            tfs_state = tfs_item.get("fields", {}).get("System.State", "")
            
            # 映射TFS状态到本地状态
            status_mapping = {
                "New": NodeStatus.NOT_STARTED,
                "Active": NodeStatus.IN_PROGRESS,
                "Closed": NodeStatus.COMPLETED,
            }
            
            new_status = status_mapping.get(tfs_state, node.status)
            
            if new_status != node.status:
                await session.flush()
                
                # 记录同步历史
                from app.persistence.models.core_model import TFSSyncLogModel, SyncType, SyncStatus
                
                sync_log = TFSSyncLogModel(
                    node_id=node.node_id,
                    sync_type=SyncType.PULL,
                    tfs_work_item_id=str(tfs_item.get("id")),
                    sync_status=SyncStatus.SUCCESS,
                    sync_result=f"Status changed from {node.status} to {new_status}"
                )
                session.add(sync_log)
                
        except Exception as e:
            logger.error(f"Failed to update node from TFS: {str(e)}")
    
    async def _log_sync_results(self, results: List[Dict[str, Any]]) -> None:
        """记录同步结果"""
        from app.persistence.db_connect import db_manager
        from app.persistence.models.core_model import TFSSyncLogModel, SyncType, SyncStatus
        
        try:
            async with db_manager.get_session_factory()() as session:
                success_count = sum(1 for r in results if r.get("status") == "updated")
                error_count = sum(1 for r in results if r.get("status") == "error")
                
                # 记录汇总日志
                log = TFSSyncLogModel(
                    node_id="BATCH_SYNC",
                    sync_type=SyncType.PULL,
                    sync_status=SyncStatus.SUCCESS if error_count == 0 else SyncStatus.PARTIAL,
                    sync_result=f"Synced {success_count} items, {error_count} errors"
                )
                session.add(log)
                await session.commit()
                
        except Exception as e:
            logger.error(f"Failed to log sync results: {str(e)}")
    
    async def get_config(self) -> CollectorConfig:
        """获取采集器配置"""
        return self.config
    
    async def push_to_tfs(self, node_id: str) -> bool:
        """推送节点到TFS"""
        try:
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.process_node_repo import ProcessNodeRepository
            
            async with db_manager.get_session_factory()() as session:
                repo = ProcessNodeRepository()
                node = await repo.get_by_node_id(session, node_id)
                
                if not node:
                    return False
                
                # TODO: 实现推送到TFS
                logger.info(f"Pushing node {node_id} to TFS")
                return True
                
        except Exception as e:
            logger.error(f"Failed to push to TFS: {str(e)}")
            return False


# 全局采集器实例
tfs_sync_collector = TFSSyncCollector()
