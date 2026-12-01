---
tags:
  - setup
  - mcp
  - claude-code
  - windows
created: 2026-11-30
---

# Obsidian MCP setup (Claude Code)

Runbook so Claude Code can redo this install from scratch on Windows. Hand it this note and say "follow it".

## What it is
- **Server:** the community plugin **Local REST API with MCP** (`obsidian-local-rest-api`, by coddingtonbear). Version 5.x has a built-in MCP server at `/mcp/`, so no separate server (no Node, no `mcp-obsidian`) is needed.
- **Client:** Claude Code, connected over HTTP at user scope.
- **Endpoints:** HTTPS `https://127.0.0.1:27124/` (self-signed CA), HTTP `http://127.0.0.1:27123/` (off by default, local only). We use HTTP so Claude Code doesn't need to trust the plugin's CA.
- **Auth:** `Authorization: Bearer <apiKey>`. The plugin generates the key on first load and stores it in `data.json` (see below). **Never put the key in a note.**

## Environment variables

| Variable | Required | Meaning | Example |
|---|---|---|---|
| `OBSIDIAN_VAULT` | **yes** | Absolute path of the vault to connect | `C:\Users\<you>\repos\MyVault` |
| `OBSIDIAN_EXE` | no | Path to `Obsidian.exe`, only needed to start Obsidian if it isn't running | `C:\Users\<you>\apps\ObsidianMD\Obsidian.exe` |

Derived paths (not set by hand):
- Vault registry: `%APPDATA%\obsidian\obsidian.json`
- Plugin dir: `%OBSIDIAN_VAULT%\.obsidian\plugins\obsidian-local-rest-api\`
- Plugin settings and API key: `<plugin dir>\data.json` (fields `apiKey`, `enableInsecureServer`, `insecurePort`)
- Claude Code MCP config: `%USERPROFILE%\.claude.json` (user scope)

## Steps

### 0. Check the variables (Claude does this, before anything else)
```powershell
foreach ($v in 'OBSIDIAN_VAULT','OBSIDIAN_EXE') { "$v = " + [Environment]::GetEnvironmentVariable($v,'User') + " | session: " + [Environment]::GetEnvironmentVariable($v) }
```
- **`OBSIDIAN_VAULT` not set:** **stop and ask the user** for the value (AskUserQuestion). As suggested options, offer the vault paths listed in `%APPDATA%\obsidian\obsidian.json`, with the `"open": true` one first. Don't pick one on your own.
- **`OBSIDIAN_EXE` not set:** only ask if Obsidian isn't running. If it is running, the path is available from `(Get-Process Obsidian).Path`.
- **Saving the values:** once the user confirms, save each one for later sessions with `[Environment]::SetEnvironmentVariable('<NAME>','<value>','User')`, and set `$env:<NAME>` for the current session.
- **Checks:** `Test-Path "$env:OBSIDIAN_VAULT\.obsidian"` must be true. If `OBSIDIAN_EXE` is set, `Test-Path $env:OBSIDIAN_EXE` must be true. If either fails, ask the user again.

### 1. Download the plugin (Claude does this)
```powershell
$d = "$env:OBSIDIAN_VAULT\.obsidian\plugins\obsidian-local-rest-api"
New-Item -ItemType Directory -Force $d | Out-Null
$rel = Invoke-RestMethod https://api.github.com/repos/coddingtonbear/obsidian-local-rest-api/releases/latest
foreach ($a in $rel.assets) { if ($a.name -in 'main.js','manifest.json','styles.css') { Invoke-WebRequest $a.browser_download_url -OutFile "$d\$($a.name)" } }
```

### 2. Mark the plugin enabled (Claude does this)
Write `$env:OBSIDIAN_VAULT\.obsidian\community-plugins.json` with `["obsidian-local-rest-api"]`. If the file already exists, add the id to the existing array.

### 3. Turn it on in Obsidian (you do this)
If Obsidian isn't running, start it with `& $env:OBSIDIAN_EXE`.
1. **Settings → Community plugins → Turn on community plugins** (turns off restricted mode).
2. Switch on **Local REST API with MCP**. If it isn't listed, click reload or restart Obsidian.
3. Optional: **Settings → Local REST API → Enable HTTP server**. Last time this toggle didn't save, which step 4 fixes.

Check: `curl -sk https://127.0.0.1:27124/` returns `"status": "OK"`.

### 4. Turn on the HTTP server if it's still off (Claude does this)
If `data.json` has `enableInsecureServer: false`, or nothing listens on 27123:
1. Back up `data.json`, set `"enableInsecureServer": true`, and save.
2. Reload Obsidian through the API so the plugin reads the file again:
   `curl -sk -X POST -H "Authorization: Bearer $KEY" https://127.0.0.1:27124/commands/app:reload/` (returns 204).
3. Wait until `curl -s http://127.0.0.1:27123/` returns `"status": "OK"`.

### 5. Register with Claude Code (Claude does this)
Read the key from `$env:OBSIDIAN_VAULT\.obsidian\plugins\obsidian-local-rest-api\data.json` without printing it, then:
```sh
claude mcp add --scope user --transport http obsidian http://127.0.0.1:27123/mcp/ --header "Authorization: Bearer $KEY"
claude mcp list   # expect: obsidian ... (HTTP) - ✔ Connected
```
If an `obsidian` entry already exists, run `claude mcp remove obsidian --scope user` first.

### 6. Restart Claude Code
The `mcp__obsidian__*` tools appear only in a new session. Test with `vault_list`.

## Troubleshooting
- **Not connected:** Obsidian must be running with the `%OBSIDIAN_VAULT%` vault open.
- **Port in use:** Ports are per vault. A second open vault with the plugin can't bind the same ports, so change one vault's ports in the plugin settings.
- **401 Unauthorized:** The API key was regenerated. Re-read `data.json` and repeat step 5.
- **Prefer HTTPS:** Use `https://127.0.0.1:27124/mcp/` and trust the CA from `https://127.0.0.1:27124/obsidian-local-rest-api.crt` (for example via `NODE_EXTRA_CA_CERTS`).

## Install log
- 2026-11-30: Installed plugin v5.6.0 and connected Claude Code over HTTP at user scope. The HTTP toggle hadn't saved, so step 4 was needed.
