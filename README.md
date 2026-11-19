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