---
tags:
  - wotr
  - audio
  - wwise
  - voice-mod
  - guide
created: 2026-11-29
reference_mod: RevenantVoice
---
# Custom Voice Mod - Creation Guide

Builds a **new player voice** for Pathfinder: WotR, the way the Rook mod does: a UMM mod with its own soundbank, picked in character creation. Nothing vanilla is overwritten. You can start from an **old/outdated voice bank** (like Revenant, made for an older Wwise) or from **your own WAV recordings**.

The worked example is `RevenantVoice` (port of "Revenant Voice Bank", Nexus 300).

> [!info] Written for Claude to follow
> Each step is a command you can run as is once the env vars below are set. Bash commands are for the Git Bash tool, PowerShell ones for the PowerShell tool.

---

## 0. Why old voice mods break

| | Old bank (pre‑2.x game) | Current game |
|---|---|---|
| Bank version in the `BKHD` header | 134 (Wwise 2019.1) | **135 (Wwise 2019.2)** |
| English(US) language ID | `0x17705D3E` | **`0x28CCF006`** |

Wwise refuses to load a bank whose version doesn't match the engine, so old banks play nothing. Hex-patching won't fix it because the layout and the IDs both changed. You have to **rebuild with Wwise 2019.2.x**.

---

## 1. Environment variables

| Var | Meaning | Current value |
|---|---|---|
| `WOTR_GAME_DIR` | Game install (contains `Wrath.exe`) | `D:\Games\Steam\steamapps\common\Pathfinder Second Adventure` |
| `WOTR_DATA_DIR` | Game's LocalLow folder (`Player.log`, used by the build to find the game) | `C:\Users\fairl\AppData\LocalLow\Owlcat Games\Pathfinder Wrath Of The Righteous` |
| `UMM_DIR` | Unity Mod Manager installer | `D:\Pathfingder_Mods\UnityModManager 21 0.33.4 2026-11-19T12-36Z h9pgOcD5I\UnityModManagerInstaller` |
| `WWISE_DIR` | Wwise **2019.2.x** install root (Authoring only) | `D:\Apps\Wwise2019.2.15.7667` |
| `WWISE_CONSOLE` | Command-line bank generator | `%WWISE_DIR%\Authoring\x64\Release\bin\WwiseConsole.exe` |
| `VGMSTREAM_DIR` | vgmstream CLI (wem → wav) | `D:\Apps\vgmstream` |
| `OWLCAT_TEMPLATES_REPO` | Local clone of xADDBx/OwlcatNuGetTemplates (reference only; the build uses the NuGet package) | `C:\Users\fairl\source\repos\OwlcatNuGetTemplates` |
| `PYTHON` | Python launcher | `py` (also `D:\Apps\Python\python.exe`) |
| `MOD_WORKSPACE` | Where mod projects are created | `D:\Pathfingder_Mods\voices` |
| `TOOLS_DIR` | The two helper scripts (`extract_bank.py`, `fill_wwise.py`) | `D:\Pathfingder_Mods\voices\RevenantVoice\tools` |
| `MOD_ID` | New mod ID, also the bank/event prefix. No spaces | e.g. `RevenantVoice` |
| `MOD_NAME` | Display name in character creation | e.g. `Revenant` |

**PowerShell**
```powershell
$env:WOTR_GAME_DIR = 'D:\Games\Steam\steamapps\common\Pathfinder Second Adventure'
$env:WOTR_DATA_DIR = "$env:USERPROFILE\AppData\LocalLow\Owlcat Games\Pathfinder Wrath Of The Righteous"
$env:UMM_DIR       = 'D:\Pathfingder_Mods\UnityModManager 21 0.33.4 2026-11-19T12-36Z h9pgOcD5I\UnityModManagerInstaller'
$env:WWISE_DIR     = 'D:\Apps\Wwise2019.2.15.7667'
$env:WWISE_CONSOLE = "$env:WWISE_DIR\Authoring\x64\Release\bin\WwiseConsole.exe"
$env:VGMSTREAM_DIR = 'D:\Apps\vgmstream'
$env:OWLCAT_TEMPLATES_REPO = 'C:\Users\fairl\source\repos\OwlcatNuGetTemplates'
$env:PYTHON        = 'py'
$env:MOD_WORKSPACE = 'D:\Pathfingder_Mods\voices'
$env:TOOLS_DIR     = 'D:\Pathfingder_Mods\voices\RevenantVoice\tools'
$env:MOD_ID        = 'MyVoice'
$env:MOD_NAME      = 'My Voice'
```

