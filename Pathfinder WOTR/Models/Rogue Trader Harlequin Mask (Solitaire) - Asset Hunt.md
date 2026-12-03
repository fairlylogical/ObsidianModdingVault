---
title: Rogue Trader Harlequin Mask (Solitaire) - Asset Hunt
game: Pathfinder: Wrath of the Righteous
source_game: Warhammer 40,000 Rogue Trader
created: 2026-11-26
tags:
  - pathfinder-wotr
  - rogue-trader
  - modding
  - equipment-entity
---

# Rogue Trader Harlequin Mask (Solitaire) - Asset Hunt

How the horned harlequin mask of the RT companion **Solitaire** (internal name **Zanni**) was found in the RT bundles and extracted, and how it fits the WotR male elf head. Follows [[Rogue Trader Head to WotR - Porting Guide]], [[Custom EquipmentEntity - Creation Guide]], [[Custom Head from External Model - Dhampir Male Guide]].

> [!info] Status (2026-11-26)
> - Mask (white face plate + gold frame + 2 horns) **extracted** and checked visually in Blender (headless renders).
> - Placed on the WotR rig with the bone-delta method, then moved 20 mm forward + local push-out: clears all 5 elf male faces (section 9).
> - **Built (`BUILDMOD result=Success`) and installed** as the elf male **beard option 2** (mod `ZanniMask`), enabled in `EnabledModifications` + `ActiveModifications` (settings backup `OwlcatModificationManagerSettings.json.bak_zannimask`). **Not yet checked in game.**

## 1. The key lesson: Harlequin looks are NOT equipment entities

- Every Zanni / Solitaire unit (`HarlequinZanni_Companion`, `HarlequinZanni`, `ZanniIncognito`, `Zanni_GrandSpectacle`, `Quetza_HarlequinZanni`...) uses the **same unit prefab** `0ba028b076e7a214c882f0cd6dcecee4.unit` (root `DrukhariSolitaire`, `UMA_Male_Rig`).
- Its `Character` component has `m_SavedEquipmentEntities` = 6 **placeholder** Drukhari EEs (`EE_Body01_M_EL`, `EE_Head01_1a_M_EL`, `EE_HelmetDrukhariKabaliteArmor3_M_EL`, backpack, accessory, `EE_DrukhariKabaliteArmor2_M_EL`). **The same 6 are on every Crown World Harlequin prefab.** Following them leads to a Drukhari Kabalite crest helmet: **wrong asset** (first attempt).
- The real look is a **baked single SkinnedMeshRenderer** in the prefab: GameObject `DrukhariSolitare`, mesh `DrukhariSolitare` (7005 v, 67 bones, 1 submesh), stored in the `equipment` bundle. Material `DrukhariSolitaire_character_d` lives in a dependency bundle (`5ba501fa26570df4297ba8e578eac823.unit`); textures `DrukhariSolitaire_d/_n/_m`, 1024x1024.
- Other Harlequins work the same way: SMR `Harlequin` (CrownWorldHarlequin, prefab `6a0b9344...`), `DrukhariTroupeMaster` (`b6d7ac45...`).
- Scanning all ~2000 EEs of `equipment` by EE name and part mesh name for harlequin/solitaire/horn finds nothing: **search the unit prefab's SkinnedMeshRenderers instead**.
- The template's blueprints predate the DLC: the game pack `Bundles/blueprints-pack.bbp` has `Solitaire_DLC3` and `DLC3_Companion`; `HarlequinZanni_Companion` (AssetId `ea3a40db...`) is the Solitaire companion (portrait `Solitair.jbp` `161e1dbd...`). The bbp contains GUIDs and names as ASCII: `LC_ALL=C /usr/bin/grep -a -b -o <guid> blueprints-pack.bbp` then `dd` around the offset.

## 2. RT bundle facts

