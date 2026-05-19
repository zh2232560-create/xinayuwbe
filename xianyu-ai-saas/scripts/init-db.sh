#!/bin/bash
# scripts/init-db.sh
# 数据库初始化脚本

DB_NAME="xianyu_saas"
DB_USER="root"
DB_PASS="${MYSQL_ROOT_PASSWORD:-root123}"

echo "🗄️ 初始化数据库 $DB_NAME ..."

# 执行Schema
mysql -u"$DB_USER" -p"$DB_PASS" -e "CREATE DATABASE IF NOT EXISTS $DB_NAME CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
mysql -u"$DB_USER" -p"$DB_PASS" "$DB_NAME" < ./database/schema.sql

echo "✅ 数据库初始化完成"

# 可选：导入演示数据
read -p "是否导入演示数据? (y/N): " choice
if [ "$choice" = "y" ] || [ "$choice" = "Y" ]; then
    mysql -u"$DB_USER" -p"$DB_PASS" "$DB_NAME" < ./database/seeds/demo_data.sql
    echo "✅ 演示数据导入完成"
fi