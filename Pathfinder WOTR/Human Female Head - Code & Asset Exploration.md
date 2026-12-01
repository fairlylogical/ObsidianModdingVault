---
title: Human Female Head - Code & Asset Exploration
game: "Pathfinder: Wrath of the Righteous"
unity_version: 2020.3.48f1
created: 2026-12-01
tags:
  - pathfinder-wotr
  - modding
  - equipment-entity
  - character-creation
---

# Human Female Head - Code & Asset Exploration

Static exploration (decompiled code + game files, **nothing tested in game**) done for a custom **Human female** face option (source model: Maman Brigitte, SMITE). It complements [[Custom Race Head - Creation Guide]] and [[Custom EquipmentEntity - Creation Guide]]; where they disagree, **trust those notes, they were tested in game**.

Machine for this session: decomp at `C:\Users\lndr\mods\pathfinder_mods\exported\decomp\Assembly-CSharp`, game at `C:\Program Files (x86)\Steam\steamapps\common\Pathfinder Second Adventure` (WotR).

## 1. Chain from blueprint to mesh

- `Races/HumanRace.jbp` (AssetId `0a5d473ead98b0646b94495af250fdc4`) → `FemaleOptions` (`CustomizationOptions`) → `m_Heads[]` = `EquipmentEntityLink { AssetId }`.
- `Bundles/locationlist.json` maps the GUID to a bundle: `971d4ec9ff97af447b415c8eb4c5b0b5` → `ee_head01_f_hm.ee` (~7 KB, holds only the EE MonoBehaviour). Dependencies (`dependencylist.json`): `equipment` (680 MB, all meshes and textures), `shaders`.
- `BundlesLoadService.GetBundleNameForAsset` asks `OwlcatModificationsManager` **first**, then the vanilla list. A mod's `OwlcatModificationSettings.json → BundlesLayout` can map new GUIDs to its own bundles (the "official" route, as opposed to the runtime clone + `s_LoadedResources` registration used in the tested guides).
- `DollData.EquipmentEntityIds` saves the head by GUID, so removing the mod breaks saves that use the head.

## 2. Human female lists (blueprint, 12 heads / 12 brows / 16 hair)

| # | Head EE | Eyebrows EE (1:1) |
|---|---|---|
| 1 | `971d4ec9ff97af447b415c8eb4c5b0b5` (ee_head01_f_hm) | `6831469a4e2bc664f9622bdfbf5ed30c` (ee_brows01_f_hm) |
| 2 | `536cf2cb6e39c01478ec2230865aa34f` (ee_head02afro_f_hm) | `9cd0bfaa032d25c42b796427d261e67b` |
| 3 | `022cceb94e2e34f4298f1a69e5402967` | `01eba6553e2c24e45a81ded03dd6b09e` |
| 4 | `5bc92526cbe57564f96530aefe05e4c6` | `59b3949189a066d4298a6b39348613e9` |
| 5 | `deb27e32c600dcc42ab7641de03a3fa8` | `22f54993daa9e2445b8d66ae3858fa1c` |
| 6 | `1709c29af3fd6634cbcc4cf1a24dd8ee` | `1b65443c1d64a5e498ba5a0978448694` |
| 7 | `55559eae6e70ef84c879803b7acecb5a` | `0e10c614b32622f42aba82f5392ef69f` |
| 8 | `f0ae81a538f807f46816f8cb78709115` | `c21fdfab8811f854e9c6a30c86963049` |
| 9 | `d4dc8479fcc84784c92e6e779dd25493` | `97144baadf90eaf4b8ae10551d9e94e8` |
| 10 | `02ac1a008378ca54e86830e7c949b80d` | `c2f29b22df77f0542b6e4a72b323858c` |
| 11 | `92baa745e0d29c641bd0525efd76f37c` | `44e188f73b4f8684d945d61766cfcfef` |
| 12 | `52a7bdb6964f65a41b735635a2513edd` | `0671abed8e0232d42adbe7cc006334bb` |

First female head `971d4ec9...` is shared by the Human group (Human/HumanThin/Sarcorian/Android/Succubus...), see the Dhampir guide section 2: use the race-instance check in the getter postfix.