- RT install: `D:\Games\Steam\steamapps\common\Warhammer 40,000 Rogue Trader`. `Bundles/locationlist.json` (`m_Guids`/`m_Bundles`), `Bundles/dependencylist.json` (`BundleToDependencies[<bundle>]`).
- **All RT EEs are in one bundle `equipment`** (~800 MB). Its `AssetBundle.m_Container` keys are the **EE GUIDs** -> PathID.
- RT `BodyPartType` values differ from WotR (RT Head = 0x80, HeadBottom 0x10000000, Ears 0x8000000, Eyes 0x8, Lashes 0x2000000, Helmet 0x100). Translate by mesh prefix (HD_, HB_, EA_, EY_, LS_, HH_...).
- RT EE field is `m_HideBodyParts` (WotR: `HideBodyParts`).
- UnityPy 1.25: load the unit bundle **together with all its dependencies** or PPtr deref fails (`File cab-... not found`).

## 3. Skeleton comparison (bind poses)

| bone | RT Eldar male | WotR elf male | WotR human male |
|---|---|---|---|
| Pelvis | (0, 1.119, 0) | (0, 0.959, 0) | same as elf |
| Neck_ADJ | (0, 1.709, -0.052) | (0, 1.526, -0.052) | same |
| Head_ADJ | (0, 1.819, -0.033) | (0, 1.618, -0.036) | same |
| L_eye | (-0.034, 1.884, 0.062) | (-0.034, 1.692, 0.082) | same |
| Face_Scale | (0, 1.874, 0.040) | (0, 1.682, 0.065) | same |

- **WotR elf male and human male skeletons are identical.** Elf vs human does not matter for fitting.
- RT Eldar: same bone names, ~16-20 cm taller; at the head +201 mm, and face bones ~2 cm further back relative to `Head_ADJ`.
- Head width: RT Eldar 140 mm, WotR elf 131, WotR human 160. RT and WotR elf faces look clearly different (RT longer and narrower, small swept ears; WotR rounder, tall ears).
- RT male elf head texture layout is nearly identical to WotR's (688x420 vs 684x420): RT heads were derived from WotR's.

## 4. The mask pieces (in `DrukhariSolitare`)

Split by **triangle connectivity only** (a position weld merges the mask into the body). Head-weighted pieces, each a mirrored L/R pair:

| piece | verts | UV (u, v) | bones |
|---|---|---|---|
| horns | 2 x 86 | 0.30-0.40, 0.00-0.14 | Head_ADJ 1.0 |
| white face plate | 2 x 199 | 0.06-0.13, 0.03-0.13 | Head_ADJ + eyelid/brow bones (mask animates with the face) |
| gold frame | 2 x 107 | 0.05-0.13, 0.00-0.17 | Head_ADJ (+ tiny Neck_ADJ) |
| hood | 2 x 58 + 2 x 128 | 0.21-0.41, 0.35-0.98 | Head_ADJ, Spine_3_ADJ, Neck_ADJ |

Mask = horns + plate + frame = **784 v, 1244 tris**, bones `Face_Scale, Head_ADJ, L/R_eye, L/R_eye_end, L/R_eyebrow, L/R_eyelish_top/bottom, Neck_ADJ, Spine_3_ADJ`. `*_eye_end` do not exist on WotR's renderers: map to `L/R_eye`.

## 5. Files and tools

