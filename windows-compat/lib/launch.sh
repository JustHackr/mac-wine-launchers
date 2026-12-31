#!/bin/sh
# Run one Windows program through Bridgeplay WineCX.
# Usage: launch.sh /path/to/app.conf
set -eu

CONF="${1:-}"
if [ -z "$CONF" ] || [ ! -f "$CONF" ]; then
  echo "usage: launch.sh /path/to/app.conf" >&2
  exit 2
fi

NAME=""
EXE=""
ARGS=""
BACKEND="dxmt"
FRAMEGEN="0"
RETINA="0"
NET="0"
WINEDLLOVERRIDES=""
SLUG=""

KIT="$(cd "$(dirname "$0")/.." && pwd)"
KIT_LIB="$KIT/lib"

# shellcheck disable=SC1090
. "$CONF"

if [ -z "${EXE:-}" ]; then
  echo "app.conf EXE is missing" >&2
  exit 1
fi
if [ -d "$EXE" ] || [ ! -f "$EXE" ]; then
  EXE=$(/usr/bin/python3 "$KIT_LIB/find_app.py" "$EXE")
fi
if [ ! -f "$EXE" ]; then
  echo "could not find a Windows program in: $EXE" >&2
  exit 1
fi

if [ -z "${NAME:-}" ]; then
  NAME=$(basename "$EXE" .exe)
fi

if [ -z "${SLUG:-}" ]; then
  SLUG=$(printf '%s' "$NAME" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//')
  [ -n "$SLUG" ] || SLUG="app"
fi

HOME_DIR="${HOME:-/Users/$(id -un)}"
APP_DIR="$(cd "$(dirname "$CONF")" && pwd)"
LOG="$APP_DIR/launch.log"
PREFIX_ROOT="$HOME_DIR/Library/Application Support/Windows Compat/prefixes/$SLUG"
INSTALL_DIR="$(cd "$(dirname "$EXE")" && pwd)"
RUN="$HOME_DIR/Library/Application Support/Steam/compatibilitytools.d/bridgeplay-proton-winecx-11.17/run"
STEAM_MAC="$HOME_DIR/Library/Application Support/Steam/Steam.AppBundle/Steam/Contents/MacOS"

if [ ! -x "$RUN" ]; then
  echo "Bridgeplay WineCX is missing: $RUN" >&2
  exit 1
fi
if [ ! -d "$STEAM_MAC" ]; then
  echo "Steam is missing: $STEAM_MAC" >&2
  exit 1
fi

mkdir -p "$PREFIX_ROOT"

# Stable fake Steam id so Bridgeplay keeps a separate prefix and log.
APP_ID=$(printf '%s' "$SLUG" | cksum | awk '{print 9100000 + ($1 % 90000)}')

WIN_EXE="Z:$(printf '%s' "$EXE" | sed 's/\//\\/g')"

export HOME="$HOME_DIR"
export USER="${USER:-$(id -un)}"
export LOGNAME="${LOGNAME:-$USER}"
export STEAM_COMPAT_APP_ID="$APP_ID"
export STEAM_COMPAT_DATA_PATH="$PREFIX_ROOT"
export STEAM_COMPAT_INSTALL_PATH="$INSTALL_DIR"
export STEAM_COMPAT_CLIENT_INSTALL_PATH="$STEAM_MAC"
export STEAM_COMPAT_LIBRARY_PATHS="$HOME_DIR/Library/Application Support/Steam"
export SteamAppId="$APP_ID"
export SteamGameId="$APP_ID"
export CX_GRAPHICS_BACKEND="$BACKEND"
export BRIDGEPLAY_RETINA="$RETINA"
export BRIDGEPLAY_FRAMEGEN="$FRAMEGEN"
export D3DM_ENABLE_METALFX=1
export MTL_HUD_ENABLED=0
unset STEAM_DYLD_INSERT_LIBRARIES
unset DYLD_INSERT_LIBRARIES

if [ "$NET" = "1" ]; then
  export NOTPROTON_ENV_DOTNET_EnableWriteXorExecute=0
  export NOTPROTON_ENV_COMPlus_EnableWriteXorExecute=0
  export NOTPROTON_ENV_DOTNET_ReadyToRun=0
  export NOTPROTON_ENV_DOTNET_EnableAVX=0
  export NOTPROTON_ENV_COMPlus_EnableAVX=0
  export NOTPROTON_ENV_DOTNET_TieredCompilation=0
  export NOTPROTON_ENV_COMPlus_TieredCompilation=0
fi

if [ -n "$WINEDLLOVERRIDES" ]; then
  export BRIDGEPLAY_DLLOVERRIDES="$WINEDLLOVERRIDES"
fi

{
  echo "=== $(date) $NAME ==="
  printf 'exe=%s\n' "$EXE"
  printf 'win=%s\n' "$WIN_EXE"
  echo "backend=$BACKEND framegen=$FRAMEGEN retina=$RETINA net=$NET"
  echo "prefix=$PREFIX_ROOT"
  echo "appid=$APP_ID"
} >> "$LOG"

set +e
# ARGS is intentionally unquoted so -dx11 and similar flags stay separate.
# shellcheck disable=SC2086
"$RUN" waitforexitandrun "$WIN_EXE" $ARGS >> "$LOG" 2>&1
status=$?
set -e
echo "=== exited $status ===" >> "$LOG"
exit "$status"
