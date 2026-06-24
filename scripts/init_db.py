"""
数据库初始化脚本
自动创建所有数据表（含二期AI预留表）
"""
import asyncio
from loguru import logger
from sqlalchemy import text
import sys
import os

# 添加项目根目录到Python路径
# 脚本位于 scripts/init_db.py，两个dirname到达项目根目录
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

# 加载 .env 文件
from dotenv import load_dotenv
load_dotenv(os.path.join(project_root, '.env'))

from app.config import settings
from app.persistence.db_connect import db_manager
from app.persistence.models import Base
from app.persistence.models import (
    ProjectModel,
    MonthlyIterationModel,
    ProcessNodeModel,
    NodeStatusHistoryModel,
    TaskProgressModel,
    RiskRecordModel,
    ApprovalRecordModel,
    TFSSyncLogModel,
    FileRecordModel,
    AgentSessionModel,
    AgentMessageModel,
    DynamicTaskModel,
    DynamicFuncModel,
    # 泳道图相关模型
    SwimlaneTemplateModel,
    SwimlaneRoleModel,
    SwimlaneStageModel,
    SwimlaneBranchModel,
    SwimlaneNodeModel,
    SwimlaneEdgeModel,
    SwimlaneArtifactModel,
    ProjectSwimlaneModel,
    NodeTaskConfigModel,
    SwimlaneNodeInstanceModel,
    TaskInstanceModel,
    IterationScheduleConfigModel
)


