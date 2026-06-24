"""
清理旧项目并导入完整的泳道图结构到 cmit_kb_update 项目
"""
import asyncio
import sys
from pathlib import Path
import json

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
env_path = project_root / '.env'
load_dotenv(env_path)

from app.persistence.db_connect import db_manager
from sqlalchemy import select, delete
from app.persistence.models.core_model import ProjectModel
from app.persistence.models.swimlane_model import (
    SwimlaneTemplateModel, SwimlaneRoleModel, SwimlaneStageModel,
    SwimlaneBranchModel, SwimlaneNodeModel, SwimlaneEdgeModel
)
from app.persistence.models.extension_model import NodeTaskConfigModel
from app.core_business.services.swimlane_service import swimlane_service

# 完整的泳道图数据结构 (来自 04_workflow.example.json)
FULL_SWIMLANE_DATA = {
    "template_id": "cmit_kb_update_template_01",
    "template_name": "CMIT KB 更新完整流程",
    "version": "1.1.0",
    "description": "CMIT知识库更新项目完整泳道流程，包含研发、测试、发布全流程",
    "is_default": True,
    "meta": {
        "zh_CN": "CMIT KB 更新完整流程",
        "en": "CMIT KB Update Complete Workflow",
        "defaultLocale": "zh-CN",
        "supportedLocales": ["zh-CN", "en-US"]
    },
    "roles": [
        {"role_id": "role_ms", "role_name": {"zh_CN": "MS 微软", "en": "Microsoft"}, "short_name": {"zh_CN": "MS", "en": "MS"}, "order": 1},
        {"role_id": "role_test_owner", "role_name": {"zh_CN": "测试负责人", "en": "Test Owner"}, "short_name": {"zh_CN": "Owner", "en": "Owner"}, "order": 2},
        {"role_id": "role_tester", "role_name": {"zh_CN": "测试执行者", "en": "Tester"}, "short_name": {"zh_CN": "Tester", "en": "Tester"}, "order": 3},
        {"role_id": "role_dev", "role_name": {"zh_CN": "开发者", "en": "Developer"}, "short_name": {"zh_CN": "Dev", "en": "Dev"}, "order": 4},
        {"role_id": "role_reviewer", "role_name": {"zh_CN": "审核者", "en": "Reviewer"}, "short_name": {"zh_CN": "Reviewer", "en": "Reviewer"}, "order": 5},
        {"role_id": "role_pm", "role_name": {"zh_CN": "项目经理", "en": "PM"}, "short_name": {"zh_CN": "PM", "en": "PM"}, "order": 6},
        {"role_id": "role_doc_reviewer", "role_name": {"zh_CN": "文档审核者", "en": "Doc Reviewer"}, "short_name": {"zh_CN": "Doc", "en": "Doc"}, "order": 7},
        {"role_id": "role_publisher", "role_name": {"zh_CN": "发布者", "en": "Publisher"}, "short_name": {"zh_CN": "Pub", "en": "Pub"}, "order": 8},
    ],
    "stages": [
        {
            "stage_id": "stage_prep",
            "stage_name": {"zh_CN": "研发测试准备", "en": "Preparation"},
            "order": 1,
            "branches": [
                {"branch_id": "branch_prep_plan", "branch_name": {"zh_CN": "方案与用例", "en": "Plan & Cases"}, "order": 1},
                {"branch_id": "branch_prep_env", "branch_name": {"zh_CN": "测试环境", "en": "Test Env"}, "order": 2},
                {"branch_id": "branch_prep_dev", "branch_name": {"zh_CN": "开发环境", "en": "Dev Env"}, "order": 3},
                {"branch_id": "branch_prep_data", "branch_name": {"zh_CN": "数据准备", "en": "Data Prep"}, "order": 4},
            ]
        },
        {
            "stage_id": "stage_ms_test",
            "stage_name": {"zh_CN": "MS 更新测试", "en": "MS Testing"},
            "order": 2,
            "branches": [
                {"branch_id": "branch_ms_notice", "branch_name": {"zh_CN": "发布通知", "en": "Release Notice"}, "order": 1},
                {"branch_id": "branch_ms_pretest", "branch_name": {"zh_CN": "MS预测试", "en": "MS Pre-test"}, "order": 2},
                {"branch_id": "branch_ms_build", "branch_name": {"zh_CN": "构建提测", "en": "Build & Submit"}, "order": 3},
                {"branch_id": "branch_ms_issue", "branch_name": {"zh_CN": "问题分析", "en": "Issue Analysis"}, "order": 4},
                {"branch_id": "branch_ms_doc", "branch_name": {"zh_CN": "文档审核", "en": "Doc Review"}, "order": 5},
            ]
        },
        {
            "stage_id": "stage_cmit_test",
            "stage_name": {"zh_CN": "CMIT 更新测试", "en": "CMIT Testing"},
            "order": 3,
            "branches": [
                {"branch_id": "branch_cmit_exec", "branch_name": {"zh_CN": "CMIT验证", "en": "CMIT Validation"}, "order": 1},
                {"branch_id": "branch_cmit_issue", "branch_name": {"zh_CN": "问题分析", "en": "Issue Analysis"}, "order": 2},
            ]
        },
        {
            "stage_id": "stage_report",
            "stage_name": {"zh_CN": "报告阶段", "en": "Reporting"},
            "order": 4,
            "branches": [
                {"branch_id": "branch_report_main", "branch_name": {"zh_CN": "测试报告", "en": "Test Report"}, "order": 1},
            ]
        },
        {
            "stage_id": "stage_review",
            "stage_name": {"zh_CN": "审核阶段", "en": "Review"},
            "order": 5,
            "branches": [
                {"branch_id": "branch_review_doc", "branch_name": {"zh_CN": "文档核对", "en": "Doc Check"}, "order": 1},
                {"branch_id": "branch_review_release", "branch_name": {"zh_CN": "发布审核", "en": "Release Review"}, "order": 2},
            ]
        },
        {
            "stage_id": "stage_release",
            "stage_name": {"zh_CN": "发布阶段", "en": "Release"},
            "order": 6,
            "branches": [
                {"branch_id": "branch_release_main", "branch_name": {"zh_CN": "正式发布", "en": "Formal Release"}, "order": 1},
            ]
        },
        {
            "stage_id": "stage_post",
            "stage_name": {"zh_CN": "发布后", "en": "Post Release"},
            "order": 7,
            "branches": [
                {"branch_id": "branch_post_observe", "branch_name": {"zh_CN": "发布观察", "en": "Observation"}, "order": 1},
            ]
        },
    ],
    "nodes": [
        # 研发测试准备阶段
        {"node_id": "node_prep_plan", "role_id": "role_test_owner", "stage_id": "stage_prep", "branch_id": "branch_prep_plan", "order": 1, "node_type": "task", "title": {"zh_CN": "方案初稿和用例撰写", "en": "Draft Plan & Write Cases"}},
        {"node_id": "node_prep_env", "role_id": "role_tester", "stage_id": "stage_prep", "branch_id": "branch_prep_env", "order": 1, "node_type": "task", "title": {"zh_CN": "搭建测试环境", "en": "Build Test Environment"}},
        {"node_id": "node_prep_dev", "role_id": "role_dev", "stage_id": "stage_prep", "branch_id": "branch_prep_dev", "order": 1, "node_type": "task", "title": {"zh_CN": "服务器自动维护", "en": "Server Auto-maintenance"}},
        {"node_id": "node_prep_data", "role_id": "role_publisher", "stage_id": "stage_prep", "branch_id": "branch_prep_data", "order": 1, "node_type": "task", "title": {"zh_CN": "环境与数据准备", "en": "Environment & Data Prep"}},
        
        # MS 更新测试阶段
        {"node_id": "node_ms_release", "role_id": "role_ms", "stage_id": "stage_ms_test", "branch_id": "branch_ms_notice", "order": 1, "node_type": "milestone", "title": {"zh_CN": "微软更新包发布", "en": "MS Package Release"}},
        {"node_id": "node_ms_notice", "role_id": "role_pm", "stage_id": "stage_ms_test", "branch_id": "branch_ms_notice", "order": 2, "node_type": "task", "title": {"zh_CN": "MS更新发布通知", "en": "MS Release Notice"}},
        {"node_id": "node_ms_plan", "role_id": "role_test_owner", "stage_id": "stage_ms_test", "branch_id": "branch_ms_pretest", "order": 1, "node_type": "task", "title": {"zh_CN": "测试方案定稿", "en": "Finalize Test Plan"}},
        {"node_id": "node_ms_pretest", "role_id": "role_tester", "stage_id": "stage_ms_test", "branch_id": "branch_ms_pretest", "order": 2, "node_type": "task", "title": {"zh_CN": "MS更新预测试", "en": "MS Pre-test"}},
        {"node_id": "node_ms_analyze", "role_id": "role_test_owner", "stage_id": "stage_ms_test", "branch_id": "branch_ms_pretest", "order": 3, "node_type": "task", "title": {"zh_CN": "测试结果分析", "en": "Analyze Test Results"}},
        {"node_id": "node_ms_decide", "role_id": "role_test_owner", "stage_id": "stage_ms_test", "branch_id": "branch_ms_pretest", "order": 4, "node_type": "decision", "title": {"zh_CN": "MS更新是否正常", "en": "Is MS Update Normal?"}},
        {"node_id": "node_ms_build", "role_id": "role_dev", "stage_id": "stage_ms_test", "branch_id": "branch_ms_build", "order": 1, "node_type": "task", "title": {"zh_CN": "CMIT更新制作", "en": "Build CMIT Update"}},
        {"node_id": "node_ms_validate", "role_id": "role_dev", "stage_id": "stage_ms_test", "branch_id": "branch_ms_build", "order": 2, "node_type": "task", "title": {"zh_CN": "CMIT更新验证", "en": "Validate CMIT Update"}},
        {"node_id": "node_ms_submit", "role_id": "role_dev", "stage_id": "stage_ms_test", "branch_id": "branch_ms_build", "order": 3, "node_type": "task", "title": {"zh_CN": "CMIT更新提测", "en": "Submit for Testing"}},
        {"node_id": "node_ms_issue_review", "role_id": "role_reviewer", "stage_id": "stage_ms_test", "branch_id": "branch_ms_issue", "order": 1, "node_type": "task", "title": {"zh_CN": "MS更新问题分析(审核者)", "en": "MS Issue Analysis (Reviewer)"}},
        {"node_id": "node_ms_issue_pm", "role_id": "role_pm", "stage_id": "stage_ms_test", "branch_id": "branch_ms_issue", "order": 2, "node_type": "task", "title": {"zh_CN": "MS更新问题分析(PM)", "en": "MS Issue Analysis (PM)"}},
        {"node_id": "node_ms_doc_review", "role_id": "role_doc_reviewer", "stage_id": "stage_ms_test", "branch_id": "branch_ms_doc", "order": 1, "node_type": "review", "title": {"zh_CN": "预发布说明审核", "en": "Pre-release Doc Review"}},
        {"node_id": "node_ms_doc_decide", "role_id": "role_doc_reviewer", "stage_id": "stage_ms_test", "branch_id": "branch_ms_doc", "order": 2, "node_type": "decision", "title": {"zh_CN": "更新包说明可发布", "en": "Package Notes Ready"}},
        
        # CMIT 更新测试阶段
        {"node_id": "node_cmit_notice", "role_id": "role_pm", "stage_id": "stage_cmit_test", "branch_id": "branch_cmit_exec", "order": 1, "node_type": "task", "title": {"zh_CN": "CMIT更新预下载通知", "en": "CMIT Pre-download Notice"}},
        {"node_id": "node_cmit_test", "role_id": "role_tester", "stage_id": "stage_cmit_test", "branch_id": "branch_cmit_exec", "order": 2, "node_type": "task", "title": {"zh_CN": "CMIT更新测试", "en": "CMIT Update Test"}},
        {"node_id": "node_cmit_analyze", "role_id": "role_test_owner", "stage_id": "stage_cmit_test", "branch_id": "branch_cmit_exec", "order": 3, "node_type": "task", "title": {"zh_CN": "测试结果分析", "en": "Analyze Test Results"}},
        {"node_id": "node_cmit_decide", "role_id": "role_test_owner", "stage_id": "stage_cmit_test", "branch_id": "branch_cmit_exec", "order": 4, "node_type": "decision", "title": {"zh_CN": "CMIT更新是否正常", "en": "Is CMIT Update Normal?"}},
        {"node_id": "node_cmit_issue_review", "role_id": "role_reviewer", "stage_id": "stage_cmit_test", "branch_id": "branch_cmit_issue", "order": 1, "node_type": "task", "title": {"zh_CN": "CMIT更新问题分析(审核者)", "en": "CMIT Issue Analysis (Reviewer)"}},
        {"node_id": "node_cmit_issue_pm", "role_id": "role_pm", "stage_id": "stage_cmit_test", "branch_id": "branch_cmit_issue", "order": 2, "node_type": "task", "title": {"zh_CN": "CMIT更新问题分析(PM)", "en": "CMIT Issue Analysis (PM)"}},
        
        # 报告阶段
        {"node_id": "node_report_write", "role_id": "role_test_owner", "stage_id": "stage_report", "branch_id": "branch_report_main", "order": 1, "node_type": "task", "title": {"zh_CN": "填写测试报告", "en": "Write Test Report"}},
        {"node_id": "node_report_publish", "role_id": "role_test_owner", "stage_id": "stage_report", "branch_id": "branch_report_main", "order": 2, "node_type": "task", "title": {"zh_CN": "测试报告发布", "en": "Publish Test Report"}},
        
        # 审核阶段
        {"node_id": "node_review_report", "role_id": "role_pm", "stage_id": "stage_review", "branch_id": "branch_review_doc", "order": 1, "node_type": "review", "title": {"zh_CN": "测试报告核对", "en": "Verify Test Report"}},
        {"node_id": "node_review_submit", "role_id": "role_pm", "stage_id": "stage_review", "branch_id": "branch_review_doc", "order": 2, "node_type": "task", "title": {"zh_CN": "提交报告审核", "en": "Submit for Review"}},
        {"node_id": "node_review_audit", "role_id": "role_reviewer", "stage_id": "stage_review", "branch_id": "branch_review_release", "order": 1, "node_type": "review", "title": {"zh_CN": "审核是否发布", "en": "Review Release Approval"}},
        {"node_id": "node_review_decide", "role_id": "role_reviewer", "stage_id": "stage_review", "branch_id": "branch_review_release", "order": 2, "node_type": "decision", "title": {"zh_CN": "同意发布", "en": "Approve Release"}},
        {"node_id": "node_review_notice", "role_id": "role_pm", "stage_id": "stage_review", "branch_id": "branch_review_release", "order": 3, "node_type": "task", "title": {"zh_CN": "更新发布通知", "en": "Update Release Notice"}},
        
        # 发布阶段
        {"node_id": "node_release_exec", "role_id": "role_publisher", "stage_id": "stage_release", "branch_id": "branch_release_main", "order": 1, "node_type": "task", "title": {"zh_CN": "离线、在线发布", "en": "Offline & Online Release"}},
        {"node_id": "node_release_notify", "role_id": "role_publisher", "stage_id": "stage_release", "branch_id": "branch_release_main", "order": 2, "node_type": "task", "title": {"zh_CN": "通知客户", "en": "Notify Customers"}},
        {"node_id": "node_release_milestone", "role_id": "role_publisher", "stage_id": "stage_release", "branch_id": "branch_release_main", "order": 3, "node_type": "milestone", "title": {"zh_CN": "CMIT更新包发布", "en": "CMIT Package Released"}},
        
        # 发布后阶段
        {"node_id": "node_post_observe", "role_id": "role_publisher", "stage_id": "stage_post", "branch_id": "branch_post_observe", "order": 1, "node_type": "task", "title": {"zh_CN": "观察发布情况", "en": "Observe Release Status"}},
    ],
    "edges": [
        # 准备阶段 -> MS测试
        {"edge_id": "edge_1", "from_node_id": "node_prep_plan", "to_node_id": "node_ms_plan", "edge_type": "sequence"},
        {"edge_id": "edge_2", "from_node_id": "node_prep_env", "to_node_id": "node_ms_pretest", "edge_type": "sequence"},
        {"edge_id": "edge_3", "from_node_id": "node_prep_dev", "to_node_id": "node_ms_build", "edge_type": "sequence"},
        
        # MS测试内部流程
        {"edge_id": "edge_4", "from_node_id": "node_ms_release", "to_node_id": "node_ms_notice", "edge_type": "sequence"},
        {"edge_id": "edge_5", "from_node_id": "node_ms_release", "to_node_id": "node_ms_pretest", "edge_type": "sequence"},
        {"edge_id": "edge_6", "from_node_id": "node_ms_plan", "to_node_id": "node_ms_pretest", "edge_type": "sequence"},
        {"edge_id": "edge_7", "from_node_id": "node_ms_pretest", "to_node_id": "node_ms_analyze", "edge_type": "sequence"},
        {"edge_id": "edge_8", "from_node_id": "node_ms_analyze", "to_node_id": "node_ms_decide", "edge_type": "sequence"},
        {"edge_id": "edge_9", "from_node_id": "node_ms_build", "to_node_id": "node_ms_validate", "edge_type": "sequence"},
        {"edge_id": "edge_10", "from_node_id": "node_ms_validate", "to_node_id": "node_ms_submit", "edge_type": "sequence"},
        
        # MS测试 -> CMIT测试
        {"edge_id": "edge_11", "from_node_id": "node_ms_submit", "to_node_id": "node_cmit_test", "edge_type": "sequence"},
        
        # CMIT测试内部流程
        {"edge_id": "edge_12", "from_node_id": "node_cmit_test", "to_node_id": "node_cmit_analyze", "edge_type": "sequence"},
        {"edge_id": "edge_13", "from_node_id": "node_cmit_analyze", "to_node_id": "node_cmit_decide", "edge_type": "sequence"},
        
        # CMIT测试 -> 报告
        {"edge_id": "edge_14", "from_node_id": "node_cmit_decide", "to_node_id": "node_report_write", "edge_type": "sequence"},
        
        # 报告内部流程
        {"edge_id": "edge_15", "from_node_id": "node_report_write", "to_node_id": "node_report_publish", "edge_type": "sequence"},
        
        # 报告 -> 审核
        {"edge_id": "edge_16", "from_node_id": "node_report_publish", "to_node_id": "node_review_report", "edge_type": "sequence"},
        
        # 审核内部流程
        {"edge_id": "edge_17", "from_node_id": "node_review_report", "to_node_id": "node_review_submit", "edge_type": "sequence"},
        {"edge_id": "edge_18", "from_node_id": "node_review_submit", "to_node_id": "node_review_audit", "edge_type": "sequence"},
        {"edge_id": "edge_19", "from_node_id": "node_review_audit", "to_node_id": "node_review_decide", "edge_type": "sequence"},
        
        # 审核 -> 发布
        {"edge_id": "edge_20", "from_node_id": "node_review_decide", "to_node_id": "node_release_exec", "edge_type": "sequence"},
        
        # 发布内部流程
        {"edge_id": "edge_21", "from_node_id": "node_release_exec", "to_node_id": "node_release_notify", "edge_type": "sequence"},
        {"edge_id": "edge_22", "from_node_id": "node_release_notify", "to_node_id": "node_release_milestone", "edge_type": "sequence"},
        
        # 发布 -> 发布后
        {"edge_id": "edge_23", "from_node_id": "node_release_milestone", "to_node_id": "node_post_observe", "edge_type": "sequence"},
    ]
}


