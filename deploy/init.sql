-- =====================================================
-- GameQA 数据库初始化脚本
-- MySQL 容器首次启动时自动执行
-- =====================================================

-- 1. 角色表
CREATE TABLE IF NOT EXISTS `user_role` (
  `role_id` int NOT NULL AUTO_INCREMENT COMMENT '角色ID',
  `role_name` varchar(20) NOT NULL COMMENT '角色名称',
  `role_code` varchar(30) NOT NULL COMMENT '权限标识(前端判断用)',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`role_id`),
  UNIQUE KEY `role_code` (`role_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. 用户表（依赖 user_role）
CREATE TABLE IF NOT EXISTS `user` (
  `user_id` int NOT NULL AUTO_INCREMENT COMMENT '用户主键',
  `username` varchar(30) NOT NULL COMMENT '登录账号',
  `password` varchar(100) NOT NULL COMMENT '加密密码(绝对不能明文)',
  `nickname` varchar(30) DEFAULT NULL COMMENT '昵称',
  `email` varchar(50) DEFAULT NULL COMMENT '邮箱',
  `avatar` varchar(255) DEFAULT NULL COMMENT '头像地址',
  `status` tinyint DEFAULT '1' COMMENT '账号状态 1正常 0禁用',
  `role_id` int NOT NULL DEFAULT '2' COMMENT '关联角色ID，默认普通用户',
  `create_time` datetime DEFAULT CURRENT_TIMESTAMP,
  `update_time` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `deleted_at` datetime DEFAULT NULL COMMENT '软删除time',
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `username` (`username`),
  KEY `role_id` (`role_id`),
  CONSTRAINT `user_ibfk_1` FOREIGN KEY (`role_id`) REFERENCES `user_role` (`role_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. 抽卡状态表
CREATE TABLE IF NOT EXISTS `user_gacha_state` (
  `state_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `pool_id` varchar(30) NOT NULL,
  `pity5` int DEFAULT '0',
  `pity4` int DEFAULT '0',
  `guaranteed` int DEFAULT '0',
  `fate_point` int DEFAULT '0',
  PRIMARY KEY (`state_id`),
  UNIQUE KEY `uk_user_pool` (`user_id`,`pool_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. 抽卡记录表（依赖 user）
CREATE TABLE IF NOT EXISTS `gacha_record` (
  `record_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `pool_id` varchar(30) NOT NULL,
  `result_json` text,
  `pity5` int DEFAULT NULL,
  `pity4` int DEFAULT NULL,
  `request_id` varchar(64) DEFAULT NULL,
  `create_time` datetime DEFAULT (now()),
  PRIMARY KEY (`record_id`),
  KEY `user_id` (`user_id`),
  KEY `ix_gacha_record_request_id` (`request_id`),
  CONSTRAINT `gacha_record_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. 初始角色数据
INSERT INTO `user_role` (`role_id`, `role_name`, `role_code`) VALUES
  (1, '游客', 'guest'),
  (2, '普通用户', 'user'),
  (3, '管理员', 'admin'),
  (4, '超级管理员', 'super_admin'),
  (6, 'player', 'player')
ON DUPLICATE KEY UPDATE
  `role_name` = VALUES(`role_name`),
  `role_code` = VALUES(`role_code`);