-- ============================================================
-- xianyu-ai-saas 数据库结构定义
-- MySQL 8.0 + utf8mb4
-- ============================================================

CREATE DATABASE IF NOT EXISTS xianyu_saas
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE xianyu_saas;

-- ─── 租户 ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS tenant (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(128) NOT NULL COMMENT '租户名称',
    plan_type   VARCHAR(32) NOT NULL DEFAULT 'basic' COMMENT '套餐类型',
    expire_time DATETIME     NULL COMMENT '到期时间',
    status      VARCHAR(16) NOT NULL DEFAULT 'active' COMMENT '状态',
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_plan_type (plan_type),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='租户';

-- ─── 用户 ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS user (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id   INT NOT NULL,
    email       VARCHAR(128) NOT NULL,
    password    VARCHAR(256) NOT NULL COMMENT '加密密码',
    role        VARCHAR(32) NOT NULL DEFAULT 'staff' COMMENT 'owner/staff',
    status      VARCHAR(16) NOT NULL DEFAULT 'active',
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX idx_email (email),
    INDEX idx_tenant_id (tenant_id),
    FOREIGN KEY (tenant_id) REFERENCES tenant(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户';

-- ─── 店铺 ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS shop (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id       INT NOT NULL,
    platform        VARCHAR(32) NOT NULL DEFAULT 'xianyu' COMMENT '平台',
    shop_name       VARCHAR(128) NOT NULL,
    cookie          TEXT COMMENT '加密后的Cookie',
    proxy_ip        VARCHAR(64) DEFAULT '' COMMENT '代理IP',
    status          VARCHAR(16) NOT NULL DEFAULT 'active',
    last_login_time DATETIME NULL,
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_tenant_id (tenant_id),
    FOREIGN KEY (tenant_id) REFERENCES tenant(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='店铺';

-- ─── 商品 ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS product (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id           INT NOT NULL,
    shop_id             INT NOT NULL,
    title               VARCHAR(256) NOT NULL,
    description         TEXT,
    price               FLOAT DEFAULT 0,
    stock               INT DEFAULT 0 COMMENT '虚拟库存',
    status              VARCHAR(16) NOT NULL DEFAULT 'active',
    platform_product_id VARCHAR(128) DEFAULT '' COMMENT '平台商品ID',
    created_at          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_shop_id (shop_id),
    INDEX idx_tenant_id (tenant_id),
    FOREIGN KEY (tenant_id) REFERENCES tenant(id),
    FOREIGN KEY (shop_id) REFERENCES shop(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='商品';

-- ─── 虚拟库存（卡密） ────────────────────────────────────
CREATE TABLE IF NOT EXISTS inventory (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    product_id  INT NOT NULL,
    content     TEXT NOT NULL COMMENT '卡密内容',
    status      VARCHAR(16) NOT NULL DEFAULT 'unused' COMMENT 'unused/used',
    used_at     DATETIME NULL,
    INDEX idx_product_id (product_id),
    INDEX idx_status (status),
    FOREIGN KEY (product_id) REFERENCES product(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存';

-- ─── 订单 ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS orders (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id           INT NOT NULL,
    shop_id             INT NOT NULL,
    product_id          INT NOT NULL,
    buyer_id            VARCHAR(64) NOT NULL COMMENT '平台买家ID',
    platform_order_id   VARCHAR(128) DEFAULT '' COMMENT '平台订单号',
    amount              FLOAT DEFAULT 0,
    status              VARCHAR(32) NOT NULL DEFAULT 'pending' COMMENT 'pending/paid/shipped/refunding',
    pay_time            DATETIME NULL,
    delivery_time       DATETIME NULL,
    created_at          DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_shop_id (shop_id),
    INDEX idx_status (status),
    INDEX idx_tenant_id (tenant_id),
    FOREIGN KEY (tenant_id) REFERENCES tenant(id),
    FOREIGN KEY (shop_id) REFERENCES shop(id),
    FOREIGN KEY (product_id) REFERENCES product(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='订单';

-- ─── 聊天会话 ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS chat_session (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id           INT NOT NULL,
    shop_id             INT NOT NULL,
    buyer_id            VARCHAR(64) NOT NULL COMMENT '平台买家ID',
    product_id          INT NULL,
    platform_session_id VARCHAR(128) DEFAULT '' COMMENT '平台会话ID',
    last_message_time   DATETIME NULL,
    status              VARCHAR(16) NOT NULL DEFAULT 'active' COMMENT 'active/closed',
    need_human          TINYINT(1) DEFAULT 0,
    risk_level          VARCHAR(16) DEFAULT 'low',
    INDEX idx_shop_id (shop_id),
    INDEX idx_tenant_id (tenant_id),
    INDEX idx_status (status),
    FOREIGN KEY (tenant_id) REFERENCES tenant(id),
    FOREIGN KEY (shop_id) REFERENCES shop(id),
    FOREIGN KEY (product_id) REFERENCES product(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='聊天会话';

-- ─── 聊天消息 ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS chat_message (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    session_id  INT NOT NULL,
    sender_type VARCHAR(16) NOT NULL COMMENT 'buyer/seller/ai',
    content     TEXT NOT NULL,
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_session_id (session_id),
    FOREIGN KEY (session_id) REFERENCES chat_session(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='聊天消息';

-- ─── AI调用日志 ─────────────────────────────────────────
CREATE TABLE IF NOT EXISTS ai_log (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id   INT NOT NULL,
    model       VARCHAR(64) NOT NULL,
    tokens      INT DEFAULT 0,
    cost        FLOAT DEFAULT 0,
    created_at  DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_tenant_id (tenant_id),
    FOREIGN KEY (tenant_id) REFERENCES tenant(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='AI日志';

-- ─── 套餐订阅 ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS subscription (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id     INT NOT NULL UNIQUE,
    plan_type     VARCHAR(32) NOT NULL DEFAULT 'basic',
    max_shops     INT DEFAULT 1,
    max_messages  INT DEFAULT 1000,
    max_tokens    INT DEFAULT 100000,
    expire_time   DATETIME NULL,
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_tenant_id (tenant_id),
    FOREIGN KEY (tenant_id) REFERENCES tenant(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='套餐订阅';

-- ─── 回复策略 ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS reply_strategy (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id         INT NOT NULL,
    shop_id           INT NOT NULL,
    persona           TEXT COMMENT '人设',
    min_price         FLOAT DEFAULT 0 COMMENT '最低售价',
    aggressive_level  INT DEFAULT 3 COMMENT '议价激进程度1-5',
    created_at        DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_shop_id (shop_id),
    FOREIGN KEY (tenant_id) REFERENCES tenant(id),
    FOREIGN KEY (shop_id) REFERENCES shop(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='回复策略';

-- ─── 用量记录 ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS usage_record (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    tenant_id       INT NOT NULL,
    ai_tokens       INT DEFAULT 0,
    message_count   INT DEFAULT 0,
    date            VARCHAR(16) NOT NULL COMMENT '日期YYYY-MM-DD',
    created_at      DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE INDEX idx_tenant_date (tenant_id, date),
    FOREIGN KEY (tenant_id) REFERENCES tenant(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用量记录';