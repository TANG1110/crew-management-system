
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


DROP TABLE IF EXISTS `notice`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `notice` (
  `notice_id` int NOT NULL AUTO_INCREMENT COMMENT '通知ID',
  `title` varchar(100) NOT NULL COMMENT '通知标题',
  `content` text NOT NULL COMMENT '通知内容',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '发布时间',
  PRIMARY KEY (`notice_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='系统通知表';
/*!40101 SET character_set_client = @saved_cs_client */;


LOCK TABLES `notice` WRITE;
/*!40000 ALTER TABLE `notice` DISABLE KEYS */;
/*!40000 ALTER TABLE `notice` ENABLE KEYS */;
UNLOCK TABLES;


DROP TABLE IF EXISTS `sailor_base`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sailor_base` (
  `sailor_id` int NOT NULL AUTO_INCREMENT COMMENT '船员唯一ID',
  `name` varchar(20) NOT NULL COMMENT '姓名',
  `gender` varchar(4) NOT NULL COMMENT '性别',
  `age` int NOT NULL COMMENT '年龄',
  `id_card` varchar(18) NOT NULL COMMENT '身份证号',
  `phone` varchar(20) NOT NULL COMMENT '本人电话',
  `family_phone` varchar(20) NOT NULL COMMENT '家属紧急电话',
  `address` varchar(100) NOT NULL COMMENT '常住地址',
  `contract_term` int NOT NULL COMMENT '合同期限(月)',
  `status` varchar(20) NOT NULL COMMENT '在岗状态：在职/待岗/休假',
  PRIMARY KEY (`sailor_id`),
  UNIQUE KEY `id_card` (`id_card`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='船员基础信息表';
/*!40101 SET character_set_client = @saved_cs_client */;


LOCK TABLES `sailor_base` WRITE;
/*!40000 ALTER TABLE `sailor_base` DISABLE KEYS */;
/*!40000 ALTER TABLE `sailor_base` ENABLE KEYS */;
UNLOCK TABLES;


DROP TABLE IF EXISTS `sailor_cert`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sailor_cert` (
  `cert_id` int NOT NULL AUTO_INCREMENT COMMENT '证书ID',
  `sailor_id` int NOT NULL COMMENT '关联船员ID',
  `level` varchar(20) NOT NULL COMMENT '船员等级',
  `cert_no` varchar(30) NOT NULL COMMENT '证书编号',
  `cert_valid` date NOT NULL COMMENT '证书有效期',
  PRIMARY KEY (`cert_id`),
  KEY `sailor_id` (`sailor_id`),
  CONSTRAINT `sailor_cert_ibfk_1` FOREIGN KEY (`sailor_id`) REFERENCES `sailor_base` (`sailor_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='船员证书表';
/*!40101 SET character_set_client = @saved_cs_client */;


LOCK TABLES `sailor_cert` WRITE;
/*!40000 ALTER TABLE `sailor_cert` DISABLE KEYS */;
/*!40000 ALTER TABLE `sailor_cert` ENABLE KEYS */;
UNLOCK TABLES;


DROP TABLE IF EXISTS `sailor_task`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sailor_task` (
  `task_id` int NOT NULL AUTO_INCREMENT COMMENT '分配记录ID',
  `sailor_id` int NOT NULL COMMENT '关联船员ID',
  `department` varchar(30) DEFAULT NULL COMMENT '所属部门：甲板部/轮机部',
  `position` varchar(30) DEFAULT NULL COMMENT '岗位：船长/水手/轮机员',
  `ship_name` varchar(50) DEFAULT NULL COMMENT '任职船舶',
  `shift` varchar(20) DEFAULT NULL COMMENT '值班班次：白班/夜班',
  `board_date` date DEFAULT NULL COMMENT '上船日期',
  `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '分配更新时间',
  PRIMARY KEY (`task_id`),
  UNIQUE KEY `sailor_id` (`sailor_id`),
  CONSTRAINT `sailor_task_ibfk_1` FOREIGN KEY (`sailor_id`) REFERENCES `sailor_base` (`sailor_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='船员岗位/工作分配表';
/*!40101 SET character_set_client = @saved_cs_client */;


LOCK TABLES `sailor_task` WRITE;
/*!40000 ALTER TABLE `sailor_task` DISABLE KEYS */;
/*!40000 ALTER TABLE `sailor_task` ENABLE KEYS */;
UNLOCK TABLES;


DROP TABLE IF EXISTS `sys_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!50503 SET character_set_client = utf8mb4 */;
CREATE TABLE `sys_user` (
  `user_id` int NOT NULL AUTO_INCREMENT COMMENT '用户ID',
  `sailor_id` int DEFAULT NULL COMMENT '关联船员ID，管理员可为NULL',
  `username` varchar(30) NOT NULL COMMENT '登录账号',
  `password` varchar(50) NOT NULL COMMENT '登录密码',
  `role` varchar(20) NOT NULL COMMENT '角色：admin 管理员 / sailor 船员',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `username` (`username`),
  UNIQUE KEY `sailor_id` (`sailor_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='系统用户表';
/*!40101 SET character_set_client = @saved_cs_client */;


LOCK TABLES `sys_user` WRITE;
/*!40000 ALTER TABLE `sys_user` DISABLE KEYS */;
/*!40000 ALTER TABLE `sys_user` ENABLE KEYS */;
UNLOCK TABLES;


DROP TABLE IF EXISTS `v_sailor_all`;
/*!50001 DROP VIEW IF EXISTS `v_sailor_all`*/;
SET @saved_cs_client     = @@character_set_client;
/*!50503 SET character_set_client = utf8mb4 */;
/*!50001 CREATE VIEW `v_sailor_all` AS SELECT 
 1 AS `sailor_id`,
 1 AS `name`,
 1 AS `gender`,
 1 AS `age`,
 1 AS `id_card`,
 1 AS `phone`,
 1 AS `family_phone`,
 1 AS `address`,
 1 AS `contract_term`,
 1 AS `status`,
 1 AS `level`,
 1 AS `cert_no`,
 1 AS `cert_valid`,
 1 AS `cert_status`,
 1 AS `department`,
 1 AS `position`,
 1 AS `ship_name`,
 1 AS `shift`,
 1 AS `board_date`,
 1 AS `username`*/;
SET character_set_client = @saved_cs_client;


/*!50001 DROP VIEW IF EXISTS `v_sailor_all`*/;
/*!50001 SET @saved_cs_client          = @@character_set_client */;
/*!50001 SET @saved_cs_results         = @@character_set_results */;
/*!50001 SET @saved_col_connection     = @@collation_connection */;
/*!50001 SET character_set_client      = utf8mb4 */;
/*!50001 SET character_set_results     = utf8mb4 */;
/*!50001 SET collation_connection      = utf8mb4_0900_ai_ci */;
/*!50001 CREATE ALGORITHM=UNDEFINED */
/*!50001 VIEW `v_sailor_all` AS select `sb`.`sailor_id` AS `sailor_id`,`sb`.`name` AS `name`,`sb`.`gender` AS `gender`,`sb`.`age` AS `age`,`sb`.`id_card` AS `id_card`,`sb`.`phone` AS `phone`,`sb`.`family_phone` AS `family_phone`,`sb`.`address` AS `address`,`sb`.`contract_term` AS `contract_term`,`sb`.`status` AS `status`,`sc`.`level` AS `level`,`sc`.`cert_no` AS `cert_no`,`sc`.`cert_valid` AS `cert_valid`,(case when (`sc`.`cert_valid` is null) then '未录入' when (`sc`.`cert_valid` < curdate()) then '已过期' when (`sc`.`cert_valid` between curdate() and (curdate() + interval 3 month)) then '即将过期' else '正常' end) AS `cert_status`,`st`.`department` AS `department`,`st`.`position` AS `position`,`st`.`ship_name` AS `ship_name`,`st`.`shift` AS `shift`,`st`.`board_date` AS `board_date`,`su`.`username` AS `username` from (((`sailor_base` `sb` left join `sailor_cert` `sc` on((`sb`.`sailor_id` = `sc`.`sailor_id`))) left join `sailor_task` `st` on((`sb`.`sailor_id` = `st`.`sailor_id`))) left join `sys_user` `su` on((`sb`.`sailor_id` = `su`.`sailor_id`))) */;
/*!50001 SET character_set_client      = @saved_cs_client */;
/*!50001 SET character_set_results     = @saved_cs_results */;
/*!50001 SET collation_connection      = @saved_col_connection */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

