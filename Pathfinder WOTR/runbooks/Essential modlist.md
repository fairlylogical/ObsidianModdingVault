
| Mod ID | Mod                                                   |
| ------ | ----------------------------------------------------- |
| 8      | Toy Box                                               |
| 119    | Allow Modded Achievements                             |
| 160    | One Feat Per Level                                    |
| 195    | Bubbles Ultimate Buff Bot Lite Extra Simple (BUBBLES) |
| 692    | MorePartyViewSlots                                    |
| 694    | MorePartySlots                                        |
| 836    | Formation Fixer for More Party Slots                  |

## Initial setup runbook (done 2026-12-01)

Game folder: `C:\Program Files (x86)\Steam\steamapps\common\Pathfinder Second Adventure`
Mods folder: `<game>\Mods\<ModId>\` (each folder holds an `Info.json`)

### 1. Download the mods from Nexus
- Needs a Nexus **premium** API key in the env var `NEXUS_TOKEN`. Direct API download links are premium-only.
- Game domain: `pathfinderwrathoftherighteous`
- For each Mod ID in the table above:
  1. `GET https://api.nexusmods.com/v1/games/pathfinderwrathoftherighteous/mods/{id}/files.json?category=main` and pick the newest file by `uploaded_timestamp`.
  2. `GET .../mods/{id}/files/{file_id}/download_link.json` and download `[0].URI`.
- Headers: `apikey`, `Application-Name`, `Application-Version`.
- **Gotcha:** some download URIs contain spaces (BUBBLES). URL-encode the URI before downloading.
- Saved to `C:\Users\lndr\mods\pathfinder_mods\downloads\`.

### 2. Extract them into the Mods folder
- The zip layouts differ. Some have a top-level folder (AllowModdedAchievements, BubbleBuffs, FormationFixer). Others are flat (ToyBox, MorePartySlots, MorePartyViewSlots, FeatsProgressionOnePerLevel).
- Find `Info.json` in each zip, read its `Id`, and extract into `Mods\<Id>\`.

| Mod | Folder (`Id`) | Version |
| --- | --- | --- |
| Toy Box | `0ToyBox0` | 1.7.36 |
| Allow Modded Achievements | `AllowModdedAchievements` | 1.0.1 |
| One Feat Per Level | `FeatsProgressionOnePerLevel` | 1.3 (the "ZIP with no subfolder" file) |
| BUBBLES | `BubbleBuffs` | 5.2.3 |
| MorePartyViewSlots | `MorePartyViewSlots` | 1.0.4 |
| MorePartySlots | `MorePartySlots` | 1.0.1 |
| Formation Fixer | `FormationFixer` | 1.0.0 |

### 3. Install Unity Mod Manager into the game
- UMM 0.33.4 is at `C:\Users\lndr\mods\pathfinder_mods\UnityModManager 21 0.33.4 ...\UnityModManagerInstaller\UnityModManager.exe`.
- Select **Pathfinder: Wrath of the Righteous**. UMM finds the game path through the registry.
- Click **Install** with the default **DoorstopProxy** method.
- Check: `winhttp.dll` should now be in the game folder. On the first attempt the install was started but never landed.
- The **Mods** tab should list all 7 mods.

### 4. Replace the game's bundled Harmony with UMM's
- **Symptom:** the UMM log shows `[FormationFixer] Not loaded` (6/7 mods loaded). `Player.log` shows `TypeLoadException: Could not resolve type ... HarmonyLib.CodeMatcher, 0Harmony, Version=2.3.6.0`.
- **Cause:** the game ships `Wrath_Data\Managed\0Harmony.dll` **2.0.4**, and that copy is the one loaded, not UMM's `Wrath_Data\Managed\UnityModManager\0Harmony.dll` (**2.4.3**). 2.0.4 has no `CodeMatcher`, which FormationFixer's patch uses. ToyBox is also built against 2.3.6.
- None of the game's own assemblies reference `0Harmony`, so swapping it only affects mods. All 7 mods target Harmony 2.0.2–2.3.6, which 2.4.3 covers.
- **Fix** (PowerShell):
  ```powershell
  $m = "C:\Program Files (x86)\Steam\steamapps\common\Pathfinder Second Adventure\Wrath_Data\Managed"
  Copy-Item "$m\0Harmony.dll" "$m\0Harmony.dll.2.0.4.bak"
  Copy-Item "$m\UnityModManager\0Harmony.dll" "$m\0Harmony.dll" -Force
  ```
- To undo: copy `0Harmony.dll.2.0.4.bak` back over `0Harmony.dll`.
- ⚠️ **Redo this after** Steam "Verify integrity of game files" or a game update. Either one restores 2.0.4.
- Check: the UMM log ends with `SUCCESSFUL LOADED 7/7 MODS`.

### 5. In game
- **Ctrl+F10** opens the UMM menu, where you can turn mods on or off and change their settings.
