#!/bin/bash
# scripts/backup.sh
# 数据库备份脚本

BACKUP_DIR="./backups"
DB_NAME="xianyu_saas"
DB_USER="root"
DB_PASS="${MYSQL_ROOT_PASSWORD:-root123}"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p "$BACKUP_DIR"

echo "📦 开始备份数据库 $DB_NAME ..."
docker exec xianyu-mysql mysqldump -u"$DB_USER" -p"$DB_PASS" "$DB_NAME" \
  | gzip > "$BACKUP_DIR/${DB_NAME}_${DATE}.sql.gz"

echo "✅ 备份完成: $BACKUP_DIR/${DB_NAME}_${DATE}.sql.gz"

# 保留最近30天备份
find "$BACKUP_DIR" -name "${DB_NAME}_*.sql.gz" -mtime +30 -delete