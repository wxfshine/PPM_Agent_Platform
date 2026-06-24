"""
数据初始化脚本
创建测试用户和项目权限配置
"""
import asyncio
import sys
import os
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# 加载 .env 文件
from dotenv import load_dotenv
env_path = project_root / '.env'
load_dotenv(env_path)
print(f"加载环境变量文件: {env_path}")
print(f"数据库配置: host={os.getenv('DB_HOST')}, user={os.getenv('DB_USER')}, password={'*' * len(os.getenv('DB_PASSWORD', ''))}")

from loguru import logger

# 初始化日志
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan> - <level>{message}</level>",
    level="INFO"
)


async def init_database():
    """初始化数据库表结构"""
    from app.persistence.db_connect import db_manager, init_db
    
    logger.info("开始初始化数据库...")
    try:
        await init_db()
        logger.info("数据库初始化成功")
    except Exception as e:
        logger.error(f"数据库初始化失败: {e}")
        raise


async def create_test_users():
    """创建测试用户账号"""
    from app.core_business.services.user_management_service import user_management_service
    from app.persistence.models.user_model import UserRole
    
    logger.info("开始创建测试用户...")
    
    # 测试用户配置
    test_users = [
        {
            "user_id": "wangxf",
            "user_name": "王小飞",
            "email": "wangxf@example.com",
            "password": "wxf123",
            "role_level": UserRole.ADMIN,
            "department": "技术部",
            "position": "平台管理员"
        },
        {
            "user_id": "wangxf_pm",
            "user_name": "王小飞(PM)",
            "email": "wangxf_pm@example.com",
            "password": "wxf_pm",
            "role_level": UserRole.PM,
            "department": "技术部",
            "position": "项目经理"
        },
        {
            "user_id": "wangxf_member",
            "user_name": "王小飞(成员)",
            "email": "wangxf_member@example.com",
            "password": "wxf_member",
            "role_level": UserRole.MEMBER,
            "department": "技术部",
            "position": "项目成员"
        }
    ]
    
    created_users = []
    
    for user_data in test_users:
        try:
            # 检查用户是否已存在
            from app.persistence.db_connect import db_manager
            from app.persistence.repositories.user_repo import UserRepository
            
            async with db_manager.get_session_factory()() as session:
                repo = UserRepository()
                existing = await repo.get_by_user_id(session, user_data["user_id"])
                
                if existing:
                    logger.warning(f"用户 {user_data['user_id']} 已存在，跳过创建")
                    created_users.append(existing)
                    continue
            
            # 创建用户
            user = await user_management_service.create_user(
                user_id=user_data["user_id"],
                user_name=user_data["user_name"],
                email=user_data["email"],
                password=user_data["password"],
                role_level=user_data["role_level"],
                department=user_data.get("department"),
                position=user_data.get("position"),
                created_by="system"
            )
            
            logger.info(f"用户创建成功: {user_data['user_id']} ({user_data['role_level'].value})")
            created_users.append(user)
            
        except Exception as e:
            logger.error(f"创建用户 {user_data['user_id']} 失败: {e}")
    
    return created_users


async def create_cmit_project():
    """创建CMIT知识库更新项目"""
    from app.core_business.services.project_service import project_service
    from app.persistence.models.core_model import ProjectStatus
    
    logger.info("开始创建 CMIT知识库更新项目...")
    
    project_data = {
        "project_id": "cmit_kb_update",
        "project_name": "CMIT知识库更新项目",
        "owner": "wangxf",
        "description": "CMIT知识库内容更新与维护项目，用于测试PPM平台功能",
        "tfs_project": "CMIT_KB"
    }
    
    try:
        # 检查项目是否已存在
        from app.persistence.db_connect import db_manager
        from app.persistence.repositories.project_repo import ProjectRepository
        
        async with db_manager.get_session_factory()() as session:
            repo = ProjectRepository()
            existing = await repo.get_by_project_id(session, project_data["project_id"])
            
            if existing:
                logger.warning(f"项目 {project_data['project_id']} 已存在，跳过创建")
                return existing
        
        # 创建项目
        project = await project_service.create_project(
            project_id=project_data["project_id"],
            project_name=project_data["project_name"],
            owner=project_data["owner"],
            description=project_data["description"],
            tfs_project=project_data["tfs_project"],
            created_by="system"
        )
        
        logger.info(f"项目创建成功: {project_data['project_id']}")
        return project
        
    except Exception as e:
        logger.error(f"创建项目失败: {e}")
        return None


