-- database/seeds/demo_data.sql
-- 演示种子数据

-- 创建演示租户
INSERT INTO tenant (id, name, plan_type, status) VALUES
(1, '演示租户', 'pro', 'active'),
(2, '测试公司', 'basic', 'active');

-- 创建演示用户 (密码: demo123, bcrypt hash)
INSERT INTO user (id, tenant_id, email, password, role) VALUES
(1, 1, 'admin@demo.com', '$2b$12$LJ3m4ys3Lg3YOCwLg3YOCeJ3m4ys3Lg3YOCwLg3YOCe', 'owner'),
(2, 1, 'staff@demo.com', '$2b$12$LJ3m4ys3Lg3YOCwLg3YOCeJ3m4ys3Lg3YOCwLg3YOCe', 'staff'),
(3, 2, 'test@test.com', '$2b$12$LJ3m4ys3Lg3YOCwLg3YOCeJ3m4ys3Lg3YOCwLg3YOCe', 'owner');

-- 创建演示店铺
INSERT INTO shop (id, tenant_id, shop_name, platform) VALUES
(1, 1, '数码小店', 'xianyu'),
(2, 1, '游戏周边', 'xianyu');

-- 创建演示商品
INSERT INTO product (id, tenant_id, shop_id, title, price, stock) VALUES
(1, 1, 1, 'Steam 10美元充值卡', 68.00, 50),
(2, 1, 1, 'Steam 20美元充值卡', 128.00, 30),
(3, 1, 2, '游戏内购代充', 198.00, 100);

-- 创建演示卡密
INSERT INTO inventory (product_id, content) VALUES
(1, 'STEAM-CARD-A1B2C3D4'),
(1, 'STEAM-CARD-E5F6G7H8'),
(2, 'STEAM-CARD-X9Y0Z1W2');

-- 创建演示订阅
INSERT INTO subscription (tenant_id, plan_type, max_shops, max_messages, max_tokens) VALUES
(1, 'pro', 5, 10000, 500000),
(2, 'basic', 1, 1000, 100000);