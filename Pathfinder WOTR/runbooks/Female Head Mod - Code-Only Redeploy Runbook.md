---
title: Female Head Mod - Code-Only Redeploy Runbook
game: "Pathfinder: Wrath of the Righteous"
created: 2026-12-01
tags:
  - pathfinder-wotr
  - modding
  - equipment-entity
  - character-creation
  - runbook
---

# Female Head Mod - Code-Only Redeploy Runbook

How to turn a head modelled in Blender into an extra **Human female** face in character creation (CC) **without Unity**. The mod is a plain C# DLL that the game's built-in Owlcat mod loader runs; mesh and textures are read from the mod folder at runtime. First used for Maman Brigitte (`MamanHead`, 2026-12-01).

Background and the reasons behind each step: [[Custom Head from Blender Scene - Squall Human Male Guide]] (same pipeline with Unity), [[Custom Head from External Model - Dhampir Male Guide]] (neck fit, overlay smear fix), [[Human Female Head - Code & Asset Exploration]] (female donor, atlas rects, vanilla reference dump), [[Neck Edge Alignment - Source to Target Mesh]].

> [!success] Status (2026-12-01)
> MamanHead built, installed and enabled, confirmed working in game.

> [!info] Resources
> Everything needed to run this runbook is in the folder **`Female Head Mod - resources/`** next to this note (exact copies of the files used for the working MamanHead build):
> - `tools/blender_dump.py`, `tools/convert_maman.py`: Blender dump and converter
> - `src/MamanHead.cs`, `src/MamanHead.csproj`: mod source and project
> - `ref/head.json`: vanilla `EE_Head01_F_HM` reference dump (Unity space: verts, weights, bind poses); `ref/human_f_head01.fbx` / `.blend`: the vanilla female head rig to align on in Blender
> - `mod_template/`: `OwlcatModificationManifest.json` (edit `UniqueName`/`DisplayName`), `OwlcatModificationSettings.json`, `Localization/enGB.json`
>
> Below, `RES` = that folder (`C:/Users/lndr/repos/ObsidianModdingVault/Pathfinder WOTR/runbooks/Female Head Mod - resources`). Never work inside it: copy it to a working folder first (step 4), so the vault keeps the clean reference.

## 1. Why code-only

The Unity route ([[Custom EquipmentEntity - Creation Guide]]) needs Unity 2020.3.48f1 + the WrathModificationTemplate to build asset bundles. This route needs neither:
- The loader (`OwlcatModification.ApplyInternal`) only needs `OwlcatModificationManifest.json`, `OwlcatModificationSettings.json` and the folders `Assemblies/`, `Bundles/`, `Blueprints/` (**all three must exist**, even empty: `Directory.GetFiles` throws on a missing folder). It loads every DLL in `Assemblies/` and calls the static method marked `[OwlcatModificationEnterPoint]`.
- The game ships `0Harmony.dll` in `Wrath_Data/Managed`, so patches work without bundling Harmony.
- The head EE is a runtime clone of the vanilla one anyway, so no Unity asset is needed: the mesh comes from a small binary (`MamanHead.bin`), the textures from PNGs (`Texture2D.LoadImage`). The atlas only `Graphics.Blit`s the textures, so uncompressed RGBA32 is fine.

## 2. Requirements

| What | Where (this machine) |
|---|---|
| Scripts, source, mod templates | `RES/tools`, `RES/src`, `RES/mod_template` (see Resources above) |
| Vanilla female reference dump | `RES/ref/head.json` (+ `RES/ref/human_f_head01.fbx/.blend` to align on) |
| Maman working project (example with outputs) | `C:\Users\lndr\mods\pathfinder_mods\MamanHeadMod` |
| Game | `C:\Program Files (x86)\Steam\steamapps\common\Pathfinder Second Adventure` |
| Mods folder | `%USERPROFILE%\AppData\LocalLow\Owlcat Games\Pathfinder Wrath Of The Righteous\Modifications` |
| Enabled list | `...\Pathfinder Wrath Of The Righteous\OwlcatModificationManagerSettings.json` |
| Build | dotnet SDK (8.0 used) + .NET Framework **4.7.2 targeting pack** (`C:\Program Files (x86)\Reference Assemblies\Microsoft\Framework\.NETFramework\v4.7.2`) |
| Python | numpy + Pillow (system Python 3.12) |
| Blender | the user's Blender with the MCP add-on (or run the dump script by hand) |

Resource files:

| File (in `RES`) | Role |
|---|---|
| `tools/blender_dump.py` | Run in Blender: dumps the evaluated mesh (world space) to `maman_dump.npz`, components to `comp.npy`, the texture to `maman_sheet.png`, prints a component table |
| `tools/convert_maman.py` | Converter: classify, neck ring snap, weights, UV repack, textures, `MamanHead.bin`, check OBJs |
| `src/MamanHead.cs` | Runtime: EE clone + register, mesh/texture loading, face list patch, overlay filter |
| `src/MamanHead.csproj` | net472 class library referencing the game DLLs (`Private=false`: nothing copied) |

## 3. Prepare the head in Blender

1. Load `RES/ref/human_f_head01.fbx` (or `.blend`) next to the new head and **align the head on the vanilla female head**: eyes on the vanilla eyes (±0.034, eye height Blender z ≈ 1.58), face looking along Blender -Y, metres. The neck may end anywhere near the vanilla HeadBottom bottom ring (Blender z ≈ 1.46-1.50); the converter snaps it.
2. Requirements on the object:
   - **One mesh object**, one material, **one image texture** (the converter repacks UV islands of that one sheet). Merge textures beforehand if needed.
   - The face skin must be **one connected component** with an open lower neck loop.
   - Modifiers and armature pose are fine: the dump uses the evaluated mesh. UDIM offsets are removed automatically.
3. Note what is what: face shell, eyeballs, hair, accessories.

## 4. Per-head edits

Copy the resources to a new working folder:
```bash
RES="C:/Users/lndr/repos/ObsidianModdingVault/Pathfinder WOTR/runbooks/Female Head Mod - resources"
M=C:/Users/lndr/mods/pathfinder_mods/NewHeadMod
mkdir -p $M && cp -r "$RES"/. $M/
```

**Identity** (must be unique per mod; two mods sharing an assembly name or UniqueName conflict):

| Where | What to change |
|---|---|
| `src/MamanHead.cs` | `NewEeId`: a **new** GUID (`python -c "import uuid;print(uuid.uuid4().hex)"`), **never change it after release** (saves store it); `NewEeName` (e.g. `EE_Head_<Name>_F_HM`); `namespace`; class name; the `[MamanHead]` log prefix |
| `src/MamanHead.csproj` | `AssemblyName` |
| `mod_template/OwlcatModificationManifest.json` | `UniqueName` (also the folder name in step 8), `DisplayName` |

The Content file names (`MamanHead.bin`, `MamanHead_Head_D.png`, ...) can stay as they are: each mod reads only its own folder. If you rename them, change both `convert_maman.py` (`write_set` calls and the `.bin` name) and `MamanHead.cs` (`Customize`).

**Model-specific constants in `tools/convert_maman.py`** (top of file and the classify block), taken from the component table printed by `blender_dump.py`:

| Constant | Meaning | Maman value |
|---|---|---|
| `FACE_COMP` | component id of the face skin (largest piece with the neck loop) | `172` |
| `EYE_COMPS` | component ids of the two eyeballs (side found from position) | `(17, 19)` |
| hair rule in the classify loop | how a component is recognised as hair (UV centroid) | `v < 0.17 or (u > 0.92 and v < 0.47)` |
| `SPREAD_R` | radius over which the neck snap is spread | `0.045` m |
| `prio_head` | relative texture scale of accessories vs face/eyes in the Head texture | `0.65` |

Everything else (eyelids, teeth, ornaments...) becomes "acc": part of the Head mesh, weights transferred from vanilla. If the hair has no clean UV region, classify it by component ids instead.

**Other race / sex**: donor `DonorEeId` (female human `971d4ec9ff97af447b415c8eb4c5b0b5`), `HumanRaceId` + `FemaleOptions`, and the reference `head.json` of that donor. Check the shared-list groups (Dhampir guide section 2): the getter compares the race's options **instance**, so it stays on one race.

## 5. Dump from Blender

In Blender (MCP `execute_blender_code`, or the Text editor):
```python
OBJ = "unnamed.001"   # the head object
OUT = r"C:\Users\lndr\mods\pathfinder_mods\NewHeadMod\tools"
exec(open(OUT + r"\blender_dump.py").read())
```
Read the printed component table (vertex count, UV centroid, world bounds) to set `FACE_COMP`, `EYE_COMPS` and the hair rule. It is read-only: nothing in the scene changes. The texture is saved from the image in the file (works for packed images).

## 6. Convert

```bash
M=C:/Users/lndr/mods/pathfinder_mods/NewHeadMod
cd $M && mkdir -p check && python -I tools/convert_maman.py tools/maman_dump.npz tools/comp.npy tools/maman_sheet.png ref/head.json build/Content check
```

