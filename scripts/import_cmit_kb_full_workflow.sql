-- ============================================
-- 从 04_workflow.example.json 生成的 SQL 脚本
-- 模板ID: cmit_kb_update_template_01
-- 生成时间: 2026-06-24 11:22:55
-- ============================================

SET @template_id = 'cmit_kb_update_template_01';
SET @project_id = 'cmit_kb_update';

-- ============================================
-- 1. 创建/更新模板
-- ============================================

INSERT INTO swimlane_template (
    id, template_id, template_name, version, is_default, 
    meta, description, project_id, schedule_type, iteration_count,
    is_deleted, created_at, updated_at
) VALUES (
    '543f5c0a-9d07-4ac2-a23e-435c7442e047', @template_id, 
    '{"zh-CN": "CMIT KB 更新研发、测试、发布完整流程", "en-US": "CMIT KB Update End-to-End R&D, Testing, and Release Flow"}',
    '1.1.0', 1,
    '{"defaultLocale": "zh-CN", "supportedLocales": ["zh-CN", "en-US"]}',
    '{"zh-CN": "依据现有流程图整理，覆盖研发测试准备、MS 更新测试、CMIT 更新测试、报告、审核、发布及发布后处理。", "en-US": "Organized from the existing flowchart, covering preparation, Microsoft update testing, CMIT update testing, reporting, review, release, and post-release handling."}',
    @project_id, 'monthly', 12,
    0, NOW(), NOW()
) ON DUPLICATE KEY UPDATE 
    template_name = VALUES(template_name),
    version = VALUES(version),
    meta = VALUES(meta),
    description = VALUES(description),
    updated_at = NOW();

-- ============================================
-- 2. 创建角色
-- ============================================

