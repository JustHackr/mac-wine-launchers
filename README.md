# mac-wine-launchers

Collection of macOS Wine / BridgePlay / CrossOver launchers and compatibility wrappers for running Windows utilities on macOS.

## Contents

- [`windows-compat/`](windows-compat/README.md) — Interactive PE/folder inspector and `.command` launcher generator (`peinfo.py`, `find_app.py`, `new_app.py`, `launch.sh`) that detects DX11/DX12/.NET/Electron requirements and launches Windows apps through BridgePlay WineCX (`d3dmetal` or `dxmt`).
- [`steam-achievement-manager/`](steam-achievement-manager/) — macOS Wine/BridgePlay `.command` and `.app` bundle launcher (`Steam Achievement Manager.command`, `app-bundle/`) for [gibbed/SteamAchievementManager](https://github.com/gibbed/SteamAchievementManager).
- [`funfile/`](funfile/) — macOS `.app` Wine wrapper (`launcher.sh`, `Info.plist`) targeting WineCX / CrossOver / Wine.
