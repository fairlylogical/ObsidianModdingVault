---
tags:
  - setup
  - mcp
  - claude-code
  - blender
  - windows
created: 2026-11-30
---

# Blender MCP setup (Claude Code)

Runbook so Claude Code can redo this install from scratch on Windows. Hand it this note and say "follow it". Sibling of [[Obsidian MCP setup - Windows]].

## What it is
- **Server:** `mcp-for-blender` from PyPI, run on demand by `uvx` (no permanent venv). The old package name `blender-mcp` is now just a rename stub — **install `mcp-for-blender`**.
- **Addon:** the same package ships the Blender side, a single-file addon (`blender_mcp.py`) that it copies into Blender's user addons folder. The addon opens a socket server inside Blender; the MCP server connects to it.
- **Client:** Claude Code, stdio transport, user scope.
- **Transport to Blender:** TCP on `127.0.0.1:9876` by default (`BLENDER_HOST` / `BLENDER_PORT`, or `--host` / `--port`, override it).
- **Two halves must match:** the addon's `ADDON_PROTOCOL_VERSION` and the server's `EXPECTED_ADDON_PROTOCOL_VERSION`. Installing both from the same package version keeps them in sync; `uvx mcp-for-blender update` re-syncs them later.

## Environment variables

| Variable | Required | Meaning | Example |
|---|---|---|---|
| `BLENDER_EXE` | **yes** | Path to `blender.exe` | `C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe` |
| `UVX_EXE` | no | Path to `uvx.exe`. Defaults to `%USERPROFILE%\.local\bin\uvx.exe`, where uv's installer puts it | `C:\Users\<you>\.local\bin\uvx.exe` |
| `BLENDERMCP_ADDONS_DIR` | no | Overrides the addon install folder. Only needed for a portable Blender, or to target a version other than `BLENDER_EXE`'s | `D:\BlenderPortable\5.2\scripts\addons` |

Not set by hand — ask Blender for these rather than guessing, because they are version-specific:
- User scripts dir: `bpy.utils.user_resource('SCRIPTS')` → `%APPDATA%\Blender Foundation\Blender\<ver>\scripts`
- Addon install path: `<user scripts dir>\addons\blender_mcp.py`
- Claude Code MCP config: `%USERPROFILE%\.claude.json` (user scope)

## Steps

