-- ============================================================
-- 企业邮箱配置功能 - 数据库迁移脚本（修复版）
-- 创建时间: 2026-07-09
-- 功能说明: 支持企业自建邮箱(IMAP)的项目进度数据采集
-- ============================================================

-- ============================================================
-- 1. 创建项目邮箱配置表
-- ============================================================
CREATE TABLE IF NOT EXISTS `project_email_config` (
    `id` INT NOT NULL AUTO_INCREMENT COMMENT 'id',
    `config_id` VARCHAR(50) NOT NULL COMMENT 'config_id',
    `project_id` VARCHAR(50) NOT NULL COMMENT 'project_id',
    `email_address` VARCHAR(200) NOT NULL COMMENT 'email_address',
    `email_password` TEXT NOT NULL COMMENT 'email_password',
    `imap_server` VARCHAR(200) NOT NULL COMMENT 'imap_server',
    `imap_port` INT DEFAULT 993 COMMENT 'imap_port',
    `use_ssl` BOOLEAN DEFAULT TRUE COMMENT 'use_ssl',
    `is_default` BOOLEAN DEFAULT FALSE COMMENT 'is_default',
    `is_active` BOOLEAN DEFAULT TRUE COMMENT 'is_active',
    `is_auto_sync` BOOLEAN DEFAULT FALSE COMMENT 'is_auto_sync',
    `sync_interval_minutes` INT DEFAULT 5 COMMENT 'sync_interval_minutes',
    `last_sync_status` ENUM('idle', 'syncing', 'success', 'failed', 'disabled') DEFAULT 'idle' COMMENT 'last_sync_status',
    `last_sync_time` DATETIME NULL COMMENT 'last_sync_time',
    `last_sync_error` TEXT NULL COMMENT 'last_sync_error',
    `sync_folders` TEXT NULL COMMENT 'sync_folders',
    `created_by` VARCHAR(50) NULL COMMENT 'created_by',
    `updated_by` VARCHAR(50) NULL COMMENT 'updated_by',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT 'created_at',
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'updated_at',
    `is_deleted` BOOLEAN DEFAULT FALSE COMMENT 'is_deleted',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_config_id` (`config_id`),
    INDEX `idx_project_id` (`project_id`),
    INDEX `idx_email_address` (`email_address`),
    INDEX `idx_is_default` (`is_default`),
    CONSTRAINT `fk_email_config_project` FOREIGN KEY (`project_id`) REFERENCES `project`(`project_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='project_email_config';

-- ============================================================
-- 2. 创建邮件原始数据表
-- ============================================================
CREATE TABLE IF NOT EXISTS `email_raw_message` (
    `id` INT NOT NULL AUTO_INCREMENT COMMENT 'id',
    `message_id` VARCHAR(200) NOT NULL COMMENT 'message_id',
    `config_id` VARCHAR(50) NOT NULL COMMENT 'config_id',
    `project_id` VARCHAR(50) NOT NULL COMMENT 'project_id',
    `subject` VARCHAR(500) NULL COMMENT 'subject',
    `sender` VARCHAR(200) NULL COMMENT 'sender',
    `recipients` TEXT NULL COMMENT 'recipients',
    `sent_time` DATETIME NULL COMMENT 'sent_time',
    `received_time` DATETIME NULL COMMENT 'received_time',
    `folder` VARCHAR(100) DEFAULT 'INBOX' COMMENT 'folder',
    `body_text` TEXT NULL COMMENT 'body_text',
    `body_html` TEXT NULL COMMENT 'body_html',
    `attachments` TEXT NULL COMMENT 'attachments',
    `raw_headers` TEXT NULL COMMENT 'raw_headers',
    `is_processed` BOOLEAN DEFAULT FALSE COMMENT 'is_processed',
    `processed_at` DATETIME NULL COMMENT 'processed_at',
    `created_by` VARCHAR(50) NULL COMMENT 'created_by',
    `updated_by` VARCHAR(50) NULL COMMENT 'updated_by',
    `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT 'created_at',
    `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT 'updated_at',
    `is_deleted` BOOLEAN DEFAULT FALSE COMMENT 'is_deleted',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_message_id` (`message_id`),
    INDEX `idx_config_id` (`config_id`),
    INDEX `idx_project_id` (`project_id`),
    INDEX `idx_sent_time` (`sent_time`),
    INDEX `idx_folder` (`folder`),
    INDEX `idx_is_processed` (`is_processed`),
    CONSTRAINT `fk_raw_message_config` FOREIGN KEY (`config_id`) REFERENCES `project_email_config`(`config_id`) ON DELETE CASCADE,
    CONSTRAINT `fk_raw_message_project` FOREIGN KEY (`project_id`) REFERENCES `project`(`project_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='email_raw_message';

-- ============================================================
-- 3. 修改 node_task_config 表，添加企业邮箱配置字段
-- ============================================================
SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'node_task_config' AND column_name = 'email_use_default');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE `node_task_config` ADD COLUMN `email_use_default` BOOLEAN DEFAULT TRUE', 'SELECT ''email_use_default already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'node_task_config' AND column_name = 'email_config_id');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE `node_task_config` ADD COLUMN `email_config_id` VARCHAR(50) NULL', 'SELECT ''email_config_id already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'node_task_config' AND column_name = 'email_filter_keywords');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE `node_task_config` ADD COLUMN `email_filter_keywords` VARCHAR(500) NULL', 'SELECT ''email_filter_keywords already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'node_task_config' AND column_name = 'email_folder');
SET @sql = IF(@col_exists = 0, 'ALTER TABLE `node_task_config` ADD COLUMN `email_folder` VARCHAR(100) DEFAULT ''INBOX''', 'SELECT ''email_folder already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================================
-- 4. 修改 completion_system 枚举，添加 EMAIL_IMAP 类型
-- ============================================================
SET @enum_exists = (SELECT column_type FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'node_task_config' AND column_name = 'completion_system');
SET @sql = IF(@enum_exists NOT LIKE '%email_imap%', 'ALTER TABLE `node_task_config` MODIFY COLUMN `completion_system` ENUM(''tfs'', ''outlook'', ''email_imap'', ''aliyun_uc'', ''dev_env'', ''manual_test'', ''auto_test'', ''other'') NULL', 'SELECT ''email_imap already in enum''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================================
-- 5. 创建索引
-- ============================================================
SET @idx_exists = (SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema = DATABASE() AND table_name = 'project_email_config' AND index_name = 'idx_email_config_project_active');
SET @sql = IF(@idx_exists = 0, 'CREATE INDEX `idx_email_config_project_active` ON `project_email_config`(`project_id`, `is_active`)', 'SELECT ''idx_email_config_project_active already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @idx_exists = (SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema = DATABASE() AND table_name = 'project_email_config' AND index_name = 'idx_email_config_default');
SET @sql = IF(@idx_exists = 0, 'CREATE INDEX `idx_email_config_default` ON `project_email_config`(`project_id`, `is_default`, `is_active`)', 'SELECT ''idx_email_config_default already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET @idx_exists = (SELECT COUNT(*) FROM information_schema.statistics WHERE table_schema = DATABASE() AND table_name = 'project_email_config' AND index_name = 'idx_email_config_sync_status');
SET @sql = IF(@idx_exists = 0, 'CREATE INDEX `idx_email_config_sync_status` ON `project_email_config`(`last_sync_status`, `is_auto_sync`)', 'SELECT ''idx_email_config_sync_status already exists''');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================================
-- 迁移完成
-- ============================================================
SELECT 'Migrations completed!' AS 'status';