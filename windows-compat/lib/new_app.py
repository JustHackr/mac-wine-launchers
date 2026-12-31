#!/usr/bin/env python3
"""Create a per-app launcher from a Windows .exe."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import find_app  # noqa: E402
import peinfo  # noqa: E402

KIT = Path(__file__).resolve().parent.parent
APPS = KIT / "apps"


def ask_path() -> Path:
    chooser = """
set choice to button returned of (display dialog "Pick a Windows .exe, or the folder you extracted it into." buttons {"Cancel", "Folder", "Exe"} default button "Folder")
if choice is "Folder" then
    return POSIX path of (choose folder with prompt "Pick the app folder")
else if choice is "Exe" then
    return POSIX path of (choose file with prompt "Pick the Windows .exe")
end if
"""
    try:
        out = subprocess.check_output(["osascript", "-e", chooser], text=True).strip()
    except subprocess.CalledProcessError as exc:
        raise SystemExit("canceled") from exc
    path = Path(out)
    if not path.exists():
        raise SystemExit(f"missing: {path}")
    return find_app.resolve(path)


def ask_text(prompt: str, default: str) -> str:
    script = (
        f'display dialog {prompt!r} default answer {default!r} '
        f'buttons {{"Cancel", "OK"}} default button "OK"'
    )
    try:
        out = subprocess.check_output(["osascript", "-e", script], text=True)
    except subprocess.CalledProcessError as exc:
        raise SystemExit("canceled") from exc
    for line in out.splitlines():
        if "text returned:" in line:
            return line.split("text returned:", 1)[1].strip()
    return default


def ask_backend(suggested: str, notes: list[str]) -> str:
    hint = " ".join(notes[:2]) if notes else "DXMT for DX11, D3DMetal for DX12."
    dxmt = "DXMT (DX10/11)"
    d3d = "D3DMetal (DX12)"
    default = d3d if suggested == "d3dmetal" else dxmt
    script = (
        f'display dialog {hint!r} buttons {{"Cancel", {dxmt!r}, {d3d!r}}} '
        f'default button {default!r}'
    )
    try:
        out = subprocess.check_output(["osascript", "-e", script], text=True)
    except subprocess.CalledProcessError as exc:
        raise SystemExit("canceled") from exc
    if "D3DMetal" in out:
        return "d3dmetal"
    return "dxmt"


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "app"


def sh_quote(value: str) -> str:
    return "'" + value.replace("'", "'\\''") + "'"


def write_conf(path: Path, **fields: str) -> None:
    lines = [f"{key}={sh_quote(value)}" for key, value in fields.items()]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_launch(path: Path) -> None:
    path.write_text(
        "#!/bin/sh\n"
        'HERE="$(cd "$(dirname "$0")" && pwd)"\n'
        'KIT="$(cd "$HERE/../.." && pwd)"\n'
        'exec "$KIT/lib/launch.sh" "$HERE/app.conf"\n',
        encoding="utf-8",
    )
    path.chmod(0o755)


def notify(title: str, message: str) -> None:
    subprocess.run(
        [
            "osascript",
            "-e",
            f'display dialog {message!r} with title {title!r} buttons {{"OK"}} default button "OK"',
        ],
        check=False,
    )


def main() -> int:  # noqa: PLR0915
    exe = ask_path()
    info = peinfo.inspect(exe)
    default_name = exe.stem
    name = ask_text("Short name for this app", default_name) or default_name
    slug = slugify(name)
    backend = ask_backend(info["backend"], info["notes"])
    args = ""
    if (exe.parent / "resources" / "app.asar").is_file():
        args = "--no-sandbox"
        info["notes"].append("Electron app. Launching with --no-sandbox.")
    app_dir = APPS / slug
    app_dir.mkdir(parents=True, exist_ok=True)
    write_conf(
        app_dir / "app.conf",
        NAME=name,
        SLUG=slug,
        EXE=str(exe),
        ARGS=args,
        BACKEND=backend,
        FRAMEGEN="0",
        RETINA="0",
        NET="1" if info["net"] else "0",
        WINEDLLOVERRIDES="",
    )
    write_launch(app_dir / "Launch.command")
    desktop = Path.home() / "Desktop" / f"{name}.command"
    if not desktop.exists():
        desktop.symlink_to(app_dir / "Launch.command")
    report = peinfo.report(info)
    (app_dir / "peinfo.txt").write_text(report + "\n", encoding="utf-8")
    extra = "\n".join(info["notes"])
    notify(
        name,
        f"Ready. Double-click {name} on the Desktop.\n\n"
        f"Backend: {backend}\n"
        f"{extra}\n\n"
        f"Config: {app_dir / 'app.conf'}",
    )
    print(app_dir)
    print(report)
    return 0


if __name__ == "__main__":
    os.chdir(str(KIT))
    raise SystemExit(main())