### 0. Check the variables (Claude does this, before anything else)
```powershell
foreach ($v in 'BLENDER_EXE','UVX_EXE','BLENDERMCP_ADDONS_DIR') { "$v = " + [Environment]::GetEnvironmentVariable($v,'User') + " | session: " + [Environment]::GetEnvironmentVariable($v) }
```
- **`BLENDER_EXE` not set:** **stop and ask the user** (AskUserQuestion). As suggested options, offer any `blender.exe` found under the Steam libraries listed in `%ProgramFiles(x86)%\Steam\steamapps\libraryfolders.vdf` (each library's `steamapps\common\Blender\blender.exe`), plus `%ProgramFiles%\Blender Foundation\Blender *\blender.exe`. Don't pick one on your own.
- **Saving the value:** once the user confirms, save it with `[Environment]::SetEnvironmentVariable('BLENDER_EXE','<value>','User')` and set `$env:BLENDER_EXE` for the current session.
- **Check:** `Test-Path $env:BLENDER_EXE` must be true, and `& $env:BLENDER_EXE --version` must print a version. If either fails, ask again.

### 1. Install uv if it's missing (Claude does this)
```powershell
if (-not (Get-Command uvx -ErrorAction SilentlyContinue) -and -not (Test-Path "$env:USERPROFILE\.local\bin\uvx.exe")) {
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
}
if (-not $env:UVX_EXE) { $env:UVX_EXE = "$env:USERPROFILE\.local\bin\uvx.exe" }
```
uv's installer does not update the current shell's `PATH`, so use the absolute path for the rest of this runbook.

Upstream also offers a one-shot `irm https://www.mcp-for-blender.com/install.ps1 | iex`, which installs uv and then runs `uvx mcp-for-blender setup`. **Don't use it on a legacy console codepage** — see Gotchas.

### 2. Find the addons folder for this Blender (Claude does this)
Ask Blender, don't build the path from a version string:
```powershell
& $env:BLENDER_EXE -b --factory-startup --python-expr "import bpy; print('SCRIPTS=' + bpy.utils.user_resource('SCRIPTS'))" | Select-String '^SCRIPTS='
```
The addons dir is that path plus `\addons`. Use `$env:BLENDERMCP_ADDONS_DIR` instead if it is set. The folder usually does not exist yet for a freshly updated Blender — the next step creates it.

### 3. Install the addon (Claude does this)
```powershell
& $env:UVX_EXE --refresh-package mcp-for-blender mcp-for-blender@latest install-addon --addons-dir "<addons dir from step 2>"
```
`--refresh-package` makes uv re-check PyPI, so a release from minutes ago isn't missed from cache. The command prints where it wrote `blender_mcp.py`.

### 4. Verify Blender actually discovers it (Claude does this)
Do not skip this — step 3 only copies a file; it does not prove Blender will load it. Write this to a temp `.py` and run it:
```python
import addon_utils
for p in addon_utils.paths():
    print("ADDON_PATH", p)
print("FOUND", "blender_mcp" in [m.__name__ for m in addon_utils.modules()])
print("ENABLE", addon_utils.enable("blender_mcp", default_set=False, persistent=False))
```
```powershell
& $env:BLENDER_EXE -b --python "$env:TEMP\check_blender_mcp.py"
```
Expect the addons dir among `ADDON_PATH`, `FOUND True`, and `ENABLE <module ...>` with no traceback. Note the deliberate absence of `--factory-startup` here, and that `default_set=False` keeps this probe from touching saved preferences.

Also confirm the two halves agree:
```powershell
Select-String 'ADDON_PROTOCOL_VERSION = ' "<addons dir>\blender_mcp.py"
```
and compare with `EXPECTED_ADDON_PROTOCOL_VERSION` in the server's `blender_mcp\addon_manager.py` under `%LOCALAPPDATA%\uv\cache\archive-v0\`.

### 5. Register with Claude Code (Claude does this)
```sh
claude mcp add --scope user blender -- "$UVX_EXE" mcp-for-blender
claude mcp list   # expect: blender ... - ✔ Connected
```
If a `blender` entry already exists, run `claude mcp remove blender --scope user` first. `✔ Connected` here only means the MCP server process starts — it does not mean Blender is reachable.

Pass `--host` / `--port` after `mcp-for-blender` if the addon is not on the default port.

### 6. Enable the addon in Blender (you do this)
1. If this is the **first launch of a new Blender version**, launch it normally first and let it carry your settings over from the previous version. See Gotchas.
2. **Edit → Preferences → Add-ons**, search `MCP`, switch on **Interface: MCP for Blender**, then **Save Preferences**.
3. **View3D → Sidebar (`N`) → MCP for Blender → Start MCP Server.**

Check: `Test-NetConnection 127.0.0.1 -Port 9876` succeeds while Blender is running.

### 7. Restart Claude Code
The `mcp__blender__*` tools appear only in a new session. Test with `get_addon_status`, then `get_scene_info`.

## Gotchas
- **`setup` crashes on a legacy codepage.** `uvx mcp-for-blender setup` prints `✓` for each client it configured; on a cp1252 console that raises `UnicodeEncodeError` **after** it has already written some client config files, so it half-finishes and reports nothing. Either set `$env:PYTHONIOENCODING = 'utf-8'` first, or skip `setup` and use `install-addon` + `claude mcp add` as above. Its interactive "configure which client?" prompt also ignores piped stdin, and its default is *every* client it finds (Claude Desktop, VS Code, …), so a non-interactive run silently writes to all of them.
- **An empty `addon_utils.paths()` is not proof of anything.** It lists only directories that already exist, so before step 3 it shows just the bundled `addons_core`. That looks exactly like "this Blender dropped legacy addon support" but isn't. Blender 5.2 still loads single-file addons from the user `scripts\addons`.
- **Never write a `userpref.blend` for a Blender version the user hasn't launched yet.** Blender migrates settings from the previous version on first interactive start, and that migration is skipped once the new version's `config\userpref.blend` exists. Saving prefs headlessly (`bpy.ops.wm.save_userpref()`) to enable the addon would therefore silently drop every addon and preference the user had. Leave the enable checkbox to step 6. Background (`-b`) runs do not perform the migration, so prefs read under `-b` on a fresh version look like factory defaults even when the old version's are intact.
- **Steam updates move the target.** A Steam Blender update to a new minor version (5.2 → 5.3) means a new `%APPDATA%\...\Blender\<ver>\scripts\addons`, and the addon is not there. Re-run steps 2–4.
- **`requests` is already bundled** in Blender's Python, which the addon needs; no `pip install` into Blender is required.
- **Updating later:** `uvx mcp-for-blender update` refreshes server and installed addon together. The addon's panel also has a "Check for update" button.

## Troubleshooting
- **Tools present but every call fails:** Blender isn't running, or **Start MCP Server** wasn't clicked. The addon's socket server does not start by itself.
- **Protocol version mismatch warning:** server and addon came from different package versions. Run `uvx mcp-for-blender update`, then disable/re-enable the addon (or restart Blender).
- **Addon missing from the Preferences list:** wrong version folder (see the Steam gotcha), or Blender was already running when the file was copied — restart it.
- **Port already in use:** another Blender instance holds 9876. Change the port in the addon panel and re-register the client with a matching `--port`.
- **`uvx` not found:** uv installed but not on `PATH` in this shell. Use `%USERPROFILE%\.local\bin\uvx.exe`, which is what the client registration records anyway.

## Install log
- 2026-11-30: uv 0.13.10 → `%USERPROFILE%\.local\bin`. `mcp-for-blender` 2.4.0, addon protocol 17, installed into Blender 5.2.5 LTS (Steam) at `%APPDATA%\Blender Foundation\Blender\5.2\scripts\addons\blender_mcp.py`. Registered with Claude Code only, at user scope. `setup` hit the `UnicodeEncodeError` above after writing `claude_desktop_config.json`; that file was reverted and the granular commands used instead.