## 3. `EE_Head01_F_HM` contents (UnityPy dump)

- `Layer 0`, `m_HideBodyParts 0`, no DLC, `OtherVariantGuid` set but **unused** in Assembly-CSharp.
- `SkeletonModifiers`: `Skull_Scale`, `Face_Scale`, `Jaw_Scale` (scale 1, offset 0).
- `PrimaryColorsProfile` = `CL_Skin_U_HM` (12 ramps + 5 special), `SecondaryColorsProfile` = `CL_Eyes_U_HM` (15 ramps). `DollState.GetSkinRamps()` reads them **from the head EE**; the same `SkinRampIndex` is applied to the body skin EE, so the order must match.
- All parts use material `Character_Diffuse_Cutout`.

| BodyPart (type) | Prefab / mesh | Verts | UV range (atlas space) | Bones |
|---|---|---|---|---|
| Head (2048) | `HD_Head01_F_HM` | 717 | u 0.006-0.325, v 0.822-0.997 | Head_ADJ, Jaw_Scale, Skull_Scale, Face_Scale, L/R_eyelish_top/bottom, L/R_eyebrow, **Neck_ADJ**, Pelvis (root Pelvis) |
| HeadBottom (536870912) | `HB_Head01Bottom_F_HM` | 170 | u 0.006-0.325, v 0.803-0.966 | Head_ADJ, Jaw/Skull/Face_Scale, Neck_ADJ, Pelvis |
| Eyes (64) | `EY_Eyes_F_HM` | 146 | u 0.540-0.625, v 0.142-0.181 | L_eye, R_eye, Pelvis |
| Ears (1073741824) | `EA_Ears_F_HM` | | | |
| Lashes (32768) | `LS_Lashes_F_HM` | | | |

Textures: Head/HeadBottom/Ears share `HD_BaseBody_F_HM_D` 688x420, `_N` 688x420, `_M` 684x420, `DefaultMask1 = whiteSquare`, plus a second description `HD_Lips_F_Any_D` 684x420 (lips overlay). Eyes `EY_BaseBody_M_HM_D/N/M` (~204x96, male-named but used for females). Lashes `LS_BaseBody_F_HM_D/M` 128x48. No blendshapes: facial animation is bones only.

## 4. Atlas (`CharacterAtlas.MapRect`, base 2048, origin bottom-left)

The source texture is copied whole (`_SrcRect 0,0,1,1`) into the type's rect, so **mesh UVs live in atlas space**:
- Head / HeadBottom / Ears / HeadTop: `(0, 1628, 685, 420)`
- Eyes: `(1090, 283, 205, 95)`
- Lashes: `(1090, 238, 125, 45)`

## 5. Built-in mod loader facts (`Kingmaker.Modding`)

