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
INSERT INTO `email_raw_message` VALUES ('<NT0PR01MB1262FFAE2E1AEBD5216B1A2EC1FB2@NT0PR01MB1262.CHNPR01.prod.partner.outlook.cn>','cmit_kb_update_email_d3520585','cmit_kb_update','a32594fc3d0ab495','email','2026-07-12 21:54:40','CMIT 月度更新”测试准备“节点','wangxf@cmgos.com','[\"cmit_kb_info@cmgos.com\"]','2026-07-12 21:53:03','2026-07-12 21:53:11','INBOX','\r\n\r\nCMIT 月度更新”测试准备“节点，状态”已完成“\r\n','<html xmlns:v=\"urn:schemas-microsoft-com:vml\" xmlns:o=\"urn:schemas-microsoft-com:office:office\" xmlns:w=\"urn:schemas-microsoft-com:office:word\" xmlns:m=\"http://schemas.microsoft.com/office/2004/12/omml\" xmlns=\"http://www.w3.org/TR/REC-html40\">\r\n<head>\r\n<meta http-equiv=\"Content-Type\" content=\"text/html; charset=utf-8\">\r\n<meta name=\"Generator\" content=\"Microsoft Word 15 (filtered medium)\">\r\n<style><!--\r\n/* Font Definitions */\r\n@font-face\r\n	{font-family:\"Cambria Math\";\r\n	panose-1:2 4 5 3 5 4 6 3 2 4;}\r\n@font-face\r\n	{font-family:等线;\r\n	panose-1:2 1 6 0 3 1 1 1 1 1;}\r\n@font-face\r\n	{font-family:\"\\@等线\";\r\n	panose-1:2 1 6 0 3 1 1 1 1 1;}\r\n/* Style Definitions */\r\np.MsoNormal, li.MsoNormal, div.MsoNormal\r\n	{margin:0cm;\r\n	text-align:justify;\r\n	text-justify:inter-ideograph;\r\n	font-size:10.5pt;\r\n	font-family:等线;\r\n	mso-ligatures:standardcontextual;}\r\nspan.EmailStyle17\r\n	{mso-style-type:personal-compose;\r\n	font-family:等线;\r\n	color:windowtext;}\r\n.MsoChpDefault\r\n	{mso-style-type:export-only;\r\n	font-size:10.5pt;}\r\n/* Page Definitions */\r\n@page WordSection1\r\n	{size:612.0pt 792.0pt;\r\n	margin:72.0pt 90.0pt 72.0pt 90.0pt;}\r\ndiv.WordSection1\r\n	{page:WordSection1;}\r\n--></style><!--[if gte mso 9]><xml>\r\n<o:shapedefaults v:ext=\"edit\" spidmax=\"1026\" />\r\n</xml><![endif]--><!--[if gte mso 9]><xml>\r\n<o:shapelayout v:ext=\"edit\">\r\n<o:idmap v:ext=\"edit\" data=\"1\" />\r\n</o:shapelayout></xml><![endif]-->\r\n</head>\r\n<body lang=\"ZH-CN\" link=\"#0563C1\" vlink=\"#954F72\" style=\"word-wrap:break-word;text-justify-trim:punctuation\">\r\n<div class=\"WordSection1\">\r\n<p class=\"MsoNormal\"><span lang=\"EN-US\"><o:p>&nbsp;</o:p></span></p>\r\n<p class=\"MsoNormal\"><span lang=\"EN-US\"><o:p>&nbsp;</o:p></span></p>\r\n<p class=\"MsoNormal\"><span lang=\"EN-US\">CMIT </span>月度更新<span lang=\"EN-US\">”</span>测试准备<span lang=\"EN-US\">“</span>节点，状态<span lang=\"EN-US\">”</span>已完成<span lang=\"EN-US\">“<o:p></o:p></span></p>\r\n</div>\r\n</body>\r\n</html>\r\n','[]','{}',0,NULL,'2026-07-12 21:54:40','2026-07-12 21:54:40',0,NULL,NULL),('<ZQZPR01MB1073C1B3E19CD9540CD150C591E82@ZQZPR01MB1073.CHNPR01.prod.partner.outlook.cn>','cmit_kb_update_email_d3520585','cmit_kb_update',NULL,'email','2026-07-10 10:32:42','关于开展2026年高温津贴有关工作的通知','zhangyc1@cmgos.com','[]','2026-06-29 08:19:58','2026-06-29 08:21:32','INBOX','根据高温天气劳动保护有关规定，为切实保障企业职工在高温天气期间的合法权益，做好高温作业劳动保护工作，现已启动2026年度高温津贴信息核验及发放工作。\r\n\r\n本次高温津贴面向企业在职职工开展信息核验，符合当地高温津贴发放政策及相关条件的人员，可按规定享受高温津贴待遇。补贴金额将根据所在地区政策、工作岗位、实际出勤情况等因素综合核定，并按规定统一发放。\r\n\r\n请各员工及时核对个人信息及补贴资格，符合条件且审核通过后，补贴资金将按规定发放至本人银行账户。为避免影响补贴审核及发放，请在规定时间内完成信息确认。\r\n\r\n请通过手机点击下方查看详情，或使用手机浏览器扫描下方二维码进行在线查看。\r\n\r\n手机点击此处查看详情<http://awhoa.cn>\r\n\r\n[cid:d50fe0d5-6067-484a-86b2-23e1f37be636]\r\n','<html>\r\n<head>\r\n<meta http-equiv=\"Content-Type\" content=\"text/html; charset=utf-8\">\r\n<style type=\"text/css\" style=\"display:none;\"> P {margin-top:0;margin-bottom:0;} </style>\r\n</head>\r\n<body dir=\"ltr\">\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n根据高温天气劳动保护有关规定，为切实保障企业职工在高温天气期间的合法权益，做好高温作业劳动保护工作，现已启动2026年度高温津贴信息核验及发放工作。</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n<br>\r\n</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n本次高温津贴面向企业在职职工开展信息核验，符合当地高温津贴发放政策及相关条件的人员，可按规定享受高温津贴待遇。补贴金额将根据所在地区政策、工作岗位、实际出勤情况等因素综合核定，并按规定统一发放。</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n<br>\r\n</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n请各员工及时核对个人信息及补贴资格，符合条件且审核通过后，补贴资金将按规定发放至本人银行账户。为避免影响补贴审核及发放，请在规定时间内完成信息确认。</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n<br>\r\n</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n请通过手机点击下方查看详情，或使用手机浏览器扫描下方二维码进行在线查看。</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n<br>\r\n</div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n<a href=\"http://awhoa.cn\" title=\"http://awhoa.cn\"><b>手机点击此处查看详情</b></a></div>\r\n<div style=\"font-family: Aptos, Aptos_EmbeddedFont, Aptos_MSFontService, Calibri, Helvetica, sans-serif; font-size: 12pt; color: rgb(0, 0, 0);\">\r\n<b><br>\r\n</b></div>\r\n<div><img id=\"image_0\" style=\"max-width: 1227px;\" size=\"13462\" data-outlook-trace=\"F:1|T:1\" src=\"cid:d50fe0d5-6067-484a-86b2-23e1f37be636\"></div>\r\n</body>\r\n</html>\r\n','[{\"filename\": \"6-29.png\", \"content_type\": \"image/png\", \"size\": 13462}]','{}',0,NULL,'2026-07-10 08:54:48','2026-07-10 08:54:48',0,NULL,NULL);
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
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='迭代实例表';
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `iteration_instance`
--

