-- 删除与 swimlane_template 相关的表（按依赖顺序）
USE ppm_platform;

SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS node_task_config;
DROP TABLE IF EXISTS task_instance;
DROP TABLE IF EXISTS project_swimlane;
DROP TABLE IF EXISTS swimlane_artifact;
DROP TABLE IF EXISTS swimlane_edge;
DROP TABLE IF EXISTS swimlane_node;
DROP TABLE IF EXISTS swimlane_branch;
DROP TABLE IF EXISTS swimlane_stage;
DROP TABLE IF EXISTS swimlane_role;
DROP TABLE IF EXISTS swimlane_template;

SET FOREIGN_KEY_CHECKS = 1;

SELECT 'Tables dropped successfully' AS status;
