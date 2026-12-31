#!/bin/sh
# Show whether a Windows .exe or extracted folder wants DX11, DX12, or .NET.
set -e
KIT="$(cd "$(dirname "$0")" && pwd)"
CHOICE=$(osascript -e 'button returned of (display dialog "Inspect a Windows .exe, or a folder you extracted." buttons {"Cancel", "Folder", "Exe"} default button "Folder")')
if [ "$CHOICE" = "Folder" ]; then
  TARGET=$(osascript -e 'POSIX path of (choose folder with prompt "Pick the app folder")')
else
  TARGET=$(osascript -e 'POSIX path of (choose file with prompt "Pick the Windows .exe")')
fi
echo "$TARGET"
/usr/bin/python3 "$KIT/lib/peinfo.py" "$TARGET"
echo
echo "Close this window when you are done."
read -r _
