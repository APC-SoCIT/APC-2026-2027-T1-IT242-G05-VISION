# apc-mssyadd1-template
Template repository for APC MSSYADD1

# Versatile Integrated System for Insight and Operational Navigation (VISION)


**How to deploy (19 November 2026 | For Development)**
1. cd system
2. bash setup.sh
3. bash frappe_setup.sh

**How to resume after shutdown (19 November 2026 | For Development)**
1. cd system
2. bash resume.sh

**How to reset the Frappe app (20 November 2026 | For Development**
1. cd system/backend/frappe-bench
2. bench drop-site dashboard.localhost --root-password [Insert MariaDB root user password]
3. bench remove-app vision_system

**How to load DocTypes to the Frappe App (24 December 2026)**
1. Copy the doctypes and files in system/backend/copies/ to their respective folders in frappe-bench/
2. bench --site dashboard.localhost migrate
3. bench --site dashboard.localhost clear-cache
4. Reload the website to check if the DocTypes appear.