async def setup_project_permissions(project_id: str):
    """设置项目权限"""
    from app.core_business.services.project_permission_service import ProjectPermissionService
    from app.core_business.services.project_service import project_service
    
    logger.info(f"开始设置项目 {project_id} 的权限...")
    
    # 设置PM
    try:
        await project_service.assign_pm(
            project_id=project_id,
            user_id="wangxf_pm",
            assigned_by="system",
            is_primary=True
        )
        logger.info(f"设置 wangxf_pm 为项目 {project_id} 的PM")
    except ValueError as e:
        if "already" in str(e).lower():
            logger.info(f"wangxf_pm 已经是项目 {project_id} 的PM，跳过")
        else:
            logger.error(f"设置PM失败: {e}")
    except Exception as e:
        logger.error(f"设置PM失败: {e}")
    
    # 设置成员
    try:
        await project_service.assign_member(
            project_id=project_id,
            user_id="wangxf_member",
            role_in_project="developer",
            swimlane_role_id=None
        )
        logger.info(f"设置 wangxf_member 为项目 {project_id} 的成员")
    except ValueError as e:
        if "already" in str(e).lower():
            logger.info(f"wangxf_member 已经是项目 {project_id} 的成员，跳过")
        else:
            logger.error(f"设置成员失败: {e}")
    except Exception as e:
        logger.error(f"设置成员失败: {e}")


async def create_iteration_schedule(project_id: str) -> bool:
    """创建迭代计划配置，返回是否成功"""
    from app.core_business.services.project_config_service import ProjectConfigService
    from datetime import datetime

    logger.info(f"开始创建项目 {project_id} 的迭代计划...")

    try:
        config_id = await ProjectConfigService.set_iteration_schedule(
            project_id=project_id,
            config_id=f"{project_id}_schedule_01",
            schedule_type="monthly",
            start_date=datetime.now(),
            iteration_count=12,
            custom_interval_days=None
        )
        logger.info(f"迭代计划创建成功: {config_id}")
        return True
    except Exception as e:
        logger.error(f"创建迭代计划失败: {e}")
        return False