**Git Bash**
```bash
export WOTR_GAME_DIR="/d/Games/Steam/steamapps/common/Pathfinder Second Adventure"
export WOTR_DATA_DIR="$USERPROFILE/AppData/LocalLow/Owlcat Games/Pathfinder Wrath Of The Righteous"
export UMM_DIR="/d/Pathfingder_Mods/UnityModManager 21 0.33.4 2026-11-19T12-36Z h9pgOcD5I/UnityModManagerInstaller"
export WWISE_DIR="/d/Apps/Wwise2019.2.15.7667"
export WWISE_CONSOLE="$WWISE_DIR/Authoring/x64/Release/bin/WwiseConsole.exe"
export VGMSTREAM_DIR="/d/Apps/vgmstream"
export OWLCAT_TEMPLATES_REPO="/c/Users/fairl/source/repos/OwlcatNuGetTemplates"
export PYTHON="py"
export MOD_WORKSPACE="/d/Pathfingder_Mods/voices"
export TOOLS_DIR="/d/Pathfingder_Mods/voices/RevenantVoice/tools"
export MOD_ID="MyVoice"
export MOD_NAME="My Voice"
```

> [!warning] Keep `TOOLS_DIR` durable
> The scripts live in the RevenantVoice project. If that folder moves, copy `tools/` somewhere permanent and update `TOOLS_DIR`. Don't leave them in a temp or scratch folder.

---

## 2. One-time setup (check each item)

1. **Game launched once with UMM applied.** Check: `"$WOTR_GAME_DIR/winhttp.dll"` and `"$WOTR_GAME_DIR/Wrath_Data/Managed/UnityModManager/"` exist, and `"$WOTR_DATA_DIR/Player.log"` exists. If not, run `UnityModManager.exe` from `$UMM_DIR`. It's a GUI, so the user has to do it.
2. **Wwise 2019.2.x, Authoring only.** In the Audiokinetic Launcher, show all versions and pick any 2019.2 build. Packages: **Authoring**. Deployment platform: **Microsoft → Windows**. **No SDK** needed. Don't use 2021+, because it writes newer bank versions.
3. **.NET SDK 9+**: `dotnet --list-sdks`.
4. **Owlcat templates**: `dotnet new install Owlcat.Templates`. Check with `dotnet new list | grep wrathsoundvoicemod`.
5. **vgmstream**, only needed when starting from an existing bank:
   ```bash
   mkdir -p "$VGMSTREAM_DIR" && cd "$VGMSTREAM_DIR" && \
   curl -sSL -o vgmstream-win64.zip https://github.com/vgmstream/vgmstream/releases/latest/download/vgmstream-win64.zip && \
   unzip -o -q vgmstream-win64.zip
   ```

> [!note] Wwise trial limit
> An unregistered Wwise project allows **200 media files**. A full voice set is about 150–160 clips.

---

## 3. Get the audio into the expected layout

`fill_wwise.py` reads this layout. Event names are the **suffixes** of the template's events:

```
<AUDIO_DIR>\
  Select_01\StealthOff\*.wav      <- normal take(s)
  Select_01\StealthOn\*.wav       <- whispered/stealth take(s), optional
  Death\StealthOff\*.wav
  Test\StealthOff\*.wav           <- character-creation preview lines
  ...
```
- Folders starting with `Unknown` or `_` are skipped.
- Containers with no stealth variant (Death, Pain, CombatStart_xx, …) use every clip in the folder.
- Valid suffixes: `AttackOrder_01..04 AttackShort CantCast CantEquip_01..02 CharCrit_01..03 CheckFail_01..02 CheckSuccess_01..02 CombatStart_01..03 CoupDeGrace Death Discovery_01..02 Fatigue LowHealth_01..02 Move_01..07 Pain SelectJoke Select_01..06 StealthMode Test Unconscious`. Cast/Precast/Omnicast exist in the template but have no sound slot.