LOCK TABLES `iteration_instance` WRITE;
/*!40000 ALTER TABLE `iteration_instance` DISABLE KEYS */;
INSERT INTO `iteration_instance` VALUES (1,'iter_monthly_202607_cmit_kb_update','cmit_kb_update','cmit_kb_update_template_01','monthly','2026年7月','2026-07-01','2026-07-31','in_progress',1,NULL,NULL,'2026-07-10 10:32:43','2026-07-10 10:32:43',0),(2,'6375de5a7663d913','cmit_kb_update','cmit_kb_update_template_01','monthly','2026年4月','2026-04-01','2026-04-30','planned',1,NULL,NULL,'2026-07-10 11:04:19','2026-07-10 11:04:19',0),(3,'051b8874e51f3998','cmit_kb_update','cmit_kb_update_template_01','monthly','2026年5月','2026-05-01','2026-05-31','planned',1,NULL,NULL,'2026-07-10 11:04:19','2026-07-10 11:04:19',0),(4,'14d8bc9976472df0','cmit_kb_update','cmit_kb_update_template_01','monthly','2026年6月','2026-06-01','2026-06-30','planned',1,NULL,NULL,'2026-07-10 11:04:19','2026-07-10 11:04:19',0),(5,'0182425466d9be70','cmit_kb_update','cmit_kb_update_template_1783739239000','monthly','2026年4月','2026-04-01','2026-04-30','planned',1,NULL,NULL,'2026-07-11 21:43:24','2026-07-11 21:43:24',0),(6,'9dadb40cddd9f05b','cmit_kb_update','cmit_kb_update_template_1783739239000','monthly','2026年5月','2026-05-01','2026-05-31','planned',1,NULL,NULL,'2026-07-11 21:43:24','2026-07-11 21:43:24',0),(7,'7f0ed64f9a851885','cmit_kb_update','cmit_kb_update_template_1783739239000','monthly','2026年6月','2026-06-01','2026-06-30','planned',1,NULL,NULL,'2026-07-11 21:43:24','2026-07-11 21:43:24',0),(8,'a32594fc3d0ab495','cmit_kb_update','cmit_kb_update_template_1783739239000','monthly','2026年7月','2026-07-01','2026-07-31','planned',1,NULL,NULL,'2026-07-11 21:43:24','2026-07-11 21:43:24',0);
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
  `importance` enum('low','medium','high','critical') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'medium' COMMENT 'task importance',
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
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `node_task_config`
--

LOCK TABLES `node_task_config` WRITE;
/*!40000 ALTER TABLE `node_task_config` DISABLE KEYS */;
INSERT INTO `node_task_config` VALUES ('cmit_kb_update_ntc_1783864323654','cmit_kb_update','cmit_kb_update_template_1783739239000','node_1','测试准备任务',NULL,'medium',1,'email_imap','','','已完成',1,'','CMIT 月度更新”测试准备“节点，状态”已完成“','INBOX',0,1,3,'user_wangxf_pm',NULL,'2026-07-12 21:52:04','2026-07-12 21:52:04',0);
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
INSERT INTO `project_email_config` VALUES ('cmit_kb_update_email_d3520585','cmit_kb_update','cmit_kb_info@cmgos.com','gAAAAABqU5yWDa1WU9db0w2f2xoQdXJ3dvQd7S_9CpHAEmF1kfNxIO4tmYQbpQTaphBghL9nzxfVrPfetXys2181qKmzJXZEBA==','mail.cmgos.com',993,1,1,1,1,5,'success','2026-07-12 22:47:19',NULL,'[\"INBOX\"]','2026-07-09 16:31:24','2026-07-12 22:47:19',0,NULL,NULL,'mail.cmgos.com',0,1);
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
  `id` int NOT NULL AUTO_INCREMENT,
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
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `project_swimlane`
--

LOCK TABLES `project_swimlane` WRITE;
/*!40000 ALTER TABLE `project_swimlane` DISABLE KEYS */;
INSERT INTO `project_swimlane` VALUES (1,'cmit_kb_update','cmit_kb_update_template_01','1.1.0',1,NULL,NULL,'2026-06-24 12:33:46','2026-06-24 12:59:55',0);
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
  `id` int NOT NULL AUTO_INCREMENT,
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
) ENGINE=InnoDB AUTO_INCREMENT=15 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_artifact`
--

LOCK TABLES `swimlane_artifact` WRITE;
/*!40000 ALTER TABLE `swimlane_artifact` DISABLE KEYS */;
INSERT INTO `swimlane_artifact` VALUES (1,'artifact_backup_data','cmit_kb_update_template_01','{\"en-US\": \"Data Backup\", \"zh-CN\": \"数据备份\"}','data',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(2,'artifact_cmit_test_request','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Submission Request\", \"zh-CN\": \"CMIT 更新提测申请\"}','document',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(3,'artifact_cmit_test_result','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Test Result\", \"zh-CN\": \"CMIT 更新测试结果\"}','report',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(4,'artifact_development_environment','cmit_kb_update_template_01','{\"en-US\": \"Development Environment\", \"zh-CN\": \"开发环境\"}','environment',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(5,'artifact_issue_analysis_result','cmit_kb_update_template_01','{\"en-US\": \"Issue Analysis Result\", \"zh-CN\": \"问题分析结果\"}','report',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(6,'artifact_ms_pretest_result','cmit_kb_update_template_01','{\"en-US\": \"Microsoft Pre-test Result\", \"zh-CN\": \"MS 更新预测试结果\"}','report',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(7,'artifact_observation_result','cmit_kb_update_template_01','{\"en-US\": \"Observation Result\", \"zh-CN\": \"观察结果\"}','report',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(8,'artifact_release_approval','cmit_kb_update_template_01','{\"en-US\": \"Release Approval Conclusion\", \"zh-CN\": \"同意发布结论\"}','record',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(9,'artifact_release_note_draft','cmit_kb_update_template_01','{\"en-US\": \"Release Note Draft\", \"zh-CN\": \"发布说明初稿\"}','document',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(10,'artifact_test_cases','cmit_kb_update_template_01','{\"en-US\": \"Test Cases\", \"zh-CN\": \"测试用例\"}','document',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(11,'artifact_test_environment','cmit_kb_update_template_01','{\"en-US\": \"Test Environment\", \"zh-CN\": \"测试环境\"}','environment',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(12,'artifact_test_plan_draft','cmit_kb_update_template_01','{\"en-US\": \"Initial Test Plan\", \"zh-CN\": \"测试方案初稿\"}','document',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(13,'artifact_test_report','cmit_kb_update_template_01','{\"en-US\": \"Test Report\", \"zh-CN\": \"测试报告\"}','report',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL),(14,'artifact_uc_actual_data','cmit_kb_update_template_01','{\"en-US\": \"UC Actual Data\", \"zh-CN\": \"UC 实际数据\"}','data',NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL);
/*!40000 ALTER TABLE `swimlane_artifact` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_branch`
--

DROP TABLE IF EXISTS `swimlane_branch`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_branch` (
  `id` int NOT NULL AUTO_INCREMENT,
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
) ENGINE=InnoDB AUTO_INCREMENT=206 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_branch`
--

