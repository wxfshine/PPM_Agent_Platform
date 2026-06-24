-- ============================================
-- 核心基础数据导入脚本（最终修正版 v4）
-- 修复外键约束：使用正确的 user_id 而不是 email
-- ============================================

USE ppm_platform;

-- ============================================
-- 1. 创建用户 (3个测试账号)
-- 使用 Argon2id 密码哈希
-- ============================================
INSERT INTO user (user_id, user_name, email, password_hash, role_level, is_active, is_deleted, created_at, updated_at) VALUES
('user_wangxf_admin', 'wangxf', 'wangxf@example.com', 
 '$argon2id$v=19$m=65536,t=3,p=4$DoLbMqF7bj9Mu4DPsQcfew$qtGp1GYBC5pFXTkmpas6QuOtVkkKF9lwzu3Ekl/+kl4', 'admin', 1, 0, NOW(), NOW()),
('user_wangxf_pm', 'wangxf_pm', 'wangxf_pm@example.com', 
 '$argon2id$v=19$m=65536,t=3,p=4$XXhvqoJOrrgmwvJZA5T2fg$vxl1ssiso/YUjPX1QKVG+sMYpJX+6zjwokeU2nYGVZY', 'pm', 1, 0, NOW(), NOW()),
('user_wangxf_member', 'wangxf_member', 'wangxf_member@example.com', 
 '$argon2id$v=19$m=65536,t=3,p=4$8oVSxmRIp3mKFlH9K8f3Cg$vPTflHFtJsrh351BcGA+diCKYI/bx0z7fhbOPjTNEOg', 'member', 1, 0, NOW(), NOW())
ON DUPLICATE KEY UPDATE 
    user_name = VALUES(user_name),
    role_level = VALUES(role_level),
    is_active = VALUES(is_active),
    is_deleted = VALUES(is_deleted),
    updated_at = NOW();

-- ============================================
-- 2. 创建项目
-- ============================================
INSERT INTO project (project_id, project_name, project_desc, owner, status, start_date, end_date, created_at, updated_at, is_deleted) VALUES
('cmit_kb_update', 'CMIT KB 更新项目', 
 'CMIT知识库更新管理项目，包含完整的研发、测试、发布流程管理', 
 'wangxf@example.com', 'IN_PROGRESS', '2024-01-01 00:00:00', '2024-12-31 00:00:00', NOW(), NOW(), 0)
ON DUPLICATE KEY UPDATE 
    project_name = VALUES(project_name),
    project_desc = VALUES(project_desc),
    updated_at = NOW();

-- ============================================
-- 3. 设置项目经理 - 使用 user_id 而不是 email
-- ============================================
INSERT INTO project_manager (project_id, user_id, assigned_at, is_primary, is_deleted, created_at, updated_at) VALUES
('cmit_kb_update', 'user_wangxf_admin', NOW(), 1, 0, NOW(), NOW())
ON DUPLICATE KEY UPDATE 
    is_primary = VALUES(is_primary),
    is_deleted = VALUES(is_deleted),
    updated_at = NOW();

-- ============================================
-- 4. 设置项目成员 - 使用 user_id 而不是 email
-- ============================================
INSERT INTO project_member (project_id, user_id, role_in_project, joined_at, is_active, is_deleted, created_at, updated_at) VALUES
('cmit_kb_update', 'user_wangxf_admin', 'admin', NOW(), 1, 0, NOW(), NOW()),
('cmit_kb_update', 'user_wangxf_pm', 'pm', NOW(), 1, 0, NOW(), NOW()),
('cmit_kb_update', 'user_wangxf_member', 'member', NOW(), 1, 0, NOW(), NOW())
ON DUPLICATE KEY UPDATE 
    role_in_project = VALUES(role_in_project),
    is_active = VALUES(is_active),
    is_deleted = VALUES(is_deleted),
    updated_at = NOW();

-- ============================================
-- 5. 关联项目与泳道图模板
-- ============================================
INSERT INTO project_swimlane (id, project_id, template_id, version, is_active, is_deleted, created_at, updated_at) VALUES
('ps_001', 'cmit_kb_update', 'cmit_kb_update_template_01', '1.1.0', 1, 0, NOW(), NOW())
ON DUPLICATE KEY UPDATE 
    version = VALUES(version),
    is_active = VALUES(is_active),
    updated_at = NOW();

