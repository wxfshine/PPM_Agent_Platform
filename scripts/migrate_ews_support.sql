-- 迁移脚本：添加 EWS 协议支持字段
-- 幂等设计：仅在字段不存在时添加

-- 添加 ews_server 字段
SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'project_email_config' AND COLUMN_NAME = 'ews_server');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE project_email_config ADD COLUMN ews_server VARCHAR(200) NULL COMMENT ''EWS服务器地址（可选，填写后支持EWS协议读取）''', 'SELECT ''ews_server already exists'' AS status');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 添加 imap_enabled 字段
SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'project_email_config' AND COLUMN_NAME = 'imap_enabled');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE project_email_config ADD COLUMN imap_enabled TINYINT(1) DEFAULT 1 COMMENT ''是否启用IMAP协议''', 'SELECT ''imap_enabled already exists'' AS status');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 添加 ews_enabled 字段
SET @col_exists = (SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'project_email_config' AND COLUMN_NAME = 'ews_enabled');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE project_email_config ADD COLUMN ews_enabled TINYINT(1) DEFAULT 0 COMMENT ''是否启用EWS协议''', 'SELECT ''ews_enabled already exists'' AS status');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 将 imap_server 改为允许 NULL（如果用户只用EWS）
SET @col_exists = (SELECT IS_NULLABLE FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'project_email_config' AND COLUMN_NAME = 'imap_server');
SET @sql = IF(@col_exists = 'NO', 'ALTER TABLE project_email_config MODIFY COLUMN imap_server VARCHAR(200) NULL COMMENT ''IMAP服务器地址（可选）''', 'SELECT ''imap_server already nullable'' AS status');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SELECT 'Migrations completed!' AS status;