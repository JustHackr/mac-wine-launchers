#!/usr/bin/env python3
"""Read a Windows PE file and print what this Mac launcher needs."""
from __future__ import annotations

import struct
import sys
from pathlib import Path


def read_imports(data: bytes) -> list[str]:
    if data[:2] != b"MZ":
        return []
    e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
    if data[e_lfanew : e_lfanew + 4] != b"PE\0\0":
        return []
    coff = e_lfanew + 4
    nsections = struct.unpack_from("<H", data, coff + 2)[0]
    opt_size = struct.unpack_from("<H", data, coff + 16)[0]
    opt = coff + 20
    magic = struct.unpack_from("<H", data, opt)[0]
    pe64 = magic == 0x20B
    dd_off = opt + (112 if pe64 else 96)
    if dd_off + 8 > len(data):
        return []
    dir_count = struct.unpack_from("<I", data, opt + (108 if pe64 else 92))[0]
    sec_off = opt + opt_size
    sections = []
    for i in range(nsections):
        s = sec_off + i * 40
        vsz, va, rsz, raw = struct.unpack_from("<IIII", data, s + 8)
        sections.append((va, raw, max(vsz, rsz), rsz))

    def rva_to_off(rva: int) -> int | None:
        for va, raw, sz, rsz in sections:
            if va <= rva < va + sz:
                off = raw + (rva - va)
                if 0 <= off < len(data):
                    return off
        return None

    def read_cstr(rva: int) -> str | None:
        off = rva_to_off(rva)
        if off is None:
            return None
        end = data.find(b"\0", off, off + 128)
        if end == -1:
            return None
        return data[off:end].decode("ascii", "ignore").lower()

    names: list[str] = []
    if dir_count > 1:
        import_rva, import_size = struct.unpack_from("<II", data, dd_off)
        off = rva_to_off(import_rva) if import_rva else None
        while off is not None and off + 20 <= len(data):
            lookup, timedate, chain, name_rva, iat = struct.unpack_from("<IIIII", data, off)
            if lookup == 0 and name_rva == 0 and iat == 0:
                break
            name = read_cstr(name_rva)
            if name:
                names.append(name)
            off += 20
    if dir_count > 13:
        delay_rva, delay_size = struct.unpack_from("<II", data, dd_off + 13 * 8)
        off = rva_to_off(delay_rva) if delay_rva else None
        while off is not None and off + 32 <= len(data):
            attrs, name_rva, module, iat, hint, bound, unload, ts = struct.unpack_from(
                "<IIIIIIII", data, off
            )
            if name_rva == 0 and iat == 0:
                break
            name = read_cstr(name_rva)
            if name:
                names.append(name)
            off += 32
    return names


def inspect(path: Path) -> dict:
    data = path.read_bytes()
    info = {
        "file": str(path),
        "pe": False,
        "arch": "unknown",
        "d3d11": False,
        "d3d12": False,
        "dxgi": False,
        "winmm": False,
        "dotnet": False,
        "unity": False,
        "unreal": False,
        "imports": [],
        "backend": "dxmt",
        "net": False,
        "notes": [],
    }
    if data[:2] != b"MZ":
        info["notes"].append("This is not a Windows program.")
        return info
    e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
    if e_lfanew + 6 > len(data) or data[e_lfanew : e_lfanew + 4] != b"PE\0\0":
        info["notes"].append("MZ file, but not a PE executable.")
        return info
    info["pe"] = True
    machine = struct.unpack_from("<H", data, e_lfanew + 4)[0]
    info["arch"] = {0x14C: "32-bit", 0x8664: "64-bit", 0xAA64: "arm64"}.get(
        machine, f"machine-{machine:#x}"
    )
    names = read_imports(data)
    sibling = path.with_name("UnityPlayer.dll")
    if sibling.is_file():
        names.extend(read_imports(sibling.read_bytes()))
        info["unity"] = True
    info["imports"] = sorted(set(names))
    info["d3d11"] = "d3d11.dll" in names
    info["d3d12"] = "d3d12.dll" in names
    info["dxgi"] = "dxgi.dll" in names
    info["winmm"] = "winmm.dll" in names
    info["dotnet"] = any(n in names for n in ("mscoree.dll", "mscoreei.dll", "coreclr.dll"))
    lower = path.name.lower()
    blob_head = data[: min(len(data), 4_000_000)]
    info["unity"] = b"UnityPlayer" in blob_head or "unityplayer.dll" in names
    info["unreal"] = b"UnrealEngine" in blob_head or path.name.upper().endswith("WIN64")
    if info["arch"] == "arm64":
        info["notes"].append("This is ARM64 Windows. WineCX on this Mac is x64 via Rosetta.")
        info["backend"] = "dxmt"
    elif info["d3d12"] and not info["d3d11"]:
        info["backend"] = "d3dmetal"
        info["notes"].append("DX12 only. Use D3DMetal. DXMT will not work.")
    elif info["d3d12"] and info["d3d11"]:
        info["backend"] = "d3dmetal"
        info["notes"].append("Uses DX12 and DX11. Start with D3DMetal. If it asks for DX12, keep D3DMetal and add -dx11 in ARGS.")
    else:
        info["backend"] = "dxmt"
        if info["d3d11"] or info["dxgi"]:
            info["notes"].append("DX11/DXGI. DXMT is the usual choice on this Mac.")
        else:
            info["notes"].append("No Direct3D import seen. DXMT is still a safe default.")
    if info["dotnet"]:
        info["net"] = True
        info["notes"].append(".NET program. The launcher will turn off write-xor-execute and AVX.")
    if info["winmm"]:
        info["notes"].append("Imports winmm. Do not drop an ASI loader named winmm.dll in the program folder unless you know it works.")
    if info["arch"] == "32-bit":
        info["notes"].append("32-bit. WineCX can run many of these, but 64-bit programs are more reliable.")
    return info


def report(info: dict) -> str:
    lines = [
        f"file     {info['file']}",
        f"pe       {info['pe']}",
        f"arch     {info['arch']}",
        f"d3d11    {info['d3d11']}",
        f"d3d12    {info['d3d12']}",
        f"dotnet   {info['dotnet']}",
        f"backend  {info['backend']}",
        f"net      {info['net']}",
    ]
    for note in info["notes"]:
        lines.append(f"note     {note}")
    return "\n".join(lines)


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: peinfo.py /path/to/program.exe-or-folder", file=sys.stderr)
        return 2
    path = Path(sys.argv[1]).expanduser()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import find_app

    resolved = find_app.resolve(path)
    print(f"resolved {resolved}")
    print(report(inspect(resolved)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