async def delete_old_project():
    """删除旧项目 cmit_kb_project_001"""
    print("=" * 80)
    print("步骤 1: 删除旧项目 cmit_kb_project_001")
    print("=" * 80)
    
    async with db_manager.get_session_factory()() as session:
        # 查找旧项目
        result = await session.execute(
            select(ProjectModel).where(ProjectModel.project_id == "cmit_kb_project_001")
        )
        old_project = result.scalar_one_or_none()
        
        if old_project:
            # 软删除
            old_project.is_deleted = True
            await session.commit()
            print(f"[OK] 已删除旧项目: {old_project.project_name} (ID: {old_project.project_id})")
        else:
            print("[INFO] 旧项目不存在或已被删除")


async def import_full_swimlane():
    """导入完整的泳道图结构到 cmit_kb_update 项目"""
    print("\n" + "=" * 80)
    print("步骤 2: 导入完整泳道图结构到 cmit_kb_update 项目")
    print("=" * 80)
    
    project_id = "cmit_kb_update"
    
    async with db_manager.get_session_factory()() as session:
        # 检查项目是否存在
        result = await session.execute(
            select(ProjectModel).where(
                ProjectModel.project_id == project_id,
                ProjectModel.is_deleted == False
            )
        )
        project = result.scalar_one_or_none()
        
        if not project:
            print(f"❌ 项目 {project_id} 不存在")
            return
        
        print(f"[OK] 找到项目: {project.project_name}")
        
        # 物理删除旧的泳道模板及相关数据（如果有）
        from sqlalchemy import delete
        
        # 先查询模板ID
        result = await session.execute(
            select(SwimlaneTemplateModel.template_id).where(
                SwimlaneTemplateModel.project_id == project_id
            )
        )
        template_ids = [row[0] for row in result.all()]
        
        for tid in template_ids:
            # 获取该模板的所有节点ID
            result = await session.execute(
                select(SwimlaneNodeModel.node_id).where(SwimlaneNodeModel.template_id == tid)
            )
            node_ids = [row[0] for row in result.all()]
            
            # 先删除引用这些节点的 node_task_config
            if node_ids:
                await session.execute(
                    delete(NodeTaskConfigModel).where(NodeTaskConfigModel.node_id.in_(node_ids))
                )
            
            # 删除相关数据（按依赖顺序）
            await session.execute(delete(SwimlaneEdgeModel).where(SwimlaneEdgeModel.template_id == tid))
            await session.execute(delete(SwimlaneNodeModel).where(SwimlaneNodeModel.template_id == tid))
            await session.execute(delete(SwimlaneBranchModel).where(SwimlaneBranchModel.template_id == tid))
            await session.execute(delete(SwimlaneStageModel).where(SwimlaneStageModel.template_id == tid))
            await session.execute(delete(SwimlaneRoleModel).where(SwimlaneRoleModel.template_id == tid))
            await session.execute(delete(SwimlaneTemplateModel).where(SwimlaneTemplateModel.template_id == tid))
        
        await session.commit()
        print(f"[OK] 已清理 {len(template_ids)} 个旧模板及其相关数据")
        
        # 导入完整模板结构
        template_data = FULL_SWIMLANE_DATA.copy()
        template_data["project_id"] = project_id
        
        try:
            # 检查模板是否已存在
            result = await session.execute(
                select(SwimlaneTemplateModel).where(
                    SwimlaneTemplateModel.template_id == template_data['template_id'],
                    SwimlaneTemplateModel.is_deleted == False
                )
            )
            existing_template = result.scalar_one_or_none()
            
            if existing_template:
                print(f"[INFO] 模板已存在，删除后重新导入")
                tid = existing_template.template_id
                # 物理删除所有相关数据
                await session.execute(delete(SwimlaneEdgeModel).where(SwimlaneEdgeModel.template_id == tid))
                await session.execute(delete(SwimlaneNodeModel).where(SwimlaneNodeModel.template_id == tid))
                await session.execute(delete(SwimlaneBranchModel).where(SwimlaneBranchModel.template_id == tid))
                await session.execute(delete(SwimlaneStageModel).where(SwimlaneStageModel.template_id == tid))
                await session.execute(delete(SwimlaneRoleModel).where(SwimlaneRoleModel.template_id == tid))
                await session.execute(delete(SwimlaneTemplateModel).where(SwimlaneTemplateModel.template_id == tid))
                await session.commit()
                print(f"[OK] 已删除旧模板数据，重新导入中...")
            else:
                template = await swimlane_service.import_template_from_json(template_data)
                # 更新 project_id
                async with db_manager.get_session_factory()() as session2:
                    result = await session2.execute(
                        select(SwimlaneTemplateModel).where(
                            SwimlaneTemplateModel.template_id == template_data['template_id']
                        )
                    )
                    tmpl = result.scalar_one()
                    tmpl.project_id = project_id
                    await session2.commit()
                
                print(f"[OK] 成功导入完整泳道图结构")
                print(f"   - 角色数量: {len(template_data['roles'])}")
                print(f"   - 阶段数量: {len(template_data['stages'])}")
                branches_count = sum(len(s.get('branches', [])) for s in template_data['stages'])
                print(f"   - 分支数量: {branches_count}")
                print(f"   - 节点数量: {len(template_data['nodes'])}")
                print(f"   - 边数量: {len(template_data['edges'])}")
        except Exception as e:
            print(f"[ERROR] 导入失败: {e}")
            import traceback
            traceback.print_exc()
            raise