### 3a. From an old vanilla-replacement bank (e.g. `PC_Male_Grumpy_GVR_ENG.bnk`)
The prefix is the vanilla voice the old mod replaced: the bank name without `_GVR_ENG`, plus `_`.
```bash
export AUDIO_DIR="$MOD_WORKSPACE/${MOD_ID}_extracted"
$PYTHON -I "$TOOLS_DIR/extract_bank.py" "<path/to/old.bnk>" "$AUDIO_DIR" "PC_Male_Grumpy_"
# convert .wem -> .wav and delete the .wem
cd "$AUDIO_DIR" && find . -name "*.wem" | while IFS= read -r f; do \
  "$VGMSTREAM_DIR/vgmstream-cli.exe" -o "${f%.wem}.wav" "$f" >/dev/null && rm "$f"; done
```
- The script prints a clip count per event. Expect `mapped == media` and `unmapped 0`.
- It follows Event → Play action → (Switch `StealthAsks` → StealthOn/StealthOff) → Random container → Sound.
- Event IDs it can't name come out as `Unknown_<id>`. Listen to those and move them into a real event folder by hand if they're wanted.
- It also works on a bank made from this template (prefix `<MOD_ID>_`), which is a good way to check a generated bank.

### 3b. From your own recordings
Make the folders above by hand: WAV, mono, 48 kHz preferred. 1–3 takes per event is typical. Set `AUDIO_DIR` to that folder.

---

## 4. Create the project

```bash
cd "$MOD_WORKSPACE" && dotnet new wrathsoundvoicemod -n "$MOD_ID" -D "$MOD_NAME"
```
This gives `$MOD_WORKSPACE/$MOD_ID/` with `WwiseTemplate/WrathTemplate.wproj` (Wwise 2019.2.15 project) and `$MOD_ID/Main.cs`. The C# side registers a `BlueprintUnitAsksList` with events named `<MOD_ID>_<Suffix>` and loads `<MOD_ID>_GVR_ENG` plus `<MOD_ID>_Test` for the preview.

Optionally fill in `Author` in `$MOD_ID/$MOD_ID/Info.json`.

---

## 5. Fill the Wwise project

```bash
$PYTHON -I "$TOOLS_DIR/fill_wwise.py" "$AUDIO_DIR" "$MOD_WORKSPACE/$MOD_ID/WwiseTemplate" "$MOD_ID"
```
What it does:
1. Copies the WAVs to `WwiseTemplate/Originals/Voices/English(US)/` as `<MOD_ID>_<file>.wav`.
2. Adds `<Sound IsVoice=True>` objects into each event's container in `Actor-Mixer Hierarchy/Default Work Unit.wwu`. Switch containers get `Random_StealthOff` / `Random_StealthOn`. Fatigue also gets its normal takes in `Fatigue_World_Map_Random`.
3. Adds **bank inclusions** in `SoundBanks/Default Work Unit.wwu`: the whole `<MOD_ID>` event folder (Asks + CombatShout + Chants) goes into `<MOD_ID>_GVR_ENG`, and the `<MOD_ID>_Test` event goes into `<MOD_ID>_Test`.
4. Switches `Default Conversion Settings` from **PCM to Vorbis**. PCM gives about 22 MB instead of about 2.5 MB.
5. Keeps a `.wwu.bak` the first time it changes each file.

> [!tip] Re-running
> The script refuses to fill containers that already have children. To redo it from scratch:
> ```bash
> cd "$MOD_WORKSPACE/$MOD_ID/WwiseTemplate"
> for f in "Actor-Mixer Hierarchy/Default Work Unit.wwu" "SoundBanks/Default Work Unit.wwu" "Conversion Settings/Default Work Unit.wwu"; do [ -f "$f.bak" ] && mv "$f.bak" "$f"; done
> rm -rf Originals GeneratedSoundBanks .cache
> ```

---

## 6. Generate the soundbanks

```bash
cd "$MOD_WORKSPACE/$MOD_ID"
"$WWISE_CONSOLE" generate-soundbank "$(cygpath -w "$PWD/WwiseTemplate/WrathTemplate.wproj")" --platform Windows --verbose > gen.log 2>&1
grep -E "Error|Warning|Status|completed|media item" gen.log
```
Expected result:
- `Status: Successful` for `<MOD_ID>_GVR_ENG`, `<MOD_ID>_Test` and `Init`.
- About 8 warnings `InvalidEventAction … Cast/CastDirect/…/Precast: Target object is not specified`. These are harmless: those template events have no sound.
- Output goes to `WwiseTemplate/GeneratedSoundBanks/Windows/English(US)/*.bnk`.