| What | Where |
|---|---|
| Tools | `D:\Pathfingder_Mods\3d\solitaire\tools\` |
| RT EE extractor (by GUID, json + obj + png) | `extract_rt_ee.py <RT Bundles> <out> <guid>...` |
| RT unit prefab SMR extractor (loads dependencies) | `extract_rt_unit_smr.py <RT Bundles> <unit guid> <out>` |
| Connected pieces (triangle-only) | `components2.py <mesh.json> <out components.json>` |
| Subset to json/obj | `subset_obj.py <mesh.json> <components.json> <out base> <ids,comma>` |
| Move onto WotR rig (bone deltas) | `mask_to_wotr.py` |
| Skeleton comparison | `compare_skel.py` |
| Renders (headless Blender, emission shading) | `render_sol.py`, `render_mask.py`, `render_mask_wotr.py` -> `..\preview\` |
| Full Solitaire mesh + textures | `D:\Pathfingder_Mods\3d\solitaire\rt_solitaire\DrukhariSolitare.{json,obj}`, `DrukhariSolitaire_{d,n,m}.png` |
| Mask only | `rt_solitaire\ZanniMask.{json,obj}`, on WotR rig `ZanniMask_wotr.obj` |
| WotR elf male reference | `wotr_ref\head01_m_el.json`, `body01_m_el.json`, `obj_el\` |
| Wrong-asset extraction (Kabalite crest helmet, kept for reference) | `rt_extract\` |

UnityPy venv: session scratchpad (recreate: `python -m venv venv && venv/Scripts/pip install UnityPy numpy Pillow`).

Pitfalls hit:
- `extract_ee.py`-style "dump every `_D` Texture2D" on WotR `ee_*.ee` + `equipment` dumps the **whole shared texture bundle**: load textures by the PathIDs referenced by the parts.
- Blender MCP was not connected: headless `"$WOTR_BLENDER" -b --factory-startup --python <script>` works. OBJ written in Blender space (Unity (x,y,z) -> (-x,-z,y), winding flipped): import with `forward_axis="Y", up_axis="Z"`.
- Principled + strong lights washed textures out to white: use **Emission** shading with `view_transform = "Standard"` to judge textures.
- In Git Bash through the rtk hook, `grep` alternations fail: use `/usr/bin/grep -E`.

## 6. Fit on the WotR elf male head

Method: `v += sum_b w_b (P_wotr(b) - P_rt(b))` (same as the MorganFay converter). Result bounds y 1.545-1.915.
- Placement right overall (`preview\mask_on_wotr_*.png`).
- **WotR nose pokes through** the face plate: up to ~19 mm (Head part). Needs a push-out of the mask (or of the face), like the converters' push-out.
- Ears behind the frame (worst 2.7 mm): hide Ears, or accept.

## 7. Next: port as a WotR item

See the slot decision in [[Rogue Trader Harlequin Mask (Solitaire) - Asset Hunt#8. Slot decision]] (filled in once checked). Plan: runtime clone of a vanilla EE, mask mesh from `.bytes` (MFH3) built on a donor renderer clone, mask textures cropped from the 1024 sheet into the part's atlas rect.

## 8. Slot decision

The mask is meant to be worn with the **WotR Rogue class outfit**, which has a hood. Checked 2026-11-26 (`tools\wotr_ee_info.py`, loads the EE bundle together with `equipment`):

- `Classes/Rogue/RogueClass.jbp`: `m_EquipmentEntities` = `KEE_Helmet_RogueClassHat` (`b6909b05...`, race dependent; elf male `ee_rogueclasshat_m_el.ee` `f7a1ddc9...`, human male `ee_rogueclasshat_m_hm.ee` `19f86105...`) + `KEE_CapeRogue` (`21d733c2...`, outfit part on Spine_3). Body: `ee_rogue_m_any.ee` + `ee_rogueaccessories_m_any.ee`.
- **The hood is a `Helmet` (0x1000) mesh part, Layer 100, `HideBodyParts` = Hair | Ears (0x840000000), ShowLowerMaterials 1.** A helmet-type mask would therefore replace the hood (an item helmet at Layer ~200 wins the Helmet type).
- Rogue outfit part types (`EE_Rogue_M_Any`, Layer 100): Skirt, UpperLegs, LowerLegs, Feet, Hands, Forearms, Belt, UpperArms, DownArms, Torso, NeckTorso, BeltBag, Spaulders, ThighBag. Accessories (Layer 300): Torso. **No Mask / MaskBottom.**
- **Beards** (CC `MaleOptions.Beards`, e.g. `ee_beard04oldmanlong_m_hm.ee`): part type **`MaskBottom` (0x20000)**, Layer 50, sometimes plus a mesh-less `Head` texture (stubble). The hood does not hide MaskBottom.
- Decision: put the harlequin mask on **`MaskBottom`** ("beard slot"), so it stacks with the Rogue hood. Atlas rect MaskBottom = (1690, 0, 358, 318): the mask texture crop (plate+frame u 0.05-0.13, horns u 0.30-0.40, v 0-0.17 of the 1024 sheet) is ~358x174 px, it fits at 1:1.
- Caveats (handled in section 9): the Elf race has **no `Beards` list** in CC (`Races/ElvenRace.jbp` MaleOptions has only m_Heads, m_Eyebrows, m_Hair), so the option must be added (getter/field patch like the Heads one in [[Custom Race Head - Creation Guide]]). MaskBottom is not one of the "show helmet" types (Helmet, Mask, HeadBand), so it is always shown. A beard chosen in CC would be replaced by the mask (same type).

## 9. Build: elf male beard option (2026-11-26)

| What | Where |
|---|---|
| WotR project (template copy) | `D:\Pathfingder_Mods\projects\ZanniMaskWotr` |
| Mod (name `ZanniMask`) | `Assets/Modifications/ZanniMask/` (`ZanniMask.asset`, `Scripts/ZanniMask.cs`, `Scripts/Ids.cs`, `Content/`) |
| Converter | `Tools/convert_mask.py <3d/solitaire> <Content>` (numpy + Pillow, venv python) |
| Visual check | `Tools/render_check.py` (headless Blender) -> `Tools/check/mask_*.png` |
| New beard EE GUID | `c3f1a9e27b5d4c8e9f06a1b2d4e5f7a8` (`EE_Beard_ZanniMask_M_EL`), **never change it** |

Game code facts (decompiled, `D:\Pathfingder_Mods\exported\source\decomp`):
- `CustomizationOptions.Beards` is a **plain public field** (no DLC cache, unlike `Heads`/`Eyebrows`/`Hair`).
- `CharGenAppearancePhaseVM.GetBeardList` (private) lists `dollState.Race.MaleOptions.Beards` as "Beard 1..N"; the PC view shows the selector only when it has entries.
- `DollState.Validate`: if the current beard is not in the list, it takes `Beards.FirstOrDefault()`. A list with only the mask would force it on every elf male, so the list is **[empty beard, mask]**; empty = Human male `Beards[0]` `b85db19d7adf6aa48b5dd2bb7bfe1502` (in `techart`).
- `BodyPartType.MaskBottom = 131072`.

Converter steps:
1. Pieces 2068, 2450, 5904, 5914 (plate + frame), 1770, 2152 (horns) of `DrukhariSolitare`; `L/R_eye_end` weights folded into `L/R_eye`.
2. Bone-delta move RT -> WotR (poses from `wotr_ref`).
3. **Rigid forward offset**: most mask verts are on `Head_ADJ` only, but relative to `Head_ADJ` the WotR face sits ~28 mm further forward than the RT one (`Face_Scale` delta). Search 0-35 mm in 2.5 mm steps for the smallest offset where the front of all 5 elf heads + eyeballs is <= 4 mm out: **20 mm**.
4. Local push: Gaussian spread (sigma 12 mm), 2 mm clearance; max 4.6 mm. Done in 3 passes.
5. UVs: plate/frame crop (42, 847)-(134, 1024) and horn crop (301, 872)-(413, 1024) of the 1024 sheet, scale 1.75, packed side by side into the MaskBottom rect: UVs u 0.829-0.997, v 0.007-0.152. Check: colour sampled through old vs new UVs, mean diff 5/255.
6. Textures 358x318: `_D` RGBA crop, `_N` copied (RT is already WotR-packed: R=255, G=y, A=x), `_M` R kept, G=B=0, A=148.
7. MFH3: donor bones `Face_Scale, Head_ADJ, Jaw_Scale, Pelvis, Skull_Scale`; extras with WotR poses `L/R_eye, L/R_eyebrow, L/R_eyelish_bottom/top, Neck_ADJ, Spine_3_ADJ`. One part `Mask`, 784 v, 1244 tris.

Push-out pitfalls hit:
- **The mask is a two-layer shell** (front skin + inner layer facing the head). Testing head verts against the nearest face of either layer made every head vertex "poke" against the inner layer; the iterative push diverged (count grew each pass). Fix: only faces that are **outward** (normal away from the head centre) **and forward** (`n.z > 0.3`).
- The mask is open at the back: skull points behind the frame's back rim count as pokes. Restrict probes to the **front of the faces** (`z > Head_ADJ.z + 40 mm`).
- A distance cutoff (3 cm) made the offset search report 0 pokes once everything was out of range: use a larger cutoff (6 cm) when scanning offsets.

Runtime (`ZanniMask.cs`):
- Donor `EE_Beard04OldmanLong_M_HM` `37335873fb751fd4d9bc55005afe010c` (MaskBottom mesh `H2_Beard04OldmanLong_M_HM`, Layer 50), cloned in a `BlueprintsCache.Init` postfix, registered, customised (mesh on a clone of the donor renderer, one texture description, other parts removed).
- `HideBodyParts |= Brows` (the mask covers the forehead). Layer 50 kept.
- `ElfRace` (`25a5878d125338244896ebd3238226c8`) `MaleOptions.Beards = [empty, mask]`, set after registering and re-checked in prefixes of `CharGenAppearancePhaseVM.GetBeardList` and `DollState.Validate`.

Build and install:
```bash
source ~/wotr_env.sh || exit 1; P=/d/Pathfingder_Mods/projects/ZanniMaskWotr; cd $P
<venv>/Scripts/python -I Tools/convert_mask.py D:/Pathfingder_Mods/3d/solitaire Assets/Modifications/ZanniMask/Content
"$WOTR_UNITY" -batchmode -nographics -quit -projectPath "$(pwd -W)" -executeMethod BuildMod.Import -modName ZanniMask -logFile import.log
python -I Tools/make_ids.py Assets/Modifications/ZanniMask
"$WOTR_UNITY" -batchmode -nographics -projectPath "$(pwd -W)" -executeMethod BuildMod.Build -modName ZanniMask -logFile build.log
/usr/bin/grep -F -e BUILDMOD -e "error CS" build.log
# game closed: copy Build/Mods/ZanniMask/ZanniMask -> $WOTR_MODS/ZanniMask, enable
```

Expected log (`grep -n -F "[ZanniMask]" "$WOTR_MODS/../GameLogFull.txt"`):
```
loaded
Mask mesh verts=784 min=... max=... bones=15 (...)
EE_Beard_ZanniMask_M_EL Layer=50 Hide=Brows
  MaskBottom mesh=ZanniMask_Mask tex=ZanniMask_D:358x318
