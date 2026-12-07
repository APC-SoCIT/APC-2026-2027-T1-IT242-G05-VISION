#!/bin/bash

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "$SCRIPT_DIR"

BENCH_DIR="$SCRIPT_DIR/backend/frappe-bench"
cd "$BENCH_DIR/sites"
"$BENCH_DIR/env/bin/python" "$SCRIPT_DIR/frappe_setup.py" dashboard.localhost