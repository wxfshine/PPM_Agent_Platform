-- ============================================================
-- 修复企业邮箱配置表 - 添加缺失字段
-- ============================================================

-- 修复 project_email_config 表
SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'project_email_config' AND column_name = 'id');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE `project_email_config` ADD COLUMN `id` INT NOT NULL AUTO_INCREMENT FIRST, ADD PRIMARY KEY (`id`)', 'SELECT ''id already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'project_email_config' AND column_name = 'created_by');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE `project_email_config` ADD COLUMN `created_by` VARCHAR(50) NULL', 'SELECT ''created_by already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'project_email_config' AND column_name = 'updated_by');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE `project_email_config` ADD COLUMN `updated_by` VARCHAR(50) NULL', 'SELECT ''updated_by already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 修复 email_raw_message 表
SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'email_raw_message' AND column_name = 'id');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE `email_raw_message` ADD COLUMN `id` INT NOT NULL AUTO_INCREMENT FIRST, ADD PRIMARY KEY (`id`)', 'SELECT ''id already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'email_raw_message' AND column_name = 'created_by');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE `email_raw_message` ADD COLUMN `created_by` VARCHAR(50) NULL', 'SELECT ''created_by already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'email_raw_message' AND column_name = 'updated_by');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE `email_raw_message` ADD COLUMN `updated_by` VARCHAR(50) NULL', 'SELECT ''updated_by already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 添加唯一索引
SET @idx_exists = (SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema = DATABASE() AND table_name = 'project_email_config' AND index_name = 'uk_config_id');
SET @sql = IF(@idx_exists = 0, 'ALTER TABLE `project_email_config` ADD UNIQUE KEY `uk_config_id` (`config_id`)', 'SELECT ''uk_config_id already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @idx_exists = (SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema = DATABASE() AND table_name = 'email_raw_message' AND index_name = 'uk_message_id');
SET @sql = IF(@idx_exists = 0, 'ALTER TABLE `email_raw_message` ADD UNIQUE KEY `uk_message_id` (`message_id`)', 'SELECT ''uk_message_id already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SELECT 'Fix completed!' AS 'status';