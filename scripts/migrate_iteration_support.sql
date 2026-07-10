-- ============================================
-- 迁移脚本：添加迭代实例支持
-- 日期: 2026-07-10
-- ============================================

USE ppm_platform;

-- ============================================
-- 1. 创建 iteration_instance 表（迭代实例表）
-- ============================================

SET @table_exists = (SELECT COUNT(*) FROM information_schema.tables 
                     WHERE table_schema = 'ppm_platform' AND table_name = 'iteration_instance');

SET @sql = IF(@table_exists = 0, 
    'CREATE TABLE iteration_instance (
        instance_id VARCHAR(50) NOT NULL COMMENT "迭代实例ID，如 iter_monthly_202607_cmit_kb",
        project_id VARCHAR(50) NOT NULL COMMENT "项目ID",
        template_id VARCHAR(50) NOT NULL COMMENT "泳道图模板ID",
        schedule_type VARCHAR(20) NOT NULL DEFAULT "monthly" COMMENT "迭代类型: monthly/weekly/yearly/custom",
        period_label VARCHAR(50) NOT NULL COMMENT "显示标签，如 2026年7月",
        start_date DATE NOT NULL COMMENT "开始日期",
        end_date DATE NOT NULL COMMENT "结束日期",
        status VARCHAR(20) NOT NULL DEFAULT "planned" COMMENT "状态: planned/in_progress/completed",
        is_auto_generated TINYINT(1) NOT NULL DEFAULT 1 COMMENT "是否自动生成",
        created_by VARCHAR(50) DEFAULT NULL COMMENT "创建人",
        updated_by VARCHAR(50) DEFAULT NULL COMMENT "更新人",
        created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT "创建时间",
        updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT "更新时间",
        is_deleted TINYINT(1) NOT NULL DEFAULT 0 COMMENT "是否删除（软删除）",
        PRIMARY KEY (instance_id),
        INDEX idx_iteration_project (project_id, is_deleted),
        INDEX idx_iteration_template (template_id, is_deleted),
        INDEX idx_iteration_dates (start_date, end_date),
        INDEX idx_iteration_type (schedule_type, status),
        CONSTRAINT fk_iteration_project FOREIGN KEY (project_id) REFERENCES project(project_id) ON DELETE CASCADE,
        CONSTRAINT fk_iteration_template FOREIGN KEY (template_id) REFERENCES swimlane_template(template_id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT="迭代实例表"',
    'SELECT "iteration_instance table already exists" as message'
);

PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================
-- 2. 修改 email_raw_message 表，添加迭代关联字段
-- ============================================

-- 2.1 添加 iteration_instance_id 字段
SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns 
                   WHERE table_schema = 'ppm_platform' AND table_name = 'email_raw_message' AND column_name = 'iteration_instance_id');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE email_raw_message ADD COLUMN iteration_instance_id VARCHAR(50) NULL COMMENT "关联迭代实例ID" AFTER project_id',
    'SELECT "email_raw_message.iteration_instance_id already exists" as message'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 2.2 添加 source_type 字段
SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns 
                   WHERE table_schema = 'ppm_platform' AND table_name = 'email_raw_message' AND column_name = 'source_type');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE email_raw_message ADD COLUMN source_type VARCHAR(20) NOT NULL DEFAULT "email" COMMENT "采集来源类型" AFTER iteration_instance_id',
    'SELECT "email_raw_message.source_type already exists" as message'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 2.3 添加 collected_at 字段
SET @col_exists = (SELECT COUNT(*) FROM information_schema.columns 
                   WHERE table_schema = 'ppm_platform' AND table_name = 'email_raw_message' AND column_name = 'collected_at');

SET @sql = IF(@col_exists = 0,
    'ALTER TABLE email_raw_message ADD COLUMN collected_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT "系统采集时间" AFTER source_type',
    'SELECT "email_raw_message.collected_at already exists" as message'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 2.4 添加索引
SET @idx_exists = (SELECT COUNT(*) FROM information_schema.statistics 
                   WHERE table_schema = 'ppm_platform' AND table_name = 'email_raw_message' AND index_name = 'idx_email_iteration');

SET @sql = IF(@idx_exists = 0,
    'ALTER TABLE email_raw_message ADD INDEX idx_email_iteration (iteration_instance_id, received_time)',
    'SELECT "idx_email_iteration already exists" as message'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 2.5 添加外键约束（可选，如果数据已存在可能失败，所以做幂等处理）
SET @fk_exists = (SELECT COUNT(*) FROM information_schema.table_constraints 
                  WHERE table_schema = 'ppm_platform' AND table_name = 'email_raw_message' AND constraint_name = 'fk_email_iteration');

SET @sql = IF(@fk_exists = 0,
    'ALTER TABLE email_raw_message ADD CONSTRAINT fk_email_iteration FOREIGN KEY (iteration_instance_id) REFERENCES iteration_instance(instance_id) ON DELETE SET NULL',
    'SELECT "fk_email_iteration already exists" as message'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================
-- 3. 修改 swimlane_node_instance 表的外键
-- ============================================

-- 3.1 先删除旧的外键约束（如果存在）
SET @fk_exists = (SELECT COUNT(*) FROM information_schema.table_constraints 
                  WHERE table_schema = 'ppm_platform' AND table_name = 'swimlane_node_instance' AND constraint_name = 'swimlane_node_instance_ibfk_1');

SET @sql = IF(@fk_exists > 0,
    'ALTER TABLE swimlane_node_instance DROP FOREIGN KEY swimlane_node_instance_ibfk_1',
    'SELECT "old FK does not exist or already dropped" as message'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 3.2 添加新的外键约束指向 iteration_instance
SET @fk_exists = (SELECT COUNT(*) FROM information_schema.table_constraints 
                  WHERE table_schema = 'ppm_platform' AND table_name = 'swimlane_node_instance' AND constraint_name = 'fk_node_instance_iteration');

SET @sql = IF(@fk_exists = 0,
    'ALTER TABLE swimlane_node_instance ADD CONSTRAINT fk_node_instance_iteration FOREIGN KEY (iteration_id) REFERENCES iteration_instance(instance_id) ON DELETE CASCADE',
    'SELECT "fk_node_instance_iteration already exists" as message'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- ============================================
-- 4. 为现有项目创建初始迭代实例（数据初始化）
-- ============================================

-- 4.1 为每个项目的活跃模板创建一个默认迭代实例（2026年7月）
INSERT IGNORE INTO iteration_instance (
    instance_id, project_id, template_id, schedule_type, period_label,
    start_date, end_date, status, is_auto_generated, created_at, updated_at
)
SELECT 
    CONCAT('iter_monthly_202607_', ps.project_id) as instance_id,
    ps.project_id,
    ps.template_id,
    COALESCE(st.schedule_type, 'monthly') as schedule_type,
    '2026年7月' as period_label,
    '2026-07-01' as start_date,
    '2026-07-31' as end_date,
    'in_progress' as status,
    1 as is_auto_generated,
    NOW() as created_at,
    NOW() as updated_at
FROM project_swimlane ps
JOIN swimlane_template st ON ps.template_id = st.template_id
WHERE ps.is_active = 1
  AND NOT EXISTS (
      SELECT 1 FROM iteration_instance ii 
      WHERE ii.project_id = ps.project_id AND ii.period_label = '2026年7月'
  );

-- ============================================
-- 迁移完成
-- ============================================
SELECT 'Iteration support migration completed!' as status;