LOCK TABLES `swimlane_branch` WRITE;
/*!40000 ALTER TABLE `swimlane_branch` DISABLE KEYS */;
INSERT INTO `swimlane_branch` VALUES (1,'cmit_execute','cmit_kb_update_template_01','cmit_test','{\"en-US\": \"CMIT Validation\", \"zh-CN\": \"CMIT 验证\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(2,'cmit_issue','cmit_kb_update_template_01','cmit_test','{\"en-US\": \"Testing Issue Analysis\", \"zh-CN\": \"测试问题分析\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(3,'cmit_preload','cmit_kb_update_template_01','cmit_test','{\"en-US\": \"Pre-download\", \"zh-CN\": \"预下载\"}',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(4,'ms_build','cmit_kb_update_template_01','ms_test','{\"en-US\": \"CMIT Build and Submission\", \"zh-CN\": \"CMIT 构建与提测\"}',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(5,'ms_doc','cmit_kb_update_template_01','ms_test','{\"en-US\": \"Pre-release Documentation\", \"zh-CN\": \"预发布说明\"}',5,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(6,'ms_issue','cmit_kb_update_template_01','ms_test','{\"en-US\": \"Issue Analysis\", \"zh-CN\": \"问题分析\"}',4,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(7,'ms_pretest','cmit_kb_update_template_01','ms_test','{\"en-US\": \"Microsoft Pre-test\", \"zh-CN\": \"MS 预测试\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(8,'ms_release_notice','cmit_kb_update_template_01','ms_test','{\"en-US\": \"Microsoft Release and Notice\", \"zh-CN\": \"微软发布与通知\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(9,'post_backup','cmit_kb_update_template_01','post_release','{\"en-US\": \"Data Backup\", \"zh-CN\": \"数据备份\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(10,'post_observe','cmit_kb_update_template_01','post_release','{\"en-US\": \"Release Observation\", \"zh-CN\": \"发布观察\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(11,'prep_data','cmit_kb_update_template_01','prep','{\"en-US\": \"Environment and Data Preparation\", \"zh-CN\": \"环境与数据准备\"}',4,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(12,'prep_dev','cmit_kb_update_template_01','prep','{\"en-US\": \"Development Environment\", \"zh-CN\": \"开发环境\"}',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(13,'prep_env','cmit_kb_update_template_01','prep','{\"en-US\": \"Test Environment\", \"zh-CN\": \"测试环境\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(14,'prep_plan','cmit_kb_update_template_01','prep','{\"en-US\": \"Plan and Test Cases\", \"zh-CN\": \"方案与用例\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(15,'release_main','cmit_kb_update_template_01','release','{\"en-US\": \"Formal Release\", \"zh-CN\": \"正式发布\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(16,'report_check','cmit_kb_update_template_01','report','{\"en-US\": \"Release Check\", \"zh-CN\": \"发布检查\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(17,'report_main','cmit_kb_update_template_01','report','{\"en-US\": \"Test Reporting\", \"zh-CN\": \"测试报告\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(18,'review_doc','cmit_kb_update_template_01','review','{\"en-US\": \"Document Verification and Submission\", \"zh-CN\": \"文档核对与提交\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(19,'review_notice','cmit_kb_update_template_01','review','{\"en-US\": \"Release Notification and Communication\", \"zh-CN\": \"发布通知与沟通\"}',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(20,'review_release','cmit_kb_update_template_01','review','{\"en-US\": \"Release Review\", \"zh-CN\": \"发布审核\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(176,'stage_1_default','cmit_kb_update_template_1783739239000','stage_1','{\"en-US\": \"Default\", \"zh-CN\": \"默认\"}',1,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,NULL,'null'),(177,'stage_2_default','cmit_kb_update_template_1783739239000','stage_2','{\"en-US\": \"Default\", \"zh-CN\": \"默认\"}',1,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,NULL,'null'),(178,'stage_3_default','cmit_kb_update_template_1783739239000','stage_3','{\"en-US\": \"Default\", \"zh-CN\": \"默认\"}',1,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,NULL,'null'),(179,'stage_4_default','cmit_kb_update_template_1783739239000','stage_4','{\"en-US\": \"Default\", \"zh-CN\": \"默认\"}',1,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,NULL,'null'),(180,'stage_5_default','cmit_kb_update_template_1783739239000','stage_5','{\"en-US\": \"Default\", \"zh-CN\": \"默认\"}',1,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,NULL,'null'),(181,'stage_6_default','cmit_kb_update_template_1783739239000','stage_6','{\"en-US\": \"Default\", \"zh-CN\": \"默认\"}',1,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,NULL,'null');
/*!40000 ALTER TABLE `swimlane_branch` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_edge`
--

DROP TABLE IF EXISTS `swimlane_edge`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_edge` (
  `id` int NOT NULL AUTO_INCREMENT,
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
) ENGINE=InnoDB AUTO_INCREMENT=215 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_edge`
--

LOCK TABLES `swimlane_edge` WRITE;
/*!40000 ALTER TABLE `swimlane_edge` DISABLE KEYS */;
INSERT INTO `swimlane_edge` VALUES (1,'edge_cmit_1','cmit_kb_update_template_01','node_cmit_predownload_notice','node_cmit_predownload','handoff',NULL,'right','top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(2,'edge_cmit_10','cmit_kb_update_template_01','node_cmit_issue_analysis_pm','node_report_write','feedback','{\"en-US\": \"Analysis results enter the test report phase\", \"zh-CN\": \"分析结果进入测试报告阶段\"}','bottom','right',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(3,'edge_cmit_11','cmit_kb_update_template_01','node_cmit_issue_analysis_reviewer','node_report_write','feedback','{\"en-US\": \"Issue to Report\", \"zh-CN\": \"异常转报告\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(4,'edge_cmit_12','cmit_kb_update_template_01','node_cmit_decide_normal','node_ms_issue_analysis_pm','feedback','{\"en-US\": \"No (Abnormal)\", \"zh-CN\": \"否（异常）\"}',NULL,'top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(5,'edge_cmit_2','cmit_kb_update_template_01','node_ms_cmit_pretest_submit','node_cmit_update_test','handoff','{\"en-US\": \"Submission accepted, enter CMIT testing\", \"zh-CN\": \"提测通过，进入 CMIT 测试\"}','bottom','right',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(6,'edge_cmit_3','cmit_kb_update_template_01','node_ms_cmit_pretest_submit','node_cmit_predownload_notice','sequence','{\"en-US\": \"Submission accepted, notify pre-download\", \"zh-CN\": \"提测通过，通知预下载\"}','bottom','top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(7,'edge_cmit_4','cmit_kb_update_template_01','node_cmit_predownload','node_report_check_work','dependency','{\"en-US\": \"Supports later release checks\", \"zh-CN\": \"支持后续发布检查\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(8,'edge_cmit_5','cmit_kb_update_template_01','node_cmit_update_test','node_cmit_analyze_result','sequence',NULL,'left','right',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(9,'edge_cmit_6','cmit_kb_update_template_01','node_cmit_analyze_result','node_cmit_decide_normal','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(10,'edge_cmit_7','cmit_kb_update_template_01','node_cmit_decide_normal','node_report_write','handoff','{\"en-US\": \"Normal, proceed to reporting\", \"zh-CN\": \"正常，进入报告阶段\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(11,'edge_cmit_8','cmit_kb_update_template_01','node_cmit_decide_normal','node_cmit_issue_analysis_reviewer','feedback','{\"en-US\": \"No (Abnormal)\", \"zh-CN\": \"否（异常）\"}',NULL,'top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(12,'edge_cmit_9','cmit_kb_update_template_01','node_cmit_issue_analysis_reviewer','node_cmit_issue_analysis_pm','sequence',NULL,'right','left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(13,'edge_ms_1','cmit_kb_update_template_01','node_ms_package_release','node_ms_release_notice','sequence',NULL,NULL,'left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(14,'edge_ms_10','cmit_kb_update_template_01','node_ms_prerelease_doc_review','node_ms_doc_publish_decision','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(15,'edge_ms_11','cmit_kb_update_template_01','node_ms_decide_normal','node_cmit_analyze_result','handoff','{\"en-US\": \"Yes (Normal)\", \"zh-CN\": \"是（正常）\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(16,'edge_ms_12','cmit_kb_update_template_01','node_ms_decide_normal','node_ms_issue_analysis_reviewer','feedback','{\"en-US\": \"No (Abnormal)\", \"zh-CN\": \"否（异常）\"}',NULL,'top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(17,'edge_ms_13','cmit_kb_update_template_01','node_ms_decide_normal','node_ms_issue_analysis_pm','feedback',NULL,NULL,'top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(18,'edge_ms_14','cmit_kb_update_template_01','node_ms_issue_analysis_pm','node_ms_cmit_make','feedback','{\"en-US\": \"Return to development for correction\", \"zh-CN\": \"分析后返回开发修正\"}','left','right',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(19,'edge_ms_15','cmit_kb_update_template_01','node_ms_doc_publish_decision','node_release_online_offline','dependency','{\"en-US\": \"Generate release note draft\", \"zh-CN\": \"形成发布说明初稿\"}','left','left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(20,'edge_ms_16','cmit_kb_update_template_01','node_ms_doc_publish_decision','node_ms_pretest_apply','feedback','{\"en-US\": \"No (Re-apply)\", \"zh-CN\": \"否（重新申请）\"}','right','bottom',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(21,'edge_ms_17','cmit_kb_update_template_01','node_ms_issue_analysis_reviewer','node_ms_issue_analysis_pm','feedback','{\"en-US\": \"Issue to Report\", \"zh-CN\": \"异常转报告\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(22,'edge_ms_18','cmit_kb_update_template_01','node_ms_issue_analysis_pm','node_report_write','feedback','{\"en-US\": \"Issue to Report\", \"zh-CN\": \"异常转报告\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(23,'edge_ms_2','cmit_kb_update_template_01','node_ms_package_release','node_ms_pretest','handoff','{\"en-US\": \"Microsoft package enters pre-test\", \"zh-CN\": \"微软更新包进入预测试\"}',NULL,'top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(24,'edge_ms_3','cmit_kb_update_template_01','node_ms_package_release','node_ms_cmit_make','handoff','{\"en-US\": \"Move into CMIT build in parallel\", \"zh-CN\": \"同步进入 CMIT 构建\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(25,'edge_ms_4','cmit_kb_update_template_01','node_ms_release_notice','node_ms_finalize_test_plan','sequence',NULL,'bottom','top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(26,'edge_ms_4b','cmit_kb_update_template_01','node_ms_pretest_apply','node_ms_prerelease_doc_review','sequence',NULL,'left','top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(27,'edge_ms_5','cmit_kb_update_template_01','node_ms_finalize_test_plan','node_ms_pretest','sequence',NULL,'right','left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(28,'edge_ms_6','cmit_kb_update_template_01','node_ms_pretest','node_ms_analyze_result','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(29,'edge_ms_7','cmit_kb_update_template_01','node_ms_analyze_result','node_ms_decide_normal','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(30,'edge_ms_8','cmit_kb_update_template_01','node_ms_cmit_make','node_ms_cmit_validate','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(31,'edge_ms_9','cmit_kb_update_template_01','node_ms_cmit_validate','node_ms_cmit_pretest_submit','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(32,'edge_post_1','cmit_kb_update_template_01','node_release_package_publish','node_post_observe_release','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(33,'edge_post_2','cmit_kb_update_template_01','node_cmit_update_test','node_post_backup_data','sequence','{\"en-US\": \"Back up data after release completes\", \"zh-CN\": \"发布完成后进行备份\"}','bottom','top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(34,'edge_prep_1','cmit_kb_update_template_01','node_prep_plan_casewrite','node_ms_finalize_test_plan','handoff','{\"en-US\": \"Plan draft moves into Microsoft testing\", \"zh-CN\": \"方案初稿进入 MS 测试阶段\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(35,'edge_prep_2','cmit_kb_update_template_01','node_prep_build_env','node_ms_pretest','dependency','{\"en-US\": \"Depends on the test environment\", \"zh-CN\": \"依赖测试环境\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(36,'edge_prep_3','cmit_kb_update_template_01','node_prep_server_maintenance','node_ms_cmit_make','dependency','{\"en-US\": \"Depends on the development environment\", \"zh-CN\": \"依赖开发环境\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(37,'edge_prep_4','cmit_kb_update_template_01','node_prep_env_self_check','node_prep_uc_data_generate','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(38,'edge_prep_5','cmit_kb_update_template_01','node_prep_uc_data_generate','node_cmit_update_test','sequence','{\"en-US\": \"Provide UC actual data\", \"zh-CN\": \"提供 UC 实际数据\"}','right','right',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(39,'edge_release_1','cmit_kb_update_template_01','node_release_online_offline','node_release_notify_customer','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(40,'edge_release_2','cmit_kb_update_template_01','node_release_notify_customer','node_release_package_publish','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(41,'edge_report_1','cmit_kb_update_template_01','node_report_write','node_report_publish','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(42,'edge_report_3','cmit_kb_update_template_01','node_report_publish','node_review_verify_report','handoff',NULL,'bottom','left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(43,'edge_report_4','cmit_kb_update_template_01','node_report_check_work','node_release_online_offline','sequence','{\"en-US\": \"Release check complete, proceed to release\", \"zh-CN\": \"发布检查完成，进入发布\"}',NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(44,'edge_review_1','cmit_kb_update_template_01','node_review_verify_report','node_review_submit','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(45,'edge_review_2','cmit_kb_update_template_01','node_review_submit','node_review_release_audit','handoff',NULL,'bottom','right',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(46,'edge_review_3','cmit_kb_update_template_01','node_review_release_audit','node_review_release_decision','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(47,'edge_review_4','cmit_kb_update_template_01','node_review_release_decision','node_review_update_notice','handoff','{\"en-US\": \"Approved for release\", \"zh-CN\": \"同意发布\"}','right','left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(48,'edge_review_5','cmit_kb_update_template_01','node_review_release_decision','node_review_department_sync','feedback','{\"en-US\": \"Release not approved，Enter Microsoft update issue handling flow\", \"zh-CN\": \"不同意发布，进入微软更新问题处理流程\"}','bottom','left',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(49,'edge_review_7','cmit_kb_update_template_01','node_review_department_sync','node_review_ms_issue_process','sequence',NULL,NULL,NULL,NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(50,'edge_review_9','cmit_kb_update_template_01','node_review_update_notice','node_release_online_offline','sequence','{\"en-US\": \"Notify CMIT update to release\", \"zh-CN\": \"通知 CMIT 更新发布\"}','right','top',NULL,NULL,'2026-06-24 11:48:15','2026-06-24 11:48:15',0),(202,'edge_1','cmit_kb_update_template_1783739239000','node_1','node_14','sequence','null',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0),(203,'edge_2','cmit_kb_update_template_1783739239000','node_2','node_5','sequence','null',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0),(204,'edge_3','cmit_kb_update_template_1783739239000','node_5','node_6','sequence','null',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0),(205,'edge_4','cmit_kb_update_template_1783739239000','node_14','node_6','sequence','null',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0),(206,'edge_5','cmit_kb_update_template_1783739239000','node_5','node_7','sequence','null',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0),(207,'edge_6','cmit_kb_update_template_1783739239000','node_7','node_12','sequence','null',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0),(208,'edge_7','cmit_kb_update_template_1783739239000','node_3','node_12','sequence','null',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0),(209,'edge_8','cmit_kb_update_template_1783739239000','node_12','node_11','sequence','null',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0),(210,'edge_9','cmit_kb_update_template_1783739239000','node_6','node_8','sequence','null',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0),(211,'edge_10','cmit_kb_update_template_1783739239000','node_8','node_9','sequence','null',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0),(212,'edge_11','cmit_kb_update_template_1783739239000','node_9','node_13','sequence','{\"zh-CN\": \"审核通过\"}',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0),(213,'edge_12','cmit_kb_update_template_1783739239000','node_13','node_11','sequence','null',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0),(214,'edge_13','cmit_kb_update_template_1783739239000','node_10','node_11','sequence','null',NULL,NULL,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0);
/*!40000 ALTER TABLE `swimlane_edge` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_node`
--

DROP TABLE IF EXISTS `swimlane_node`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_node` (
  `id` int NOT NULL AUTO_INCREMENT,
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
) ENGINE=InnoDB AUTO_INCREMENT=402 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_node`
--

LOCK TABLES `swimlane_node` WRITE;
/*!40000 ALTER TABLE `swimlane_node` DISABLE KEYS */;
INSERT INTO `swimlane_node` VALUES (1,'node_cmit_analyze_result','cmit_kb_update_template_01','cmit_test_owner','cmit_test','cmit_execute','task','{\"en-US\": \"Analyze CMIT Test Result_Owner\", \"zh-CN\": \"测试结果分析_测试负责人\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(2,'node_cmit_decide_normal','cmit_kb_update_template_01','cmit_test_owner','cmit_test','cmit_execute','decision','{\"en-US\": \"Is CMIT Update Normal?\", \"zh-CN\": \"CMIT 更新是否正常\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(3,'node_cmit_issue_analysis_pm','cmit_kb_update_template_01','cmit_pm','cmit_test','cmit_issue','task','{\"en-US\": \"Project-level CMIT Update Issue Analysis_PM\", \"zh-CN\": \"CMIT 更新问题分析_项目经理\"}',NULL,'[\"artifact_issue_analysis_result\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(4,'node_cmit_issue_analysis_reviewer','cmit_kb_update_template_01','cmit_reviewer','cmit_test','cmit_issue','task','{\"en-US\": \"Analyze CMIT Update Testing Issue_Reviewer\", \"zh-CN\": \"CMIT 更新问题分析_审核者\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(5,'node_cmit_predownload','cmit_kb_update_template_01','cmit_publisher','cmit_test','cmit_preload','task','{\"en-US\": \"Perform CMIT Update Pre-download\", \"zh-CN\": \"CMIT 更新预下载\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(6,'node_cmit_predownload_notice','cmit_kb_update_template_01','cmit_pm','cmit_test','cmit_execute','task','{\"en-US\": \"Notify CMIT Update Pre-download\", \"zh-CN\": \"CMIT 更新预下载通知\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(7,'node_cmit_update_test','cmit_kb_update_template_01','cmit_tester','cmit_test','cmit_execute','task','{\"en-US\": \"Run CMIT Update Test\", \"zh-CN\": \"CMIT 更新测试\"}',NULL,'[\"artifact_cmit_test_result\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(8,'node_ms_analyze_result','cmit_kb_update_template_01','cmit_test_owner','ms_test','ms_pretest','task','{\"en-US\": \"Analyze Test Result_Owner\", \"zh-CN\": \"测试结果分析_测试负责人\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(9,'node_ms_cmit_make','cmit_kb_update_template_01','cmit_dev','ms_test','ms_build','task','{\"en-US\": \"Build CMIT Update\", \"zh-CN\": \"CMIT 更新制作\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(10,'node_ms_cmit_pretest_submit','cmit_kb_update_template_01','cmit_dev','ms_test','ms_build','task','{\"en-US\": \"Submit CMIT Update for Testing\", \"zh-CN\": \"CMIT 更新提测\"}',NULL,'[\"artifact_cmit_test_request\"]',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(11,'node_ms_cmit_validate','cmit_kb_update_template_01','cmit_dev','ms_test','ms_build','task','{\"en-US\": \"Validate CMIT Update\", \"zh-CN\": \"CMIT 更新验证\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(12,'node_ms_decide_normal','cmit_kb_update_template_01','cmit_test_owner','ms_test','ms_pretest','decision','{\"en-US\": \"Is MS Update Normal?\", \"zh-CN\": \"MS 更新是否正常\"}',NULL,NULL,3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(13,'node_ms_doc_publish_decision','cmit_kb_update_template_01','cmit_doc_reviewer','ms_test','ms_doc','decision','{\"en-US\": \"Update Package Notes Ready for Release\", \"zh-CN\": \"更新包说明可发布\"}',NULL,'[\"artifact_release_note_draft\"]',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(14,'node_ms_finalize_test_plan','cmit_kb_update_template_01','cmit_test_owner','ms_test','ms_pretest','task','{\"en-US\": \"Finalize Test Plan\", \"zh-CN\": \"测试方案定稿\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(15,'node_ms_issue_analysis_pm','cmit_kb_update_template_01','cmit_pm','ms_test','ms_issue','task','{\"en-US\": \"Project-level MS Update Issue Analysis_PM\", \"zh-CN\": \"MS 更新问题分析_项目经理\"}',NULL,'[\"artifact_issue_analysis_result\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(16,'node_ms_issue_analysis_reviewer','cmit_kb_update_template_01','cmit_reviewer','ms_test','ms_issue','task','{\"en-US\": \"MS Update Issue Analysis_Reviewer\", \"zh-CN\": \"MS 更新问题分析_审核者\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(17,'node_ms_package_release','cmit_kb_update_template_01','ms','ms_test','ms_release_notice','milestone','{\"en-US\": \"Microsoft Update Package Release\", \"zh-CN\": \"微软更新包发布\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(18,'node_ms_prerelease_doc_review','cmit_kb_update_template_01','cmit_doc_reviewer','ms_test','ms_doc','review','{\"en-US\": \"Review Pre-release Notes\", \"zh-CN\": \"预发布说明审核\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(19,'node_ms_pretest','cmit_kb_update_template_01','cmit_tester','ms_test','ms_pretest','task','{\"en-US\": \"Run Microsoft Update Pre-test\", \"zh-CN\": \"MS 更新预测试\"}',NULL,'[\"artifact_ms_pretest_result\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(20,'node_ms_pretest_apply','cmit_kb_update_template_01','cmit_publisher','ms_test','ms_release_notice','task','{\"en-US\": \"Pre-test and Pre-apply Release Notes\", \"zh-CN\": \"发布预测试和说明预申请\"}',NULL,NULL,3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(21,'node_ms_release_notice','cmit_kb_update_template_01','cmit_pm','ms_test','ms_release_notice','task','{\"en-US\": \"Microsoft Update Release Notice\", \"zh-CN\": \"MS 更新发布通知\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(22,'node_post_backup_data','cmit_kb_update_template_01','cmit_tester','post_release','post_backup','task','{\"en-US\": \"Test Data Backup\", \"zh-CN\": \"测试数据备份\"}',NULL,'[\"artifact_backup_data\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(23,'node_post_observe_release','cmit_kb_update_template_01','cmit_publisher','post_release','post_observe','task','{\"en-US\": \"Observe Release Status\", \"zh-CN\": \"观察发布情况\"}',NULL,'[\"artifact_observation_result\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(24,'node_prep_build_env','cmit_kb_update_template_01','cmit_tester','prep','prep_env','task','{\"en-US\": \"Build Test Environment\", \"zh-CN\": \"搭建测试环境\"}',NULL,'[\"artifact_test_environment\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(25,'node_prep_env_self_check','cmit_kb_update_template_01','cmit_publisher','prep','prep_data','task','{\"en-US\": \"Perform Environment Self-check\", \"zh-CN\": \"环境自检\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(26,'node_prep_plan_casewrite','cmit_kb_update_template_01','cmit_test_owner','prep','prep_plan','task','{\"en-US\": \"Draft Initial Plan and Write Test Cases\", \"zh-CN\": \"方案初稿和用例撰写\"}',NULL,'[\"artifact_test_plan_draft\", \"artifact_test_cases\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(27,'node_prep_server_maintenance','cmit_kb_update_template_01','cmit_dev','prep','prep_dev','task','{\"en-US\": \"Enable Server Auto-maintenance\", \"zh-CN\": \"服务器自动维护\"}',NULL,'[\"artifact_development_environment\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(28,'node_prep_uc_data_generate','cmit_kb_update_template_01','cmit_publisher','prep','prep_data','task','{\"en-US\": \"Generate UC Data\", \"zh-CN\": \"UC 数据生成\"}',NULL,'[\"artifact_uc_actual_data\"]',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(29,'node_release_notify_customer','cmit_kb_update_template_01','cmit_publisher','release','release_main','task','{\"en-US\": \"Notify Customers\", \"zh-CN\": \"通知客户\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(30,'node_release_online_offline','cmit_kb_update_template_01','cmit_publisher','release','release_main','task','{\"en-US\": \"Perform Offline and Online Release\", \"zh-CN\": \"离线、在线发布\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(31,'node_release_package_publish','cmit_kb_update_template_01','cmit_publisher','release','release_main','milestone','{\"en-US\": \"CMIT Update Package Release\", \"zh-CN\": \"CMIT 更新包发布\"}',NULL,NULL,3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(32,'node_report_check_work','cmit_kb_update_template_01','cmit_publisher','report','report_check','task','{\"en-US\": \"Perform Release Check Work\", \"zh-CN\": \"发布检查工作\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(33,'node_report_publish','cmit_kb_update_template_01','cmit_test_owner','report','report_main','task','{\"en-US\": \"Publish Test Report\", \"zh-CN\": \"测试报告发布\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(34,'node_report_write','cmit_kb_update_template_01','cmit_test_owner','report','report_main','task','{\"en-US\": \"Write Test Report\", \"zh-CN\": \"填写测试报告\"}',NULL,'[\"artifact_test_report\"]',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(35,'node_review_department_sync','cmit_kb_update_template_01','cmit_pm','review','review_notice','task','{\"en-US\": \"Notify Departments and Follow Up\", \"zh-CN\": \"各部门通知和后续沟通\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(36,'node_review_ms_issue_process','cmit_kb_update_template_01','cmit_pm','review','review_notice','milestone','{\"en-US\": \"Microsoft Update Issue Handling Flow\", \"zh-CN\": \"微软更新问题处理流程\"}',NULL,NULL,3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(37,'node_review_release_audit','cmit_kb_update_template_01','cmit_reviewer','review','review_release','review','{\"en-US\": \"Review Whether to Release\", \"zh-CN\": \"审核是否发布\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(38,'node_review_release_decision','cmit_kb_update_template_01','cmit_reviewer','review','review_release','decision','{\"en-US\": \"Approve Release\", \"zh-CN\": \"同意发布\"}',NULL,'[\"artifact_release_approval\"]',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(39,'node_review_submit','cmit_kb_update_template_01','cmit_pm','review','review_doc','task','{\"en-US\": \"Submit Report for Review\", \"zh-CN\": \"提交报告审核\"}',NULL,NULL,2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(40,'node_review_update_notice','cmit_kb_update_template_01','cmit_pm','review','review_notice','task','{\"en-US\": \"Send Update Release Notice\", \"zh-CN\": \"更新发布通知\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(41,'node_review_verify_report','cmit_kb_update_template_01','cmit_pm','review','review_doc','review','{\"en-US\": \"Verify Test Report\", \"zh-CN\": \"测试报告核对\"}',NULL,NULL,1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(388,'node_1','cmit_kb_update_template_1783739239000','role_2','stage_1','stage_1_default','task','{\"en-US\": \"Test Preparation\", \"zh-CN\": \"测试准备\"}','null','[]',1,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(389,'node_2','cmit_kb_update_template_1783739239000','role_3','stage_1','stage_1_default','task','{\"en-US\": \"Development Preparation\", \"zh-CN\": \"开发准备\"}','null','[]',2,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(390,'node_3','cmit_kb_update_template_1783739239000','role_7','stage_1','stage_1_default','task','{\"en-US\": \"Release Preparation\", \"zh-CN\": \"发布准备\"}','null','[]',3,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(391,'node_4','cmit_kb_update_template_1783739239000','role_1','stage_2','stage_2_default','task','{\"en-US\": \"Microsoft Update Test\", \"zh-CN\": \"发布 MS 月度更新\"}','null','[]',4,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(392,'node_5','cmit_kb_update_template_1783739239000','role_3','stage_2','stage_2_default','task','{\"en-US\": \"CMIT Update Creation and Test Submission\", \"zh-CN\": \"CMIT 更新创建和提测\"}','null','[]',5,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(393,'node_6','cmit_kb_update_template_1783739239000','role_2','stage_3','stage_3_default','task','{\"en-US\": \"CMIT Update Package Test\", \"zh-CN\": \"CMIT 更新测试\"}','null','[]',6,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(394,'node_7','cmit_kb_update_template_1783739239000','role_4','stage_3','stage_3_default','task','{\"en-US\": \"CMIT Update Pre-Release Test Notification\", \"zh-CN\": \"CMIT 更新预发布测试通知\"}','null','[]',7,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(395,'node_8','cmit_kb_update_template_1783739239000','role_4','stage_4','stage_4_default','task','{\"en-US\": \"CMIT Update Release Review Notification\", \"zh-CN\": \"CMIT 更新发布审核通知\"}','null','[]',8,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(396,'node_9','cmit_kb_update_template_1783739239000','role_5','stage_4','stage_4_default','review','{\"en-US\": \"CMIT Update Release Review\", \"zh-CN\": \"CMIT 更新发布审核\"}','null','[]',9,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(397,'node_10','cmit_kb_update_template_1783739239000','role_6','stage_4','stage_5_default','task','{\"en-US\": \"CMIT Release Notes Creation\", \"zh-CN\": \"CMIT 更新说明创建\"}','null','[]',10,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(398,'node_11','cmit_kb_update_template_1783739239000','role_7','stage_5','stage_5_default','task','{\"en-US\": \"CMIT Update Release\", \"zh-CN\": \"CMIT 更新发布\"}','null','[]',11,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(399,'node_12','cmit_kb_update_template_1783739239000','role_7','stage_3','stage_3_default','task','{\"en-US\": \"CMIT Update  Pre-Release Test\", \"zh-CN\": \"CMIT 更新预发布测试\"}','null','[]',12,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(400,'node_13','cmit_kb_update_template_1783739239000','role_4','stage_5','stage_5_default','task','{\"en-US\": \"CMIT Update Release Notification\", \"zh-CN\": \"CMIT 更新发布通知\"}','null','[]',13,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]'),(401,'node_14','cmit_kb_update_template_1783739239000','role_2','stage_2','stage_2_default','task','{\"en-US\": \"MS Update Test\", \"zh-CN\": \"MS 更新测试\"}','null','[]',14,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'[]','[]');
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
  `id` int NOT NULL AUTO_INCREMENT,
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
) ENGINE=InnoDB AUTO_INCREMENT=292 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_role`
--

LOCK TABLES `swimlane_role` WRITE;
/*!40000 ALTER TABLE `swimlane_role` DISABLE KEYS */;
INSERT INTO `swimlane_role` VALUES (1,'cmit_dev','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Developer\", \"zh-CN\": \"CMIT 更新开发者\"}',4,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(2,'cmit_doc_reviewer','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Documentation Reviewer\", \"zh-CN\": \"CMIT 更新说明审核者\"}',7,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(3,'cmit_pm','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Project Manager\", \"zh-CN\": \"CMIT 更新项目经理\"}',6,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(4,'cmit_publisher','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Publisher\", \"zh-CN\": \"CMIT 更新发布者\"}',8,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(5,'cmit_reviewer','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Reviewer\", \"zh-CN\": \"CMIT 更新审核者\"}',5,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(6,'cmit_test_owner','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Test Owner\", \"zh-CN\": \"CMIT 更新测试负责人\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(7,'cmit_tester','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Test Executor\", \"zh-CN\": \"CMIT 更新测试执行者\"}',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(8,'ms','cmit_kb_update_template_01','{\"en-US\": \"Microsoft\", \"zh-CN\": \"MS 微软\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(9,'role_1','cmit_kb_update_template_1783696131961','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-10 23:08:52','2026-07-10 23:08:52',0,'null','null'),(10,'role_1','cmit_kb_update_template_1783696223157','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-10 23:10:23','2026-07-10 23:10:23',0,'null','null'),(11,'role_1','cmit_kb_update_template_1783700353986','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-11 00:19:14','2026-07-11 00:19:14',0,'null','null'),(12,'role_1','cmit_kb_update_template_1783700579029','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-11 00:22:59','2026-07-11 00:22:59',0,'null','null'),(13,'role_1','cmit_kb_update_template_1783700692303','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-11 00:24:52','2026-07-11 00:24:52',0,'null','null'),(16,'role_1','cmit_kb_update_template_1783701678707','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-11 00:41:19','2026-07-11 00:41:19',0,'null','null'),(23,'role_1','cmit_kb_update_template_1783702290109','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-11 00:51:30','2026-07-11 00:51:30',0,'null','null'),(257,'role_1','cmit_kb_update_template_1783739239000','{\"en-US\": \"Microsoft\", \"zh-CN\": \"微软\"}',1,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'null','null'),(258,'role_2','cmit_kb_update_template_1783739239000','{\"en-US\": \"CMIT Update Tester\", \"zh-CN\": \"CMIT 更新包测试者\"}',2,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'null','null'),(259,'role_3','cmit_kb_update_template_1783739239000','{\"en-US\": \"CMIT Update Developer\", \"zh-CN\": \"CMIT 更新包开发者\"}',3,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'null','null'),(260,'role_4','cmit_kb_update_template_1783739239000','{\"en-US\": \"CMIT Update Project Manager\", \"zh-CN\": \"CMIT 更新项目经理\"}',4,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'null','null'),(261,'role_5','cmit_kb_update_template_1783739239000','{\"en-US\": \"CMIT Update Release Reviewer\", \"zh-CN\": \"CMIT 更新发布审核者\"}',5,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'null','null'),(262,'role_6','cmit_kb_update_template_1783739239000','{\"en-US\": \"CMIT Release Notes Publisher\", \"zh-CN\": \"CMIT 更新说明发布者\"}',6,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'null','null'),(263,'role_7','cmit_kb_update_template_1783739239000','{\"en-US\": \"CMIT Update Package Publisher\", \"zh-CN\": \"CMIT 更新发布者\"}',7,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,'null','null');
/*!40000 ALTER TABLE `swimlane_role` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_stage`
--

DROP TABLE IF EXISTS `swimlane_stage`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_stage` (
  `id` int NOT NULL AUTO_INCREMENT,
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
) ENGINE=InnoDB AUTO_INCREMENT=244 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_stage`
--

LOCK TABLES `swimlane_stage` WRITE;
/*!40000 ALTER TABLE `swimlane_stage` DISABLE KEYS */;
INSERT INTO `swimlane_stage` VALUES (1,'cmit_test','cmit_kb_update_template_01','{\"en-US\": \"CMIT Update Testing\", \"zh-CN\": \"CMIT 更新测试\"}',3,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(2,'ms_test','cmit_kb_update_template_01','{\"en-US\": \"Microsoft Update Testing\", \"zh-CN\": \"MS 更新测试\"}',2,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(3,'post_release','cmit_kb_update_template_01','{\"en-US\": \"Post Release\", \"zh-CN\": \"发布后\"}',7,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(4,'prep','cmit_kb_update_template_01','{\"en-US\": \"Preparation for R&D Testing\", \"zh-CN\": \"研发测试准备\"}',1,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(5,'release','cmit_kb_update_template_01','{\"en-US\": \"Release\", \"zh-CN\": \"发布阶段\"}',6,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(6,'report','cmit_kb_update_template_01','{\"en-US\": \"Reporting\", \"zh-CN\": \"报告阶段\"}',4,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(7,'review','cmit_kb_update_template_01','{\"en-US\": \"Review\", \"zh-CN\": \"审核阶段\"}',5,NULL,NULL,'2026-06-24 11:48:14','2026-06-24 11:48:14',0,NULL,NULL),(8,'stage_1','cmit_kb_update_template_1783696131961','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-10 23:08:52','2026-07-10 23:08:52',0,NULL,'null'),(9,'stage_1','cmit_kb_update_template_1783696223157','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-10 23:10:23','2026-07-10 23:10:23',0,NULL,'null'),(10,'stage_1','cmit_kb_update_template_1783700353986','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-11 00:19:14','2026-07-11 00:19:14',0,NULL,'null'),(11,'stage_1','cmit_kb_update_template_1783700579029','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-11 00:22:59','2026-07-11 00:22:59',0,NULL,'null'),(12,'stage_1','cmit_kb_update_template_1783700692303','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-11 00:24:52','2026-07-11 00:24:52',0,NULL,'null'),(15,'stage_1','cmit_kb_update_template_1783701678707','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-11 00:41:19','2026-07-11 00:41:19',0,NULL,'null'),(19,'stage_1','cmit_kb_update_template_1783702290109','{\"en-US\": \"\", \"zh-CN\": \"\"}',1,NULL,NULL,'2026-07-11 00:51:30','2026-07-11 00:51:30',0,NULL,'null'),(214,'stage_1','cmit_kb_update_template_1783739239000','{\"en-US\": \"Preparation Phase\", \"zh-CN\": \"准备阶段\"}',1,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,NULL,'null'),(215,'stage_2','cmit_kb_update_template_1783739239000','{\"en-US\": \"MS Update Package Test Phase\", \"zh-CN\": \"MS 更新包测试阶段\"}',2,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,NULL,'null'),(216,'stage_3','cmit_kb_update_template_1783739239000','{\"en-US\": \"CMIT Update Package Test Phase\", \"zh-CN\": \"CMIT 更新包测试阶段\"}',3,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,NULL,'null'),(217,'stage_4','cmit_kb_update_template_1783739239000','{\"en-US\": \"CMIT Update Review Phase\", \"zh-CN\": \"CMIT 更新审核阶段\"}',4,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,NULL,'null'),(218,'stage_5','cmit_kb_update_template_1783739239000','{\"en-US\": \"CMIT Update Release Phase\", \"zh-CN\": \"CMIT 更新发布阶段\"}',5,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,NULL,'null'),(219,'stage_6','cmit_kb_update_template_1783739239000','{\"en-US\": \"Post CMIT Update Release Phase\", \"zh-CN\": \"CMIT 更新发布后阶段\"}',6,NULL,NULL,'2026-07-11 16:03:32','2026-07-11 16:03:32',0,NULL,'null');
/*!40000 ALTER TABLE `swimlane_stage` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `swimlane_template`
--

DROP TABLE IF EXISTS `swimlane_template`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `swimlane_template` (
  `id` int NOT NULL AUTO_INCREMENT,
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
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `swimlane_template`
--

LOCK TABLES `swimlane_template` WRITE;
/*!40000 ALTER TABLE `swimlane_template` DISABLE KEYS */;
INSERT INTO `swimlane_template` VALUES (1,'cmit_kb_update_template_01','{\"zh_CN\": \"CMIT KB 更新研发、测试、发布完整流程\", \"en_US\": \"CMIT KB Update End-to-End R&D, Testing, and Release Flow\"}','1.1.0','{\"zh_CN\": \"依据现有流程图整理，覆盖研发测试准备、MS 更新测试、CMIT 更新测试、报告、审核、发布及发布后处理。\", \"en_US\": \"Organized from the existing flowchart, covering preparation, Microsoft update testing, CMIT update testing, reporting, review, release, and post-release handling.\"}',1,'{\"defaultLocale\": \"zh-CN\", \"supportedLocales\": [\"zh-CN\", \"en-US\"]}','cmit_kb_update','monthly',NULL,12,NULL,NULL,NULL,'2026-06-24 12:22:21','2026-06-24 12:22:21',0),(2,'cmit_kb_update_template_1783695249702','CMIT 月度更新快速流程','1.0','',0,'{\"en-US\": \"\", \"zh-CN\": \"CMIT 月度更新快速流程\"}',NULL,'monthly',NULL,12,NULL,NULL,NULL,'2026-07-10 22:54:10','2026-07-11 00:17:06',1),(3,'cmit_kb_update_template_1783696131961','{\"zh-CN\":\"CMIT 月度更新包快速流程\",\"en-US\":\"CMIT 月度更新快速流程\"}','1.0','',0,'{\"en-US\": \"\", \"zh-CN\": \"CMIT 月度更新快速流程\"}','cmit_kb_update','monthly',NULL,12,NULL,NULL,NULL,'2026-07-10 23:08:52','2026-07-11 00:17:43',1),(4,'cmit_kb_update_template_1783696223157','CMIT 月度更新快速流程','1.0','',0,'{\"en-US\": \"\", \"zh-CN\": \"CMIT 月度更新快速流程\"}','cmit_kb_update','monthly',NULL,12,NULL,NULL,NULL,'2026-07-10 23:10:23','2026-07-11 00:16:58',1),(5,'cmit_kb_update_template_1783700353986','{\"zh-CN\":\"CMIT 月度更新快速流程\",\"en-US\":\"CMIT Monthly Quick Update Process\"}','1.0','',0,'{\"en-US\": \"CMIT Monthly Quick Update Process\", \"zh-CN\": \"CMIT 月度更新快速流程\"}','cmit_kb_update','monthly',NULL,12,NULL,NULL,NULL,'2026-07-11 00:19:14','2026-07-11 11:12:15',0),(6,'cmit_kb_update_template_1783700579029','{\"zh-CN\":\"CMIT 月度更新快速流程2\",\"en-US\":\"CMIT Monthly Quick Update Process2\"}','1.0','',0,'{\"en-US\": \"CMIT Monthly Quick Update Process2\", \"zh-CN\": \"CMIT 月度更新快速流程2\"}','cmit_kb_update','monthly',NULL,12,NULL,NULL,NULL,'2026-07-11 00:22:59','2026-07-11 00:39:25',1),(7,'cmit_kb_update_template_1783700692303','{\"zh-CN\":\"CMIT 月度更新快速流程 3\",\"en-US\":\"CMIT Monthly Quick Update Process 3\"}','1.0','',0,'{\"en-US\": \"CMIT Monthly Quick Update Process 3\", \"zh-CN\": \"CMIT 月度更新快速流程 3\"}','cmit_kb_update','monthly',NULL,12,NULL,NULL,NULL,'2026-07-11 00:24:52','2026-07-11 00:24:52',0),(8,'cmit_kb_update_template_1783701678707','{\"zh-CN\":\"CMIT 月度更新快速流程 4\",\"en-US\":\"CMIT Monthly Quick Update Process 4\"}','1.0','',0,'{\"en-US\": \"CMIT Monthly Quick Update Process 4\", \"zh-CN\": \"CMIT 月度更新快速流程 4\"}','cmit_kb_update','monthly',NULL,12,NULL,NULL,NULL,'2026-07-11 00:41:19','2026-07-11 00:41:19',0),(9,'cmit_kb_update_template_1783702290109','{\"zh-CN\":\"CMIT 月度更新快速流程 5\",\"en-US\":\"CMIT Monthly Quick Update Process 5\"}','1.0','',0,'{\"en-US\": \"CMIT Monthly Quick Update Process 5\", \"zh-CN\": \"CMIT 月度更新快速流程 5\"}','cmit_kb_update','monthly',NULL,12,NULL,NULL,NULL,'2026-07-11 00:51:30','2026-07-11 00:51:30',0),(10,'cmit_kb_update_template_1783739239000','{\"zh-CN\":\"CMIT 月度更新快速流程\",\"en-US\":\"CMIT Monthly Quick Update Process\"}','1.0','',0,'{\"en-US\": \"Process6\", \"zh-CN\": \"流程6\"}','cmit_kb_update','monthly',NULL,12,NULL,NULL,NULL,'2026-07-11 11:07:19','2026-07-11 16:03:32',0);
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
  `status` enum('pending','in_progress','completed','blocked','cancelled') COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT 'pending' COMMENT 'task status',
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
  CONSTRAINT `task_instance_ibfk_5` FOREIGN KEY (`iteration_id`) REFERENCES `iteration_instance` (`instance_id`)
) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `task_instance`
--

LOCK TABLES `task_instance` WRITE;
/*!40000 ALTER TABLE `task_instance` DISABLE KEYS */;
INSERT INTO `task_instance` VALUES ('cmit_kb_update_ti_1783865350276','cmit_kb_update','cmit_kb_update_template_1783739239000','node_1','cmit_kb_update_ntc_1783864323654','a32594fc3d0ab495','测试准备任务',NULL,'email_imap',NULL,'completed',NULL,NULL,NULL,'2026-07-12 22:09:10','2026-07-12 22:09:10','email_auto_match','{\"matched_email_id\": \"<NT0PR01MB1262FFAE2E1AEBD5216B1A2EC1FB2@NT0PR01MB1262.CHNPR01.prod.partner.outlook.cn>\", \"matched_keywords\": [\"CMIT \\u6708\\u5ea6\\u66f4\\u65b0\\u201d\\u6d4b\\u8bd5\\u51c6\\u5907\\u201c\\u8282\\u70b9\\uff0c\\u72b6\\u6001\\u201d\\u5df2\\u5b8c\\u6210\\u201c\"], \"subject\": \"CMIT \\u6708\\u5ea6\\u66f4\\u65b0\\u201d\\u6d4b\\u8bd5\\u51c6\\u5907\\u201c\\u8282\\u70b9\", \"sender\": \"wangxf@cmgos.com\", \"received_time\": \"2026-07-12T21:53:11\"}',6,NULL,NULL,'2026-07-12 22:09:10','2026-07-12 22:09:10',0);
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
INSERT INTO `user` VALUES ('user_wangxf_admin','wangxf','wangxf@example.com','$argon2id$v=19$m=65536,t=3,p=4$RMYSn/zwYN2HU+EUFqvskg$6LbWZdlhCVwt3maiYt7KQRi5AwTXvnt/gMBt5oWZ/Gk','ADMIN',NULL,NULL,NULL,1,'2026-07-10 13:12:02',1,NULL,NULL,'2026-06-24 12:54:13','2026-07-10 13:12:02',0),('user_wangxf_pm','wangxf_pm','wangxf_pm@example.com','$argon2id$v=19$m=65536,t=3,p=4$B/Q7giEuHYvGY6ExQoXBaQ$oCoQ+hRLaXpslOEreO2YYeAqh6650PuP5CMyxSThQ40','PM',NULL,NULL,NULL,1,'2026-07-12 22:08:47',2,NULL,NULL,'2026-06-24 12:54:13','2026-07-12 22:08:47',0),('user_wangxf_member','wangxf_member','wangxf_member@example.com','$argon2id$v=19$m=65536,t=3,p=4$3jksiHQHNsvws0kg6hfoDQ$5MuvVfoXTY+Of8sv/80LuWeB1I+ZzF4cvEn8A3uOj38','MEMBER',NULL,NULL,NULL,1,'2026-07-10 20:29:20',3,NULL,NULL,'2026-06-24 12:54:13','2026-07-10 20:29:20',0);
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

-- Dump completed on 2026-07-12 22:50:15
