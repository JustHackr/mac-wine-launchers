#!/bin/sh
# Pick a Windows .exe and make a double-click launcher for it.
set -e
KIT="$(cd "$(dirname "$0")" && pwd)"
export USER="${USER:-$(id -un)}"
export LOGNAME="${LOGNAME:-$USER}"
cd "$KIT"
/usr/bin/python3 "$KIT/lib/new_app.py"
