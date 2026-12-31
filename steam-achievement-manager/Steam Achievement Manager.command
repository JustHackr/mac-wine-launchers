#!/bin/bash
# Opens the Steam Achievement Manager app. Steam must already be running.
SOURCE="$0"
while [ -L "$SOURCE" ]; do
  DIR="$(cd -P "$(dirname "$SOURCE")" && pwd)"
  SOURCE="$(readlink "$SOURCE")"
  case "$SOURCE" in
    /*) ;;
    *) SOURCE="$DIR/$SOURCE" ;;
  esac
done
APP_DIR="$(cd -P "$(dirname "$SOURCE")" && pwd)"
open "$APP_DIR/Steam Achievement Manager.app"
