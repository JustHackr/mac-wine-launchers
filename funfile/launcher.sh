#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CONTENTS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
RESOURCES_DIR="${CONTENTS_DIR}/Resources"

APP_NAME=FunFile
CONFIGURED_WINE="${BRIDGEPLAY_WINE:-$HOME/Library/Application Support/bridgeplay/runners/crossover-winecx-11.17/CrossOver/bin/wine}"
IS_BUNDLED=0
EXE_BASE=FunFile.exe
ABS_EXE="${FUNFILE_EXE:-$HOME/Downloads/FunFile.exe}"
CUSTOM_PREFIX=''
EXTRA_ARGS=''

if [[ "$IS_BUNDLED" -eq 1 ]]; then
  TARGET_EXE="${RESOURCES_DIR}/app/${EXE_BASE}"
else
  TARGET_EXE="$ABS_EXE"
fi

if [[ -n "$CUSTOM_PREFIX" ]]; then
  export WINEPREFIX="$CUSTOM_PREFIX"
else
  export WINEPREFIX="${HOME}/Library/Application Support/WineWrappers/${APP_NAME}"
fi

export WINEARCH=win64
export WINEDEBUG=-all
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:${PATH}"

LOG_DIR="${HOME}/Library/Logs"
mkdir -p "${LOG_DIR}"
LOG_FILE="${LOG_DIR}/${APP_NAME}-wine.log"
exec >> "${LOG_FILE}" 2>&1

notify_error() {
  local msg="$1"
  printf '[%s] ERROR: %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$msg"
  if command -v osascript >/dev/null 2>&1; then
    osascript - "$APP_NAME" "$msg" >/dev/null 2>&1 <<'APPLESCRIPT' || true
on run argv
  display alert (item 1 of argv) message (item 2 of argv) as critical
end run
APPLESCRIPT
  fi
  exit 1
}

find_wine() {
  if [[ -n "$CONFIGURED_WINE" && -x "$CONFIGURED_WINE" ]]; then
    printf '%s' "$CONFIGURED_WINE"
    return 0
  fi

  local candidates=(
    "$(command -v wine64 2>/dev/null || true)"
    "$(command -v wine 2>/dev/null || true)"
    "/opt/homebrew/bin/wine64"
    "/opt/homebrew/bin/wine"
    "/usr/local/bin/wine64"
    "/usr/local/bin/wine"
    "/Applications/Wine Stable.app/Contents/Resources/wine/bin/wine64"
    "/Applications/Wine Stable.app/Contents/Resources/wine/bin/wine"
    "/Applications/Wine Devel.app/Contents/Resources/wine/bin/wine64"
    "/Applications/Wine Devel.app/Contents/Resources/wine/bin/wine"
    "/Applications/Wine Crossover.app/Contents/Resources/wine/bin/wine64"
    "/Applications/Wine Crossover.app/Contents/Resources/wine/bin/wine"
  )

  local c
  for c in "${candidates[@]}"; do
    if [[ -n "$c" && -x "$c" ]]; then
      printf '%s' "$c"
      return 0
    fi
  done
  return 1
}

WINE_BIN="$(find_wine || true)"
if [[ -z "$WINE_BIN" ]]; then
  notify_error "Wine was not found. Install Wine (e.g., Homebrew wine-stable) or pass --wine when generating this wrapper."
fi

if [[ ! -f "$TARGET_EXE" ]]; then
  notify_error "Target executable not found: ${TARGET_EXE}"
fi

WINE_BIN_DIR="$(dirname "$WINE_BIN")"
export PATH="${WINE_BIN_DIR}:${PATH}"

mkdir -p "$WINEPREFIX"
if [[ ! -f "${WINEPREFIX}/system.reg" ]]; then
  WINEBOOT="${WINE_BIN_DIR}/wineboot"
  if [[ -x "$WINEBOOT" ]]; then
    "$WINEBOOT" --init
  else
    "$WINE_BIN" wineboot --init
  fi
fi

cd "$(dirname "$TARGET_EXE")"
if [[ -n "$EXTRA_ARGS" ]]; then
  # shellcheck disable=SC2086
  exec "$WINE_BIN" "$TARGET_EXE" $EXTRA_ARGS "$@"
else
  exec "$WINE_BIN" "$TARGET_EXE" "$@"
fi
