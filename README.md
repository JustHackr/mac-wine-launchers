<div align="center">

# mac-wine-launchers

**macOS compatibility kits, PE/backend auto-detectors, and double-click Wine / BridgePlay app wrappers for Windows utilities.**

[![Platform: macOS](https://img.shields.io/badge/platform-macOS%20(Apple%20Silicon%20%2F%20Intel)-black?style=for-the-badge&logo=apple)](https://github.com/JustHackr/mac-wine-launchers/releases)
[![Wine: BridgePlay / CrossOver](https://img.shields.io/badge/Wine-BridgePlay%20%2F%20CrossOver-722F37?style=for-the-badge)](https://github.com/JustHackr/mac-wine-launchers)
[![License: MIT](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)](LICENSE)

</div>

---

Running Windows games on macOS through **BridgePlay**, **CrossOver**, or **NotProton** works well inside Steam, but standalone Windows tools — mod managers, trainers, save editors, and Steam utilities — still fight missing DirectX backends, isolated prefixes, `.NET` runtimes, Electron sandboxing, and raw `wine` invocation headaches.

`mac-wine-launchers` bundles the macOS-side wrappers and reusable compatibility baseplate built to turn those Windows `.exe`s (and extracted app folders) into clickable macOS launchers.

---

## Included Tools

| Tool | What It Solves | Key Files |
| :--- | :--- | :--- |
| **`windows-compat`** | Reusable baseplate that inspects any `.exe` or folder, recommends `d3dmetal` vs `dxmt`, detects `.NET` / Electron (`--no-sandbox`), creates an isolated prefix, and writes a double-click `.command` launcher. | [`peinfo.py`](windows-compat/lib/peinfo.py), [`find_app.py`](windows-compat/lib/find_app.py), [`new_app.py`](windows-compat/lib/new_app.py), [`launch.sh`](windows-compat/lib/launch.sh) |
| **`steam-achievement-manager`** | Runs [`gibbed/SteamAchievementManager`](https://github.com/gibbed/SteamAchievementManager) against native **macOS Steam** through BridgePlay's WineCX + Steam bridge DLLs (`steamclient*.dll`, `lsteamclient.dll`, Wine registry `InstallPath`). | [`Steam Achievement Manager.command`](steam-achievement-manager/Steam%20Achievement%20Manager.command), [`app-bundle/`](steam-achievement-manager/app-bundle/Contents/MacOS/launcher) |
| **`funfile`** | Portable `.app` bundle Wine wrapper supporting bundled or external `.exe`s, WineCX/CrossOver/Homebrew Wine fallback discovery, first-run `wineboot --init`, and GUI error alerts via AppleScript. | [`launcher.sh`](funfile/launcher.sh), [`Info.plist`](funfile/Info.plist) |

---

## How `windows-compat` Works

1. **PE & Folder Inspection (`peinfo.py`, `find_app.py`):**
   - Walks extracted Windows folders while filtering out crash reporters, uninstallers, and redistributables (`UnityCrashHandler`, `vc_redist`, `dxsetup`, etc.).
   - Parses PE import tables to detect `d3d12.dll` (suggests **D3DMetal**), `d3d11.dll` / `dxgi.dll` (suggests **DXMT**), and `.NET` (`mscoree.dll` / CLR).
   - Recognizes Unreal Engine shipping binaries (`*-Win64-Shipping.exe`) and Electron `app.asar` bundles (automatically adding `--no-sandbox`).
2. **Per-App Prefix & Config (`new_app.py`, `launch.sh`):**
   - Stores clean per-app configs (`apps/<slug>/app.conf`) and isolated prefixes under `~/Library/Application Support/Windows Compat/prefixes/<slug>`.
   - Assigns deterministic pseudo-AppIDs (`9100000–9189999`) so BridgePlay keeps logs and prefixes cleanly separated from real Steam games.
   - Maps `Z:\...` paths and runs via BridgePlay's `bridgeplay-proton-winecx-11.17/run`.

---

## Quick Start

1. Download the latest archive from [Releases](https://github.com/JustHackr/mac-wine-launchers/releases) (or clone this repo).
2. Double-click `windows-compat/Check App.command` to inspect any `.exe` or extracted Windows app folder, or `windows-compat/New App.command` to generate a clickable launcher.
3. For **Steam Achievement Manager**, place `SAM.Picker.exe` + its upstream release DLLs from [`gibbed/SteamAchievementManager`](https://github.com/gibbed/SteamAchievementManager/releases) into `steam-achievement-manager/app/` while Steam is running, then launch `Steam Achievement Manager.command`.

## Requirements

- macOS (Apple Silicon / Intel) with Python 3
- **BridgePlay** (`crossover-winecx-11.17` runner) or Wine / CrossOver installed
- Native **macOS Steam** running when using Steam-bridged utilities like `steam-achievement-manager`
