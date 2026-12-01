---
tags:
  - setup
  - claude-code
  - windows
created: 2026-12-01
---

# rtk setup (Claude Code)

Runbook for Claude Code to redo this install from scratch on Windows. Give it this note and say "follow it". Related notes: [[Blender MCP setup - Windows]], [[Obsidian MCP setup - Windows]].

## What it is
- **rtk (Rust Token Killer)**, from `github.com/rtk-ai/rtk`, is a single Rust binary. It runs as a CLI proxy that condenses command output (git, grep, tests, logs, …) before that output reaches the LLM context.
- **Claude Code integration:** a `PreToolUse` hook on the **Bash** tool runs `rtk hook claude`, which rewrites commands so they go through rtk. A global instruction file, `RTK.md`, tells Claude to treat the condensed output as the complete result.
- **No package manager:** this machine has no cargo, scoop or choco, so the install uses the prebuilt Windows release zip.

## Files and paths

| What | Where |
|---|---|
| Binary | `%LOCALAPPDATA%\Programs\rtk\rtk.exe` (plus `LICENSE`, `LICENSE-ENGINE`) |
| PATH | User `Path` has `%LOCALAPPDATA%\Programs\rtk` appended |
| Hook | `%USERPROFILE%\.claude\settings.json` → `hooks.PreToolUse[matcher=Bash]` → `rtk hook claude` |
| Instructions | `%USERPROFILE%\.claude\RTK.md`, pulled in by an `@RTK.md` line in `%USERPROFILE%\.claude\CLAUDE.md` |

## Steps

### 1. Check whether it's already installed (Claude does this)
```powershell
Get-Command rtk -ErrorAction SilentlyContinue; Test-Path "$env:LOCALAPPDATA\Programs\rtk\rtk.exe"
```

### 2. Download and verify the release (Claude does this)
Look up the latest tag and asset names:
```sh
curl -s https://api.github.com/repos/rtk-ai/rtk/releases/latest | grep -E '"tag_name"|"browser_download_url"'
```
Use **`rtk-x86_64-pc-windows-msvc.zip`**. Don't use the `rtk-oss-*` or `rtk-proxy-*` variants. Download it into its own empty folder in the scratchpad, together with `checksums.txt`:
```sh
TAG=v1.3.0   # from the API output
curl -sSLO https://github.com/rtk-ai/rtk/releases/download/$TAG/rtk-x86_64-pc-windows-msvc.zip
curl -sSLO https://github.com/rtk-ai/rtk/releases/download/$TAG/checksums.txt
grep 'rtk-x86_64-pc-windows-msvc.zip' checksums.txt; sha256sum rtk-x86_64-pc-windows-msvc.zip   # the hashes must match
unzip -o -q rtk-x86_64-pc-windows-msvc.zip -d out
```

### 3. Install and put it on PATH (Claude does this)
```powershell
$dst = "$env:LOCALAPPDATA\Programs\rtk"; New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item "<download dir>\out\*" $dst -Force
$up = [Environment]::GetEnvironmentVariable('Path','User')
if (($up -split ';') -notcontains $dst) { [Environment]::SetEnvironmentVariable('Path', ($up.TrimEnd(';') + ';' + $dst), 'User') }
& "$dst\rtk.exe" --version
```
Terminals that are already open, including the running Claude Code session, don't pick up the new PATH.

### 4. Hook it into Claude Code (you do this)
In a **new** terminal:
```sh
rtk init -g
```
This adds the Bash `PreToolUse` hook to `~/.claude/settings.json`, writes `~/.claude/RTK.md`, and adds `@RTK.md` to `~/.claude/CLAUDE.md`. You run this step, not Claude, because it changes global Claude settings.

### 5. Restart Claude Code and verify
- `claude` must be started from a terminal that has the new PATH, otherwise the hook can't find `rtk`.
- Run any Bash command in a session, for example `git status`. Then run `rtk gain`, which should show savings being recorded.

## Gotchas
- **The hook only covers the Bash tool.** Commands sent through Claude Code's **PowerShell** tool and the built-in Read/Grep/Glob tools are not condensed.
- **Unusable output:** if a result is empty or garbled, re-run the command as `rtk bypass <cmd>` to get the raw output.
- **Updating:** repeat steps 2–3 with the new tag. The hook and `RTK.md` don't need to change.
- **Uninstalling:** delete the hook entry from `settings.json`, the `@RTK.md` line and `RTK.md`, the `rtk` folder, and its user PATH entry.

## Install log
- 2026-12-01: rtk 1.3.0 (`rtk-x86_64-pc-windows-msvc.zip`, sha256 `350863b6…c0b971`, matched `checksums.txt`) installed to `%LOCALAPPDATA%\Programs\rtk` and added to the user PATH. `rtk init -g` was run by hand afterwards.