async def create_project_swimlane_template(project_id: str) -> bool:
    """创建项目泳道模板（包含完整节点结构），返回是否成功"""
    from app.core_business.services.project_config_service import ProjectConfigService
    from app.persistence.db_connect import db_manager
    from app.persistence.repositories.swimlane_repo import (
        SwimlaneRoleRepository, SwimlaneStageRepository, 
        SwimlaneBranchRepository, SwimlaneNodeRepository
    )
    from app.persistence.models.swimlane_model import SwimlaneTemplateModel
    from sqlalchemy import select

    logger.info(f"开始创建项目 {project_id} 的泳道模板...")

    template_id = f"{project_id}_template_01"

    try:
        async with db_manager.get_session_factory()() as session:
            # 检查模板是否已存在
            result = await session.execute(
                select(SwimlaneTemplateModel).where(SwimlaneTemplateModel.template_id == template_id)
            )
            if result.scalar_one_or_none():
                logger.info(f"泳道模板 {template_id} 已存在，跳过创建")
                return True

            # 创建模板
            await ProjectConfigService.create_project_swimlane(
                project_id=project_id,
                template_id=template_id,
                template_name="CMIT标准流程",
                version="1.0",
                description="CMIT知识库更新项目的标准泳道流程模板"
            )

            # 创建角色
            role_repo = SwimlaneRoleRepository()
            await role_repo.create(session, role_id="role_pm", template_id=template_id, 
                                  role_name={"zh_CN": "项目经理", "en": "PM"}, 
                                  short_name={"zh_CN": "PM", "en": "PM"}, order=1)
            await role_repo.create(session, role_id="role_dev", template_id=template_id,
                                  role_name={"zh_CN": "开发人员", "en": "Developer"},
                                  short_name={"zh_CN": "DEV", "en": "DEV"}, order=2)
            await role_repo.create(session, role_id="role_test", template_id=template_id,
                                  role_name={"zh_CN": "测试人员", "en": "Tester"},
                                  short_name={"zh_CN": "QA", "en": "QA"}, order=3)

            # 创建阶段
            stage_repo = SwimlaneStageRepository()
            await stage_repo.create(session, stage_id="stage_req", template_id=template_id,
                                   stage_name={"zh_CN": "需求阶段", "en": "Requirements"}, order=1)
            await stage_repo.create(session, stage_id="stage_design", template_id=template_id,
                                   stage_name={"zh_CN": "设计阶段", "en": "Design"}, order=2)
            await stage_repo.create(session, stage_id="stage_dev", template_id=template_id,
                                   stage_name={"zh_CN": "开发阶段", "en": "Development"}, order=3)
            await stage_repo.create(session, stage_id="stage_test", template_id=template_id,
                                   stage_name={"zh_CN": "测试阶段", "en": "Testing"}, order=4)
            await stage_repo.create(session, stage_id="stage_release", template_id=template_id,
                                   stage_name={"zh_CN": "发布阶段", "en": "Release"}, order=5)

            # 创建分支
            branch_repo = SwimlaneBranchRepository()
            await branch_repo.create(session, branch_id="branch_req", template_id=template_id, stage_id="stage_req",
                                    branch_name={"zh_CN": "需求", "en": "Requirements"}, order=1)
            await branch_repo.create(session, branch_id="branch_design", template_id=template_id, stage_id="stage_design",
                                    branch_name={"zh_CN": "设计", "en": "Design"}, order=1)
            await branch_repo.create(session, branch_id="branch_dev", template_id=template_id, stage_id="stage_dev",
                                    branch_name={"zh_CN": "开发", "en": "Development"}, order=1)
            await branch_repo.create(session, branch_id="branch_test", template_id=template_id, stage_id="stage_test",
                                    branch_name={"zh_CN": "测试", "en": "Testing"}, order=1)
            await branch_repo.create(session, branch_id="branch_release", template_id=template_id, stage_id="stage_release",
                                    branch_name={"zh_CN": "发布", "en": "Release"}, order=1)

            # 创建节点（关键！这些是 node_task_config 外键引用的节点）
            node_repo = SwimlaneNodeRepository()
            await node_repo.create(session, node_id="requirement_analysis", template_id=template_id,
                                  role_id="role_pm", stage_id="stage_req", branch_id="branch_req",
                                  order=1, node_type="task", title={"zh_CN": "需求分析", "en": "Requirements Analysis"})
            await node_repo.create(session, node_id="design_review", template_id=template_id,
                                  role_id="role_dev", stage_id="stage_design", branch_id="branch_design",
                                  order=1, node_type="task", title={"zh_CN": "设计评审", "en": "Design Review"})
            await node_repo.create(session, node_id="dev_complete", template_id=template_id,
                                  role_id="role_dev", stage_id="stage_dev", branch_id="branch_dev",
                                  order=1, node_type="task", title={"zh_CN": "开发完成", "en": "Dev Complete"})
            await node_repo.create(session, node_id="test_complete", template_id=template_id,
                                  role_id="role_test", stage_id="stage_test", branch_id="branch_test",
                                  order=1, node_type="task", title={"zh_CN": "测试完成", "en": "Test Complete"})
            await node_repo.create(session, node_id="deploy_prod", template_id=template_id,
                                  role_id="role_pm", stage_id="stage_release", branch_id="branch_release",
                                  order=1, node_type="milestone", title={"zh_CN": "生产部署", "en": "Deploy to Prod"})

            await session.commit()
            logger.info(f"泳道模板创建成功: {template_id}")
            return True

    except Exception as e:
        logger.error(f"创建泳道模板失败: {e}")
        return False


