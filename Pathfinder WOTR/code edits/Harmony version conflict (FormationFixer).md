---
tags:
  - wotr
  - modding
  - troubleshooting
  - harmony
  - umm
date: 2026-11-29
status: solved
---
# Harmony version conflict (FormationFixer fails to load)

## Symptom
After installing **Formation Fixer for More Party Slots** (by DarthParametric, via Vortex), UMM reports the mod as `Not loaded`:

```
[FormationFixer] [Error] Error trying to call 'FormationFixer.Main.Load'.
HarmonyLib.HarmonyException: Patching exception in method
  Kingmaker.Formations.PartyAutoFormationHelper::SetupPositions(...)
---> System.TypeLoadException: Could not resolve type with token 01000022
  (from typeref, class/assembly HarmonyLib.CodeMatcher, 0Harmony, Version=2.3.6.0, ...)
```

## Cause
There are **two copies of Harmony** in the install:

| File | Version | Has `CodeMatcher` |
|---|---|---|
| `Wrath_Data\Managed\0Harmony.dll` (ships with the game) | 2.0.4 | ❌ |
| `Wrath_Data\Managed\UnityModManager\0Harmony.dll` (ships with UMM) | 2.4.3 | ✅ |

The game loads its own **2.0.4** copy first, so every mod uses that one. FormationFixer was built against Harmony 2.3.6. Its transpiler uses `HarmonyLib.CodeMatcher`, which 2.0.4 doesn't have, so the type fails to load and patching throws.

Other mods (ToyBox, BubbleBuffs, MorePartySlots, ...) loaded fine because they don't use the newer API.

> General rule: a `TypeLoadException` / `MissingMethodException` that names a `HarmonyLib.*` type means a mod needs a newer Harmony than the one the game loaded.

## Fix
With the game **closed**, put UMM's newer Harmony in place of the game's copy (and keep a backup):

```powershell
$m = "D:\Games\Steam\steamapps\common\Pathfinder Second Adventure\Wrath_Data\Managed"
Copy-Item "$m\0Harmony.dll" "$m\0Harmony.dll.2.0.4.bak"
Copy-Item "$m\UnityModManager\0Harmony.dll" "$m\0Harmony.dll" -Force
[Reflection.AssemblyName]::GetAssemblyName("$m\0Harmony.dll").Version   # should be 2.4.3.0
```

Result: FormationFixer loads and works. ✅ (fixed 2026-11-29)

Harmony 2.x versions work with code written for older ones, so the game and the other mods are fine with 2.4.3.

## Caveats
- A **Steam update** or **Verify integrity of game files** will put back the 2.0.4 copy, and the error will return. Run the fix again if that happens.
- If a UMM update ships a newer Harmony, copy that one over instead.
- **Rollback:** copy `0Harmony.dll.2.0.4.bak` back over `0Harmony.dll`.

## How to check which Harmony is in use
```powershell
Get-ChildItem "...\Wrath_Data\Managed" -Recurse -Filter 0Harmony.dll |
  % { "$($_.FullName)  $([Reflection.AssemblyName]::GetAssemblyName($_.FullName).Version)" }
```
