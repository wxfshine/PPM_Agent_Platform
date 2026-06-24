"""
初始化默认泳道图模板数据
"""
import asyncio
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

# 加载 .env 文件
from dotenv import load_dotenv
project_root = Path(__file__).parent.parent
load_dotenv(os.path.join(project_root, '.env'))

from app.persistence.db_connect import db_manager
from app.core_business.services.swimlane_service import swimlane_service


async def init_swimlane_templates():
    """初始化泳道图模板"""
    print("开始初始化泳道图模板...")
    
    template_data = {
        "template_id": "cmit_kb_workflow_v1",
        "template_name": "CMIT知识库工作流",
        "version": "1.0.0",
        "description": "CMIT知识库标准工作流程模板",
        "is_default": True,
        "meta": {
            "zh_CN": "CMIT知识库工作流",
            "en": "CMIT KB Workflow"
        },
        "roles": [
            {"role_id": "role_pm", "role_name": {"zh_CN": "项目经理", "en": "Project Manager"}, "short_name": {"zh_CN": "PM", "en": "PM"}, "order": 1},
            {"role_id": "role_dev", "role_name": {"zh_CN": "开发人员", "en": "Developer"}, "short_name": {"zh_CN": "DEV", "en": "DEV"}, "order": 2},
            {"role_id": "role_test", "role_name": {"zh_CN": "测试人员", "en": "Tester"}, "short_name": {"zh_CN": "QA", "en": "QA"}, "order": 3},
            {"role_id": "role_release", "role_name": {"zh_CN": "发布人员", "en": "Release"}, "short_name": {"zh_CN": "REL", "en": "REL"}, "order": 4}
        ],
        "stages": [
            {"stage_id": "stage_planning", "stage_name": {"zh_CN": "规划阶段", "en": "Planning"}, "order": 1, "branches": [
                {"branch_id": "branch_req", "branch_name": {"zh_CN": "需求", "en": "Requirements"}, "order": 1}
            ]},
            {"stage_id": "stage_design", "stage_name": {"zh_CN": "设计阶段", "en": "Design"}, "order": 2, "branches": [
                {"branch_id": "branch_arch", "branch_name": {"zh_CN": "架构设计", "en": "Architecture"}, "order": 1},
                {"branch_id": "branch_detail", "branch_name": {"zh_CN": "详细设计", "en": "Detail Design"}, "order": 2}
            ]},
            {"stage_id": "stage_dev", "stage_name": {"zh_CN": "开发阶段", "en": "Development"}, "order": 3, "branches": [
                {"branch_id": "branch_coding", "branch_name": {"zh_CN": "编码", "en": "Coding"}, "order": 1}
            ]},
            {"stage_id": "stage_test", "stage_name": {"zh_CN": "测试阶段", "en": "Testing"}, "order": 4, "branches": [
                {"branch_id": "branch_test", "branch_name": {"zh_CN": "测试", "en": "Testing"}, "order": 1}
            ]},
            {"stage_id": "stage_release", "stage_name": {"zh_CN": "发布阶段", "en": "Release"}, "order": 5, "branches": [
                {"branch_id": "branch_release", "branch_name": {"zh_CN": "发布", "en": "Release"}, "order": 1}
            ]}
        ],
        "nodes": [
            {"node_id": "node_req", "role_id": "role_pm", "stage_id": "stage_planning", "branch_id": "branch_req", "order": 1, "node_type": "task", "title": {"zh_CN": "需求分析", "en": "Requirements Analysis"}, "description": {"zh_CN": "分析并编写需求文档", "en": "Analyze and write requirements"}},
            {"node_id": "node_arch", "role_id": "role_dev", "stage_id": "stage_design", "branch_id": "branch_arch", "order": 1, "node_type": "task", "title": {"zh_CN": "架构设计", "en": "Architecture Design"}, "description": {"zh_CN": "设计系统架构", "en": "Design system architecture"}},
            {"node_id": "node_detail", "role_id": "role_dev", "stage_id": "stage_design", "branch_id": "branch_detail", "order": 1, "node_type": "task", "title": {"zh_CN": "详细设计", "en": "Detail Design"}, "description": {"zh_CN": "编写详细设计", "en": "Write detail design"}},
            {"node_id": "node_coding", "role_id": "role_dev", "stage_id": "stage_dev", "branch_id": "branch_coding", "order": 1, "node_type": "task", "title": {"zh_CN": "编码开发", "en": "Coding"}, "description": {"zh_CN": "按照设计文档编码", "en": "Implement according to design"}},
            {"node_id": "node_test", "role_id": "role_test", "stage_id": "stage_test", "branch_id": "branch_test", "order": 1, "node_type": "task", "title": {"zh_CN": "测试验证", "en": "Testing"}, "description": {"zh_CN": "执行测试用例", "en": "Execute test cases"}},
            {"node_id": "node_release", "role_id": "role_release", "stage_id": "stage_release", "branch_id": "branch_release", "order": 1, "node_type": "milestone", "title": {"zh_CN": "正式发布", "en": "Release"}, "description": {"zh_CN": "发布到生产环境", "en": "Deploy to production"}}
        ],
        "edges": [
            {"edge_id": "edge_1", "from_node_id": "node_req", "to_node_id": "node_arch", "edge_type": "sequence"},
            {"edge_id": "edge_2", "from_node_id": "node_arch", "to_node_id": "node_detail", "edge_type": "sequence"},
            {"edge_id": "edge_3", "from_node_id": "node_detail", "to_node_id": "node_coding", "edge_type": "sequence"},
            {"edge_id": "edge_4", "from_node_id": "node_coding", "to_node_id": "node_test", "edge_type": "handoff"},
            {"edge_id": "edge_5", "from_node_id": "node_test", "to_node_id": "node_release", "edge_type": "handoff"}
        ]
    }
    
    try:
        await swimlane_service.import_template_from_json(template_data)
        print("泳道图模板初始化成功!")
    except Exception as e:
        print(f"泳道图模板初始化失败: {str(e)}")


if __name__ == "__main__":
    asyncio.run(init_swimlane_templates())