async def create_sample_node_task_configs(project_id: str, template_id: str) -> bool:
    """创建示例节点任务配置，返回是否成功"""
    from app.core_business.services.project_config_service import ProjectConfigService

    logger.info(f"开始创建节点任务配置...")

    # 示例任务配置
    sample_tasks = [
        {
            "config_id": f"{project_id}_task_001",
            "node_id": "requirement_analysis",
            "task_name": "需求分析评审",
            "task_owner_role": "pm",
            "importance": "high",
            "is_required": True,
            "completion_system": "outlook",
            "completion_status_requirement": "评审通过"
        },
        {
            "config_id": f"{project_id}_task_002",
            "node_id": "design_review",
            "task_name": "设计文档评审",
            "task_owner_role": "pm",
            "importance": "high",
            "is_required": True,
            "completion_system": "tfs",
            "completion_status_requirement": "已签入"
        },
        {
            "config_id": f"{project_id}_task_003",
            "node_id": "dev_complete",
            "task_name": "开发完成检查",
            "task_owner_role": "developer",
            "importance": "medium",
            "is_required": True,
            "completion_system": "dev_env",
            "completion_status_requirement": "编译成功"
        },
        {
            "config_id": f"{project_id}_task_004",
            "node_id": "test_complete",
            "task_name": "测试用例执行",
            "task_owner_role": "tester",
            "importance": "high",
            "is_required": True,
            "completion_system": "auto_test",
            "completion_status_requirement": "通过率>95%"
        },
        {
            "config_id": f"{project_id}_task_005",
            "node_id": "deploy_prod",
            "task_name": "生产环境部署",
            "task_owner_role": "pm",
            "importance": "critical",
            "is_required": True,
            "completion_system": "manual_test",
            "completion_status_requirement": "部署成功"
        }
    ]

    success_count = 0
    for task_data in sample_tasks:
        try:
            config_id = await ProjectConfigService.add_node_task_config(
                config_id=task_data["config_id"],
                project_id=project_id,
                template_id=template_id,
                node_id=task_data["node_id"],
                task_name=task_data["task_name"],
                task_owner_role=task_data["task_owner_role"],
                importance=task_data["importance"],
                is_required=task_data["is_required"],
                completion_system=task_data["completion_system"],
                check_location=None,
                check_content=None,
                completion_status_requirement=task_data["completion_status_requirement"]
            )
            logger.info(f"任务配置创建成功: {task_data['task_name']}")
            success_count += 1
        except Exception as e:
            logger.error(f"创建任务配置 {task_data['task_name']} 失败: {e}")

    # 如果至少创建了3个任务，认为成功
    return success_count >= 3


async def main():
    """主函数"""
    logger.info("=" * 60)
    logger.info("PPM Agent Platform - 数据初始化脚本")
    logger.info("=" * 60)

    # 状态跟踪
    status = {
        "database": False,
        "users": False,
        "project": False,
        "permissions": False,
        "iteration_schedule": False,
        "swimlane_template": False,
        "node_tasks": False,
    }

    try:
        # 1. 初始化数据库
        await init_database()
        status["database"] = True

        # 2. 创建测试用户
        users = await create_test_users()
        if len(users) >= 3:
            status["users"] = True
        logger.info(f"共创建/获取 {len(users)} 个用户")

        # 3. 创建CMIT项目
        project = await create_cmit_project()
        if project:
            status["project"] = True

            # 4. 设置项目权限
            await setup_project_permissions(project.project_id)
            status["permissions"] = True

            # 5. 创建迭代计划
            status["iteration_schedule"] = await create_iteration_schedule(project.project_id)

            # 6. 创建泳道模板
            status["swimlane_template"] = await create_project_swimlane_template(project.project_id)

            # 7. 创建示例节点任务配置
            if status["swimlane_template"]:
                template_id = f"{project.project_id}_template_01"
                status["node_tasks"] = await create_sample_node_task_configs(project.project_id, template_id)

        # 计算成功率
        success_count = sum(1 for v in status.values() if v)
        total_count = len(status)
        success_rate = (success_count / total_count) * 100

        # 最终总结
        logger.info("")
        logger.info("=" * 60)
        if success_rate >= 80:
            logger.info("✅ 数据初始化成功!")
        elif success_rate >= 50:
            logger.info("⚠️  数据初始化部分成功 (部分步骤失败)")
        else:
            logger.info("❌ 数据初始化失败!")
        logger.info("=" * 60)
        logger.info(f"执行结果: {success_count}/{total_count} 步骤成功 ({success_rate:.0f}%)")
        logger.info("")
        logger.info("详细状态:")
        for step, ok in status.items():
            icon = "✅" if ok else "❌"
            logger.info(f"  {icon} {step}")
        logger.info("")
        logger.info("测试账号信息:")
        logger.info("  管理员: wangxf / wxf123")
        logger.info("  PM: wangxf_pm / wxf_pm")
        logger.info("  成员: wangxf_member / wxf_member")
        logger.info("=" * 60)

        return status

    except Exception as e:
        logger.error(f"初始化失败: {e}")
        logger.info("")
        logger.info("=" * 60)
        logger.info("❌ 数据初始化失败!")
        logger.info("=" * 60)
        logger.info(f"执行结果: 0/{len(status)} 步骤成功 (0%)")
        logger.info("")
        logger.info("详细状态:")
        for step, ok in status.items():
            icon = "✅" if ok else "❌"
            logger.info(f"  {icon} {step}")
        logger.info("=" * 60)
        raise


if __name__ == "__main__":
    asyncio.run(main())