**Verify the bank**: version must be **135**, and the bytes after the bank ID must start with `06f0cc28`:
```bash
$PYTHON -I "$TOOLS_DIR/extract_bank.py" "WwiseTemplate/GeneratedSoundBanks/Windows/English(US)/${MOD_ID}_GVR_ENG.bnk" "$TEMP/bankcheck" "${MOD_ID}_"
```
Every event should show its clips. Any event missing from the list wasn't included in the bank (see Troubleshooting).

---

## 7. Build and deploy

```bash
cd "$MOD_WORKSPACE/$MOD_ID" && dotnet build "$MOD_ID.slnx" -c Release
```
- The first build writes `GamePath.props` from `Player.log` ("Mono path[0]"). Check that it points at `$WOTR_GAME_DIR`.
- The build copies `Info.json`, the DLL, both `.bnk` files and `SoundbanksInfo.xml` (not `Init.bnk`) to `$WOTR_GAME_DIR/Mods/$MOD_ID/`.
- It also makes a shareable zip: `$MOD_ID/bin/$MOD_ID-<Version>.zip`.

**Check that the code and the bank agree** (should print `missing in bank: []`):
```bash
$PYTHON -I -c "
import re,os
m=os.environ['MOD_ID']
s=open(f'{m}/Main.cs',encoding='utf-8-sig').read()
used=set(re.findall(r'AkEvent = \"('+m+r'_\w+)\"',s))
x=open('WwiseTemplate/GeneratedSoundBanks/Windows/SoundbanksInfo.xml',encoding='utf-8').read()
print(len(used),'events; missing in bank:',sorted(used-set(re.findall(r'Name=\"('+m+r'_\w+)\"',x))))"
```

**In game**: enable the mod in UMM, then go to character creation or the mirror, pick `$MOD_NAME` and press the preview button.

---

## 8. Troubleshooting

| Symptom | Cause / fix |
|---|---|
| `WwiseConsole: Project contains errors and cannot be loaded` | A hand-edited `.wwu` is malformed. Bank inclusion `ObjectRef`s **need `Origin="Manual"`**. To find the broken file, copy the project, restore one `.bak` at a time and run `generate-soundbank` again. `--verbose` shows the last work unit that loaded. |
| Pain / Death / AttackShort / CoupDeGrace silent | They live in the `CombatShout` event folder, not `Asks`. Include the parent `<MOD_ID>` folder in the bank. |
| `MissingOriginalFile` | WAV not in `Originals/Voices/English(US)/`, or the filename in the `.wwu` doesn't match. |
| Bank is huge (~20 MB+) | Conversion is still PCM. Check `Conversion Settings/Default Work Unit.wwu` uses `PluginName="Vorbis" PluginID="4"`. |
| Bank version ≠ 135 | Wrong Wwise version. Must be 2019.2.x. |
| Voice not in the list in game | Mod not enabled in UMM, or its UMM log shows a load error. Check `$WOTR_GAME_DIR/Mods/$MOD_ID/` contains the DLL and the banks. |
| Trial-mode warning about 200 media | Fine below 200. Above that, register the project with Audiokinetic (free for non-commercial use) or cut clips. |

---

## Reference

- Template source: `$OWLCAT_TEMPLATES_REPO/content/Wrath.SoundVoiceModTemplate` (Wwise project `WwiseVersion="v2019.2.15"`, build 7667). Don't use `Kingmaker.SoundVoiceModTemplate`, which targets Wwise 2016.2.
- Wiki: https://github.com/WittleWolfie/OwlcatModdingWiki/wiki/Creating-Custom-SoundBanks
- Worked example: `D:\Pathfingder_Mods\voices\RevenantVoice`. The bark mapping it extracted is in `D:\Pathfingder_Mods\voices\Revenant_extracted\mapping.json`.
- HIRC object types used by the extractor (v134/135): 2 Sound, 3 Action (Play = `0x0403`), 4 Event, 5 Random/Sequence container, 6 Switch container (`StealthAsks`: `StealthOn`/`StealthOff`). Event and switch IDs are lowercase FNV-1 32-bit hashes of their names.
