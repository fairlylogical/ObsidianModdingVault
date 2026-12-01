---
tags:
  - setup
  - herdr
  - agents
  - windows
created: 2026-12-01
source: https://herdr.dev/download/
---

# herdr setup (Windows)

Runbook so Claude Code can redo this install from scratch on Windows. Hand it this note and say "follow it".

## What it is
- **Herdr:** a free, open-source (Apache 2.0) desktop app for running and managing AI agents such as Claude Code and Codex.
- **herdr-core:** the runtime underneath. The installer sets it up if it isn't already installed. Standalone info: https://herdr.dev/core/
- **Platforms:** Windows **x86_64 only**. macOS (Apple silicon) and Linux (x86_64/arm64) use `install.sh` (see appendix).
- **Updates:** the app updates itself after install. There's no manual update step.

## Prerequisites
The download page lists none. In practice:
- Windows 10/11 on x86_64 (`$env:PROCESSOR_ARCHITECTURE` = `AMD64`)
- PowerShell 5.1+ and internet access to `releases.herdr.dev`
- Optional: Claude Code and/or Codex installed, so there are agents to start

## Steps

### 0. Check the architecture (Claude does this)
```powershell
$env:PROCESSOR_ARCHITECTURE   # must be AMD64; ARM64 is not supported
```
If it isn't `AMD64`, **stop** and tell the user Windows ARM isn't supported.

### 1. Review the installer (Claude does this)
The official command pipes a remote script straight into `iex`. Download it and read it first:
```powershell
$dir = Join-Path $env:TEMP "herdr-install"
New-Item -ItemType Directory -Force $dir | Out-Null
Invoke-WebRequest https://releases.herdr.dev/app/install.ps1 -OutFile "$dir\install.ps1"
Get-Content "$dir\install.ps1"
```
Check what it downloads, where it installs, and whether it changes PATH or the registry. Show the user a short summary before step 2.

### 2. Install (Claude does this, after the user approves)
Official one-liner from https://herdr.dev/download/:
```powershell
powershell -c "irm https://releases.herdr.dev/app/install.ps1 | iex"
```
Or run the copy you reviewed:
```powershell
powershell -ExecutionPolicy Bypass -File "$env:TEMP\herdr-install\install.ps1"
```
The installer adds a **Start menu** entry and sets up herdr-core if it's missing.

### 3. Verify
The download page doesn't list verification steps. These checks are ours:
- **Start menu:** search for "Herdr". The entry should be there.
  ```powershell
  Get-ChildItem "$env:APPDATA\Microsoft\Windows\Start Menu\Programs","$env:ProgramData\Microsoft\Windows\Start Menu\Programs" -Recurse -Filter "*herdr*"
  ```
- **App launches:** open Herdr from the Start menu.

### 4. First run (you do this)
1. Open Herdr and start an agent from the **`+`** in the tab bar: Claude Code, Codex, or any program.
2. Point the agent at its guide, `~/.config/herdr-app/AGENTS.md` (on Windows probably `%USERPROFILE%\.config\herdr-app\AGENTS.md`; confirm after install). The guide lists everything the agent can change.
3. Ask the agent for changes, or pick a setup from the gallery: https://herdr.dev/gallery/

### 5. Optional: mobile
The iPhone/iPad and Android apps connect to herdr-core on your machines over **SSH**.
- App Store: https://apps.apple.com/app/id6828898364
- Google Play: https://play.google.com/store/apps/details?id=dev.herdr.app
- Info: https://herdr.dev/mobile/

## Uninstall
The download page doesn't cover this. Try **Settings → Apps** first. Otherwise, check the install paths you found in step 1 and the guide at https://herdr.dev/guide/.

## Troubleshooting
- **Script blocked by execution policy:** use `-ExecutionPolicy Bypass` for that one run (see step 2). Don't change the machine policy.
- **ARM64 machine:** not supported on Windows.
- **Anything else:** see the guide (https://herdr.dev/guide/), GitHub (https://github.com/herdrdev), or Discord (https://discord.gg/PsgRfzmUDg).

## Appendix: macOS / Linux
- macOS: download the DMG from https://releases.herdr.dev/app/Herdr.dmg and drag Herdr to Applications. Or use the script below.
- macOS/Linux script (on Linux it adds Herdr to the app launcher):
  ```sh
  curl -fsSL https://releases.herdr.dev/app/install.sh | sh
  ```

## Related
- Herdr TUI: https://herdr.dev/tui/
- [[Obsidian MCP setup - Windows]] · [[Blender MCP setup - Windows]]

## Install log
- 2026-12-01: Runbook written from https://herdr.dev/download/. Herdr not installed yet.
