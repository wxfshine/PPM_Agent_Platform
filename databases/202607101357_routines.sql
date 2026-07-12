-- MySQL dump 10.13  Distrib 8.0.42, for Win64 (x86_64)
--
-- Host: localhost    Database: ppm_platform
-- ------------------------------------------------------
-- Server version	8.0.42

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!50503 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `ppm_platform`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `ppm_platform` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;

USE `ppm_platform`;

--
-- Table structure for table `agent_message`
--

DROP TABLE IF EXISTS `agent_message`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agent_message` (
  `message_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '消息ID',
  `session_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '会话ID',
  `role` enum('USER','ASSISTANT','SYSTEM') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '消息角色',
  `content` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '消息内容',
  `message_time` datetime NOT NULL COMMENT '消息时间',
  `token_count` int DEFAULT NULL COMMENT 'Token数量',
  `model` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '使用的模型',
  `extra_data` text COLLATE utf8mb4_unicode_ci COMMENT '元数据（JSON格式）',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `message_id` (`message_id`),
  KEY `session_id` (`session_id`),
  CONSTRAINT `agent_message_ibfk_1` FOREIGN KEY (`session_id`) REFERENCES `agent_session` (`session_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `agent_message`
--

LOCK TABLES `agent_message` WRITE;
/*!40000 ALTER TABLE `agent_message` DISABLE KEYS */;
/*!40000 ALTER TABLE `agent_message` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `agent_session`
--

DROP TABLE IF EXISTS `agent_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `agent_session` (
  `session_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '会话ID',
  `user_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户ID',
  `session_start_time` datetime NOT NULL COMMENT '会话开始时间',
  `session_end_time` datetime DEFAULT NULL COMMENT '会话结束时间',
  `status` enum('ACTIVE','CLOSED','TIMEOUT') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '会话状态',
  `context` text COLLATE utf8mb4_unicode_ci COMMENT '会话上下文（JSON格式）',
  `topic` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '会话主题',
  `message_count` int NOT NULL COMMENT '消息数量',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `session_id` (`session_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `agent_session`
--

LOCK TABLES `agent_session` WRITE;
/*!40000 ALTER TABLE `agent_session` DISABLE KEYS */;
/*!40000 ALTER TABLE `agent_session` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `approval_record`
--

DROP TABLE IF EXISTS `approval_record`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `approval_record` (
  `node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点ID',
  `approval_type` enum('NODE_APPROVAL','MILESTONE_APPROVAL','DELIVERY_APPROVAL','CHANGE_APPROVAL') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '审批类型',
  `approval_title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '审批标题',
  `approval_desc` text COLLATE utf8mb4_unicode_ci COMMENT '审批描述',
  `approval_status` enum('PENDING','APPROVED','REJECTED','CANCELLED') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '审批状态',
  `approver` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '审批人',
  `approval_time` datetime DEFAULT NULL COMMENT '审批时间',
  `approval_comment` text COLLATE utf8mb4_unicode_ci COMMENT '审批意见',
  `applicant` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '申请人',
  `apply_time` datetime NOT NULL COMMENT '申请时间',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  KEY `ix_approval_record_node_id` (`node_id`),
  CONSTRAINT `approval_record_ibfk_1` FOREIGN KEY (`node_id`) REFERENCES `process_node` (`node_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `approval_record`
--

LOCK TABLES `approval_record` WRITE;
/*!40000 ALTER TABLE `approval_record` DISABLE KEYS */;
/*!40000 ALTER TABLE `approval_record` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `dynamic_func`
--

DROP TABLE IF EXISTS `dynamic_func`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `dynamic_func` (
  `func_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '功能ID',
  `func_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '功能名称',
  `func_desc` text COLLATE utf8mb4_unicode_ci COMMENT '功能描述',
  `func_type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '功能类型',
  `status` enum('ACTIVE','INACTIVE','DEPRECATED') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '功能状态',
  `config` text COLLATE utf8mb4_unicode_ci COMMENT '配置（JSON格式）',
  `code` text COLLATE utf8mb4_unicode_ci COMMENT '功能代码',
  `version` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '版本',
  `last_executed_time` datetime DEFAULT NULL COMMENT '最后执行时间',
  `execution_count` int NOT NULL COMMENT '执行次数',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `func_id` (`func_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dynamic_func`
--

LOCK TABLES `dynamic_func` WRITE;
/*!40000 ALTER TABLE `dynamic_func` DISABLE KEYS */;
/*!40000 ALTER TABLE `dynamic_func` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `dynamic_task`
--

DROP TABLE IF EXISTS `dynamic_task`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `dynamic_task` (
  `task_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务ID',
  `task_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务名称',
  `task_desc` text COLLATE utf8mb4_unicode_ci COMMENT '任务描述',
  `task_config` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务配置（JSON格式）',
  `task_type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务类型',
  `status` enum('PENDING','RUNNING','COMPLETED','FAILED','CANCELLED') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务状态',
  `priority` int NOT NULL COMMENT '优先级',
  `start_time` datetime DEFAULT NULL COMMENT '开始时间',
  `end_time` datetime DEFAULT NULL COMMENT '结束时间',
  `result` text COLLATE utf8mb4_unicode_ci COMMENT '任务结果（JSON格式）',
  `error_message` text COLLATE utf8mb4_unicode_ci COMMENT '错误信息',
  `related_session_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '关联会话ID',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `task_id` (`task_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `dynamic_task`
--

LOCK TABLES `dynamic_task` WRITE;
/*!40000 ALTER TABLE `dynamic_task` DISABLE KEYS */;
/*!40000 ALTER TABLE `dynamic_task` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `email_raw_message`
--

DROP TABLE IF EXISTS `email_raw_message`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `email_raw_message` (
  `message_id` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '閭?欢鍞?竴鏍囪瘑',
  `config_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '閭??閰嶇疆ID',
  `project_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '椤圭洰ID',
  `iteration_instance_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '关联迭代实例ID',
  `source_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'email' COMMENT '采集来源类型',
  `collected_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '系统采集时间',
  `subject` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '閭?欢涓婚?',
  `sender` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '鍙戜欢浜',
  `recipients` text COLLATE utf8mb4_unicode_ci COMMENT '鏀朵欢浜哄垪琛?紙JSON锛',
  `sent_time` datetime DEFAULT NULL COMMENT '鍙戦?鏃堕棿',
  `received_time` datetime DEFAULT NULL COMMENT '鎺ユ敹鏃堕棿',
  `folder` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT 'INBOX' COMMENT '閭?欢鏂囦欢澶',
  `body_text` text COLLATE utf8mb4_unicode_ci COMMENT '绾?枃鏈??鏂',
  `body_html` text COLLATE utf8mb4_unicode_ci COMMENT 'HTML姝ｆ枃',
  `attachments` text COLLATE utf8mb4_unicode_ci COMMENT '闄勪欢鍏冩暟鎹?紙JSON锛',
  `raw_headers` text COLLATE utf8mb4_unicode_ci COMMENT '鍘熷?閭?欢澶达紙JSON锛',
  `is_processed` tinyint(1) DEFAULT '0' COMMENT '鏄?惁宸茶В鏋愬?鐞',
  `processed_at` datetime DEFAULT NULL COMMENT '瑙ｆ瀽澶勭悊鏃堕棿',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '鍒涘缓鏃堕棿',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '鏇存柊鏃堕棿',
  `is_deleted` tinyint(1) DEFAULT '0' COMMENT '鏄?惁鍒犻櫎',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  PRIMARY KEY (`message_id`),
  KEY `idx_config_id` (`config_id`),
  KEY `idx_project_id` (`project_id`),
  KEY `idx_sent_time` (`sent_time`),
  KEY `idx_folder` (`folder`),
  KEY `idx_is_processed` (`is_processed`),
  KEY `idx_email_iteration` (`iteration_instance_id`,`received_time`),
  CONSTRAINT `fk_email_iteration` FOREIGN KEY (`iteration_instance_id`) REFERENCES `iteration_instance` (`instance_id`) ON DELETE SET NULL,
  CONSTRAINT `fk_raw_message_project` FOREIGN KEY (`project_id`) REFERENCES `project` (`project_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='閭?欢鍘熷?鏁版嵁琛';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `email_raw_message`
--

LOCK TABLES `email_raw_message` WRITE;
/*!40000 ALTER TABLE `email_raw_message` DISABLE KEYS */;
INSERT INTO `email_raw_message` VALUES ('<ZQZPR01MB1073C1B3E19CD9540CD150C591E82@ZQZPR01MB1073.CHNPR01.prod.partner.outlook.cn>','cmit_kb_update_email_d3520585','cmit_kb_update',NULL,'email','2026-07-10 10:32:42','关于开展2026年高温津贴有关工作的通知','zhangyc1@cmgos.com','[]','2026-06-29 08:19:58','2026-06-29 08:21:32','INBOX','根据高温天气劳动保护有关规定，为切实保障企业职工在高温天气期间的合法权益，做好高温作业劳动保护工作，现已启动2026年度高温津贴信息核验及发放工作。\r\n\r\n本次高温津贴面向企业在职职工开展信息核验，符合当地高温津贴发放政策及相关条件的人员，可按规定享受高温津贴待遇。补贴金额将根据所在地区政策、工作岗位、实际出勤情况等因素综合核定，并按规定统一发放。\r\n\r\n请各员工及时核对个人信息及补贴资格，符合条件且审核通过后，补贴资金将按规定发放至本人银行账户。为避免影响补贴审核及发放，请在规定时间内完成信息确认。\r\n\r\n请通过手机点击下方查看详情，或使用手机浏览器扫描下方二维码进行在线查看。\r\n\r\n手机点击此处查看详情<http://awhoa.cn>\r\n\r\n[cid:d50fe0d5-6067-484a-86b2-23e1f37be636]\r\n','<html>\r\n<head>\r\n<meta http-equiv=\"Content-Type\" content=\"text/html; charset=utf-8\">\r\n<style type=\"text/css\" style=\"display:none;\"> P {margin-top:0;margin-bottom:0;} </style>\r\n</head>\r\n<body dir=\"ltr\">\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n根据高温天气劳动保护有关规定，为切实保障企业职工在高温天气期间的合法权益，做好高温作业劳动保护工作，现已启动2026年度高温津贴信息核验及发放工作。</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n<br>\r\n</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n本次高温津贴面向企业在职职工开展信息核验，符合当地高温津贴发放政策及相关条件的人员，可按规定享受高温津贴待遇。补贴金额将根据所在地区政策、工作岗位、实际出勤情况等因素综合核定，并按规定统一发放。</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n<br>\r\n</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n请各员工及时核对个人信息及补贴资格，符合条件且审核通过后，补贴资金将按规定发放至本人银行账户。为避免影响补贴审核及发放，请在规定时间内完成信息确认。</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n<br>\r\n</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n请通过手机点击下方查看详情，或使用手机浏览器扫描下方二维码进行在线查看。</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n<br>\r\n</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n<a href=\"http://awhoa.cn\" title=\"http://awhoa.cn\"><b>手机点击此处查看详情</b></a></div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n<b><br>\r\n</b></div>\r\n<div><img id=\"image_0\" style=\"max-width: 1227px;\" size=\"13462\" data-outlook-trace=\"F:1|T:1\" src=\"cid:d50fe0d5-6067-484a-86b2-23e1f37be636\"></div>\r\n</body>\r\n</html>\r\n','[{\"filename\": \"6-29.png\", \"content_type\": \"image/png\", \"size\": 13462}]','{}',0,NULL,'2026-07-10 08:54:48','2026-07-10 08:54:48',0,NULL,NULL);
/*!40000 ALTER TABLE `email_raw_message` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `file_record`
--

DROP TABLE IF EXISTS `file_record`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `file_record` (
  `file_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '文件ID',
  `file_name` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '文件名',
  `file_type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '文件类型',
  `file_size` int NOT NULL COMMENT '文件大小（字节）',
  `file_path` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '存储路径',
  `encrypted_path` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '加密存储路径',
  `uploader` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '上传人',
  `upload_time` datetime NOT NULL COMMENT '上传时间',
  `related_iteration` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '关联迭代ID',
  `related_node` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '关联节点ID',
  `ocr_text` text COLLATE utf8mb4_unicode_ci COMMENT 'OCR识别文本',
  `file_hash` varchar(64) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '文件哈希值',
  `mime_type` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'MIME类型',
  `is_encrypted` tinyint(1) NOT NULL COMMENT '是否加密',
  `download_count` int NOT NULL COMMENT '下载次数',
  `last_download_time` datetime DEFAULT NULL COMMENT '最后下载时间',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `file_id` (`file_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `file_record`
--

LOCK TABLES `file_record` WRITE;
/*!40000 ALTER TABLE `file_record` DISABLE KEYS */;
/*!40000 ALTER TABLE `file_record` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `iteration_instance`
--

DROP TABLE IF EXISTS `iteration_instance`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iteration_instance` (
  `id` int NOT NULL AUTO_INCREMENT,
  `instance_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '迭代实例ID，如 iter_monthly_202607_cmit_kb',
  `project_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '项目ID',
  `template_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '泳道图模板ID',
  `schedule_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'monthly' COMMENT '迭代类型: monthly/weekly/yearly/custom',
  `period_label` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '显示标签，如 2026年7月',
  `start_date` date NOT NULL COMMENT '开始日期',
  `end_date` date NOT NULL COMMENT '结束日期',
  `status` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'planned' COMMENT '状态: planned/in_progress/completed',
  `is_auto_generated` tinyint(1) NOT NULL DEFAULT '1' COMMENT '是否自动生成',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL DEFAULT '0' COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_instance_id` (`instance_id`),
  KEY `idx_iteration_project` (`project_id`,`is_deleted`),
  KEY `idx_iteration_template` (`template_id`,`is_deleted`),
  KEY `idx_iteration_dates` (`start_date`,`end_date`),
  KEY `idx_iteration_type` (`schedule_type`,`status`),
  CONSTRAINT `fk_iteration_project` FOREIGN KEY (`project_id`) REFERENCES `project` (`project_id`) ON DELETE CASCADE,
  CONSTRAINT `fk_iteration_template` FOREIGN KEY (`template_id`) REFERENCES `swimlane_template` (`template_id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='迭代实例表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `iteration_instance`
--

LOCK TABLES `iteration_instance` WRITE;
/*!40000 ALTER TABLE `iteration_instance` DISABLE KEYS */;
INSERT INTO `iteration_instance` VALUES (1,'iter_monthly_202607_cmit_kb_update','cmit_kb_update','cmit_kb_update_template_01','monthly','2026年7月','2026-07-01','2026-07-31','in_progress',1,NULL,NULL,'2026-07-10 10:32:43','2026-07-10 10:32:43',0),(2,'6375de5a7663d913','cmit_kb_update','cmit_kb_update_template_01','monthly','2026年4月','2026-04-01','2026-04-30','planned',1,NULL,NULL,'2026-07-10 11:04:19','2026-07-10 11:04:19',0),(3,'051b8874e51f3998','cmit_kb_update','cmit_kb_update_template_01','monthly','2026年5月','2026-05-01','2026-05-31','planned',1,NULL,NULL,'2026-07-10 11:04:19','2026-07-10 11:04:19',0),(4,'14d8bc9976472df0','cmit_kb_update','cmit_kb_update_template_01','monthly','2026年6月','2026-06-01','2026-06-30','planned',1,NULL,NULL,'2026-07-10 11:04:19','2026-07-10 11:04:19',0);
/*!40000 ALTER TABLE `iteration_instance` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `iteration_schedule_config`
--

DROP TABLE IF EXISTS `iteration_schedule_config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `iteration_schedule_config` (
  `config_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '配置ID',
  `template_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '泳道图模板ID',
  `project_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '项目ID（已弃用）',
  `schedule_type` enum('WEEKLY','MONTHLY','YEARLY','CUSTOM') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '迭代类型',
  `start_date` datetime NOT NULL COMMENT '迭代开始日期',
  `iteration_count` int NOT NULL COMMENT '迭代周期数',
  `custom_interval_days` int DEFAULT NULL COMMENT '自定义间隔天数',
  `is_active` tinyint(1) NOT NULL COMMENT '是否启用',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `config_id` (`config_id`),
  KEY `ix_iteration_schedule_config_template_id` (`template_id`),
  KEY `ix_iteration_schedule_config_project_id` (`project_id`),
  CONSTRAINT `iteration_schedule_config_ibfk_1` FOREIGN KEY (`template_id`) REFERENCES `swimlane_template` (`template_id`),
  CONSTRAINT `iteration_schedule_config_ibfk_2` FOREIGN KEY (`project_id`) REFERENCES `project` (`project_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `iteration_schedule_config`
--

LOCK TABLES `iteration_schedule_config` WRITE;
/*!40000 ALTER TABLE `iteration_schedule_config` DISABLE KEYS */;
/*!40000 ALTER TABLE `iteration_schedule_config` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `monthly_iteration`
--

DROP TABLE IF EXISTS `monthly_iteration`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `monthly_iteration` (
  `iteration_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '迭代ID',
  `project_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '项目ID',
  `iteration_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '迭代名称',
  `iteration_desc` text COLLATE utf8mb4_unicode_ci COMMENT '迭代描述',
  `owner` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '迭代负责人',
  `status` enum('NOT_STARTED','IN_PROGRESS','COMPLETED','CANCELLED','ON_HOLD') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '迭代状态',
  `start_date` datetime NOT NULL COMMENT '开始日期',
  `end_date` datetime NOT NULL COMMENT '结束日期',
  `sprint_number` int DEFAULT NULL COMMENT '冲刺编号',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `iteration_id` (`iteration_id`),
  KEY `project_id` (`project_id`),
  CONSTRAINT `monthly_iteration_ibfk_1` FOREIGN KEY (`project_id`) REFERENCES `project` (`project_id`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `monthly_iteration`
--

LOCK TABLES `monthly_iteration` WRITE;
/*!40000 ALTER TABLE `monthly_iteration` DISABLE KEYS */;
INSERT INTO `monthly_iteration` VALUES ('iter_2024_01','cmit_kb_update','2024年1月迭代','1月份更新迭代','wangxf@example.com','IN_PROGRESS','2024-01-01 00:00:00','2024-01-31 00:00:00',1,9,NULL,NULL,'2026-06-24 12:57:41','2026-06-24 12:59:55',0),('iter_2024_02','cmit_kb_update','2024年2月迭代','2月份更新迭代','wangxf_pm@example.com','NOT_STARTED','2024-02-01 00:00:00','2024-02-29 00:00:00',2,10,NULL,NULL,'2026-06-24 12:57:41','2026-06-24 12:59:55',0);
/*!40000 ALTER TABLE `monthly_iteration` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `node_status_history`
--

DROP TABLE IF EXISTS `node_status_history`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `node_status_history` (
  `node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点ID',
  `old_status` varchar(32) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '原状态',
  `new_status` varchar(32) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '新状态',
  `change_reason` text COLLATE utf8mb4_unicode_ci COMMENT '变更原因',
  `changed_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '变更人',
  `change_time` datetime NOT NULL COMMENT '变更时间',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  KEY `ix_node_status_history_node_id` (`node_id`),
  CONSTRAINT `node_status_history_ibfk_1` FOREIGN KEY (`node_id`) REFERENCES `process_node` (`node_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `node_status_history`
--

LOCK TABLES `node_status_history` WRITE;
/*!40000 ALTER TABLE `node_status_history` DISABLE KEYS */;
/*!40000 ALTER TABLE `node_status_history` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `node_task_config`
--

DROP TABLE IF EXISTS `node_task_config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `node_task_config` (
  `config_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '配置ID',
  `project_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '项目ID',
  `template_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '泳道图模板ID',
  `node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点ID',
  `task_name` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务名称',
  `task_owner_role` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '任务所有人角色',
  `importance` enum('LOW','MEDIUM','HIGH','CRITICAL') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务重要性',
  `is_required` tinyint(1) NOT NULL COMMENT '任务是否必须',
  `completion_system` enum('tfs','outlook','email_imap','aliyun_uc','dev_env','manual_test','auto_test','other') COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '任务完成系统',
  `check_location` text COLLATE utf8mb4_unicode_ci COMMENT '任务检查地点（预留）',
  `check_content` text COLLATE utf8mb4_unicode_ci COMMENT '任务检查内容（预留）',
  `completion_status_requirement` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '任务完成状态要求',
  `email_use_default` tinyint(1) DEFAULT '1' COMMENT '鏄?惁浣跨敤椤圭洰榛樿?閭??',
  `email_config_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '鑷?畾涔夐偖绠遍厤缃甀D',
  `email_filter_keywords` varchar(500) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '閭?欢杩囨护鍏抽敭璇嶏紙閫楀彿鍒嗛殧锛',
  `email_folder` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT 'INBOX' COMMENT '璇诲彇鐨勯偖浠舵枃浠跺す',
  `task_order` int NOT NULL COMMENT '任务顺序',
  `is_active` tinyint(1) NOT NULL COMMENT '是否启用',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`,`config_id`),
  UNIQUE KEY `config_id` (`config_id`),
  KEY `ix_node_task_config_project_id` (`project_id`),
  KEY `ix_node_task_config_node_id` (`node_id`),
  KEY `ix_node_task_config_template_id` (`template_id`),
  CONSTRAINT `node_task_config_ibfk_1` FOREIGN KEY (`project_id`) REFERENCES `project` (`project_id`),
  CONSTRAINT `node_task_config_ibfk_2` FOREIGN KEY (`template_id`) REFERENCES `swimlane_template` (`template_id`),
  CONSTRAINT `node_task_config_ibfk_3` FOREIGN KEY (`node_id`) REFERENCES `swimlane_node` (`node_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `node_task_config`
--

LOCK TABLES `node_task_config` WRITE;
/*!40000 ALTER TABLE `node_task_config` DISABLE KEYS */;
/*!40000 ALTER TABLE `node_task_config` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `process_node`
--

DROP TABLE IF EXISTS `process_node`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `process_node` (
  `node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点ID',
  `iteration_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '迭代ID',
  `node_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点名称',
  `node_type` enum('REQUIREMENT','DEVELOPMENT','TESTING','DEPLOYMENT','REVIEW','OTHER') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点类型',
  `sequence` int NOT NULL COMMENT '节点顺序',
  `status` enum('NOT_STARTED','PREPARING','IN_PROGRESS','COMPLETED','ERROR','BLOCKED') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点状态',
  `plan_start_time` datetime NOT NULL COMMENT '计划开始时间',
  `plan_end_time` datetime NOT NULL COMMENT '计划结束时间',
  `sla_threshold` int DEFAULT NULL COMMENT 'SLA预警阈值（小时）',
  `actual_start_time` datetime DEFAULT NULL COMMENT '实际开始时间',
  `actual_end_time` datetime DEFAULT NULL COMMENT '实际结束时间',
  `dependencies` text COLLATE utf8mb4_unicode_ci COMMENT '依赖节点ID列表（JSON格式）',
  `owner` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点负责人',
  `assignees` text COLLATE utf8mb4_unicode_ci COMMENT '分配人员列表（JSON格式）',
  `tfs_work_item_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'TFS工作项ID',
  `template_node_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '泳道图模板节点ID',
  `swimlane_node_instance_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '泳道图节点实例ID',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '节点描述',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `node_id` (`node_id`),
  KEY `iteration_id` (`iteration_id`),
  KEY `swimlane_node_instance_id` (`swimlane_node_instance_id`),
  CONSTRAINT `process_node_ibfk_1` FOREIGN KEY (`iteration_id`) REFERENCES `monthly_iteration` (`iteration_id`),
  CONSTRAINT `process_node_ibfk_2` FOREIGN KEY (`swimlane_node_instance_id`) REFERENCES `swimlane_node_instance` (`instance_id`)
) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `process_node`
--

LOCK TABLES `process_node` WRITE;
/*!40000 ALTER TABLE `process_node` DISABLE KEYS */;
INSERT INTO `process_node` VALUES ('node_req_001','iter_2024_01','需求分析','REQUIREMENT',1,'COMPLETED','2024-01-01 00:00:00','2024-01-05 00:00:00',NULL,NULL,NULL,NULL,'wangxf@example.com',NULL,NULL,NULL,NULL,'分析本月更新需求',31,NULL,NULL,'2026-06-24 12:59:55','2026-06-24 12:59:55',0),('node_dev_001','iter_2024_01','开发实现','DEVELOPMENT',2,'IN_PROGRESS','2024-01-05 00:00:00','2024-01-20 00:00:00',NULL,NULL,NULL,NULL,'wangxf_pm@example.com',NULL,NULL,NULL,NULL,'开发更新功能',32,NULL,NULL,'2026-06-24 12:59:55','2026-06-24 12:59:55',0),('node_test_001','iter_2024_01','测试验证','TESTING',3,'NOT_STARTED','2024-01-20 00:00:00','2024-01-28 00:00:00',NULL,NULL,NULL,NULL,'wangxf_member@example.com',NULL,NULL,NULL,NULL,'测试更新内容',33,NULL,NULL,'2026-06-24 12:59:55','2026-06-24 12:59:55',0),('node_release_001','iter_2024_01','发布上线','DEPLOYMENT',4,'NOT_STARTED','2024-01-28 00:00:00','2024-01-31 00:00:00',NULL,NULL,NULL,NULL,'wangxf@example.com',NULL,NULL,NULL,NULL,'正式发布更新',34,NULL,NULL,'2026-06-24 12:59:55','2026-06-24 12:59:55',0),('node_req_002','iter_2024_02','需求分析','REQUIREMENT',1,'NOT_STARTED','2024-02-01 00:00:00','2024-02-05 00:00:00',NULL,NULL,NULL,NULL,'wangxf_pm@example.com',NULL,NULL,NULL,NULL,'分析2月更新需求',35,NULL,NULL,'2026-06-24 12:59:55','2026-06-24 12:59:55',0),('node_dev_002','iter_2024_02','开发实现','DEVELOPMENT',2,'NOT_STARTED','2024-02-05 00:00:00','2024-02-20 00:00:00',NULL,NULL,NULL,NULL,'wangxf_member@example.com',NULL,NULL,NULL,NULL,'开发2月更新功能',36,NULL,NULL,'2026-06-24 12:59:55','2026-06-24 12:59:55',0);
/*!40000 ALTER TABLE `process_node` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `project`
--

DROP TABLE IF EXISTS `project`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `project` (
  `project_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '项目ID',
  `project_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '项目名称',
  `project_desc` text COLLATE utf8mb4_unicode_ci COMMENT '项目描述',
  `owner` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '项目负责人',
  `status` enum('NOT_STARTED','IN_PROGRESS','COMPLETED','CANCELLED','ON_HOLD') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '项目状态',
  `start_date` datetime DEFAULT NULL COMMENT '开始日期',
  `end_date` datetime DEFAULT NULL COMMENT '结束日期',
  `tfs_project` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'TFS项目标识',
  `default_template_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '默认泳道图模板ID',
  `swimlane_version` int DEFAULT NULL COMMENT '泳道图版本',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `project_id` (`project_id`),
  KEY `ix_project_default_template_id` (`default_template_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `project`
--

LOCK TABLES `project` WRITE;
/*!40000 ALTER TABLE `project` DISABLE KEYS */;
INSERT INTO `project` VALUES ('cmit_kb_update','CMIT KB 更新项目','CMIT知识库更新管理项目，包含完整的研发、测试、发布流程管理','wangxf@example.com','IN_PROGRESS','2024-01-01 00:00:00','2024-12-31 00:00:00',NULL,NULL,NULL,1,NULL,NULL,'2026-06-24 12:36:29','2026-06-24 12:59:55',0);
/*!40000 ALTER TABLE `project` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `project_email_config`
--

DROP TABLE IF EXISTS `project_email_config`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `project_email_config` (
  `config_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '閰嶇疆ID',
  `project_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '椤圭洰ID',
  `email_address` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '閭??鍦板潃',
  `email_password` text COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '鍔犲瘑鍚庣殑瀵嗙爜',
  `imap_server` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'IMAP服务器地址（可选）',
  `imap_port` int DEFAULT '993' COMMENT 'IMAP绔?彛',
  `use_ssl` tinyint(1) DEFAULT '1' COMMENT '鏄?惁浣跨敤SSL',
  `is_default` tinyint(1) DEFAULT '0' COMMENT '鏄?惁涓洪」鐩?粯璁ら偖绠',
  `is_active` tinyint(1) DEFAULT '1' COMMENT '鏄?惁鍚?敤',
  `is_auto_sync` tinyint(1) DEFAULT '0' COMMENT '鏄?惁寮?惎鑷?姩鍚屾?',
  `sync_interval_minutes` int DEFAULT '5' COMMENT '鍚屾?闂撮殧锛堝垎閽燂級',
  `last_sync_status` enum('idle','syncing','success','failed','disabled') COLLATE utf8mb4_unicode_ci DEFAULT 'idle' COMMENT '鏈?悗鍚屾?鐘舵?',
  `last_sync_time` datetime DEFAULT NULL COMMENT '鏈?悗鍚屾?鏃堕棿',
  `last_sync_error` text COLLATE utf8mb4_unicode_ci COMMENT '鏈?悗鍚屾?閿欒?淇℃伅',
  `sync_folders` text COLLATE utf8mb4_unicode_ci COMMENT '鍚屾?鐨勯偖浠舵枃浠跺す鍒楄〃锛圝SON锛',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '鍒涘缓鏃堕棿',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '鏇存柊鏃堕棿',
  `is_deleted` tinyint(1) DEFAULT '0' COMMENT '鏄?惁鍒犻櫎',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `ews_server` varchar(200) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'EWS服务器地址（可选，填写后支持EWS协议读取）',
  `imap_enabled` tinyint(1) DEFAULT '1' COMMENT '是否启用IMAP协议',
  `ews_enabled` tinyint(1) DEFAULT '0' COMMENT '是否启用EWS协议',
  KEY `idx_project_id` (`project_id`),
  KEY `idx_email_address` (`email_address`),
  KEY `idx_is_default` (`is_default`),
  KEY `idx_email_config_project_active` (`project_id`,`is_active`),
  KEY `idx_email_config_default` (`project_id`,`is_default`,`is_active`),
  KEY `idx_email_config_sync_status` (`last_sync_status`,`is_auto_sync`),
  CONSTRAINT `fk_email_config_project` FOREIGN KEY (`project_id`) REFERENCES `project` (`project_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='椤圭洰閭??閰嶇疆琛';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `project_email_config`
--

LOCK TABLES `project_email_config` WRITE;
/*!40000 ALTER TABLE `project_email_config` DISABLE KEYS */;
INSERT INTO `project_email_config` VALUES ('cmit_kb_update_email_d3520585','cmit_kb_update','cmit_kb_info@cmgos.com','gAAAAABqUET39tUmPx3Q2joGLA6EodlZD8X5Yt8nC0dhywIXjNQ7qRHkWsA0YGmwWftEjAntaBz9Fm2N4O6yXDrZuW4H539K1A==','mail.cmgos.com',993,1,1,1,1,5,'success','2026-07-10 13:57:45',NULL,'[\"INBOX\"]','2026-07-09 16:31:24','2026-07-10 13:57:45',0,NULL,NULL,'mail.cmgos.com',0,1);
/*!40000 ALTER TABLE `project_email_config` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `project_manager`
--

DROP TABLE IF EXISTS `project_manager`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `project_manager` (
  `project_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '项目ID',
  `user_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户ID',
  `assigned_at` datetime NOT NULL COMMENT '指派时间',
  `assigned_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '指派人',
  `is_primary` tinyint(1) NOT NULL COMMENT '是否主要负责人',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  KEY `ix_project_manager_user_id` (`user_id`),
  KEY `ix_project_manager_project_id` (`project_id`),
  CONSTRAINT `project_manager_ibfk_1` FOREIGN KEY (`project_id`) REFERENCES `project` (`project_id`),
  CONSTRAINT `project_manager_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `user` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `project_manager`
--

LOCK TABLES `project_manager` WRITE;
/*!40000 ALTER TABLE `project_manager` DISABLE KEYS */;
INSERT INTO `project_manager` VALUES ('cmit_kb_update','user_wangxf_admin','2026-06-24 12:59:55',NULL,1,3,NULL,NULL,'2026-06-24 12:59:55','2026-06-24 12:59:55',0);
/*!40000 ALTER TABLE `project_manager` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `project_member`
--

DROP TABLE IF EXISTS `project_member`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `project_member` (
  `project_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '项目ID',
  `user_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户ID',
  `role_in_project` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '项目中的角色',
  `swimlane_role_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '关联的泳道图角色ID',
  `joined_at` datetime NOT NULL COMMENT '加入时间',
  `is_active` tinyint(1) NOT NULL COMMENT '是否激活',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  KEY `ix_project_member_swimlane_role_id` (`swimlane_role_id`),
  KEY `ix_project_member_project_id` (`project_id`),
  KEY `ix_project_member_user_id` (`user_id`),
  CONSTRAINT `project_member_ibfk_1` FOREIGN KEY (`project_id`) REFERENCES `project` (`project_id`),
  CONSTRAINT `project_member_ibfk_2` FOREIGN KEY (`user_id`) REFERENCES `user` (`user_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `project_member`
--

LOCK TABLES `project_member` WRITE;
/*!40000 ALTER TABLE `project_member` DISABLE KEYS */;
INSERT INTO `project_member` VALUES ('cmit_kb_update','user_wangxf_admin','admin',NULL,'2026-06-24 12:59:55',1,4,NULL,NULL,'2026-06-24 12:59:55','2026-06-24 12:59:55',0),('cmit_kb_update','user_wangxf_pm','pm',NULL,'2026-06-24 12:59:55',1,5,NULL,NULL,'2026-06-24 12:59:55','2026-06-24 12:59:55',0),('cmit_kb_update','user_wangxf_member','member',NULL,'2026-06-24 12:59:55',1,6,NULL,NULL,'2026-06-24 12:59:55','2026-06-24 12:59:55',0);
/*!40000 ALTER TABLE `project_member` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `project_swimlane`
--

DROP TABLE IF EXISTS `project_swimlane`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `project_swimlane` (
  `id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `project_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `template_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `version` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `is_active` tinyint(1) DEFAULT '1',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `is_deleted` tinyint(1) DEFAULT '0',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_project_template` (`project_id`,`template_id`),
  KEY `idx_project_id` (`project_id`),
  KEY `idx_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `project_swimlane`
--

LOCK TABLES `project_swimlane` WRITE;
/*!40000 ALTER TABLE `project_swimlane` DISABLE KEYS */;
INSERT INTO `project_swimlane` VALUES ('ps_001','cmit_kb_update','cmit_kb_update_template_01','1.1.0',1,NULL,NULL,'2026-06-24 12:33:46','2026-06-24 12:59:55',0);
/*!40000 ALTER TABLE `project_swimlane` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `risk_record`
--

DROP TABLE IF EXISTS `risk_record`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `risk_record` (
  `node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点ID',
  `risk_title` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '风险标题',
  `risk_desc` text COLLATE utf8mb4_unicode_ci COMMENT '风险描述',
  `risk_level` enum('LOW','MEDIUM','HIGH','CRITICAL') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '风险等级',
  `risk_status` enum('IDENTIFIED','ASSESSED','MITIGATING','RESOLVED','ACCEPTED') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '风险状态',
  `probability` float DEFAULT NULL COMMENT '发生概率（0-1）',
  `impact` float DEFAULT NULL COMMENT '影响程度（0-1）',
  `mitigation_plan` text COLLATE utf8mb4_unicode_ci COMMENT '缓解计划',
  `contingency_plan` text COLLATE utf8mb4_unicode_ci COMMENT '应急计划',
  `owner` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '负责人',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  KEY `ix_risk_record_node_id` (`node_id`),
  CONSTRAINT `risk_record_ibfk_1` FOREIGN KEY (`node_id`) REFERENCES `process_node` (`node_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `risk_record`
--

LOCK TABLES `risk_record` WRITE;
/*!40000 ALTER TABLE `risk_record` DISABLE KEYS */;
/*!40000 ALTER TABLE `risk_record` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_artifact`
--

DROP TABLE IF EXISTS `swimlane_artifact`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_artifact` (
  `id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `artifact_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `template_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `artifact_name` json NOT NULL,
  `artifact_type` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `is_deleted` tinyint(1) DEFAULT '0',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '产出物描述',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_artifact_template` (`artifact_id`,`template_id`),
  KEY `idx_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_artifact`
--

LOCK TABLES `swimlane_artifact` WRITE;
/*!40000 ALTER TABLE `swimlane_artifact` DISABLE KEYS */;
INSERT INTO `swimlane_artifact` VALUES ('0dac1c67-7516-4afd-bec4-0a9dda38906b','artifact_test_environment','cmit_kb_update_template_01','{\"en-US\": \"Test Environment\", \"zh-CN\": \"测试环境\"}','environment',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('15256982-e118-4761-8832-6f34c0abd21a','artifact_backup_data','cmit_kb_update_template_01','{\"en-US\": \"Data Backup\", \"zh-CN\": \"数据备份\"}','data',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('21a83ad7-381f-4a3f-ae0e-e6700a38eb99','artifact_uc_actual_data','cmit_kb_update_template_01','{\"en-US\": \"UC Actual Data\", \"zh-CN\": \"UC 实际数据\"}','data',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('423ab257-a7bb-47e0-acee-1f4134cd567a','artifact_development_environment','cmit_kb_update_template_01','{\"en-US\": \"Development Environment\", \"zh-CN\": \"开发环境\"}','environment',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('452c18f5-0cb2-4e96-8d7c-73d0a85b037f','artifact_cmit_test_result','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Test Result\", \"zh-CN\": \"CMIT 更新测试结果\"}','report',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('4a51c78f-35de-4240-9069-04b4ae371660','artifact_release_note_draft','cmit_kb_update_template_01','{\"en-US\": \"Release Note Draft\", \"zh-CN\": \"发布说明初稿\"}','document',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('529f8d20-d513-4c5b-8682-f16f43648407','artifact_observation_result','cmit_kb_update_template_01','{\"en-US\": \"Observation Result\", \"zh-CN\": \"观察结果\"}','report',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('68e1d4c2-39a1-464a-83f8-d09a16bc52f8','artifact_issue_analysis_result','cmit_kb_update_template_01','{\"en-US\": \"Issue Analysis Result\", \"zh-CN\": \"问题分析结果\"}','report',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('73bfb2ea-883c-40ab-9699-762c1a3a4eb8','artifact_cmit_test_request','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Submission Request\", \"zh-CN\": \"CMIT 更新提测申请\"}','document',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('73d6c982-407d-4261-ad10-4354a0faf47f','artifact_release_approval','cmit_kb_update_template_01','{\"en-US\": \"Release Approval Conclusion\", \"zh-CN\": \"同意发布结论\"}','record',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('746f985b-b893-4025-bc79-99791ca5399b','artifact_test_plan_draft','cmit_kb_update_template_01','{\"en-US\": \"Initial Test Plan\", \"zh-CN\": \"测试方案初稿\"}','document',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('a0d5b837-21a1-4002-9c69-7a3347f72837','artifact_test_report','cmit_kb_update_template_01','{\"en-US\": \"Test Report\", \"zh-CN\": \"测试报告\"}','report',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('a4423911-c9ca-48c3-b5d0-377395f586ca','artifact_ms_pretest_result','cmit_kb_update_template_01','{\"en-US\": \"Microsoft Pre-test Result\", \"zh-CN\": \"MS 更新预测试结果\"}','report',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),('f2b903cd-2dbf-4e5f-bc7a-a11073ad2a3b','artifact_test_cases','cmit_kb_update_template_01','{\"en-US\": \"Test Cases\", \"zh-CN\": \"测试用例\"}','document',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL);
/*!40000 ALTER TABLE `swimlane_artifact` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_branch`
--

DROP TABLE IF EXISTS `swimlane_branch`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_branch` (
  `id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `branch_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `template_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `stage_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `branch_name` json NOT NULL,
  `order` int NOT NULL,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `is_deleted` tinyint(1) DEFAULT '0',
  `short_name` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '分支简称',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '分支描述',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_branch_template` (`branch_id`,`template_id`),
  KEY `idx_template_id` (`template_id`),
  KEY `idx_stage_id` (`stage_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_branch`
--

LOCK TABLES `swimlane_branch` WRITE;
/*!40000 ALTER TABLE `swimlane_branch` DISABLE KEYS */;
INSERT INTO `swimlane_branch` VALUES ('0001b910-13a2-4ec1-898a-574088fdbeca','post_backup','cmit_kb_update_template_01','post_release','{\"en-US\": \"Data Backup\", \"zh-CN\": \"数据备份\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('019ab06f-74c5-4514-8a14-8c6f769e2151','prep_env','cmit_kb_update_template_01','prep','{\"en-US\": \"Test Environment\", \"zh-CN\": \"测试环境\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('05a80946-a717-4ffe-9b11-99c39486d089','ms_doc','cmit_kb_update_template_01','ms_test','{\"en-US\": \"Pre-release Documentation\", \"zh-CN\": \"预发布说明\"}',5,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('08dd51c8-4984-47e2-990c-0186d4998915','release_main','cmit_kb_update_template_01','release','{\"en-US\": \"Formal Release\", \"zh-CN\": \"正式发布\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('099e8b66-8e69-4d3f-84ca-6568fe4a26f0','review_release','cmit_kb_update_template_01','review','{\"en-US\": \"Release Review\", \"zh-CN\": \"发布审核\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('0db43b01-c6ee-4cfe-9c9a-481040f53a9e','ms_build','cmit_kb_update_template_01','ms_test','{\"en-US\": \"CMIT Build and Submission\", \"zh-CN\": \"CMIT 构建与提测\"}',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('0ecc98fe-71fb-4e19-bba1-490b3e5bd1f1','cmit_preload','cmit_kb_update_template_01','cmit_test','{\"en-US\": \"Pre-download\", \"zh-CN\": \"预下载\"}',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('2eb2db49-cd2e-4f7b-a031-9379ca0abf10','ms_pretest','cmit_kb_update_template_01','ms_test','{\"en-US\": \"Microsoft Pre-test\", \"zh-CN\": \"MS 预测试\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('38f94ba6-5d77-426d-b57b-04c2656522ee','cmit_issue','cmit_kb_update_template_01','cmit_test','{\"en-US\": \"Testing Issue Analysis\", \"zh-CN\": \"测试问题分析\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('3ade1802-8114-49ab-9fef-2f9ba98d341b','review_doc','cmit_kb_update_template_01','review','{\"en-US\": \"Document Verification and Submission\", \"zh-CN\": \"文档核对与提交\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('51e820de-7243-4c6b-bbfb-440c5350b47f','review_notice','cmit_kb_update_template_01','review','{\"en-US\": \"Release Notification and Communication\", \"zh-CN\": \"发布通知与沟通\"}',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('80122e9a-7d4d-49bc-9ddd-550746343620','report_main','cmit_kb_update_template_01','report','{\"en-US\": \"Test Reporting\", \"zh-CN\": \"测试报告\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('8d9d8cbb-72c6-48bb-a1ef-10fce3933d83','ms_release_notice','cmit_kb_update_template_01','ms_test','{\"en-US\": \"Microsoft Release and Notice\", \"zh-CN\": \"微软发布与通知\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('92bed2a4-6960-4e4c-89eb-759f2abece67','post_observe','cmit_kb_update_template_01','post_release','{\"en-US\": \"Release Observation\", \"zh-CN\": \"发布观察\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('9dedd1de-9d84-4657-8978-7e6a9359931e','ms_issue','cmit_kb_update_template_01','ms_test','{\"en-US\": \"Issue Analysis\", \"zh-CN\": \"问题分析\"}',4,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('bc49f6db-6e6e-4f4f-9301-20356a576b59','report_check','cmit_kb_update_template_01','report','{\"en-US\": \"Release Check\", \"zh-CN\": \"发布检查\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('c5bfc2e0-37cf-4375-95e8-fa0fb2efc202','prep_plan','cmit_kb_update_template_01','prep','{\"en-US\": \"Plan and Test Cases\", \"zh-CN\": \"方案与用例\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('ca0d2c14-2eef-44e0-8e3c-f2dca0c3734e','prep_data','cmit_kb_update_template_01','prep','{\"en-US\": \"Environment and Data Preparation\", \"zh-CN\": \"环境与数据准备\"}',4,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('cb9da5e5-cc83-430c-a6c2-fe62a804bf11','cmit_execute','cmit_kb_update_template_01','cmit_test','{\"en-US\": \"CMIT Validation\", \"zh-CN\": \"CMIT 验证\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('f3726112-b48f-487a-bce6-8cdbf5ea1098','prep_dev','cmit_kb_update_template_01','prep','{\"en-US\": \"Development Environment\", \"zh-CN\": \"开发环境\"}',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL);
/*!40000 ALTER TABLE `swimlane_branch` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_edge`
--

DROP TABLE IF EXISTS `swimlane_edge`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_edge` (
  `id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `edge_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `template_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `from_node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `to_node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `edge_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `label` json DEFAULT NULL,
  `source_side` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `target_side` varchar(10) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `is_deleted` tinyint(1) DEFAULT '0',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_edge_template` (`edge_id`,`template_id`),
  KEY `idx_template_id` (`template_id`),
  KEY `idx_from_node` (`from_node_id`),
  KEY `idx_to_node` (`to_node_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_edge`
--

LOCK TABLES `swimlane_edge` WRITE;
/*!40000 ALTER TABLE `swimlane_edge` DISABLE KEYS */;
INSERT INTO `swimlane_edge` VALUES ('03d4dffc-98bd-4a44-b5c3-f39cf4f0ab16','edge_cmit_10','cmit_kb_update_template_01','node_cmit_issue_analysis_pm','node_report_write','feedback','{\"en-US\": \"Analysis results enter the test report phase\", \"zh-CN\": \"分析结果进入测试报告阶段\"}','bottom','right',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('04b58c85-9d6b-4ddb-9ec8-c4c40997ee00','edge_report_1','cmit_kb_update_template_01','node_report_write','node_report_publish','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('051b7c26-07da-429c-940c-232afc7c64f8','edge_review_4','cmit_kb_update_template_01','node_review_release_decision','node_review_update_notice','handoff','{\"en-US\": \"Approved for release\", \"zh-CN\": \"同意发布\"}','right','left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('0c96285e-0b8b-4da3-a25d-8aa3ead7c035','edge_ms_2','cmit_kb_update_template_01','node_ms_package_release','node_ms_pretest','handoff','{\"en-US\": \"Microsoft package enters pre-test\", \"zh-CN\": \"微软更新包进入预测试\"}',NULL,'top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('25fefd73-a5a3-4e06-a871-24c0eefec73d','edge_review_7','cmit_kb_update_template_01','node_review_department_sync','node_review_ms_issue_process','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('2bbf4de7-163c-4a5c-8547-fa33df06bb82','edge_cmit_1','cmit_kb_update_template_01','node_cmit_predownload_notice','node_cmit_predownload','handoff',NULL,'right','top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('2d92cff6-f935-415a-84c7-e1d079404bb9','edge_prep_4','cmit_kb_update_template_01','node_prep_env_self_check','node_prep_uc_data_generate','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('31a3f769-fa0e-4177-b06b-744729f9cceb','edge_release_1','cmit_kb_update_template_01','node_release_online_offline','node_release_notify_customer','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('40c66d78-e634-455e-8831-8d38fe2a51a5','edge_ms_16','cmit_kb_update_template_01','node_ms_doc_publish_decision','node_ms_pretest_apply','feedback','{\"en-US\": \"No (Re-apply)\", \"zh-CN\": \"否（重新申请）\"}','right','bottom',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('43293b72-9800-415a-9d1c-41fd48c87ad1','edge_ms_6','cmit_kb_update_template_01','node_ms_pretest','node_ms_analyze_result','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('47aba7e2-d364-4f53-8ef6-786f5833f7f3','edge_ms_13','cmit_kb_update_template_01','node_ms_decide_normal','node_ms_issue_analysis_pm','feedback',NULL,NULL,'top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('4a4042e4-bb12-4a84-bc5a-d67d38c6cf2b','edge_ms_17','cmit_kb_update_template_01','node_ms_issue_analysis_reviewer','node_ms_issue_analysis_pm','feedback','{\"en-US\": \"Issue to Report\", \"zh-CN\": \"异常转报告\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('4ba72d1f-6268-4527-92a4-ea3f1f90a5d0','edge_review_9','cmit_kb_update_template_01','node_review_update_notice','node_release_online_offline','sequence','{\"en-US\": \"Notify CMIT update to release\", \"zh-CN\": \"通知 CMIT 更新发布\"}','right','top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('55fa83bd-d08c-4437-9b6c-0399f2d79d3a','edge_ms_12','cmit_kb_update_template_01','node_ms_decide_normal','node_ms_issue_analysis_reviewer','feedback','{\"en-US\": \"No (Abnormal)\", \"zh-CN\": \"否（异常）\"}',NULL,'top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('58197f3e-3ade-4dc1-ad92-4ad6f875bc0c','edge_cmit_5','cmit_kb_update_template_01','node_cmit_update_test','node_cmit_analyze_result','sequence',NULL,'left','right',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('5ad663aa-4b48-4092-ae6b-25f81dafdc62','edge_cmit_4','cmit_kb_update_template_01','node_cmit_predownload','node_report_check_work','dependency','{\"en-US\": \"Supports later release checks\", \"zh-CN\": \"支持后续发布检查\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('6215db08-9ef5-4e86-bfa5-a7a4315aa5c9','edge_cmit_8','cmit_kb_update_template_01','node_cmit_decide_normal','node_cmit_issue_analysis_reviewer','feedback','{\"en-US\": \"No (Abnormal)\", \"zh-CN\": \"否（异常）\"}',NULL,'top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('64274849-63a8-4acb-9a21-49fe47df3a8a','edge_prep_3','cmit_kb_update_template_01','node_prep_server_maintenance','node_ms_cmit_make','dependency','{\"en-US\": \"Depends on the development environment\", \"zh-CN\": \"依赖开发环境\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('64c58a48-63a5-46f3-8419-bad8a7ae6cdc','edge_report_3','cmit_kb_update_template_01','node_report_publish','node_review_verify_report','handoff',NULL,'bottom','left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('64d89a39-8970-4a01-a159-5899b330a6bf','edge_review_1','cmit_kb_update_template_01','node_review_verify_report','node_review_submit','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('75d9ddf0-3fca-4846-b560-f713d9e0c193','edge_report_4','cmit_kb_update_template_01','node_report_check_work','node_release_online_offline','sequence','{\"en-US\": \"Release check complete, proceed to release\", \"zh-CN\": \"发布检查完成，进入发布\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('8070dadc-5687-4001-aa53-a4095a7fe60a','edge_post_2','cmit_kb_update_template_01','node_cmit_update_test','node_post_backup_data','sequence','{\"en-US\": \"Back up data after release completes\", \"zh-CN\": \"发布完成后进行备份\"}','bottom','top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('861af1d1-55cb-4c68-8b2c-82a6b707952d','edge_cmit_9','cmit_kb_update_template_01','node_cmit_issue_analysis_reviewer','node_cmit_issue_analysis_pm','sequence',NULL,'right','left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('8636008d-b3c5-4c73-996a-66311e364cae','edge_ms_9','cmit_kb_update_template_01','node_ms_cmit_validate','node_ms_cmit_pretest_submit','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('86efbd0c-fde6-4560-b9e0-0cf4e0e0d51f','edge_ms_18','cmit_kb_update_template_01','node_ms_issue_analysis_pm','node_report_write','feedback','{\"en-US\": \"Issue to Report\", \"zh-CN\": \"异常转报告\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('8f4d8b61-b0d3-4208-a5ee-72ccfd17c42d','edge_ms_7','cmit_kb_update_template_01','node_ms_analyze_result','node_ms_decide_normal','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('8fe48801-5f02-45cc-b731-f844362e4142','edge_ms_11','cmit_kb_update_template_01','node_ms_decide_normal','node_cmit_analyze_result','handoff','{\"en-US\": \"Yes (Normal)\", \"zh-CN\": \"是（正常）\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('912c4cf4-511a-478b-bcbe-e226a10df032','edge_ms_4b','cmit_kb_update_template_01','node_ms_pretest_apply','node_ms_prerelease_doc_review','sequence',NULL,'left','top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('929cf21c-6ab5-4559-b71d-dc9f2a38ca0d','edge_cmit_6','cmit_kb_update_template_01','node_cmit_analyze_result','node_cmit_decide_normal','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('940b1006-22b5-48f3-9790-c85bd5da0411','edge_release_2','cmit_kb_update_template_01','node_release_notify_customer','node_release_package_publish','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('98d3c27d-0516-498e-a9a5-c97b31be5ea5','edge_review_2','cmit_kb_update_template_01','node_review_submit','node_review_release_audit','handoff',NULL,'bottom','right',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('9c325c9f-6016-4c1b-bab4-2cc4cb6f1aeb','edge_ms_1','cmit_kb_update_template_01','node_ms_package_release','node_ms_release_notice','sequence',NULL,NULL,'left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('9d55382d-5dd7-4587-ba37-89537f356974','edge_ms_15','cmit_kb_update_template_01','node_ms_doc_publish_decision','node_release_online_offline','dependency','{\"en-US\": \"Generate release note draft\", \"zh-CN\": \"形成发布说明初稿\"}','left','left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('a09473bd-47d3-4457-b434-1b5edae117da','edge_prep_1','cmit_kb_update_template_01','node_prep_plan_casewrite','node_ms_finalize_test_plan','handoff','{\"en-US\": \"Plan draft moves into Microsoft testing\", \"zh-CN\": \"方案初稿进入 MS 测试阶段\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('ab62e253-3745-4dd0-9f56-784009e15b66','edge_prep_2','cmit_kb_update_template_01','node_prep_build_env','node_ms_pretest','dependency','{\"en-US\": \"Depends on the test environment\", \"zh-CN\": \"依赖测试环境\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('ab991093-31c4-4375-8093-92a776b3ebea','edge_cmit_3','cmit_kb_update_template_01','node_ms_cmit_pretest_submit','node_cmit_predownload_notice','sequence','{\"en-US\": \"Submission accepted, notify pre-download\", \"zh-CN\": \"提测通过，通知预下载\"}','bottom','top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('b4b75f38-3943-4bba-a6a8-70e3778da3fd','edge_ms_14','cmit_kb_update_template_01','node_ms_issue_analysis_pm','node_ms_cmit_make','feedback','{\"en-US\": \"Return to development for correction\", \"zh-CN\": \"分析后返回开发修正\"}','left','right',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('b8c820f6-d430-4a5f-8405-88dea978ddba','edge_prep_5','cmit_kb_update_template_01','node_prep_uc_data_generate','node_cmit_update_test','sequence','{\"en-US\": \"Provide UC actual data\", \"zh-CN\": \"提供 UC 实际数据\"}','right','right',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('bcc33f3d-a719-42d3-b2fe-736ee59e5c11','edge_cmit_12','cmit_kb_update_template_01','node_cmit_decide_normal','node_ms_issue_analysis_pm','feedback','{\"en-US\": \"No (Abnormal)\", \"zh-CN\": \"否（异常）\"}',NULL,'top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('be07afb0-2d1e-4f7e-8e87-1351581210eb','edge_ms_10','cmit_kb_update_template_01','node_ms_prerelease_doc_review','node_ms_doc_publish_decision','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('ca45cfe3-9da0-4953-8096-2620f4e3461e','edge_ms_3','cmit_kb_update_template_01','node_ms_package_release','node_ms_cmit_make','handoff','{\"en-US\": \"Move into CMIT build in parallel\", \"zh-CN\": \"同步进入 CMIT 构建\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('d42c39b8-91fd-44f6-8db3-747191a09c40','edge_ms_8','cmit_kb_update_template_01','node_ms_cmit_make','node_ms_cmit_validate','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('d4d4d741-1c07-4f4d-83be-45d63db47413','edge_cmit_11','cmit_kb_update_template_01','node_cmit_issue_analysis_reviewer','node_report_write','feedback','{\"en-US\": \"Issue to Report\", \"zh-CN\": \"异常转报告\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('d74ebcb9-77d1-4581-a63d-1d054392cf46','edge_post_1','cmit_kb_update_template_01','node_release_package_publish','node_post_observe_release','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('d834d7b7-81fe-4c23-a189-56217fa38590','edge_cmit_7','cmit_kb_update_template_01','node_cmit_decide_normal','node_report_write','handoff','{\"en-US\": \"Normal, proceed to reporting\", \"zh-CN\": \"正常，进入报告阶段\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('df4f187b-7a9e-4d4b-8258-48cfac08fb85','edge_review_5','cmit_kb_update_template_01','node_review_release_decision','node_review_department_sync','feedback','{\"en-US\": \"Release not approved，Enter Microsoft update issue handling flow\", \"zh-CN\": \"不同意发布，进入微软更新问题处理流程\"}','bottom','left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('e421a5f2-bf42-4ebd-a830-e6904c22c38f','edge_cmit_2','cmit_kb_update_template_01','node_ms_cmit_pretest_submit','node_cmit_update_test','handoff','{\"en-US\": \"Submission accepted, enter CMIT testing\", \"zh-CN\": \"提测通过，进入 CMIT 测试\"}','bottom','right',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('e4c1b004-69f2-41be-b267-2c606c7f5353','edge_review_3','cmit_kb_update_template_01','node_review_release_audit','node_review_release_decision','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('ea98cb63-1079-4eb5-ade3-bc6911733d58','edge_ms_5','cmit_kb_update_template_01','node_ms_finalize_test_plan','node_ms_pretest','sequence',NULL,'right','left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),('f848c580-dc03-4145-94bd-f7b52e5e32d7','edge_ms_4','cmit_kb_update_template_01','node_ms_release_notice','node_ms_finalize_test_plan','sequence',NULL,'bottom','top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0);
/*!40000 ALTER TABLE `swimlane_edge` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_node`
--

DROP TABLE IF EXISTS `swimlane_node`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_node` (
  `id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `template_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `role_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `stage_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `branch_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `node_type` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `title` json NOT NULL,
  `description` json DEFAULT NULL,
  `output_ids` json DEFAULT NULL,
  `order` int NOT NULL,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `is_deleted` tinyint(1) DEFAULT '0',
  `outputs` json DEFAULT NULL COMMENT '节点输出',
  `links` json DEFAULT NULL COMMENT '节点链接',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_node_template` (`node_id`,`template_id`),
  KEY `idx_template_id` (`template_id`),
  KEY `idx_role_id` (`role_id`),
  KEY `idx_stage_id` (`stage_id`),
  KEY `idx_branch_id` (`branch_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_node`
--

LOCK TABLES `swimlane_node` WRITE;
/*!40000 ALTER TABLE `swimlane_node` DISABLE KEYS */;
INSERT INTO `swimlane_node` VALUES ('095fabe2-c947-431f-9a9b-3aab6a121339','node_ms_cmit_validate','cmit_kb_update_template_01','cmit_dev','ms_test','ms_build','task','{\"en-US\": \"Validate CMIT Update\", \"zh-CN\": \"CMIT 更新验证\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('1ea5f89e-e34b-4b39-9610-34532593c162','node_ms_issue_analysis_pm','cmit_kb_update_template_01','cmit_pm','ms_test','ms_issue','task','{\"en-US\": \"Project-level MS Update Issue Analysis_PM\", \"zh-CN\": \"MS 更新问题分析_项目经理\"}',NULL,'[\"artifact_issue_analysis_result\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('1f5e61bc-a7c8-4dd4-9427-ab5f42640143','node_report_check_work','cmit_kb_update_template_01','cmit_publisher','report','report_check','task','{\"en-US\": \"Perform Release Check Work\", \"zh-CN\": \"发布检查工作\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('2314eefe-1b58-4be1-8e3c-5bb4008892ff','node_ms_analyze_result','cmit_kb_update_template_01','cmit_test_owner','ms_test','ms_pretest','task','{\"en-US\": \"Analyze Test Result_Owner\", \"zh-CN\": \"测试结果分析_测试负责人\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('2a15d38b-c980-45a1-aff0-7f2ed967caa0','node_ms_package_release','cmit_kb_update_template_01','ms','ms_test','ms_release_notice','milestone','{\"en-US\": \"Microsoft Update Package Release\", \"zh-CN\": \"微软更新包发布\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('2b4e1efb-06c4-4909-949a-dce86794a342','node_review_ms_issue_process','cmit_kb_update_template_01','cmit_pm','review','review_notice','milestone','{\"en-US\": \"Microsoft Update Issue Handling Flow\", \"zh-CN\": \"微软更新问题处理流程\"}',NULL,NULL,3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('2da5cf55-c5ae-48b3-9368-cd0c3d7650ef','node_release_online_offline','cmit_kb_update_template_01','cmit_publisher','release','release_main','task','{\"en-US\": \"Perform Offline and Online Release\", \"zh-CN\": \"离线、在线发布\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('30f8485a-215d-4fdd-bb37-7fd868b361c2','node_cmit_issue_analysis_reviewer','cmit_kb_update_template_01','cmit_reviewer','cmit_test','cmit_issue','task','{\"en-US\": \"Analyze CMIT Update Testing Issue_Reviewer\", \"zh-CN\": \"CMIT 更新问题分析_审核者\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('35d64d59-cb0f-4920-b430-2187e5e5f081','node_cmit_issue_analysis_pm','cmit_kb_update_template_01','cmit_pm','cmit_test','cmit_issue','task','{\"en-US\": \"Project-level CMIT Update Issue Analysis_PM\", \"zh-CN\": \"CMIT 更新问题分析_项目经理\"}',NULL,'[\"artifact_issue_analysis_result\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('36adc646-47e3-4d70-a5f5-e6a63e0cc79b','node_ms_prerelease_doc_review','cmit_kb_update_template_01','cmit_doc_reviewer','ms_test','ms_doc','review','{\"en-US\": \"Review Pre-release Notes\", \"zh-CN\": \"预发布说明审核\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('4baa1ab0-fb2b-4975-95f1-22cd1319c0ff','node_cmit_predownload','cmit_kb_update_template_01','cmit_publisher','cmit_test','cmit_preload','task','{\"en-US\": \"Perform CMIT Update Pre-download\", \"zh-CN\": \"CMIT 更新预下载\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('4e72f1af-6c7c-400a-9b34-0e9638c82abc','node_prep_build_env','cmit_kb_update_template_01','cmit_tester','prep','prep_env','task','{\"en-US\": \"Build Test Environment\", \"zh-CN\": \"搭建测试环境\"}',NULL,'[\"artifact_test_environment\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('542f7218-0375-4e23-9e90-ae03cd917b0e','node_prep_server_maintenance','cmit_kb_update_template_01','cmit_dev','prep','prep_dev','task','{\"en-US\": \"Enable Server Auto-maintenance\", \"zh-CN\": \"服务器自动维护\"}',NULL,'[\"artifact_development_environment\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('6aff28d7-8eb4-48a5-b2b9-d29478802597','node_cmit_update_test','cmit_kb_update_template_01','cmit_tester','cmit_test','cmit_execute','task','{\"en-US\": \"Run CMIT Update Test\", \"zh-CN\": \"CMIT 更新测试\"}',NULL,'[\"artifact_cmit_test_result\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('76645808-9cfe-4b40-b460-cebbbac28bea','node_report_publish','cmit_kb_update_template_01','cmit_test_owner','report','report_main','task','{\"en-US\": \"Publish Test Report\", \"zh-CN\": \"测试报告发布\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('913ec417-50c7-4112-8f95-cc10f80eb6da','node_ms_issue_analysis_reviewer','cmit_kb_update_template_01','cmit_reviewer','ms_test','ms_issue','task','{\"en-US\": \"MS Update Issue Analysis_Reviewer\", \"zh-CN\": \"MS 更新问题分析_审核者\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('9289870d-f8ad-4337-838f-6b0ab14e47b8','node_prep_env_self_check','cmit_kb_update_template_01','cmit_publisher','prep','prep_data','task','{\"en-US\": \"Perform Environment Self-check\", \"zh-CN\": \"环境自检\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('967e6cb7-0306-4a3d-95bb-bf021ebf60fb','node_cmit_predownload_notice','cmit_kb_update_template_01','cmit_pm','cmit_test','cmit_execute','task','{\"en-US\": \"Notify CMIT Update Pre-download\", \"zh-CN\": \"CMIT 更新预下载通知\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('a387cdbc-dd99-4bfa-9d67-6f6a195d3bae','node_report_write','cmit_kb_update_template_01','cmit_test_owner','report','report_main','task','{\"en-US\": \"Write Test Report\", \"zh-CN\": \"填写测试报告\"}',NULL,'[\"artifact_test_report\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('a4680a34-de0d-41b3-baa9-98d690ce8a1b','node_post_backup_data','cmit_kb_update_template_01','cmit_tester','post_release','post_backup','task','{\"en-US\": \"Test Data Backup\", \"zh-CN\": \"测试数据备份\"}',NULL,'[\"artifact_backup_data\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('a5baa9d4-6091-4ed7-bae2-8a35a4d84284','node_review_submit','cmit_kb_update_template_01','cmit_pm','review','review_doc','task','{\"en-US\": \"Submit Report for Review\", \"zh-CN\": \"提交报告审核\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('a763d778-1b3f-4790-a0b9-f2f67356187d','node_ms_pretest','cmit_kb_update_template_01','cmit_tester','ms_test','ms_pretest','task','{\"en-US\": \"Run Microsoft Update Pre-test\", \"zh-CN\": \"MS 更新预测试\"}',NULL,'[\"artifact_ms_pretest_result\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('ad529203-fa9d-4ca0-a3ce-5f68f042d21d','node_post_observe_release','cmit_kb_update_template_01','cmit_publisher','post_release','post_observe','task','{\"en-US\": \"Observe Release Status\", \"zh-CN\": \"观察发布情况\"}',NULL,'[\"artifact_observation_result\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('b200d495-7c40-483f-9f40-a85e02edc859','node_review_verify_report','cmit_kb_update_template_01','cmit_pm','review','review_doc','review','{\"en-US\": \"Verify Test Report\", \"zh-CN\": \"测试报告核对\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('b2610a64-6b8f-41e2-924b-ea1bd561f929','node_review_release_decision','cmit_kb_update_template_01','cmit_reviewer','review','review_release','decision','{\"en-US\": \"Approve Release\", \"zh-CN\": \"同意发布\"}',NULL,'[\"artifact_release_approval\"]',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('b653e9e0-c9b9-46de-98e7-ae9b879077ef','node_review_update_notice','cmit_kb_update_template_01','cmit_pm','review','review_notice','task','{\"en-US\": \"Send Update Release Notice\", \"zh-CN\": \"更新发布通知\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('becc0b8e-2c35-46fc-8a0a-49be34ac05bc','node_prep_uc_data_generate','cmit_kb_update_template_01','cmit_publisher','prep','prep_data','task','{\"en-US\": \"Generate UC Data\", \"zh-CN\": \"UC 数据生成\"}',NULL,'[\"artifact_uc_actual_data\"]',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('c10d5231-74ea-474a-94d5-ae7fff8722a9','node_ms_cmit_pretest_submit','cmit_kb_update_template_01','cmit_dev','ms_test','ms_build','task','{\"en-US\": \"Submit CMIT Update for Testing\", \"zh-CN\": \"CMIT 更新提测\"}',NULL,'[\"artifact_cmit_test_request\"]',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('c5ee5ac2-5ce7-4bed-9c72-1dbf6b9dd494','node_review_department_sync','cmit_kb_update_template_01','cmit_pm','review','review_notice','task','{\"en-US\": \"Notify Departments and Follow Up\", \"zh-CN\": \"各部门通知和后续沟通\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('c603b62b-3454-4f23-9ef2-c8b70238a5ec','node_ms_release_notice','cmit_kb_update_template_01','cmit_pm','ms_test','ms_release_notice','task','{\"en-US\": \"Microsoft Update Release Notice\", \"zh-CN\": \"MS 更新发布通知\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('caed9904-204e-4a79-a136-b0dc3e99f451','node_ms_finalize_test_plan','cmit_kb_update_template_01','cmit_test_owner','ms_test','ms_pretest','task','{\"en-US\": \"Finalize Test Plan\", \"zh-CN\": \"测试方案定稿\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('d012c39b-8012-4588-9280-87c023e22578','node_cmit_decide_normal','cmit_kb_update_template_01','cmit_test_owner','cmit_test','cmit_execute','decision','{\"en-US\": \"Is CMIT Update Normal?\", \"zh-CN\": \"CMIT 更新是否正常\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('d811a76d-f47a-4e19-a85b-82175178d7c7','node_review_release_audit','cmit_kb_update_template_01','cmit_reviewer','review','review_release','review','{\"en-US\": \"Review Whether to Release\", \"zh-CN\": \"审核是否发布\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('d8839709-6619-427a-99c5-0a9de47af36b','node_ms_pretest_apply','cmit_kb_update_template_01','cmit_publisher','ms_test','ms_release_notice','task','{\"en-US\": \"Pre-test and Pre-apply Release Notes\", \"zh-CN\": \"发布预测试和说明预申请\"}',NULL,NULL,3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('db8ace62-28b2-4bc6-971b-a660ba7e3a0a','node_prep_plan_casewrite','cmit_kb_update_template_01','cmit_test_owner','prep','prep_plan','task','{\"en-US\": \"Draft Initial Plan and Write Test Cases\", \"zh-CN\": \"方案初稿和用例撰写\"}',NULL,'[\"artifact_test_plan_draft\", \"artifact_test_cases\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('e322365e-4552-481c-bff0-35558462bef4','node_cmit_analyze_result','cmit_kb_update_template_01','cmit_test_owner','cmit_test','cmit_execute','task','{\"en-US\": \"Analyze CMIT Test Result_Owner\", \"zh-CN\": \"测试结果分析_测试负责人\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('e86ee1bd-5e5e-4327-87b2-a52f5db71aec','node_ms_decide_normal','cmit_kb_update_template_01','cmit_test_owner','ms_test','ms_pretest','decision','{\"en-US\": \"Is MS Update Normal?\", \"zh-CN\": \"MS 更新是否正常\"}',NULL,NULL,3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('ed242817-e56f-48f3-9fb8-bc480d5f0e22','node_release_notify_customer','cmit_kb_update_template_01','cmit_publisher','release','release_main','task','{\"en-US\": \"Notify Customers\", \"zh-CN\": \"通知客户\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('f5bd9550-ad5d-4182-8842-c2d57ffd9ad5','node_release_package_publish','cmit_kb_update_template_01','cmit_publisher','release','release_main','milestone','{\"en-US\": \"CMIT Update Package Release\", \"zh-CN\": \"CMIT 更新包发布\"}',NULL,NULL,3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('f6c78483-72fe-4cc7-a08e-be70d6622b2c','node_ms_doc_publish_decision','cmit_kb_update_template_01','cmit_doc_reviewer','ms_test','ms_doc','decision','{\"en-US\": \"Update Package Notes Ready for Release\", \"zh-CN\": \"更新包说明可发布\"}',NULL,'[\"artifact_release_note_draft\"]',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('fc3eb095-ead8-454d-9497-0344649b24ed','node_ms_cmit_make','cmit_kb_update_template_01','cmit_dev','ms_test','ms_build','task','{\"en-US\": \"Build CMIT Update\", \"zh-CN\": \"CMIT 更新制作\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL);
/*!40000 ALTER TABLE `swimlane_node` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_node_instance`
--

DROP TABLE IF EXISTS `swimlane_node_instance`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_node_instance` (
  `instance_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '实例ID',
  `iteration_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '迭代ID',
  `template_node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '模板节点ID',
  `swimlane_node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '泳道节点ID',
  `status` enum('PLANNED','ACTIVE','COMPLETED','BLOCKED','ERROR') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点状态',
  `actual_start_time` datetime DEFAULT NULL COMMENT '实际开始时间',
  `actual_end_time` datetime DEFAULT NULL COMMENT '实际结束时间',
  `assignee` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '负责人',
  `completed_count` int NOT NULL COMMENT '完成数量',
  `total_count` int NOT NULL COMMENT '总数量',
  `links` text COLLATE utf8mb4_unicode_ci COMMENT '关联链接',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`,`instance_id`),
  UNIQUE KEY `instance_id` (`instance_id`),
  KEY `ix_swimlane_node_instance_status` (`status`),
  KEY `ix_swimlane_node_instance_swimlane_node_id` (`swimlane_node_id`),
  KEY `ix_swimlane_node_instance_template_node_id` (`template_node_id`),
  KEY `ix_swimlane_node_instance_iteration_id` (`iteration_id`),
  KEY `ix_swimlane_node_instance_assignee` (`assignee`),
  CONSTRAINT `fk_node_instance_iteration` FOREIGN KEY (`iteration_id`) REFERENCES `iteration_instance` (`instance_id`) ON DELETE CASCADE,
  CONSTRAINT `swimlane_node_instance_ibfk_2` FOREIGN KEY (`template_node_id`) REFERENCES `swimlane_node` (`node_id`),
  CONSTRAINT `swimlane_node_instance_ibfk_3` FOREIGN KEY (`swimlane_node_id`) REFERENCES `swimlane_node` (`node_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_node_instance`
--

LOCK TABLES `swimlane_node_instance` WRITE;
/*!40000 ALTER TABLE `swimlane_node_instance` DISABLE KEYS */;
/*!40000 ALTER TABLE `swimlane_node_instance` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_role`
--

DROP TABLE IF EXISTS `swimlane_role`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_role` (
  `id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `role_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `template_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `role_name` json NOT NULL,
  `order` int NOT NULL,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `is_deleted` tinyint(1) DEFAULT '0',
  `short_name` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '角色简称',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '角色描述',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_role_template` (`role_id`,`template_id`),
  KEY `idx_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_role`
--

LOCK TABLES `swimlane_role` WRITE;
/*!40000 ALTER TABLE `swimlane_role` DISABLE KEYS */;
INSERT INTO `swimlane_role` VALUES ('05c06c22-ed80-4bd0-8362-eb10b3fd7483','cmit_test_owner','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Test Owner\", \"zh-CN\": \"CMIT 更新测试负责人\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('24b0a9d9-d0f1-4dd3-b9b4-350e390e8fa9','cmit_doc_reviewer','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Documentation Reviewer\", \"zh-CN\": \"CMIT 更新说明审核者\"}',7,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('2e728cfa-20a0-4d08-ad4e-c35dd207a5df','cmit_tester','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Test Executor\", \"zh-CN\": \"CMIT 更新测试执行者\"}',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('462fae3d-6bef-44b5-8b91-4c504b309daf','ms','cmit_kb_update_template_01','{\"en-US\": \"Microsoft\", \"zh-CN\": \"MS 微软\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('a54fb973-ee4e-4efe-8c80-eb83f8b19d83','cmit_dev','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Developer\", \"zh-CN\": \"CMIT 更新开发者\"}',4,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('d9700b6a-ed79-406a-a1c3-c136bf538778','cmit_publisher','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Publisher\", \"zh-CN\": \"CMIT 更新发布者\"}',8,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('f403f9c0-896c-48d7-883d-8da9eb003215','cmit_pm','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Project Manager\", \"zh-CN\": \"CMIT 更新项目经理\"}',6,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('f523bdbb-7df4-4c28-9f2c-3fbb65e05062','cmit_reviewer','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Reviewer\", \"zh-CN\": \"CMIT 更新审核者\"}',5,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL);
/*!40000 ALTER TABLE `swimlane_role` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_stage`
--

DROP TABLE IF EXISTS `swimlane_stage`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_stage` (
  `id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `stage_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `template_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `stage_name` json NOT NULL,
  `order` int NOT NULL,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `is_deleted` tinyint(1) DEFAULT '0',
  `short_name` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '阶段简称',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '阶段描述',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_stage_template` (`stage_id`,`template_id`),
  KEY `idx_template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_stage`
--

LOCK TABLES `swimlane_stage` WRITE;
/*!40000 ALTER TABLE `swimlane_stage` DISABLE KEYS */;
INSERT INTO `swimlane_stage` VALUES ('1d269a7a-e023-40e8-9bbb-15a30d684f0a','report','cmit_kb_update_template_01','{\"en-US\": \"Reporting\", \"zh-CN\": \"报告阶段\"}',4,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('47413c9f-45a4-4f2f-bd27-99d2c070111e','prep','cmit_kb_update_template_01','{\"en-US\": \"Preparation for R&D Testing\", \"zh-CN\": \"研发测试准备\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('4b239d8e-6a97-4003-b5ed-b83af09ed43c','post_release','cmit_kb_update_template_01','{\"en-US\": \"Post Release\", \"zh-CN\": \"发布后\"}',7,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('a9c4bc8a-9b20-41a3-b309-7d486f8c9882','release','cmit_kb_update_template_01','{\"en-US\": \"Release\", \"zh-CN\": \"发布阶段\"}',6,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('e186cbac-6cf6-433a-826c-749fdaf83f3a','review','cmit_kb_update_template_01','{\"en-US\": \"Review\", \"zh-CN\": \"审核阶段\"}',5,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('e4c371a3-33f0-44e0-a40b-d88a8f6d14b7','ms_test','cmit_kb_update_template_01','{\"en-US\": \"Microsoft Update Testing\", \"zh-CN\": \"MS 更新测试\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),('f6a426f3-076d-49d0-960a-0ab259fa6442','cmit_test','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Testing\", \"zh-CN\": \"CMIT 更新测试\"}',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL);
/*!40000 ALTER TABLE `swimlane_stage` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_template`
--

DROP TABLE IF EXISTS `swimlane_template`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_template` (
  `id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `template_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL,
  `template_name` varchar(500) COLLATE utf8mb4_unicode_ci NOT NULL,
  `version` varchar(20) COLLATE utf8mb4_unicode_ci NOT NULL,
  `description` text COLLATE utf8mb4_unicode_ci,
  `is_default` tinyint(1) DEFAULT '0',
  `meta` json NOT NULL,
  `project_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `schedule_type` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `schedule_start_date` datetime DEFAULT NULL,
  `iteration_count` int DEFAULT '12',
  `custom_interval_days` int DEFAULT NULL,
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `is_deleted` tinyint(1) DEFAULT '0',
  PRIMARY KEY (`id`),
  UNIQUE KEY `template_id` (`template_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_template`
--

LOCK TABLES `swimlane_template` WRITE;
/*!40000 ALTER TABLE `swimlane_template` DISABLE KEYS */;
INSERT INTO `swimlane_template` VALUES ('543f5c0a-9d07-4ac2-a23e-435c7442e047','cmit_kb_update_template_01','{\"zh_CN\": \"CMIT KB 更新研发、测试、发布完整流程\", \"en_US\": \"CMIT KB Update End-to-End R&D, Testing, and Release Flow\"}','1.1.0','{\"zh_CN\": \"依据现有流程图整理，覆盖研发测试准备、MS 更新测试、CMIT 更新测试、报告、审核、发布及发布后处理。\", \"en_US\": \"Organized from the existing flowchart, covering preparation, Microsoft update testing, CMIT update testing, reporting, review, release, and post-release handling.\"}',1,'{\"defaultLocale\": \"zh-CN\", \"supportedLocales\": [\"zh-CN\", \"en-US\"]}','cmit_kb_update','monthly',NULL,12,NULL,NULL,NULL,'2026-06-24 12:22:21','2026-06-24 12:22:21',0);
/*!40000 ALTER TABLE `swimlane_template` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `task`
--

DROP TABLE IF EXISTS `task`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `task` (
  `task_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务ID',
  `node_instance_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点实例ID',
  `iteration_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '迭代ID',
  `task_name` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务名称',
  `task_type` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '任务类型',
  `status` enum('PENDING','IN_PROGRESS','COMPLETED','FAILED','CANCELLED') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务状态',
  `assignee` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '执行人',
  `start_time` datetime DEFAULT NULL COMMENT '开始时间',
  `end_time` datetime DEFAULT NULL COMMENT '结束时间',
  `tfs_task_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'TFS任务ID',
  `tfs_status` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'TFS状态',
  `description` text COLLATE utf8mb4_unicode_ci COMMENT '任务描述',
  `output_file_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '输出文件ID',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`,`task_id`),
  UNIQUE KEY `task_id` (`task_id`),
  KEY `ix_task_status` (`status`),
  KEY `ix_task_tfs_task_id` (`tfs_task_id`),
  KEY `ix_task_node_instance_id` (`node_instance_id`),
  KEY `ix_task_assignee` (`assignee`),
  KEY `ix_task_iteration_id` (`iteration_id`),
  CONSTRAINT `task_ibfk_1` FOREIGN KEY (`node_instance_id`) REFERENCES `swimlane_node_instance` (`instance_id`),
  CONSTRAINT `task_ibfk_2` FOREIGN KEY (`iteration_id`) REFERENCES `monthly_iteration` (`iteration_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `task`
--

LOCK TABLES `task` WRITE;
/*!40000 ALTER TABLE `task` DISABLE KEYS */;
/*!40000 ALTER TABLE `task` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `task_instance`
--

DROP TABLE IF EXISTS `task_instance`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `task_instance` (
  `instance_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '实例ID',
  `project_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '项目ID',
  `template_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '泳道图模板ID',
  `node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点ID',
  `config_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '关联的node_task_config配置ID',
  `iteration_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '所属迭代ID',
  `task_name` varchar(200) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务名称',
  `task_owner` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '实际任务所有人',
  `system_source` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '数据来源系统',
  `external_task_id` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '外部系统任务ID',
  `status` enum('PENDING','IN_PROGRESS','COMPLETED','BLOCKED','CANCELLED') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '任务状态',
  `planned_start_date` datetime DEFAULT NULL COMMENT '计划开始日期',
  `planned_end_date` datetime DEFAULT NULL COMMENT '计划结束日期',
  `actual_start_date` datetime DEFAULT NULL COMMENT '实际开始日期',
  `actual_end_date` datetime DEFAULT NULL COMMENT '实际结束日期',
  `collected_at` datetime DEFAULT NULL COMMENT '数据采集时间',
  `collector_type` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '采集器类型',
  `raw_data` text COLLATE utf8mb4_unicode_ci COMMENT '原始采集数据',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`,`instance_id`),
  UNIQUE KEY `instance_id` (`instance_id`),
  KEY `ix_task_instance_project_id` (`project_id`),
  KEY `ix_task_instance_template_id` (`template_id`),
  KEY `ix_task_instance_iteration_id` (`iteration_id`),
  KEY `ix_task_instance_config_id` (`config_id`),
  KEY `ix_task_instance_node_id` (`node_id`),
  CONSTRAINT `task_instance_ibfk_1` FOREIGN KEY (`project_id`) REFERENCES `project` (`project_id`),
  CONSTRAINT `task_instance_ibfk_2` FOREIGN KEY (`template_id`) REFERENCES `swimlane_template` (`template_id`),
  CONSTRAINT `task_instance_ibfk_3` FOREIGN KEY (`node_id`) REFERENCES `swimlane_node` (`node_id`),
  CONSTRAINT `task_instance_ibfk_4` FOREIGN KEY (`config_id`) REFERENCES `node_task_config` (`config_id`),
  CONSTRAINT `task_instance_ibfk_5` FOREIGN KEY (`iteration_id`) REFERENCES `monthly_iteration` (`iteration_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `task_instance`
--

LOCK TABLES `task_instance` WRITE;
/*!40000 ALTER TABLE `task_instance` DISABLE KEYS */;
/*!40000 ALTER TABLE `task_instance` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `task_progress`
--

DROP TABLE IF EXISTS `task_progress`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `task_progress` (
  `node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点ID',
  `total_tasks` int NOT NULL COMMENT '总任务数',
  `completed_tasks` int NOT NULL COMMENT '已完成任务数',
  `progress_percentage` float NOT NULL COMMENT '进度百分比',
  `last_update_time` datetime NOT NULL COMMENT '最后更新时间',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `node_id` (`node_id`),
  CONSTRAINT `task_progress_ibfk_1` FOREIGN KEY (`node_id`) REFERENCES `process_node` (`node_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `task_progress`
--

LOCK TABLES `task_progress` WRITE;
/*!40000 ALTER TABLE `task_progress` DISABLE KEYS */;
/*!40000 ALTER TABLE `task_progress` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `tfs_sync_log`
--

DROP TABLE IF EXISTS `tfs_sync_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `tfs_sync_log` (
  `node_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '节点ID',
  `sync_type` enum('PULL','PUSH') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '同步类型',
  `tfs_work_item_id` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT 'TFS工作项ID',
  `sync_status` enum('SUCCESS','FAILED','PARTIAL') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '同步状态',
  `sync_data` text COLLATE utf8mb4_unicode_ci COMMENT '同步数据',
  `sync_result` text COLLATE utf8mb4_unicode_ci COMMENT '同步结果',
  `error_message` text COLLATE utf8mb4_unicode_ci COMMENT '错误信息',
  `sync_time` datetime NOT NULL COMMENT '同步时间',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  KEY `ix_tfs_sync_log_node_id` (`node_id`),
  CONSTRAINT `tfs_sync_log_ibfk_1` FOREIGN KEY (`node_id`) REFERENCES `process_node` (`node_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `tfs_sync_log`
--

LOCK TABLES `tfs_sync_log` WRITE;
/*!40000 ALTER TABLE `tfs_sync_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `tfs_sync_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `user`
--

DROP TABLE IF EXISTS `user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `user` (
  `user_id` varchar(50) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户ID',
  `user_name` varchar(100) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户名',
  `email` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '邮箱',
  `password_hash` varchar(255) COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '密码哈希',
  `role_level` enum('ADMIN','PM','MEMBER') COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '权限等级',
  `department` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '部门',
  `position` varchar(100) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '职位',
  `phone` varchar(20) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '电话',
  `is_active` tinyint(1) NOT NULL COMMENT '是否激活',
  `last_login_time` datetime DEFAULT NULL COMMENT '最后登录时间',
  `id` int NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `created_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '创建人',
  `updated_by` varchar(50) COLLATE utf8mb4_unicode_ci DEFAULT NULL COMMENT '更新人',
  `created_at` datetime NOT NULL COMMENT '创建时间',
  `updated_at` datetime NOT NULL COMMENT '更新时间',
  `is_deleted` tinyint(1) NOT NULL COMMENT '是否删除（软删除）',
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  UNIQUE KEY `ix_user_email` (`email`),
  KEY `ix_user_is_active` (`is_active`),
  KEY `ix_user_role_level` (`role_level`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `user`
--

LOCK TABLES `user` WRITE;
/*!40000 ALTER TABLE `user` DISABLE KEYS */;
INSERT INTO `user` VALUES ('user_wangxf_admin','wangxf','wangxf@example.com','$argon2id$v=19$m=65536,t=3,p=4$RMYSn/zwYN2HU+EUFqvskg$6LbWZdlhCVwt3maiYt7KQRi5AwTXvnt/gMBt5oWZ/Gk','ADMIN',NULL,NULL,NULL,1,'2026-07-10 13:12:02',1,NULL,NULL,'2026-06-24 12:54:13','2026-07-10 13:12:02',0),('user_wangxf_pm','wangxf_pm','wangxf_pm@example.com','$argon2id$v=19$m=65536,t=3,p=4$B/Q7giEuHYvGY6ExQoXBaQ$oCoQ+hRLaXpslOEreO2YYeAqh6650PuP5CMyxSThQ40','PM',NULL,NULL,NULL,1,'2026-07-10 13:49:51',2,NULL,NULL,'2026-06-24 12:54:13','2026-07-10 13:49:51',0),('user_wangxf_member','wangxf_member','wangxf_member@example.com','$argon2id$v=19$m=65536,t=3,p=4$3jksiHQHNsvws0kg6hfoDQ$5MuvVfoXTY+Of8sv/80LuWeB1I+ZzF4cvEn8A3uOj38','MEMBER',NULL,NULL,NULL,1,'2026-07-02 12:25:39',3,NULL,NULL,'2026-06-24 12:54:13','2026-07-02 12:25:39',0);
/*!40000 ALTER TABLE `user` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping events for database 'ppm_platform'
--

--
-- Dumping routines for database 'ppm_platform'
--
/*!50003 DROP PROCEDURE IF EXISTS `AddColumnIfNotExists` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = gbk */ ;
/*!50003 SET character_set_results = gbk */ ;
/*!50003 SET collation_connection  = gbk_chinese_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `AddColumnIfNotExists`(
    IN tableName VARCHAR(100),
    IN columnName VARCHAR(100),
    IN columnDefinition VARCHAR(500)
)
BEGIN
    DECLARE columnCount INT DEFAULT 0;
    
    SELECT COUNT(*) INTO columnCount
    FROM information_schema.columns
    WHERE table_schema = DATABASE()
      AND table_name = tableName
      AND column_name = columnName;
    
    IF columnCount = 0 THEN
        SET @sql = CONCAT('ALTER TABLE `', tableName, '` ADD COLUMN `', columnName, '` ', columnDefinition);
        PREPARE stmt FROM @sql;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
        SELECT CONCAT('Added column: ', tableName, '.', columnName) AS 'result';
    ELSE
        SELECT CONCAT('Column exists, skipped: ', tableName, '.', columnName) AS 'result';
    END IF;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `AddIndexIfNotExists` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = gbk */ ;
/*!50003 SET character_set_results = gbk */ ;
/*!50003 SET collation_connection  = gbk_chinese_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `AddIndexIfNotExists`(
    IN tableName VARCHAR(100),
    IN indexName VARCHAR(100),
    IN indexColumns VARCHAR(500)
)
BEGIN
    DECLARE indexCount INT DEFAULT 0;
    
    SELECT COUNT(*) INTO indexCount
    FROM information_schema.statistics
    WHERE table_schema = DATABASE()
      AND table_name = tableName
      AND index_name = indexName;
    
    IF indexCount = 0 THEN
        SET @sql = CONCAT('CREATE INDEX `', indexName, '` ON `', tableName, '`(', indexColumns, ')');
        PREPARE stmt FROM @sql;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
        SELECT CONCAT('Added index: ', tableName, '.', indexName) AS 'result';
    ELSE
        SELECT CONCAT('Index exists, skipped: ', tableName, '.', indexName) AS 'result';
    END IF;
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!50003 DROP PROCEDURE IF EXISTS `MigrateEmailConfig` */;
/*!50003 SET @saved_cs_client      = @@character_set_client */ ;
/*!50003 SET @saved_cs_results     = @@character_set_results */ ;
/*!50003 SET @saved_col_connection = @@collation_connection */ ;
/*!50003 SET character_set_client  = gbk */ ;
/*!50003 SET character_set_results = gbk */ ;
/*!50003 SET collation_connection  = gbk_chinese_ci */ ;
/*!50003 SET @saved_sql_mode       = @@sql_mode */ ;
/*!50003 SET sql_mode              = 'ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION' */ ;
DELIMITER ;;
CREATE DEFINER=`root`@`localhost` PROCEDURE `MigrateEmailConfig`()
BEGIN
    
    
    
    CREATE TABLE IF NOT EXISTS `project_email_config` (
        `config_id` VARCHAR(50) NOT NULL COMMENT '配置ID',
        `project_id` VARCHAR(50) NOT NULL COMMENT '项目ID',
        `email_address` VARCHAR(200) NOT NULL COMMENT '邮箱地址',
        `email_password` TEXT NOT NULL COMMENT '加密后的密码',
        `imap_server` VARCHAR(200) NOT NULL COMMENT 'IMAP服务器地址',
        `imap_port` INT DEFAULT 993 COMMENT 'IMAP端口',
        `use_ssl` BOOLEAN DEFAULT TRUE COMMENT '是否使用SSL',
        `is_default` BOOLEAN DEFAULT FALSE COMMENT '是否为项目默认邮箱',
        `is_active` BOOLEAN DEFAULT TRUE COMMENT '是否启用',
        `is_auto_sync` BOOLEAN DEFAULT FALSE COMMENT '是否开启自动同步',
        `sync_interval_minutes` INT DEFAULT 5 COMMENT '同步间隔（分钟）',
        `last_sync_status` ENUM('idle', 'syncing', 'success', 'failed', 'disabled') DEFAULT 'idle' COMMENT '最后同步状态',
        `last_sync_time` DATETIME NULL COMMENT '最后同步时间',
        `last_sync_error` TEXT NULL COMMENT '最后同步错误信息',
        `sync_folders` TEXT NULL COMMENT '同步的邮件文件夹列表（JSON）',
        `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
        `is_deleted` BOOLEAN DEFAULT FALSE COMMENT '是否删除',
        PRIMARY KEY (`config_id`),
        INDEX `idx_project_id` (`project_id`),
        INDEX `idx_email_address` (`email_address`),
        INDEX `idx_is_default` (`is_default`),
        CONSTRAINT `fk_email_config_project` FOREIGN KEY (`project_id`) REFERENCES `project`(`project_id`) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='项目邮箱配置表';
    
    SELECT 'Table created: project_email_config' AS 'step';
    
    
    
    
    CREATE TABLE IF NOT EXISTS `email_raw_message` (
        `message_id` VARCHAR(200) NOT NULL COMMENT '邮件唯一标识',
        `config_id` VARCHAR(50) NOT NULL COMMENT '邮箱配置ID',
        `project_id` VARCHAR(50) NOT NULL COMMENT '项目ID',
        `subject` VARCHAR(500) NULL COMMENT '邮件主题',
        `sender` VARCHAR(200) NULL COMMENT '发件人',
        `recipients` TEXT NULL COMMENT '收件人列表（JSON）',
        `sent_time` DATETIME NULL COMMENT '发送时间',
        `received_time` DATETIME NULL COMMENT '接收时间',
        `folder` VARCHAR(100) DEFAULT 'INBOX' COMMENT '邮件文件夹',
        `body_text` TEXT NULL COMMENT '纯文本正文',
        `body_html` TEXT NULL COMMENT 'HTML正文',
        `attachments` TEXT NULL COMMENT '附件元数据（JSON）',
        `raw_headers` TEXT NULL COMMENT '原始邮件头（JSON）',
        `is_processed` BOOLEAN DEFAULT FALSE COMMENT '是否已解析处理',
        `processed_at` DATETIME NULL COMMENT '解析处理时间',
        `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
        `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
        `is_deleted` BOOLEAN DEFAULT FALSE COMMENT '是否删除',
        PRIMARY KEY (`message_id`),
        INDEX `idx_config_id` (`config_id`),
        INDEX `idx_project_id` (`project_id`),
        INDEX `idx_sent_time` (`sent_time`),
        INDEX `idx_folder` (`folder`),
        INDEX `idx_is_processed` (`is_processed`),
        CONSTRAINT `fk_raw_message_config` FOREIGN KEY (`config_id`) REFERENCES `project_email_config`(`config_id`) ON DELETE CASCADE,
        CONSTRAINT `fk_raw_message_project` FOREIGN KEY (`project_id`) REFERENCES `project`(`project_id`) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='邮件原始数据表';
    
    SELECT 'Table created: email_raw_message' AS 'step';
    
    
    
    
    CALL AddColumnIfNotExists('node_task_config', 'email_use_default', 'BOOLEAN DEFAULT TRUE COMMENT ''是否使用项目默认邮箱''');
    CALL AddColumnIfNotExists('node_task_config', 'email_config_id', 'VARCHAR(50) NULL COMMENT ''自定义邮箱配置ID''');
    CALL AddColumnIfNotExists('node_task_config', 'email_filter_keywords', 'VARCHAR(500) NULL COMMENT ''邮件过滤关键词（逗号分隔）''');
    CALL AddColumnIfNotExists('node_task_config', 'email_folder', 'VARCHAR(100) DEFAULT ''INBOX'' COMMENT ''读取的邮件文件夹''');
    
    SELECT 'Columns added to node_task_config' AS 'step';
    
    
    
    
    
    SELECT column_type INTO @currentEnum
    FROM information_schema.columns
    WHERE table_schema = DATABASE()
      AND table_name = 'node_task_config'
      AND column_name = 'completion_system';
    
    IF @currentEnum NOT LIKE '%email_imap%' THEN
        ALTER TABLE `node_task_config` 
        MODIFY COLUMN `completion_system` ENUM('tfs', 'outlook', 'email_imap', 'aliyun_uc', 'dev_env', 'manual_test', 'auto_test', 'other') NULL COMMENT '任务完成系统';
        SELECT 'Enum updated: email_imap added to completion_system' AS 'step';
    ELSE
        SELECT 'Enum already contains email_imap, skipped' AS 'step';
    END IF;
    
    
    
    
    CALL AddIndexIfNotExists('project_email_config', 'idx_email_config_project_active', '`project_id`, `is_active`');
    CALL AddIndexIfNotExists('project_email_config', 'idx_email_config_default', '`project_id`, `is_default`, `is_active`');
    CALL AddIndexIfNotExists('project_email_config', 'idx_email_config_sync_status', '`last_sync_status`, `is_auto_sync`');
    
    SELECT 'Indexes created' AS 'step';
    
    
    
    
    SELECT 'All migrations completed successfully!' AS 'result';
END ;;
DELIMITER ;
/*!50003 SET sql_mode              = @saved_sql_mode */ ;
/*!50003 SET character_set_client  = @saved_cs_client */ ;
/*!50003 SET character_set_results = @saved_cs_results */ ;
/*!50003 SET collation_connection  = @saved_col_connection */ ;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-07-10 13:57:58