async def create_database():
    """
    创建数据库（如果不存在）
    """
    try:
        # 使用pymysql创建连接
        import pymysql
        
        # 构建不带数据库名的连接URL
        connection_url = settings.database.database_url.replace(
            f"/{settings.database.db_name}", ""
        )
        
        logger.info(f"Connecting to MySQL server: {connection_url.split('@')[-1]}")
        
        # 连接MySQL服务器
        conn = pymysql.connect(
            host=settings.database.db_host,
            port=settings.database.db_port,
            user=settings.database.db_user,
            password=settings.database.db_password,
            charset='utf8mb4'
        )
        
        # 创建数据库
        with conn.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {settings.database.db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            logger.info(f"Database '{settings.database.db_name}' created or already exists")
        
        conn.close()
        
    except Exception as e:
        logger.error(f"Failed to create database: {str(e)}")
        raise


async def init_tables():
    """
    初始化所有数据表
    """
    try:
        logger.info("Starting database table initialization...")
        
        # 导入所有模型以确保它们被注册
        from app.persistence.models import (
            ProjectModel,
            MonthlyIterationModel,
            ProcessNodeModel,
            NodeStatusHistoryModel,
            TaskProgressModel,
            RiskRecordModel,
            ApprovalRecordModel,
            TFSSyncLogModel,
            FileRecordModel,
            AgentSessionModel,
            AgentMessageModel,
            DynamicTaskModel,
            DynamicFuncModel,
            # 泳道图相关模型
            SwimlaneTemplateModel,
            SwimlaneRoleModel,
            SwimlaneStageModel,
            SwimlaneBranchModel,
            SwimlaneNodeModel,
            SwimlaneEdgeModel,
            SwimlaneArtifactModel,
            ProjectSwimlaneModel,
            NodeTaskConfigModel,
            SwimlaneNodeInstanceModel,
            TaskInstanceModel,
            IterationScheduleConfigModel
        )
        
        # 创建所有表
        async with db_manager.get_engine().begin() as conn:
            await conn.run_sync(lambda connection: Base.metadata.create_all(connection))
        
        logger.info("Database tables created successfully")
        
        # 输出创建的表信息
        await list_tables()
        
    except Exception as e:
        logger.error(f"Failed to initialize tables: {str(e)}")
        raise


async def list_tables():
    """
    列出所有表
    """
    try:
        async with db_manager.get_engine().begin() as conn:
            result = await conn.execute(text("SHOW TABLES"))
            tables = result.fetchall()
            
            logger.info(f"Total tables in database: {len(tables)}")
            for table in tables:
                logger.info(f"  - {table[0]}")
                
    except Exception as e:
        logger.error(f"Failed to list tables: {str(e)}")


async def drop_tables():
    """
    删除所有表（危险操作，仅用于开发环境）
    """
    try:
        logger.warning("Dropping all tables...")
        
        # 确认操作
        confirm = input("Are you sure you want to drop all tables? This is a dangerous operation! (yes/no): ")
        if confirm.lower() != "yes":
            logger.info("Operation cancelled")
            return
        
        # 删除所有表
        async with db_manager.get_engine().begin() as conn:
            await conn.run_sync(lambda connection: Base.metadata.drop_all(connection))
        
        logger.warning("All tables dropped successfully")
        
    except Exception as e:
        logger.error(f"Failed to drop tables: {str(e)}")
        raise


async def reset_database():
    """
    重置数据库（删除所有表并重新创建）
    """
    try:
        logger.warning("Resetting database...")
        
        # 确认操作
        confirm = input("Are you sure you want to reset the database? All data will be lost! (yes/no): ")
        if confirm.lower() != "yes":
            logger.info("Operation cancelled")
            return
        
        # 删除所有表
        await drop_tables()
        
        # 重新创建所有表
        await init_tables()
        
        logger.info("Database reset successfully")
        
    except Exception as e:
        logger.error(f"Failed to reset database: {str(e)}")
        raise


async def seed_test_data():
    """
    插入测试数据
    """
    try:
        logger.info("Seeding test data...")
        
        from app.persistence.models import ProjectModel, MonthlyIterationModel, ProcessNodeModel
        from datetime import datetime, timedelta
        
        async with db_manager.get_session() as session:
            # 创建测试项目
            project = ProjectModel(
                project_id="TEST_PROJECT_001",
                project_name="测试项目",
                project_desc="这是一个测试项目",
                owner="test_user",
                status="in_progress",
                start_date=datetime.now(),
                end_date=datetime.now() + timedelta(days=90),
                tfs_project="TestProject"
            )
            
            session.add(project)
            await session.flush()
            
            # 创建测试迭代
            iteration = MonthlyIterationModel(
                iteration_id="TEST_ITERATION_001",
                project_id="TEST_PROJECT_001",
                iteration_name="一月迭代",
                iteration_desc="一月的迭代开发",
                owner="test_user",
                status="in_progress",
                start_date=datetime.now(),
                end_date=datetime.now() + timedelta(days=30),
                sprint_number=1
            )
            
            session.add(iteration)
            await session.flush()
            
            # 创建测试节点
            node1 = ProcessNodeModel(
                node_id="TEST_NODE_001",
                iteration_id="TEST_ITERATION_001",
                node_name="需求分析",
                node_type="requirement",
                sequence=1,
                status="completed",
                plan_start_time=datetime.now(),
                plan_end_time=datetime.now() + timedelta(days=5),
                owner="test_user",
                description="需求分析阶段"
            )
            
            node2 = ProcessNodeModel(
                node_id="TEST_NODE_002",
                iteration_id="TEST_ITERATION_001",
                node_name="开发实现",
                node_type="development",
                sequence=2,
                status="in_progress",
                plan_start_time=datetime.now() + timedelta(days=5),
                plan_end_time=datetime.now() + timedelta(days=20),
                owner="test_user",
                description="开发实现阶段"
            )
            
            session.add(node1)
            session.add(node2)
            
            await session.commit()
        
        logger.info("Test data seeded successfully")
        
    except Exception as e:
        logger.error(f"Failed to seed test data: {str(e)}")
        raise


async def main():
    """
    主函数
    """
    import argparse
    
    parser = argparse.ArgumentParser(description="Database management script")
    parser.add_argument("--create-db", action="store_true", help="Create database")
    parser.add_argument("--init-tables", action="store_true", help="Initialize tables")
    parser.add_argument("--drop-tables", action="store_true", help="Drop all tables")
    parser.add_argument("--reset-db", action="store_true", help="Reset database")
    parser.add_argument("--seed-data", action="store_true", help="Seed test data")
    parser.add_argument("--list-tables", action="store_true", help="List all tables")
    
    args = parser.parse_args()
    
    try:
        if args.create_db:
            await create_database()
        
        if args.init_tables:
            await init_tables()
        
        if args.drop_tables:
            await drop_tables()
        
        if args.reset_db:
            await reset_database()
        
        if args.seed_data:
            await seed_test_data()
        
        if args.list_tables:
            await list_tables()
        
        # 如果没有指定任何操作，执行完整初始化
        if not any([args.create_db, args.init_tables, args.drop_tables, args.reset_db, args.seed_data, args.list_tables]):
            logger.info("Running full database initialization...")
            await create_database()
            await init_tables()
        
        logger.info("Database initialization completed successfully")
        
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        sys.exit(1)
    finally:
        # 关闭数据库连接
        await db_manager.close()


if __name__ == "__main__":
    asyncio.run(main())