async def verify_import():
    """验证导入结果"""
    print("\n" + "=" * 80)
    print("步骤 3: 验证导入结果")
    print("=" * 80)
    
    project_id = "cmit_kb_update"
    
    async with db_manager.get_session_factory()() as session:
        # 查询模板
        result = await session.execute(
            select(SwimlaneTemplateModel).where(
                SwimlaneTemplateModel.project_id == project_id,
                SwimlaneTemplateModel.is_deleted == False
            )
        )
        templates = result.scalars().all()
        print(f"[OK] 项目共有 {len(templates)} 个泳道模板")
        
        for template in templates:
            print(f"\n   模板: {template.template_name} ({template.template_id})")
            
            # 统计角色
            result = await session.execute(
                select(SwimlaneRoleModel).where(
                    SwimlaneRoleModel.template_id == template.template_id,
                    SwimlaneRoleModel.is_deleted == False
                )
            )
            roles = result.scalars().all()
            print(f"      - 角色: {len(roles)} 个")
            
            # 统计阶段
            result = await session.execute(
                select(SwimlaneStageModel).where(
                    SwimlaneStageModel.template_id == template.template_id,
                    SwimlaneStageModel.is_deleted == False
                )
            )
            stages = result.scalars().all()
            print(f"      - 阶段: {len(stages)} 个")
            
            # 统计节点
            result = await session.execute(
                select(SwimlaneNodeModel).where(
                    SwimlaneNodeModel.template_id == template.template_id,
                    SwimlaneNodeModel.is_deleted == False
                )
            )
            nodes = result.scalars().all()
            print(f"      - 节点: {len(nodes)} 个")
            
            # 统计边
            result = await session.execute(
                select(SwimlaneEdgeModel).where(
                    SwimlaneEdgeModel.template_id == template.template_id,
                    SwimlaneEdgeModel.is_deleted == False
                )
            )
            edges = result.scalars().all()
            print(f"      - 边: {len(edges)} 个")


async def main():
    """主函数"""
    print("\n" + "=" * 80)
    print("清理旧项目并导入完整泳道图结构")
    print("=" * 80 + "\n")
    
    try:
        await delete_old_project()
        await import_full_swimlane()
        await verify_import()
        
        print("\n" + "=" * 80)
        print("[SUCCESS] 所有操作完成!")
        print("=" * 80)
        print("\n现在 cmit_kb_update 项目拥有完整的泳道图结构，")
        print("与 swimlane_viewer.html 中的结构一致。")
        print("\n您可以刷新前端页面查看效果。")
        
    except Exception as e:
        print(f"\n[ERROR] 操作失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