What it does:
1. Blender world → Unity: `(x, y, z) → (-x, z, -y)`, triangle winding flipped. Unity -X = character's left = `L_*` bones.
2. **Neck ring snap**: lowest open loop of the face vs the vanilla HeadBottom bottom ring (16 verts, Unity y 1.459-1.503); each source ring vertex moves to the vanilla ring at the same angle around the ring centre, the move is spread over face vertices within `SPREAD_R` (harmonic, 600 passes). Accessories within 4 cm follow the nearest face vertex (necklaces, collars). **Hair is not moved.**
3. **Weights**: face + accessories = 4 nearest vanilla Head/HeadBottom/Ears vertices (`1/(d+3mm)^2`), lid and brow bones folded into `Face_Scale`; ring vertices = 2 nearest (vanilla neck weights); eyeballs `L_eye`/`R_eye` = 1; **hair = `Head_ADJ` 1.0** (user choice for Maman's afro: rigid on the head).
4. **UV repack**: UV islands of each part are cut from the sheet (merged when they overlap) and shelf-packed, with the largest scale that fits, into:
   - `Head` texture 684x420 → atlas Head rect `(0, 1628, 685, 420)`,
   - `Hair` texture 584x512 → atlas Hair rect `(1465, 1060, 584, 512)`.
   Colour is bled into empty texels; **alpha is kept** (cut-out below 0.3). `_N` is flat (packed `255,128,128,128`), `_M` constant `188,0,0,148` (vanilla female head means).
5. Writes `build/Content/MamanHead.bin` + 6 PNGs, and `check/check_Head.obj`, `check/check_Hair.obj` (back in Blender coords).

Maman printout (reference):
```
kinds Counter({'hair': 6188, 'face': 1163, 'acc': 895, 'eye_R': 61, 'eye_L': 61})
src ring 16 vanilla ring 16
ring move mm min 17.7 max 30.2
neck snap: 206 tris touched, flipped 0, normal turn >60deg 0, area ratio 0.39-1.74
ring residual mm 0.000
head: 12 rects, scale 0.791
hair: 12 rects, scale 0.515
part Head verts 2186 tris 3799 min [-0.09 1.442 -0.088] max [0.158 1.833 0.112] uv u 0.001-0.327 v 0.796-0.999
part Hair verts 6188 tris 8430 ...
L_eye verts mean x -0.0322 (must be negative)
```

Checks before going on:
- `flipped 0`, `ring residual 0.000`, `L_eye ... negative`.
- `area ratio` not extreme (< 0.2 or > 3 means the neck is folded: raise `SPREAD_R`).
- Head + Hair verts well below ~50000 (the merged character uses a 16-bit index buffer, 65535 max with body and clothes).
- Look at `build/Content/MamanHead_Head_D.png` / `_Hair_D.png`: every island present, face large enough.
- Import the check OBJs into a hidden `converter_check` collection (`bpy.ops.wm.obj_import(filepath=..., forward_axis='Y', up_axis='Z')`) and compare with `HB_Head01Bottom_F_HM`. Hide the hair and the source object to see the neck; restore visibility and selection afterwards.

## 7. Build the DLL

```bash
cd C:/Users/lndr/mods/pathfinder_mods/NewHeadMod/src && dotnet build -c Release -nologo
```
Output `src/bin/<AssemblyName>.dll`. Only needed when the `.cs` changed or for a new mod.

The csproj (key lines): `TargetFramework net472`, `LangVersion 7.3`, `FrameworkPathOverride` = the 4.7.2 reference assemblies, references (`Private=false`) to `Assembly-CSharp`, `0Harmony`, `Owlcat.Runtime.Core`, `UnityEngine`, `UnityEngine.CoreModule`, `UnityEngine.ImageConversionModule` from `Wrath_Data/Managed`.

## 8. Package and install (game closed)

Check the game is not running (`Get-Process | ? ProcessName -match wrath`). Then:

```bash
set -e
M=C:/Users/lndr/mods/pathfinder_mods/NewHeadMod; MOD=NewHead      # = manifest UniqueName
P=$M/package/$MOD
rm -rf $M/package; mkdir -p $P/Assemblies $P/Bundles $P/Blueprints $P/Localization $P/Content
cp $M/src/bin/*.dll $P/Assemblies/
cp $M/build/Content/* $P/Content/
cp -r $M/mod_template/. $P/          # manifest (edited in step 4), settings, Localization/enGB.json
grep -q "\"UniqueName\": \"$MOD\"" $P/OwlcatModificationManifest.json || { echo "FATAL: manifest UniqueName is not $MOD"; exit 1; }
L="$HOME/AppData/LocalLow/Owlcat Games/Pathfinder Wrath Of The Righteous"
mkdir -p "$L/Modifications" && cp -r $P "$L/Modifications/"
```

Enable: add `"<UniqueName>"` to `EnabledModifications` in `$L/OwlcatModificationManagerSettings.json`. If the file does not exist, create it:
```json
{"SourceDirectories":[],"EnabledModifications":["MamanHead","NewHead"]}
```
Edit an existing file by hand (keep the other entries) and back it up first.

Settings JSON (`mod_template/OwlcatModificationSettings.json`): keep the lists written out explicitly. `LocationList.OnAfterDeserialize` loops over `m_Guids` and `DependencyData` over `m_List`, so missing lists risk a NullReferenceException.

**Redeploy** after a converter or code change: overwrite only `Content/*` and/or `Assemblies/*.dll` in the installed folder (game closed). The EE GUID stays the same, so existing characters keep the head.

## 9. Test

1. New game or "mirror" in a throwaway save, Human female, faces list: the new face is **last** (Maman: Face 13 of 12 vanilla + 1).
2. Log:
   ```bash
   grep -n -F "[MamanHead]" "$HOME/AppData/LocalLow/Owlcat Games/Pathfinder Wrath Of The Righteous/GameLogFull.txt"
   ```
   Expected (Maman):
   ```
   patched
   MamanHead_Head mesh verts=2186 min=... bones=14
   MamanHead_Hair mesh verts=6188 min=... bones=14
   EE_Head_Maman_F_HM Layer=51 Hide=Brows, Hair
     Head mesh=MamanHead_Head tex=MamanHead_Head_D:684x420
     Hair mesh=MamanHead_Hair tex=MamanHead_Hair_D:584x512
   added to Human female face list, count=13
   ```
   Also look for `Apply modification: MamanHead`, `Missing modification`, `ApplyException`, `ERROR`.
3. In game: neck seam, haircut changes (the face must not get hair texture smeared on it), helmets, head turning, blinking.

## 10. What the runtime does (`MamanHead.cs`)

- `BlueprintsCache.Init` postfix: `TryGetResource<EquipmentEntity>(donor)`, `Instantiate`, register in `ResourcesLibrary.s_LoadedResources` under the new GUID (`RequestCounter`/`HandleCounter` = 1), then customise. `BundlesLoadService.HasLocation` postfix returns true for the new GUID (preloading).
- Mesh parts: each is built on an `Instantiate` of the donor Head `RendererPrefab` (renderers disabled, object kept active). `smr.bones` = transforms found by name, plus **placeholder child Transforms** for bones the donor renderer lacks (`L_eye`, `R_eye`); bind poses come from the `.bin` (vanilla ones from `head.json`). `Character.EnsureBones` matches by name.
- Head part: new mesh, **one** texture description without ramp (CC skin colour does not tint the face; pick a matching skin tone for the body). New `Hair` BodyPart (donor material). Removed `HeadBottom | Ears | Lashes | Eyes`. `HideBodyParts |= Hair | Brows`. `Layer = 51`.
- Textures: `LoadImage` into RGBA32; `_N`/`_M` copied into a **linear** RGBA32 texture (`new Texture2D(w, h, RGBA32, false, true)` + `SetPixels32`), so their values are not sRGB-converted.
- `CustomizationOptions.Heads` getter postfix: only when `ReferenceEquals(HumanRace.FemaleOptions, __instance)` (`HumanRace` = `0a5d473ead98b0646b94495af250fdc4`); appends the link and writes it back to `m_HeadsCache`. Brows: `DollState` range-checks `Eyebrows[headIndex]`, so the extra head simply gets no brows.
- `Character.MergeOverlays` prefix: if our Head part is in the overlay list and no other Head **mesh** is, drop every other Head-type overlay (haircuts at Layer 50 and armor coifs paint vanilla-UV textures into the Head rect).

`.bin` layout (`MHB1`, little endian): `int nBones`, per bone `string name` + 16 floats (bind pose, row-major); `int nParts`, per part `string name`, `int nv`, `nv×3` float positions, `nv×3` normals, `nv×2` uv (atlas space), `nv×4` int bone indices, `nv×4` float weights, `int nTris`, `nTris×3` int indices. Strings are `int length` + UTF-8 bytes.

## 11. Known limits / open points

- Confirmed working in game for Maman (2026-12-01). Helmets, blinking and removal from a save were not part of that check.
- No normal map from the source (flat `_N`); mask values are guesses from vanilla means.
- Hair rigid on `Head_ADJ`: long or large hair can clip shoulders, armor collars and cloaks when the head turns. No push-out from the body (no body reference dump on this machine; the Dhampir guide's push-out needs `body_*.json`).
- Eyelids: no blink weights (lid bones folded into `Face_Scale`).
- Texture resolution is limited by the atlas rects (Head 685x420, Hair 584x512 out of 2048).
- The game marks saves as modded once any mod is applied. Removing the mod from a save that uses the head is untested: assume unsafe.