elf male beards: b85db19d7adf6aa48b5dd2bb7bfe1502, c3f1a9e27b5d4c8e9f06a1b2d4e5f7a8
```

### Fix: eyes looked wide open in game (2026-11-26)

- First in-game test: model loads fine, but the mask's eye holes looked **wide open**. Not the push-out (eye region moved 0.5 mm on average; the push is on the nose, max 5.5 mm at y 1.66).
- Cause: RT skinning. The plate's eye holes are weighted to the face bones (L/R: `eyelish_top` 10 verts up to 0.98, `eyelish_bottom` 29, `eyebrow` 42, `eye` 4). WotR animates those bones (blink, expressions), dragging the hard mask open. Renders in bind pose looked right (narrow, frowning slits), which hid it.
- Fix: `convert_mask.py` is now **rigid by default**: all `eyelish`/`eyebrow`/`_eye`/`Face_Scale`/`Jaw_Scale` weights go to `Head_ADJ` (the RT→WotR move still uses the original weights). Weights now: Head_ADJ 780, Neck_ADJ 3, Spine_3_ADJ 1. `--expressive` restores the RT skinning. Rebuilt and reinstalled; backups `D:\Pathfingder_Mods\ZanniMask_backups\content_before_rigid`, `installed_before_rigid`. **Not yet checked in game.**
- OBJ for Blender: `Tools/bytes_to_obj.py <Content> <out>` -> `D:\Pathfingder_Mods\3d\solitaire\export\ZanniMask.obj` (+ `.mtl`, `ZanniMask_D.png`, `ZanniMask_weights.json`): final WotR positions in Blender space, UVs rescaled to the MaskBottom rect so they map onto `ZanniMask_D.png`. Import with Forward Y, Up Z.

### Fix 2: extruded brow ridge + fully rigid mask (2026-11-26)

- In game (CC, rigid-skinned version): the mask's **brow ridge jutted forward** like a shelf. Cause: the RT -> WotR move used **per-vertex bone deltas**. Brow verts weighted to `L/R_eyebrow` moved 17 mm further forward than their neighbours, because WotR's eyebrow bones sit further forward relative to `Head_ADJ` than RT's. The skin fix alone (weights to Head_ADJ) did not undo the move.
- **Lesson: for a hard prop, move it as one block (one bone delta), never per vertex.** Per-vertex bone deltas are right for skin (face, neck), wrong for rigid shells.
- `convert_mask.py` RIGID (default): all weights `Head_ADJ` 1.0 (log: `bones={'Head_ADJ': 784}`), move = Head_ADJ delta only, then the 20 mm forward offset + local push. Clearance raised 2 -> 4 mm (faces move with blinks/expressions under a rigid mask). Push max 6.5 mm, 2 passes. Side render: smooth brow like the RT original.

### Trickster mythic mask (2026-11-26)

- `Mythic/Trickster/TricksterVisual/Trickster_Progression.jbp`: level 1 `Trickster_1_Visual`, level 7 `Trickster_2_Visual` (`BlueprintClassAdditionalVisualSettings`, `CommonSettings.m_EquipmentEntities`): `KEE_Accesories_MythicTrickster_Saturation` (outfit part on Pelvis, Layer 50) + **`KEE_Goggles_GogglesMaskTrickster`** (`ecb9eaa4b6ec4d4ea9a0d36986c22ee1`, race dependent; elf male `ee_gogglesmasktrickster_m_el.ee` `83beb29c5191d574f8a1c672cff184da`).
- The Trickster mask = **`MaskGoggles` (0x40000) mesh + mesh-less `Head` texture, Layer 200**. Not a beard (MaskBottom).
- `KingmakerEquipmentEntity.GetLinks(gender, race)`: `m_RaceDependentArrays[(int)race]` (`Race.Human = 0`, `Race.Elf = 1`), falls back to `m_MaleArray`/`m_FemaleArray` if that entry is empty. Fields are public, no cache.
- Done in `ZanniMask.cs`:
  - A) beard EE `HideBodyParts = Brows | MaskGoggles` (side effect: also hides real goggles items while the Zanni beard is worn).
  - B) `EE_TricksterMask_ZanniMask_M_EL` (`7d2e64b1c9a84f0bb3e5c1d8a2f90e46`, **never change it**): `Instantiate` of the customised beard EE, Layer 200, registered; the KEE's `m_RaceDependentArrays[1].MaleArray` is replaced by it in the `BlueprintsCache.Init` postfix. Same MaskBottom type as the beard, so beard + Trickster gives one mesh. The Trickster face paint (Head texture) is dropped for elf males.
- Built (`BUILDMOD result=Success`) and **installed 2026-11-26** (identical to the build, still enabled + active). **Not yet checked in game.** Backups: `ZanniMask_backups/content_before_fullrigid`, `installed_before_fullrigid`.
- Expected extra log lines: `EE_TricksterMask_ZanniMask_M_EL Layer=200 Hide=Brows, MaskGoggles` and `Trickster mask elf male: 83beb29c5191d574f8a1c672cff184da -> 7d2e64b1c9a84f0bb3e5c1d8a2f90e46`.

### Eyes opened slightly (2026-11-27)

- In game (fully rigid version): brows fine, but the mask's **eyes looked completely shut**. The sculpt has **no eye hole**: each eye is a recessed pocket, and in bind pose the upper-lid verts reach 4 mm below the eye centre, the lower-lid verts 2 mm above it (the lids overlap). In RT, lid animation opened them.
- `convert_mask.py --eye-open DEG` (default **12**): before any move, in RT space, lid verts rotate around their eye centre (`L/R_eye` bind position) about X: upper lid up by `DEG * w(eyelish_top)`, lower lid down by `DEG * w(eyelish_bottom)` (RT weights; normals rotated too). 68 verts.
- Preview `Tools/eye_open_preview.py` -> `Tools/check/eye_open_variants.png` (0/10/20/30 deg): 10 = narrow open slit, 20 = almond, 30 = wide and stretched.
- Built (`BUILDMOD result=Success`), OBJ export refreshed, **installed 2026-11-27** (identical to the build, enabled + active). **Not yet checked in game.** Backups `ZanniMask_backups/content_before_eyeopen`, `installed_before_eyeopen`.

### Shaky brows: texture de-block (2026-11-27)

- In game, eyes fine, but the brows looked **shaky**, also visible in `eye_open_variants.png`. Not geometry: an untextured close-up (`Tools/brow_closeup.py`, Workbench) shows a smooth brow. Cause: the **RT 1024 sheet is DXT-compressed**, so the painted brow line is made of 4x4-pixel block steps; the 1.75x Lanczos enlargement kept them (and WotR recompresses).
- `convert_mask.py` now de-blocks `_D` (RGB) and `_N` (G, B, A) by default: enlarge 4x bicubic, 2 passes `cv2.bilateralFilter(sigmaColor 24, sigmaSpace 6)`, shrink with INTER_AREA. Stronger (36, 9) smeared the paint. `--no-deblock` = old Lanczos path. Needs `opencv-python-headless` in the venv. Mesh unchanged (byte-identical `.bytes`).
- Before/after: `Tools/deblock_compare.py` -> `Tools/check/deblock_compare.png` (cleaner brow strokes, no block noise on the gold centre piece and horns). The painted brow stroke itself is still a slightly wavy shape: a straighter one would need hand repainting of `ZanniMask_D.png`.
- Built (`BUILDMOD result=Success`), OBJ refreshed. **Not installed when written (game running).** Backups `ZanniMask_backups/content_before_deblock`.

### Item "Nocturne's mask" in the Rogue starting kit (2026-11-27)

- Game code: `LevelUpHelper.AddStartingItems` (called by `LevelUpController` at character creation, not for pregens, only main character / custom companions) gives `maxClass.StartingItems`, or the items of the first archetype with `ReplaceStartingEquipment`. Each item is added and **auto-equipped into the first free slot that accepts it**. Field: `BlueprintCharacterClass.m_StartingItems` / `BlueprintArchetype.m_StartingItems` (private `BlueprintItemReference[]`).
- `RogueClass` `299aa766dee3cbf4790da4efb8c72484` (StartingGold 411; studded leather, light crossbow, cold iron shortsword, 2 potions). Archetypes replacing the kit: `EldritchScoundrelArchetype` `57f93dd8...`, `KnifeMasterArchetype` `9e94d184...`. The other 6 use the class kit.
- `Tools/make_item.py <mod>` writes:
  - `Blueprints/NocturnesMask.jbp` (`4b8e1f0c6d2a4e7f9a3c5d1e8b0f2a64`): copy of `GooglesOfMadScientistItem` (`BlueprintItemEquipmentGlasses`), enchantments and components removed, cost 10, weight 1, icon `Content/Icon.png` (sprite, `fileid 21300000`, GUID from the `.meta`, so run after an import).
  - `Blueprints/KEE_NocturnesMask.jbp` (`9e2c7a4f1b3d4c6e8f0a2b4c6d8e0f13`): race dependent, 13 entries, only `[1]` (Elf) male = `EE_TricksterMask_ZanniMask_M_EL`. No visual for other races or females.
  - `Localization/enGB.json`: name "Nocturne's mask", neutral description.
- Icon: `Tools/render_icon.py` (headless Blender, 128x128, transparent, export OBJ + `ZanniMask_D`).
- `ZanniMask.cs` `AddRogueStartingItem()` (in the `BlueprintsCache.Init` postfix): `OnEnableWithLibrary()` on the item, then appends the item reference to `m_StartingItems` of RogueClass and the 2 archetypes (idempotent). Log: `starting items of RogueClass: +... (count 6)`.
- Build: `ZanniMask_BlueprintDirectReferences` bundle carries the icon (Texture2D + Sprite). Built and **installed 2026-11-27**; backup `ZanniMask_backups/installed_before_item`. **Not yet checked in game.**
- Only for **new** characters (character creation). Existing saves do not get it.

## 10. Open points

- In game: beard selector visible for elf males? "Beard 2" = mask. Check with the Rogue hood, without it, blinking (plate has lid/brow weights), all 5 faces.
- Mask channel meanings (`_M` R kept, A=148) are a guess.
- Ears poke through the frame sides by up to ~3 mm without the hood (the hood hides Ears).
- The mask is not hidden by "show helmet" (MaskBottom); helmets do not hide it either unless they hide MaskBottom.
- Removing the mod from a save that uses the mask: untested, assume unsafe.