-- ============================================
-- 6. 创建月度迭代
-- ============================================
DELETE FROM monthly_iteration WHERE project_id = 'cmit_kb_update';

INSERT INTO monthly_iteration (iteration_id, project_id, iteration_name, iteration_desc, owner, status, start_date, end_date, sprint_number, created_at, updated_at, is_deleted) VALUES
('iter_2024_01', 'cmit_kb_update', '2024年1月迭代', '1月份更新迭代', 'wangxf@example.com', 'IN_PROGRESS', '2024-01-01 00:00:00', '2024-01-31 00:00:00', 1, NOW(), NOW(), 0),
('iter_2024_02', 'cmit_kb_update', '2024年2月迭代', '2月份更新迭代', 'wangxf_pm@example.com', 'NOT_STARTED', '2024-02-01 00:00:00', '2024-02-29 00:00:00', 2, NOW(), NOW(), 0)
ON DUPLICATE KEY UPDATE 
    iteration_name = VALUES(iteration_name),
    status = VALUES(status),
    updated_at = NOW();

-- ============================================
-- 7. 创建流程节点
-- ============================================
DELETE FROM process_node WHERE iteration_id LIKE 'iter_2024_%';

INSERT INTO process_node (node_id, iteration_id, node_name, node_type, sequence, status, plan_start_time, plan_end_time, owner, description, created_at, updated_at, is_deleted) VALUES
-- 1月迭代节点
('node_req_001', 'iter_2024_01', '需求分析', 'REQUIREMENT', 1, 'COMPLETED', '2024-01-01 00:00:00', '2024-01-05 00:00:00', 'wangxf@example.com', '分析本月更新需求', NOW(), NOW(), 0),
('node_dev_001', 'iter_2024_01', '开发实现', 'DEVELOPMENT', 2, 'IN_PROGRESS', '2024-01-05 00:00:00', '2024-01-20 00:00:00', 'wangxf_pm@example.com', '开发更新功能', NOW(), NOW(), 0),
('node_test_001', 'iter_2024_01', '测试验证', 'TESTING', 3, 'NOT_STARTED', '2024-01-20 00:00:00', '2024-01-28 00:00:00', 'wangxf_member@example.com', '测试更新内容', NOW(), NOW(), 0),
('node_release_001', 'iter_2024_01', '发布上线', 'DEPLOYMENT', 4, 'NOT_STARTED', '2024-01-28 00:00:00', '2024-01-31 00:00:00', 'wangxf@example.com', '正式发布更新', NOW(), NOW(), 0),

-- 2月迭代节点
('node_req_002', 'iter_2024_02', '需求分析', 'REQUIREMENT', 1, 'NOT_STARTED', '2024-02-01 00:00:00', '2024-02-05 00:00:00', 'wangxf_pm@example.com', '分析2月更新需求', NOW(), NOW(), 0),
('node_dev_002', 'iter_2024_02', '开发实现', 'DEVELOPMENT', 2, 'NOT_STARTED', '2024-02-05 00:00:00', '2024-02-20 00:00:00', 'wangxf_member@example.com', '开发2月更新功能', NOW(), NOW(), 0)

ON DUPLICATE KEY UPDATE 
    node_name = VALUES(node_name),
    status = VALUES(status),
    updated_at = NOW();

-- ============================================
-- 8. 验证数据
-- ============================================
SELECT '数据导入完成' AS result;

SELECT '用户表' AS table_name, COUNT(*) AS count FROM user
UNION ALL SELECT '项目表', COUNT(*) FROM project
UNION ALL SELECT '项目经理表', COUNT(*) FROM project_manager
UNION ALL SELECT '项目成员表', COUNT(*) FROM project_member
UNION ALL SELECT '项目泳道图表', COUNT(*) FROM project_swimlane
UNION ALL SELECT '月度迭代表', COUNT(*) FROM monthly_iteration
UNION ALL SELECT '流程节点表', COUNT(*) FROM process_node;

-- 查看用户列表
SELECT user_id, user_name, email, role_level, is_active FROM user;

-- 查看项目经理
SELECT project_id, user_id, is_primary FROM project_manager;

-- 查看项目成员
SELECT project_id, user_id, role_in_project FROM project_member;