INSERT INTO swimlane_role (id, role_id, template_id, role_name, `order`, is_deleted, created_at) 
VALUES ('462fae3d-6bef-44b5-8b91-4c504b309daf', 'ms', @template_id, '{"zh-CN": "MS 微软", "en-US": "Microsoft"}', 1, 0, NOW())
ON DUPLICATE KEY UPDATE role_name = VALUES(role_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_role (id, role_id, template_id, role_name, `order`, is_deleted, created_at) 
VALUES ('05c06c22-ed80-4bd0-8362-eb10b3fd7483', 'cmit_test_owner', @template_id, '{"zh-CN": "CMIT 更新测试负责人", "en-US": "CMIT Update Test Owner"}', 2, 0, NOW())
ON DUPLICATE KEY UPDATE role_name = VALUES(role_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_role (id, role_id, template_id, role_name, `order`, is_deleted, created_at) 
VALUES ('2e728cfa-20a0-4d08-ad4e-c35dd207a5df', 'cmit_tester', @template_id, '{"zh-CN": "CMIT 更新测试执行者", "en-US": "CMIT Update Test Executor"}', 3, 0, NOW())
ON DUPLICATE KEY UPDATE role_name = VALUES(role_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_role (id, role_id, template_id, role_name, `order`, is_deleted, created_at) 
VALUES ('a54fb973-ee4e-4efe-8c80-eb83f8b19d83', 'cmit_dev', @template_id, '{"zh-CN": "CMIT 更新开发者", "en-US": "CMIT Update Developer"}', 4, 0, NOW())
ON DUPLICATE KEY UPDATE role_name = VALUES(role_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_role (id, role_id, template_id, role_name, `order`, is_deleted, created_at) 
VALUES ('f523bdbb-7df4-4c28-9f2c-3fbb65e05062', 'cmit_reviewer', @template_id, '{"zh-CN": "CMIT 更新审核者", "en-US": "CMIT Update Reviewer"}', 5, 0, NOW())
ON DUPLICATE KEY UPDATE role_name = VALUES(role_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_role (id, role_id, template_id, role_name, `order`, is_deleted, created_at) 
VALUES ('f403f9c0-896c-48d7-883d-8da9eb003215', 'cmit_pm', @template_id, '{"zh-CN": "CMIT 更新项目经理", "en-US": "CMIT Update Project Manager"}', 6, 0, NOW())
ON DUPLICATE KEY UPDATE role_name = VALUES(role_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_role (id, role_id, template_id, role_name, `order`, is_deleted, created_at) 
VALUES ('24b0a9d9-d0f1-4dd3-b9b4-350e390e8fa9', 'cmit_doc_reviewer', @template_id, '{"zh-CN": "CMIT 更新说明审核者", "en-US": "CMIT Update Documentation Reviewer"}', 7, 0, NOW())
ON DUPLICATE KEY UPDATE role_name = VALUES(role_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_role (id, role_id, template_id, role_name, `order`, is_deleted, created_at) 
VALUES ('d9700b6a-ed79-406a-a1c3-c136bf538778', 'cmit_publisher', @template_id, '{"zh-CN": "CMIT 更新发布者", "en-US": "CMIT Update Publisher"}', 8, 0, NOW())
ON DUPLICATE KEY UPDATE role_name = VALUES(role_name), `order` = VALUES(`order`), updated_at = NOW();

-- ============================================
-- 3. 创建阶段
-- ============================================

INSERT INTO swimlane_stage (id, stage_id, template_id, stage_name, `order`, is_deleted, created_at) 
VALUES ('47413c9f-45a4-4f2f-bd27-99d2c070111e', 'prep', @template_id, '{"zh-CN": "研发测试准备", "en-US": "Preparation for R&D Testing"}', 1, 0, NOW())
ON DUPLICATE KEY UPDATE stage_name = VALUES(stage_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_stage (id, stage_id, template_id, stage_name, `order`, is_deleted, created_at) 
VALUES ('e4c371a3-33f0-44e0-a40b-d88a8f6d14b7', 'ms_test', @template_id, '{"zh-CN": "MS 更新测试", "en-US": "Microsoft Update Testing"}', 2, 0, NOW())
ON DUPLICATE KEY UPDATE stage_name = VALUES(stage_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_stage (id, stage_id, template_id, stage_name, `order`, is_deleted, created_at) 
VALUES ('f6a426f3-076d-49d0-960a-0ab259fa6442', 'cmit_test', @template_id, '{"zh-CN": "CMIT 更新测试", "en-US": "CMIT Update Testing"}', 3, 0, NOW())
ON DUPLICATE KEY UPDATE stage_name = VALUES(stage_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_stage (id, stage_id, template_id, stage_name, `order`, is_deleted, created_at) 
VALUES ('1d269a7a-e023-40e8-9bbb-15a30d684f0a', 'report', @template_id, '{"zh-CN": "报告阶段", "en-US": "Reporting"}', 4, 0, NOW())
ON DUPLICATE KEY UPDATE stage_name = VALUES(stage_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_stage (id, stage_id, template_id, stage_name, `order`, is_deleted, created_at) 
VALUES ('e186cbac-6cf6-433a-826c-749fdaf83f3a', 'review', @template_id, '{"zh-CN": "审核阶段", "en-US": "Review"}', 5, 0, NOW())
ON DUPLICATE KEY UPDATE stage_name = VALUES(stage_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_stage (id, stage_id, template_id, stage_name, `order`, is_deleted, created_at) 
VALUES ('a9c4bc8a-9b20-41a3-b309-7d486f8c9882', 'release', @template_id, '{"zh-CN": "发布阶段", "en-US": "Release"}', 6, 0, NOW())
ON DUPLICATE KEY UPDATE stage_name = VALUES(stage_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_stage (id, stage_id, template_id, stage_name, `order`, is_deleted, created_at) 
VALUES ('4b239d8e-6a97-4003-b5ed-b83af09ed43c', 'post_release', @template_id, '{"zh-CN": "发布后", "en-US": "Post Release"}', 7, 0, NOW())
ON DUPLICATE KEY UPDATE stage_name = VALUES(stage_name), `order` = VALUES(`order`), updated_at = NOW();

-- ============================================
-- 4. 创建分支
-- ============================================

INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('c5bfc2e0-37cf-4375-95e8-fa0fb2efc202', 'prep_plan', @template_id, 'prep', '{"zh-CN": "方案与用例", "en-US": "Plan and Test Cases"}', 1, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('019ab06f-74c5-4514-8a14-8c6f769e2151', 'prep_env', @template_id, 'prep', '{"zh-CN": "测试环境", "en-US": "Test Environment"}', 2, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('f3726112-b48f-487a-bce6-8cdbf5ea1098', 'prep_dev', @template_id, 'prep', '{"zh-CN": "开发环境", "en-US": "Development Environment"}', 3, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('ca0d2c14-2eef-44e0-8e3c-f2dca0c3734e', 'prep_data', @template_id, 'prep', '{"zh-CN": "环境与数据准备", "en-US": "Environment and Data Preparation"}', 4, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('8d9d8cbb-72c6-48bb-a1ef-10fce3933d83', 'ms_release_notice', @template_id, 'ms_test', '{"zh-CN": "微软发布与通知", "en-US": "Microsoft Release and Notice"}', 1, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('2eb2db49-cd2e-4f7b-a031-9379ca0abf10', 'ms_pretest', @template_id, 'ms_test', '{"zh-CN": "MS 预测试", "en-US": "Microsoft Pre-test"}', 2, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('0db43b01-c6ee-4cfe-9c9a-481040f53a9e', 'ms_build', @template_id, 'ms_test', '{"zh-CN": "CMIT 构建与提测", "en-US": "CMIT Build and Submission"}', 3, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('9dedd1de-9d84-4657-8978-7e6a9359931e', 'ms_issue', @template_id, 'ms_test', '{"zh-CN": "问题分析", "en-US": "Issue Analysis"}', 4, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('05a80946-a717-4ffe-9b11-99c39486d089', 'ms_doc', @template_id, 'ms_test', '{"zh-CN": "预发布说明", "en-US": "Pre-release Documentation"}', 5, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('cb9da5e5-cc83-430c-a6c2-fe62a804bf11', 'cmit_execute', @template_id, 'cmit_test', '{"zh-CN": "CMIT 验证", "en-US": "CMIT Validation"}', 1, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('38f94ba6-5d77-426d-b57b-04c2656522ee', 'cmit_issue', @template_id, 'cmit_test', '{"zh-CN": "测试问题分析", "en-US": "Testing Issue Analysis"}', 2, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('0ecc98fe-71fb-4e19-bba1-490b3e5bd1f1', 'cmit_preload', @template_id, 'cmit_test', '{"zh-CN": "预下载", "en-US": "Pre-download"}', 3, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('80122e9a-7d4d-49bc-9ddd-550746343620', 'report_main', @template_id, 'report', '{"zh-CN": "测试报告", "en-US": "Test Reporting"}', 1, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('bc49f6db-6e6e-4f4f-9301-20356a576b59', 'report_check', @template_id, 'report', '{"zh-CN": "发布检查", "en-US": "Release Check"}', 2, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('3ade1802-8114-49ab-9fef-2f9ba98d341b', 'review_doc', @template_id, 'review', '{"zh-CN": "文档核对与提交", "en-US": "Document Verification and Submission"}', 1, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('099e8b66-8e69-4d3f-84ca-6568fe4a26f0', 'review_release', @template_id, 'review', '{"zh-CN": "发布审核", "en-US": "Release Review"}', 2, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('51e820de-7243-4c6b-bbfb-440c5350b47f', 'review_notice', @template_id, 'review', '{"zh-CN": "发布通知与沟通", "en-US": "Release Notification and Communication"}', 3, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('08dd51c8-4984-47e2-990c-0186d4998915', 'release_main', @template_id, 'release', '{"zh-CN": "正式发布", "en-US": "Formal Release"}', 1, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('92bed2a4-6960-4e4c-89eb-759f2abece67', 'post_observe', @template_id, 'post_release', '{"zh-CN": "发布观察", "en-US": "Release Observation"}', 1, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();


INSERT INTO swimlane_branch (id, branch_id, template_id, stage_id, branch_name, `order`, is_deleted, created_at) 
VALUES ('0001b910-13a2-4ec1-898a-574088fdbeca', 'post_backup', @template_id, 'post_release', '{"zh-CN": "数据备份", "en-US": "Data Backup"}', 2, 0, NOW())
ON DUPLICATE KEY UPDATE branch_name = VALUES(branch_name), `order` = VALUES(`order`), updated_at = NOW();

-- ============================================
-- 5. 创建产出物
-- ============================================

INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('746f985b-b893-4025-bc79-99791ca5399b', 'artifact_test_plan_draft', @template_id, '{"zh-CN": "测试方案初稿", "en-US": "Initial Test Plan"}', 'document', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('f2b903cd-2dbf-4e5f-bc7a-a11073ad2a3b', 'artifact_test_cases', @template_id, '{"zh-CN": "测试用例", "en-US": "Test Cases"}', 'document', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('0dac1c67-7516-4afd-bec4-0a9dda38906b', 'artifact_test_environment', @template_id, '{"zh-CN": "测试环境", "en-US": "Test Environment"}', 'environment', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('423ab257-a7bb-47e0-acee-1f4134cd567a', 'artifact_development_environment', @template_id, '{"zh-CN": "开发环境", "en-US": "Development Environment"}', 'environment', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('21a83ad7-381f-4a3f-ae0e-e6700a38eb99', 'artifact_uc_actual_data', @template_id, '{"zh-CN": "UC 实际数据", "en-US": "UC Actual Data"}', 'data', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('a4423911-c9ca-48c3-b5d0-377395f586ca', 'artifact_ms_pretest_result', @template_id, '{"zh-CN": "MS 更新预测试结果", "en-US": "Microsoft Pre-test Result"}', 'report', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('73bfb2ea-883c-40ab-9699-762c1a3a4eb8', 'artifact_cmit_test_request', @template_id, '{"zh-CN": "CMIT 更新提测申请", "en-US": "CMIT Update Submission Request"}', 'document', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('68e1d4c2-39a1-464a-83f8-d09a16bc52f8', 'artifact_issue_analysis_result', @template_id, '{"zh-CN": "问题分析结果", "en-US": "Issue Analysis Result"}', 'report', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('4a51c78f-35de-4240-9069-04b4ae371660', 'artifact_release_note_draft', @template_id, '{"zh-CN": "发布说明初稿", "en-US": "Release Note Draft"}', 'document', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('452c18f5-0cb2-4e96-8d7c-73d0a85b037f', 'artifact_cmit_test_result', @template_id, '{"zh-CN": "CMIT 更新测试结果", "en-US": "CMIT Update Test Result"}', 'report', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('a0d5b837-21a1-4002-9c69-7a3347f72837', 'artifact_test_report', @template_id, '{"zh-CN": "测试报告", "en-US": "Test Report"}', 'report', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('73d6c982-407d-4261-ad10-4354a0faf47f', 'artifact_release_approval', @template_id, '{"zh-CN": "同意发布结论", "en-US": "Release Approval Conclusion"}', 'record', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('529f8d20-d513-4c5b-8682-f16f43648407', 'artifact_observation_result', @template_id, '{"zh-CN": "观察结果", "en-US": "Observation Result"}', 'report', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();


INSERT INTO swimlane_artifact (id, artifact_id, template_id, artifact_name, artifact_type, is_deleted, created_at) 
VALUES ('15256982-e118-4761-8832-6f34c0abd21a', 'artifact_backup_data', @template_id, '{"zh-CN": "数据备份", "en-US": "Data Backup"}', 'data', 0, NOW())
ON DUPLICATE KEY UPDATE artifact_name = VALUES(artifact_name), artifact_type = VALUES(artifact_type), updated_at = NOW();

-- ============================================
-- 6. 创建节点 (共 41 个)
-- ============================================

INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('db8ace62-28b2-4bc6-971b-a660ba7e3a0a', 'node_prep_plan_casewrite', @template_id, 'cmit_test_owner', 'prep', 'prep_plan', 'task', '{"zh-CN": "方案初稿和用例撰写", "en-US": "Draft Initial Plan and Write Test Cases"}', '["artifact_test_plan_draft", "artifact_test_cases"]', 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('4e72f1af-6c7c-400a-9b34-0e9638c82abc', 'node_prep_build_env', @template_id, 'cmit_tester', 'prep', 'prep_env', 'task', '{"zh-CN": "搭建测试环境", "en-US": "Build Test Environment"}', '["artifact_test_environment"]', 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('542f7218-0375-4e23-9e90-ae03cd917b0e', 'node_prep_server_maintenance', @template_id, 'cmit_dev', 'prep', 'prep_dev', 'task', '{"zh-CN": "服务器自动维护", "en-US": "Enable Server Auto-maintenance"}', '["artifact_development_environment"]', 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('9289870d-f8ad-4337-838f-6b0ab14e47b8', 'node_prep_env_self_check', @template_id, 'cmit_publisher', 'prep', 'prep_data', 'task', '{"zh-CN": "环境自检", "en-US": "Perform Environment Self-check"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('becc0b8e-2c35-46fc-8a0a-49be34ac05bc', 'node_prep_uc_data_generate', @template_id, 'cmit_publisher', 'prep', 'prep_data', 'task', '{"zh-CN": "UC 数据生成", "en-US": "Generate UC Data"}', '["artifact_uc_actual_data"]', 2, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('2a15d38b-c980-45a1-aff0-7f2ed967caa0', 'node_ms_package_release', @template_id, 'ms', 'ms_test', 'ms_release_notice', 'milestone', '{"zh-CN": "微软更新包发布", "en-US": "Microsoft Update Package Release"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('c603b62b-3454-4f23-9ef2-c8b70238a5ec', 'node_ms_release_notice', @template_id, 'cmit_pm', 'ms_test', 'ms_release_notice', 'task', '{"zh-CN": "MS 更新发布通知", "en-US": "Microsoft Update Release Notice"}', NULL, 2, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('d8839709-6619-427a-99c5-0a9de47af36b', 'node_ms_pretest_apply', @template_id, 'cmit_publisher', 'ms_test', 'ms_release_notice', 'task', '{"zh-CN": "发布预测试和说明预申请", "en-US": "Pre-test and Pre-apply Release Notes"}', NULL, 3, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('caed9904-204e-4a79-a136-b0dc3e99f451', 'node_ms_finalize_test_plan', @template_id, 'cmit_test_owner', 'ms_test', 'ms_pretest', 'task', '{"zh-CN": "测试方案定稿", "en-US": "Finalize Test Plan"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('a763d778-1b3f-4790-a0b9-f2f67356187d', 'node_ms_pretest', @template_id, 'cmit_tester', 'ms_test', 'ms_pretest', 'task', '{"zh-CN": "MS 更新预测试", "en-US": "Run Microsoft Update Pre-test"}', '["artifact_ms_pretest_result"]', 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('2314eefe-1b58-4be1-8e3c-5bb4008892ff', 'node_ms_analyze_result', @template_id, 'cmit_test_owner', 'ms_test', 'ms_pretest', 'task', '{"zh-CN": "测试结果分析_测试负责人", "en-US": "Analyze Test Result_Owner"}', NULL, 2, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('e86ee1bd-5e5e-4327-87b2-a52f5db71aec', 'node_ms_decide_normal', @template_id, 'cmit_test_owner', 'ms_test', 'ms_pretest', 'decision', '{"zh-CN": "MS 更新是否正常", "en-US": "Is MS Update Normal?"}', NULL, 3, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('fc3eb095-ead8-454d-9497-0344649b24ed', 'node_ms_cmit_make', @template_id, 'cmit_dev', 'ms_test', 'ms_build', 'task', '{"zh-CN": "CMIT 更新制作", "en-US": "Build CMIT Update"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('095fabe2-c947-431f-9a9b-3aab6a121339', 'node_ms_cmit_validate', @template_id, 'cmit_dev', 'ms_test', 'ms_build', 'task', '{"zh-CN": "CMIT 更新验证", "en-US": "Validate CMIT Update"}', NULL, 2, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('c10d5231-74ea-474a-94d5-ae7fff8722a9', 'node_ms_cmit_pretest_submit', @template_id, 'cmit_dev', 'ms_test', 'ms_build', 'task', '{"zh-CN": "CMIT 更新提测", "en-US": "Submit CMIT Update for Testing"}', '["artifact_cmit_test_request"]', 3, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('913ec417-50c7-4112-8f95-cc10f80eb6da', 'node_ms_issue_analysis_reviewer', @template_id, 'cmit_reviewer', 'ms_test', 'ms_issue', 'task', '{"zh-CN": "MS 更新问题分析_审核者", "en-US": "MS Update Issue Analysis_Reviewer"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('1ea5f89e-e34b-4b39-9610-34532593c162', 'node_ms_issue_analysis_pm', @template_id, 'cmit_pm', 'ms_test', 'ms_issue', 'task', '{"zh-CN": "MS 更新问题分析_项目经理", "en-US": "Project-level MS Update Issue Analysis_PM"}', '["artifact_issue_analysis_result"]', 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('36adc646-47e3-4d70-a5f5-e6a63e0cc79b', 'node_ms_prerelease_doc_review', @template_id, 'cmit_doc_reviewer', 'ms_test', 'ms_doc', 'review', '{"zh-CN": "预发布说明审核", "en-US": "Review Pre-release Notes"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('f6c78483-72fe-4cc7-a08e-be70d6622b2c', 'node_ms_doc_publish_decision', @template_id, 'cmit_doc_reviewer', 'ms_test', 'ms_doc', 'decision', '{"zh-CN": "更新包说明可发布", "en-US": "Update Package Notes Ready for Release"}', '["artifact_release_note_draft"]', 2, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('967e6cb7-0306-4a3d-95bb-bf021ebf60fb', 'node_cmit_predownload_notice', @template_id, 'cmit_pm', 'cmit_test', 'cmit_execute', 'task', '{"zh-CN": "CMIT 更新预下载通知", "en-US": "Notify CMIT Update Pre-download"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('4baa1ab0-fb2b-4975-95f1-22cd1319c0ff', 'node_cmit_predownload', @template_id, 'cmit_publisher', 'cmit_test', 'cmit_preload', 'task', '{"zh-CN": "CMIT 更新预下载", "en-US": "Perform CMIT Update Pre-download"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('6aff28d7-8eb4-48a5-b2b9-d29478802597', 'node_cmit_update_test', @template_id, 'cmit_tester', 'cmit_test', 'cmit_execute', 'task', '{"zh-CN": "CMIT 更新测试", "en-US": "Run CMIT Update Test"}', '["artifact_cmit_test_result"]', 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('e322365e-4552-481c-bff0-35558462bef4', 'node_cmit_analyze_result', @template_id, 'cmit_test_owner', 'cmit_test', 'cmit_execute', 'task', '{"zh-CN": "测试结果分析_测试负责人", "en-US": "Analyze CMIT Test Result_Owner"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('d012c39b-8012-4588-9280-87c023e22578', 'node_cmit_decide_normal', @template_id, 'cmit_test_owner', 'cmit_test', 'cmit_execute', 'decision', '{"zh-CN": "CMIT 更新是否正常", "en-US": "Is CMIT Update Normal?"}', NULL, 2, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('30f8485a-215d-4fdd-bb37-7fd868b361c2', 'node_cmit_issue_analysis_reviewer', @template_id, 'cmit_reviewer', 'cmit_test', 'cmit_issue', 'task', '{"zh-CN": "CMIT 更新问题分析_审核者", "en-US": "Analyze CMIT Update Testing Issue_Reviewer"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('35d64d59-cb0f-4920-b430-2187e5e5f081', 'node_cmit_issue_analysis_pm', @template_id, 'cmit_pm', 'cmit_test', 'cmit_issue', 'task', '{"zh-CN": "CMIT 更新问题分析_项目经理", "en-US": "Project-level CMIT Update Issue Analysis_PM"}', '["artifact_issue_analysis_result"]', 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('a387cdbc-dd99-4bfa-9d67-6f6a195d3bae', 'node_report_write', @template_id, 'cmit_test_owner', 'report', 'report_main', 'task', '{"zh-CN": "填写测试报告", "en-US": "Write Test Report"}', '["artifact_test_report"]', 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('76645808-9cfe-4b40-b460-cebbbac28bea', 'node_report_publish', @template_id, 'cmit_test_owner', 'report', 'report_main', 'task', '{"zh-CN": "测试报告发布", "en-US": "Publish Test Report"}', NULL, 2, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('1f5e61bc-a7c8-4dd4-9427-ab5f42640143', 'node_report_check_work', @template_id, 'cmit_publisher', 'report', 'report_check', 'task', '{"zh-CN": "发布检查工作", "en-US": "Perform Release Check Work"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('b200d495-7c40-483f-9f40-a85e02edc859', 'node_review_verify_report', @template_id, 'cmit_pm', 'review', 'review_doc', 'review', '{"zh-CN": "测试报告核对", "en-US": "Verify Test Report"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('a5baa9d4-6091-4ed7-bae2-8a35a4d84284', 'node_review_submit', @template_id, 'cmit_pm', 'review', 'review_doc', 'task', '{"zh-CN": "提交报告审核", "en-US": "Submit Report for Review"}', NULL, 2, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('d811a76d-f47a-4e19-a85b-82175178d7c7', 'node_review_release_audit', @template_id, 'cmit_reviewer', 'review', 'review_release', 'review', '{"zh-CN": "审核是否发布", "en-US": "Review Whether to Release"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('b2610a64-6b8f-41e2-924b-ea1bd561f929', 'node_review_release_decision', @template_id, 'cmit_reviewer', 'review', 'review_release', 'decision', '{"zh-CN": "同意发布", "en-US": "Approve Release"}', '["artifact_release_approval"]', 2, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('b653e9e0-c9b9-46de-98e7-ae9b879077ef', 'node_review_update_notice', @template_id, 'cmit_pm', 'review', 'review_notice', 'task', '{"zh-CN": "更新发布通知", "en-US": "Send Update Release Notice"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('c5ee5ac2-5ce7-4bed-9c72-1dbf6b9dd494', 'node_review_department_sync', @template_id, 'cmit_pm', 'review', 'review_notice', 'task', '{"zh-CN": "各部门通知和后续沟通", "en-US": "Notify Departments and Follow Up"}', NULL, 2, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('2b4e1efb-06c4-4909-949a-dce86794a342', 'node_review_ms_issue_process', @template_id, 'cmit_pm', 'review', 'review_notice', 'milestone', '{"zh-CN": "微软更新问题处理流程", "en-US": "Microsoft Update Issue Handling Flow"}', NULL, 3, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('2da5cf55-c5ae-48b3-9368-cd0c3d7650ef', 'node_release_online_offline', @template_id, 'cmit_publisher', 'release', 'release_main', 'task', '{"zh-CN": "离线、在线发布", "en-US": "Perform Offline and Online Release"}', NULL, 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('ed242817-e56f-48f3-9fb8-bc480d5f0e22', 'node_release_notify_customer', @template_id, 'cmit_publisher', 'release', 'release_main', 'task', '{"zh-CN": "通知客户", "en-US": "Notify Customers"}', NULL, 2, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('f5bd9550-ad5d-4182-8842-c2d57ffd9ad5', 'node_release_package_publish', @template_id, 'cmit_publisher', 'release', 'release_main', 'milestone', '{"zh-CN": "CMIT 更新包发布", "en-US": "CMIT Update Package Release"}', NULL, 3, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('ad529203-fa9d-4ca0-a3ce-5f68f042d21d', 'node_post_observe_release', @template_id, 'cmit_publisher', 'post_release', 'post_observe', 'task', '{"zh-CN": "观察发布情况", "en-US": "Observe Release Status"}', '["artifact_observation_result"]', 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();


INSERT INTO swimlane_node (id, node_id, template_id, role_id, stage_id, branch_id, node_type, title, output_ids, `order`, is_deleted, created_at) 
VALUES ('a4680a34-de0d-41b3-baa9-98d690ce8a1b', 'node_post_backup_data', @template_id, 'cmit_tester', 'post_release', 'post_backup', 'task', '{"zh-CN": "测试数据备份", "en-US": "Test Data Backup"}', '["artifact_backup_data"]', 1, 0, NOW())
ON DUPLICATE KEY UPDATE title = VALUES(title), role_id = VALUES(role_id), stage_id = VALUES(stage_id), branch_id = VALUES(branch_id), updated_at = NOW();

-- ============================================
-- 7. 创建边 (共 50 条)
-- ============================================

INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('a09473bd-47d3-4457-b434-1b5edae117da', 'edge_prep_1', @template_id, 'node_prep_plan_casewrite', 'node_ms_finalize_test_plan', 'handoff', '{"zh-CN": "方案初稿进入 MS 测试阶段", "en-US": "Plan draft moves into Microsoft testing"}', NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('ab62e253-3745-4dd0-9f56-784009e15b66', 'edge_prep_2', @template_id, 'node_prep_build_env', 'node_ms_pretest', 'dependency', '{"zh-CN": "依赖测试环境", "en-US": "Depends on the test environment"}', NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('64274849-63a8-4acb-9a21-49fe47df3a8a', 'edge_prep_3', @template_id, 'node_prep_server_maintenance', 'node_ms_cmit_make', 'dependency', '{"zh-CN": "依赖开发环境", "en-US": "Depends on the development environment"}', NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('2d92cff6-f935-415a-84c7-e1d079404bb9', 'edge_prep_4', @template_id, 'node_prep_env_self_check', 'node_prep_uc_data_generate', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('b8c820f6-d430-4a5f-8405-88dea978ddba', 'edge_prep_5', @template_id, 'node_prep_uc_data_generate', 'node_cmit_update_test', 'sequence', '{"zh-CN": "提供 UC 实际数据", "en-US": "Provide UC actual data"}', 'right', 'right', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('9c325c9f-6016-4c1b-bab4-2cc4cb6f1aeb', 'edge_ms_1', @template_id, 'node_ms_package_release', 'node_ms_release_notice', 'sequence', NULL, NULL, 'left', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('0c96285e-0b8b-4da3-a25d-8aa3ead7c035', 'edge_ms_2', @template_id, 'node_ms_package_release', 'node_ms_pretest', 'handoff', '{"zh-CN": "微软更新包进入预测试", "en-US": "Microsoft package enters pre-test"}', NULL, 'top', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('ca45cfe3-9da0-4953-8096-2620f4e3461e', 'edge_ms_3', @template_id, 'node_ms_package_release', 'node_ms_cmit_make', 'handoff', '{"zh-CN": "同步进入 CMIT 构建", "en-US": "Move into CMIT build in parallel"}', NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('f848c580-dc03-4145-94bd-f7b52e5e32d7', 'edge_ms_4', @template_id, 'node_ms_release_notice', 'node_ms_finalize_test_plan', 'sequence', NULL, 'bottom', 'top', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('912c4cf4-511a-478b-bcbe-e226a10df032', 'edge_ms_4b', @template_id, 'node_ms_pretest_apply', 'node_ms_prerelease_doc_review', 'sequence', NULL, 'left', 'top', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('ea98cb63-1079-4eb5-ade3-bc6911733d58', 'edge_ms_5', @template_id, 'node_ms_finalize_test_plan', 'node_ms_pretest', 'sequence', NULL, 'right', 'left', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('43293b72-9800-415a-9d1c-41fd48c87ad1', 'edge_ms_6', @template_id, 'node_ms_pretest', 'node_ms_analyze_result', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('8f4d8b61-b0d3-4208-a5ee-72ccfd17c42d', 'edge_ms_7', @template_id, 'node_ms_analyze_result', 'node_ms_decide_normal', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('d42c39b8-91fd-44f6-8db3-747191a09c40', 'edge_ms_8', @template_id, 'node_ms_cmit_make', 'node_ms_cmit_validate', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('8636008d-b3c5-4c73-996a-66311e364cae', 'edge_ms_9', @template_id, 'node_ms_cmit_validate', 'node_ms_cmit_pretest_submit', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('be07afb0-2d1e-4f7e-8e87-1351581210eb', 'edge_ms_10', @template_id, 'node_ms_prerelease_doc_review', 'node_ms_doc_publish_decision', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('8fe48801-5f02-45cc-b731-f844362e4142', 'edge_ms_11', @template_id, 'node_ms_decide_normal', 'node_cmit_analyze_result', 'handoff', '{"zh-CN": "是（正常）", "en-US": "Yes (Normal)"}', NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('55fa83bd-d08c-4437-9b6c-0399f2d79d3a', 'edge_ms_12', @template_id, 'node_ms_decide_normal', 'node_ms_issue_analysis_reviewer', 'feedback', '{"zh-CN": "否（异常）", "en-US": "No (Abnormal)"}', NULL, 'top', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('47aba7e2-d364-4f53-8ef6-786f5833f7f3', 'edge_ms_13', @template_id, 'node_ms_decide_normal', 'node_ms_issue_analysis_pm', 'feedback', NULL, NULL, 'top', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('b4b75f38-3943-4bba-a6a8-70e3778da3fd', 'edge_ms_14', @template_id, 'node_ms_issue_analysis_pm', 'node_ms_cmit_make', 'feedback', '{"zh-CN": "分析后返回开发修正", "en-US": "Return to development for correction"}', 'left', 'right', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('9d55382d-5dd7-4587-ba37-89537f356974', 'edge_ms_15', @template_id, 'node_ms_doc_publish_decision', 'node_release_online_offline', 'dependency', '{"zh-CN": "形成发布说明初稿", "en-US": "Generate release note draft"}', 'left', 'left', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('40c66d78-e634-455e-8831-8d38fe2a51a5', 'edge_ms_16', @template_id, 'node_ms_doc_publish_decision', 'node_ms_pretest_apply', 'feedback', '{"zh-CN": "否（重新申请）", "en-US": "No (Re-apply)"}', 'right', 'bottom', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('2bbf4de7-163c-4a5c-8547-fa33df06bb82', 'edge_cmit_1', @template_id, 'node_cmit_predownload_notice', 'node_cmit_predownload', 'handoff', NULL, 'right', 'top', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('e421a5f2-bf42-4ebd-a830-e6904c22c38f', 'edge_cmit_2', @template_id, 'node_ms_cmit_pretest_submit', 'node_cmit_update_test', 'handoff', '{"zh-CN": "提测通过，进入 CMIT 测试", "en-US": "Submission accepted, enter CMIT testing"}', 'bottom', 'right', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('ab991093-31c4-4375-8093-92a776b3ebea', 'edge_cmit_3', @template_id, 'node_ms_cmit_pretest_submit', 'node_cmit_predownload_notice', 'sequence', '{"zh-CN": "提测通过，通知预下载", "en-US": "Submission accepted, notify pre-download"}', 'bottom', 'top', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('5ad663aa-4b48-4092-ae6b-25f81dafdc62', 'edge_cmit_4', @template_id, 'node_cmit_predownload', 'node_report_check_work', 'dependency', '{"zh-CN": "支持后续发布检查", "en-US": "Supports later release checks"}', NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('58197f3e-3ade-4dc1-ad92-4ad6f875bc0c', 'edge_cmit_5', @template_id, 'node_cmit_update_test', 'node_cmit_analyze_result', 'sequence', NULL, 'left', 'right', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('929cf21c-6ab5-4559-b71d-dc9f2a38ca0d', 'edge_cmit_6', @template_id, 'node_cmit_analyze_result', 'node_cmit_decide_normal', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('d834d7b7-81fe-4c23-a189-56217fa38590', 'edge_cmit_7', @template_id, 'node_cmit_decide_normal', 'node_report_write', 'handoff', '{"zh-CN": "正常，进入报告阶段", "en-US": "Normal, proceed to reporting"}', NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('6215db08-9ef5-4e86-bfa5-a7a4315aa5c9', 'edge_cmit_8', @template_id, 'node_cmit_decide_normal', 'node_cmit_issue_analysis_reviewer', 'feedback', '{"zh-CN": "否（异常）", "en-US": "No (Abnormal)"}', NULL, 'top', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('861af1d1-55cb-4c68-8b2c-82a6b707952d', 'edge_cmit_9', @template_id, 'node_cmit_issue_analysis_reviewer', 'node_cmit_issue_analysis_pm', 'sequence', NULL, 'right', 'left', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('03d4dffc-98bd-4a44-b5c3-f39cf4f0ab16', 'edge_cmit_10', @template_id, 'node_cmit_issue_analysis_pm', 'node_report_write', 'feedback', '{"zh-CN": "分析结果进入测试报告阶段", "en-US": "Analysis results enter the test report phase"}', 'bottom', 'right', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('d4d4d741-1c07-4f4d-83be-45d63db47413', 'edge_cmit_11', @template_id, 'node_cmit_issue_analysis_reviewer', 'node_report_write', 'feedback', '{"zh-CN": "异常转报告", "en-US": "Issue to Report"}', NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('bcc33f3d-a719-42d3-b2fe-736ee59e5c11', 'edge_cmit_12', @template_id, 'node_cmit_decide_normal', 'node_ms_issue_analysis_pm', 'feedback', '{"zh-CN": "否（异常）", "en-US": "No (Abnormal)"}', NULL, 'top', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('04b58c85-9d6b-4ddb-9ec8-c4c40997ee00', 'edge_report_1', @template_id, 'node_report_write', 'node_report_publish', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('64c58a48-63a5-46f3-8419-bad8a7ae6cdc', 'edge_report_3', @template_id, 'node_report_publish', 'node_review_verify_report', 'handoff', NULL, 'bottom', 'left', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('75d9ddf0-3fca-4846-b560-f713d9e0c193', 'edge_report_4', @template_id, 'node_report_check_work', 'node_release_online_offline', 'sequence', '{"zh-CN": "发布检查完成，进入发布", "en-US": "Release check complete, proceed to release"}', NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('64d89a39-8970-4a01-a159-5899b330a6bf', 'edge_review_1', @template_id, 'node_review_verify_report', 'node_review_submit', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('98d3c27d-0516-498e-a9a5-c97b31be5ea5', 'edge_review_2', @template_id, 'node_review_submit', 'node_review_release_audit', 'handoff', NULL, 'bottom', 'right', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('e4c1b004-69f2-41be-b267-2c606c7f5353', 'edge_review_3', @template_id, 'node_review_release_audit', 'node_review_release_decision', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('051b7c26-07da-429c-940c-232afc7c64f8', 'edge_review_4', @template_id, 'node_review_release_decision', 'node_review_update_notice', 'handoff', '{"zh-CN": "同意发布", "en-US": "Approved for release"}', 'right', 'left', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('df4f187b-7a9e-4d4b-8258-48cfac08fb85', 'edge_review_5', @template_id, 'node_review_release_decision', 'node_review_department_sync', 'feedback', '{"zh-CN": "不同意发布，进入微软更新问题处理流程", "en-US": "Release not approved，Enter Microsoft update issue handling flow"}', 'bottom', 'left', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('25fefd73-a5a3-4e06-a871-24c0eefec73d', 'edge_review_7', @template_id, 'node_review_department_sync', 'node_review_ms_issue_process', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('4ba72d1f-6268-4527-92a4-ea3f1f90a5d0', 'edge_review_9', @template_id, 'node_review_update_notice', 'node_release_online_offline', 'sequence', '{"zh-CN": "通知 CMIT 更新发布", "en-US": "Notify CMIT update to release"}', 'right', 'top', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('31a3f769-fa0e-4177-b06b-744729f9cceb', 'edge_release_1', @template_id, 'node_release_online_offline', 'node_release_notify_customer', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('940b1006-22b5-48f3-9790-c85bd5da0411', 'edge_release_2', @template_id, 'node_release_notify_customer', 'node_release_package_publish', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('d74ebcb9-77d1-4581-a63d-1d054392cf46', 'edge_post_1', @template_id, 'node_release_package_publish', 'node_post_observe_release', 'sequence', NULL, NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('8070dadc-5687-4001-aa53-a4095a7fe60a', 'edge_post_2', @template_id, 'node_cmit_update_test', 'node_post_backup_data', 'sequence', '{"zh-CN": "发布完成后进行备份", "en-US": "Back up data after release completes"}', 'bottom', 'top', 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('4a4042e4-bb12-4a84-bc5a-d67d38c6cf2b', 'edge_ms_17', @template_id, 'node_ms_issue_analysis_reviewer', 'node_ms_issue_analysis_pm', 'feedback', '{"zh-CN": "异常转报告", "en-US": "Issue to Report"}', NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();


INSERT INTO swimlane_edge (id, edge_id, template_id, from_node_id, to_node_id, edge_type, label, source_side, target_side, is_deleted, created_at) 
VALUES ('86efbd0c-fde6-4560-b9e0-0cf4e0e0d51f', 'edge_ms_18', @template_id, 'node_ms_issue_analysis_pm', 'node_report_write', 'feedback', '{"zh-CN": "异常转报告", "en-US": "Issue to Report"}', NULL, NULL, 0, NOW())
ON DUPLICATE KEY UPDATE edge_type = VALUES(edge_type), label = VALUES(label), updated_at = NOW();

-- ============================================
-- 8. 更新项目关联
-- ============================================

INSERT INTO project_swimlane (id, project_id, template_id, version, is_active, is_deleted, created_at) 
SELECT 'cc594e5e-b906-4392-a288-2ae7b15129e6', @project_id, @template_id, '1.1.0', 1, 0, NOW()
WHERE NOT EXISTS (
    SELECT 1 FROM project_swimlane 
    WHERE project_id = @project_id AND template_id = @template_id
);

-- ============================================
-- 9. 统计信息
-- ============================================
SELECT '泳道图数据导入完成' AS result;
SELECT CONCAT('模板: ', @template_id) AS info;
SELECT CONCAT('角色数: ', (SELECT COUNT(*) FROM swimlane_role WHERE template_id = @template_id)) AS info;
SELECT CONCAT('阶段数: ', (SELECT COUNT(*) FROM swimlane_stage WHERE template_id = @template_id)) AS info;
SELECT CONCAT('分支数: ', (SELECT COUNT(*) FROM swimlane_branch WHERE template_id = @template_id)) AS info;
SELECT CONCAT('节点数: ', (SELECT COUNT(*) FROM swimlane_node WHERE template_id = @template_id)) AS info;
SELECT CONCAT('边数: ', (SELECT COUNT(*) FROM swimlane_edge WHERE template_id = @template_id)) AS info;