#!/bin/bash
set -e

echo "Installing system dependencies..."
sudo apt-get update
sudo apt-get install -y python3-dev python3-venv python3-pip \
    redis-server mariadb-server mariadb-client libmysqlclient-dev \
    wkhtmltopdf xvfb libfontconfig curl cron

sudo tee -a /etc/mysql/mariadb.conf.d/50-server.cnf > /dev/null <<'EOF'
[mysqld]
character-set-client-handshake = FALSE
character-set-server = utf8mb4
collation-server = utf8mb4_unicode_ci

[mysql]
default-character-set = utf8mb4
EOF

npm install -g yarn 2>/dev/null || true
pip install frappe-bench

echo "Starting services..."
sudo service mariadb start
sudo service redis-server start
sudo service cron start

echo "Setting MariaDB root auth..."
sudo mysql -u root -e "ALTER USER 'root'@'localhost' IDENTIFIED VIA mysql_native_password USING PASSWORD('redhatdawgs'); FLUSH PRIVILEGES;"

echo "Initializing bench..."
bench init frappe-bench --frappe-branch version-15 --python "$(which python3)"
cd frappe-bench

echo "Creating department apps..."
bench new-app business_development \
    --title "Business Development" \
    --description "Sales & Marketing Department Dashboard" \
    --publisher "Your Team" \
    --email "team@example.com" \
    --license "mit"

bench new-app finance \
    --title "Finance" \
    --description "Finance Department Dashboard" \
    --publisher "Your Team" \
    --email "team@example.com" \
    --license "mit"

bench new-app technology \
    --title "Technology" \
    --description "Technology Department Dashboard" \
    --publisher "Your Team" \
    --email "team@example.com" \
    --license "mit"

bench new-app operations \
    --title "Operations" \
    --description "Operations Department Dashboard" \
    --publisher "Your Team" \
    --email "team@example.com" \
    --license "mit"

echo "Creating site..."
bench new-site dashboard.localhost \
    --install-app business_development \
    --install-app finance \
    --install-app technology \
    --install-app operations \
    --mariadb-root-password redhatdawgs \
    --admin-password admin

bench use dashboard.localhost

echo "Done. Run 'bash resume.sh' to launch."