- Folder: `%USERPROFILE%\AppData\LocalLow\Owlcat Games\Pathfinder Wrath Of The Righteous\Modifications\<mod>\` with `OwlcatModificationManifest.json` (UniqueName), `OwlcatModificationSettings.json`, `Assemblies/`, `Bundles/`, `Blueprints/`, `Localization/<locale>.json`. Enabled by UniqueName in `OwlcatModificationManagerSettings.json` → `EnabledModifications`.
- A bundle whose file name ends in `BlueprintDirectReferences` is loaded as the `BlueprintReferencedAssets` list. Bundled materials get their shaders swapped for the game's `shaders` bundle only if listed in an `OwlcatModificationMaterialsInBundleAsset`.
- Blueprint patches (`Settings.BlueprintPatches`, guid → file) are applied in `OnResourceLoaded` via `JObject.Merge`; `"_#ArrayMergeSettings": "Concat"|"Union"|"Merge"` (default Replace), `"_#Entries": [...]` for several entries. Candidate patch (**untested**, may hit the same cache issue as the `m_Heads` append in [[Custom Race Head - Creation Guide]] section 2; the getter postfix is the proven route):
  ```json
  { "_#ArrayMergeSettings": "Concat",
    "FemaleOptions": { "m_Heads": [ {"AssetId": "<new EE>"} ],
                       "m_Eyebrows": [ {"AssetId": "6831469a4e2bc664f9622bdfbf5ed30c"} ] } }
  ```
- Official template `OwlcatOpenSource/WrathModificationTemplate` README says Unity **2019.4.26f1**, but the game bundles are **2020.3.48f1** (the tested guides use 2020.3.48f1).

## 6. Extracted reference files

Extracted 2026-12-01 to `C:\Users\lndr\mods\pathfinder_mods\exported\heads\human_f_head01\`:

| File | What |
|---|---|
| `human_f_head01.fbx` | Armature (23 bones, full chain up to the root) + 5 skinned meshes `HD_Head01_F_HM`, `HB_Head01Bottom_F_HM`, `EY_Eyes_F_HM`, `EA_Ears_F_HM`, `LS_Lashes_F_HM`. Custom prop `wotr_bodypart_type` per mesh. |
| `human_f_head01.blend` | Same scene, materials wired (diffuse + decoded normal). |
| `head.json` | Raw dump in **Unity space**: verts, normals, atlas UVs, triangles, bone names, bind poses, weights, bone hierarchy (local TRS), texture refs, ramp lists, atlas rects. Same idea as the Dhampir guide's `Tools/ref/*.json`. |
| `textures/` | `HD_BaseBody_F_HM_D/N/M`, `HD_Lips_F_Any_D`, `EY_BaseBody_M_HM_D/N/M`, `LS_BaseBody_F_HM_D/M`, `whiteSquare`, all skin ramps (`CR_Skin_*`, 12 + 5 mythic) and eye ramps (`CR_Armor_*`, 15). `*_N_decodedRGB.png` = packed WotR normal (R=255, G=y, B=y, A=x) rebuilt as a standard RGB tangent map. |

Conventions:
- Unity (x, y, z) → Blender (-x, -z, y), triangle winding flipped (same mapping as the Dhampir guide). Face looks along Blender -Y; head spans z 1.459-1.689 m.
- Two UV layers per mesh: `atlas` (original, 2048 atlas space: **keep this one for the game**) and `texture` (active; the part's atlas rect remapped to 0-1 so the cropped 688x420 textures display).
- `EY_Eyes_F_HM` has **no bone weights** in the game mesh; in the FBX its verts are assigned by side: Unity -X → `L_eye`, +X → `R_eye` (assumption, consistent with "L = Unity -X" in the Dhampir guide).
- The head diffuse is neutral grey (mean 121), tinted in game by the skin ramp; the eye diffuse is dark (mean ~50), tinted by the eye ramp. A grey/black preview is expected.
- Bone rest positions from the hierarchy match the bind poses exactly (0.0000 m).
- Female `Head` renderer includes `Neck_ADJ` (male does not, per the Dhampir guide).

Scripts (scratch folder, **may disappear**: `C:\Users\lndr\AppData\Local\Temp\claude\4ab26a46eb843704\4d2f03f1-3a57-4c62-9557-9abf18c3ee24\scratchpad\scripts\`):
- `extract_head.py`: `python -I extract_head.py <UnityPy dir> <Bundles dir> ee_head01_f_hm.ee <out dir>` (UnityPy 1.25.4 installed with `pip install --target <dir> UnityPy`). Works for any head EE bundle name.
- `build_head_fbx.py`: `blender -b --factory-startup --python build_head_fbx.py -- <out dir> <basename>` (Blender 5.2 at `C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe`).

#### 7. Next steps for Maman Brigitte

- Align the source head on `human_f_head01.fbx` in Blender, then follow [[Custom Head from Blender Scene - Squall Human Male Guide]] / [[Custom Head from External Model - Dhampir Male Guide]] (converter, neck ring snap per [[Neck Edge Alignment - Source to Target Mesh]], runtime clone of donor `971d4ec9...`, `Heads` getter postfix with the Human race-instance check, since the female list is shared by the Human group).
- The tooling from those guides (`D:\Pathfingder_Mods\...`, `convert_head.py`) is **not on this machine** (checked 2026-12-01): copy it over or rebuild it.
