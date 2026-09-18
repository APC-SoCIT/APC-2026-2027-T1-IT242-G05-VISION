#!/bin/bash
# workarea/resume.sh
set -e

echo "Starting services..."
sudo service mariadb start 2>/dev/null || true
sudo service redis-server start 2>/dev/null || true
sudo service cron start 2>/dev/null || true

echo "Verifying MariaDB..."
until mysql -u root -predhatdawgs -e "SELECT 1;" &>/dev/null; do
  echo "Waiting for MariaDB..."
  sleep 1
done

cd frappe-bench
bench use dashboard.localhost
bench start