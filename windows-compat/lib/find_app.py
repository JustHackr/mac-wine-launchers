#!/usr/bin/env python3
"""Turn a Windows .exe or an extracted installer folder into the real program path."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

SKIP_PARTS = (
    "uninstall",
    "unins000",
    "setup",
    "crash",
    "handler",
    "update",
    "elevate",
    "vcredist",
    "unitycrash",
    "crashpad",
    "installer",
)


def sevenzip() -> str | None:
    for name in ("7zz", "7z"):
        found = shutil.which(name)
        if found:
            return found
    brew = Path("/opt/homebrew/bin/7zz")
    if brew.is_file():
        return str(brew)
    return None


def unpack_nsis_payload(folder: Path) -> Path | None:
    plugins = folder / "$PLUGINSDIR"
    if not plugins.is_dir():
        return None
    archive = None
    for name in ("app-64.7z", "app-32.7z", "app.7z"):
        candidate = plugins / name
        if candidate.is_file():
            archive = candidate
            break
    if archive is None:
        return None
    dest = folder / "app"
    marker = dest / ".extracted-from-nsis"
    if marker.is_file() or any(dest.glob("*.exe")):
        return dest
    tool = sevenzip()
    if tool is None:
        raise SystemExit("This folder is an extracted installer. Install 7zip (7zz) to unpack it.")
    dest.mkdir(parents=True, exist_ok=True)
    subprocess.check_call([tool, "x", "-y", f"-o{dest}", str(archive)], stdout=subprocess.DEVNULL)
    marker.write_text(archive.name + "\n", encoding="utf-8")
    return dest


def looks_like_helper(path: Path) -> bool:
    name = path.name.lower()
    return any(part in name for part in SKIP_PARTS)


def score_exe(path: Path, folder: Path, hint: str) -> tuple:
    rel = path.relative_to(folder)
    parts = [p.lower() for p in rel.parts]
    helper = looks_like_helper(path)
    size = path.stat().st_size
    name = path.stem.lower()
    in_libs = "libs" in parts or "resources" in parts
    match = hint and (hint in name or name in hint)
    return (
        0 if helper else 1,
        1 if match else 0,
        0 if in_libs else 1,
        1 if rel.parent == Path(".") or rel.parts[:1] == ("app",) and len(rel.parts) == 2 else 0,
        size,
    )


def hint_from(folder: Path) -> str:
    stem = folder.name.lower()
    stem = stem.replace(".exe", "")
    for sep in (".v", "_v", "-v"):
        if sep in stem:
            stem = stem.split(sep, 1)[0]
    return "".join(ch for ch in stem if ch.isalnum())


def find_exes(folder: Path) -> list[Path]:
    found: list[Path] = []
    for root, dirs, files in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in (".git", "locales")]
        for name in files:
            if name.lower().endswith(".exe"):
                found.append(Path(root) / name)
    return found


def resolve(path: Path) -> Path:
    path = path.expanduser().resolve()
    if path.is_file():
        if path.suffix.lower() == ".exe":
            parent_payload = unpack_nsis_payload(path.parent)
            if parent_payload is not None:
                return resolve(parent_payload)
            return path
        if path.suffix.lower() == ".7z" and path.name.lower().startswith("app"):
            dest = path.parent.parent / "app"
            dest.mkdir(parents=True, exist_ok=True)
            tool = sevenzip()
            if tool is None:
                raise SystemExit("Need 7zz to unpack this archive.")
            subprocess.check_call([tool, "x", "-y", f"-o{dest}", str(path)], stdout=subprocess.DEVNULL)
            return resolve(dest)
        raise SystemExit(f"not a Windows program: {path}")
    if not path.is_dir():
        raise SystemExit(f"missing: {path}")
    payload = unpack_nsis_payload(path)
    search = payload or path
    exes = find_exes(search)
    if not exes:
        raise SystemExit(f"no .exe in {path}")
    hint = hint_from(path)
    exes.sort(key=lambda item: score_exe(item, search, hint), reverse=True)
    return exes[0]


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: find_app.py /path/to/app.exe-or-folder", file=sys.stderr)
        return 2
    print(resolve(Path(sys.argv[1])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
