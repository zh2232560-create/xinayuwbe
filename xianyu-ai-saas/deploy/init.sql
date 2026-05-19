-- xianyu-ai-saas 数据库初始化脚本
CREATE DATABASE IF NOT EXISTS xianyu_saas CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE xianyu_saas;

-- 表会在服务启动时由 SQLAlchemy 自动创建
-- 此文件仅用于确保数据库字符集正确