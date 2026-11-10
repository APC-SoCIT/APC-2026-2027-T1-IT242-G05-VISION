#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "$SCRIPT_DIR"

# Code created by Jez, on 6 November 2026. Updated 11 November 2026
# resume.sh is the file to be executed after the Codespace or the Azure VM has restarted. This assumes the system has been setup.

set -e

echo "Starting services..."
sudo service mariadb start 2>/dev/null || true
# The prototype had Redis server, but since `bench start` launches its own instance
# The prototype had cron, but cron was only needed for installation in setup.sh

