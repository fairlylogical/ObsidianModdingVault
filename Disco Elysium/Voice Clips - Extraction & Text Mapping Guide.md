---
tags:
  - disco-elysium
  - audio
  - voice-over
  - unity
  - guide
game_version: Unity 2020.3.12f1 (Final Cut, Epic install)
created: 2026-11-29
---
# Disco Elysium – Voice Clips: Extraction & Text Mapping

Quick reference for (1) pulling a character's voice clips out of the game and (2) getting the line of dialogue for each clip.
Worked example: [[Measurehead - Voice Clip Text Mapping]].

Script: `de_vo.py` (in this folder) does both steps in one go.

```bash
pip install UnityPy                                   # once (use a venv)
python -I de_vo.py --list                             # all speaker slugs + bundle count
python -I de_vo.py measurehead                        # -> <game>\measurehead_VO\measurehead_lines.csv
python -I de_vo.py measurehead --audio                # + one .wav per clip
python -I de_vo.py kim-kitsuragi --out D:\out\kim     # any character
```

Runtime ≈ 30 s for a character (first run also caches the dialogue DB as JSON in the output folder).

---

## 1. Finding a character's voice clips

**Location:** `D:\Games\DiscoElysium\Disco Elysium_Data\StreamingAssets\aa\StandaloneWindows64\` (~1800 Addressables bundles)

**Naming:** `<conversation-area>_<speaker-slug>_assets_all_<hash>.bundle`

- The **last** `_`-separated part before `_assets_all` is the **speaker**. For example, `whirling_kim-kitsuragi_…` holds Kim's lines from the Whirling-in-Rags conversations.
- A character's own lines = every bundle matching `*_<slug>_assets_all_*`. So for Measurehead:
  - `gates_measurehead_…` (30 MB, 225 clips)
  - `measurehead_measurehead_…` (20 MB, 157 clips)
- `measurehead_logic_…`, `measurehead_kim-kitsuragi_…`, etc. = **other** speakers (skills, Kim) inside Measurehead's conversations. Don't confuse them with his own lines.
- A bundle with a hyphen instead of an underscore (`gates-measurehead_…`) = **sound effects** for the scene (punches, branches breaking), not voice.

**Quick shell search:**
```bash
cd ".../StandaloneWindows64" && ls | grep -iE "_measurehead_assets_all_"
```

**Bundle format:** UnityFS, uncompressed, Unity 2020.3.12f1. Clips are `AudioClip` assets with FMOD FSB5 data inside. Container path inside the bundle, e.g.:
`Assets/Sounds/Dialogue/VOImports/gates/measurehead/Measurehead-GATES  MEASUREHEAD-236.wav`

**Exporting audio:**
- GUI: **AssetStudio** → Load file → filter `AudioClip` → Export selected (gives .wav)
- Script: `de_vo.py <slug> --audio` (UnityPy `AudioClip.samples` → .wav bytes)

---

## 2. Mapping clips → dialogue text

### ⚠️ Trap: the number in the clip name is NOT the dialogue entry ID
Clip name format: `<Actor>-<CONVERSATION TITLE without "/">-<n>.wav`, e.g. `Measurehead-GATES  MEASUREHEAD-236` (the double space is where `/` was).
Looking up entry `n` in conversation `GATES / MEASUREHEAD` gives **wrong lines** (other speakers, empty nodes). The numbers are from an old export of the dialogue database and no longer match.
Proof: correlating clip duration with text length gave r = 0.11 with the naive ID match vs r = 0.94 with the method below.

### The real chain
1. **VO lookup table** in `Disco Elysium_Data\sharedassets1.assets` (13.5 MB). It holds one record per clip:
   ```
   <len>"Scab Leader-GATES  SCAB LEADER-399"  <len=0x12>"0x0100000700009780"  <len>"gates_scab-leader"  <len>"Assets\Sounds/Dialogue/VOImports\...\....wav"
   ```
   → clip name ⇒ **Articy ID** (stable node ID). No typetree (IL2CPP build), so it is parsed as raw bytes: find `\0<name>\0`, then the next `\x12\x00\x00\x00` + 18-char `0x…` string.
2. **Dialogue database** = `StandaloneWindows64\dialoguebundle_assets_all_….bundle` → MonoBehaviour `Disco Elysium` (Pixel Crushers Dialogue System `DialogueDatabase`). UnityPy `read_typetree()` works. Keys: `actors`, `conversations[].dialogueEntries[]`. Each has `fields` = list of `{title, value}`.
3. Find the dialogue entry whose field `Articy Id` equals the ID → field `Dialogue Text` = the line; field `Actor` = actor ID → `actors[].fields["Name"]`.

### Alternate takes
- `alternative-<N>-<parent clip name>-0.wav` is nested in the lookup table **under its parent record** (no Articy ID of its own). Use the parent's ID.
- Text = parent entry field `Alternate<N+1>`; the condition under which it plays = `Condition<N+1>`, e.g. `IsKimHere()`, `Variable["gates.mhead_fight_failure"]`.

### Unreferenced clips
Some clips exist in bundles but not in the lookup table (e.g. Measurehead `GATES  MEASUREHEAD-2/3/4/6`). These are probably cut lines, and there's no reliable text for them.

### Sanity check
Matched clip speech rate should be ~10–12 chars/sec, and duration vs text length should correlate at r ≈ 0.9+. If it's ~0.1, the mapping is wrong.

---

## Useful dialogue DB fields (per entry)
`Title`, `Dialogue Text`, `Articy Id`, `Actor`, `Conversant`, `Alternate1–4`, `Condition1–4`, `Sequence`, `AlwaysPlayVoice`, `SkillType`, `DifficultyPass`. Entries also have `outgoingLinks`, `conditionsString` and `userScript`.
