ALTER TABLE `node_task_config`
ADD COLUMN `email_parse_mode` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'keyword' COMMENT '邮件解析模式: keyword(关键词)/template(结构化模板)' AFTER `email_folder`,
ADD COLUMN `email_template_pattern` text COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '结构化模板规则JSON' AFTER `email_parse_mode`,
ADD COLUMN `email_status_mapping` text COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '状态值映射JSON，如{"已完成":"completed"}' AFTER `email_template_pattern`;