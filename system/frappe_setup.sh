#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "$SCRIPT_DIR"

# Code created by Jez, on 11 November 2026. Updated 6 November 2026.
# frappe_setup.sh is the file to run after setup.sh, to establish the new app on Frappe Framework.

cd "$SCRIPT_DIR/backend/frappe-bench/"

echo "Creating the VISION system's files"

# For creating the new site
bench new-site dashboard.localhost
bench use dashboard.localhost

# For recording DocTypes as files instead of simple database objects
bench --site dashboard.localhost set-config developer_mode 1

# For creating the new app
bench new-app vision_system

# For creating the modules
cd "$SCRIPT_DIR/backend/frappe-bench/apps/vision_system/vision_system"


# For installing the vision_system app onto the site
bench --site dashboard.localhost install-app vision_system