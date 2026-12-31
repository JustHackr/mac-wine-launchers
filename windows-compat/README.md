# Windows Compat

Run a Windows `.exe` on this Mac through the same Bridgeplay WineCX layer that already launches Persona 5 Royal and Metaphor.

This is not a native port. It is a reusable Wine launch kit. Steam and Bridgeplay stay installed. You do not press Play in Steam.

## First launch of a new program

1. Double-click `New App`.
2. Choose **Folder** if you extracted an installer, or **Exe** if you still have the `.exe`.
3. Give it a short name.
4. Keep the suggested backend unless you already know it is wrong:
   - **DXMT** for DirectX 10/11
   - **D3DMetal** for DirectX 12
5. Double-click the new icon on the Desktop. Leave that Terminal window open.

Each app gets its own prefix at:

`~/Library/Application Support/Windows Compat/prefixes/<name>`

Do not share prefixes. Mods, .NET runtimes, and DLL overrides leak across programs if you do.

## Edit an app

Open:

`Desktop/Windows Compat/apps/<name>/app.conf`

| Key | What it does |
|---|---|
| `EXE` | Full path to the `.exe`, or the folder you extracted |
| `ARGS` | Extra flags, for example `-dx11` |
| `BACKEND` | `dxmt`, `d3dmetal`, `dxvk`, or `wined3d` |
| `FRAMEGEN` | Keep `0` unless the game already proved MetalFX is safe |
| `RETINA` | Keep `0` on this laptop |
| `NET` | `1` for .NET programs. Turns off write-xor-execute and AVX |
| `WINEDLLOVERRIDES` | Only if a specific DLL must be native, for example `winmm=n,b` |

Logs are `apps/<name>/launch.log`.

## If it will not open

1. `Check App` on the `.exe`. If it is DX12-only, D3DMetal is the only backend that works here.
2. A DX12-not-supported dialog with DXMT is expected. Switch to `d3dmetal`. Some games still need `ARGS='-dx11'` even then.
3. Do not put `winmm.dll` or a `.asi` next to the `.exe` unless that exact hook is known to work. That freeze is a loader deadlock, not a missing file.
4. Overlay and framegen inject shims into helper processes. This kit starts with both off.
5. .NET mods abort under Wine unless `NET=1`.
6. 8 GB RAM plus a huge Unreal pack can still kill the process after it “opens.” That is memory, not the launcher.

## What this will not do

- It will not turn a Windows program into a Mac app.
- It will not bypass Steam ownership or DLC checks.
- It will not make every `.exe` run. 32-bit, kernel anticheat, and some DX12 paths still fail.

Steam stays the way to launch games that already have a Bridgeplay Play button. Use this kit for extra Windows programs, tools, and games that Steam does not start for you.
