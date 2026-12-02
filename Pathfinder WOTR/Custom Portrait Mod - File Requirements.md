---
tags:
  - wotr
  - portraits
  - reference
---
# Custom Portrait Mod - File Requirements


One folder per portrait, holding exactly three PNGs:

| File (exact name) | Width × Height (px) | Aspect | Where the game uses it | Reference file size |
|---|---|---|---|---|
| `Small.png` | **185 × 242** | ~0.76 | Party bar, initiative tracker, small UI slots | ~89 KB |
| `Medium.png` | **330 × 432** | ~0.76 | Character sheet, dialogue, inventory | ~247 KB |
| `Fulllength.png` | **692 × 1024** | ~0.68 | Character creation / full-body view | ~989 KB |

```
Portraits/
└── F-1/
    ├── Fulllength.png
    ├── Medium.png
    └── Small.png
```

## Filenames

- The names must match **exactly**, including case: `Small.png`, `Medium.png`, `Fulllength.png`.
  - Watch out: it is `Fulllength` (three `l`s, lowercase `l` in "length"). `FullLength.png` and `Fullength.png` are wrong.
- All three files should be there. If one is missing, that slot shows blank or the default in-game.
- The **folder name** is free: the game reads every subfolder of `Portraits`. This mod uses `F-1`/`M-1`. Portraits created in-game get numbered folders. Keep folder names unique and ASCII.

## File format

- **PNG** only (`.png`). Do not just rename a JPG/WebP to `.png`. Re-export it as a real PNG.
- 8 bits per channel, non-interlaced.
- **RGB and RGBA both work.** The reference mod mixes them: `Small.png` is always RGB, while some `Medium`/`Fulllength` files are RGBA. Transparency isn't needed because the UI frames the image. Use plain RGB unless you have a reason not to.

Check a file quickly (Git Bash):

```bash
file Small.png Medium.png Fulllength.png
# Small.png:      PNG image data, 185 x 242, 8-bit/color RGB, non-interlaced
# Medium.png:     PNG image data, 330 x 432, 8-bit/color RGB, non-interlaced
# Fulllength.png: PNG image data, 692 x 1024, 8-bit/color RGB, non-interlaced
```

## Image dimensions

- Use the **exact pixel sizes** in the table. All 21 portraits in the reference mod match them. The game scales other sizes, but they come out stretched or blurry because the aspect ratio is off.
- `Small` and `Medium` have roughly the same aspect ratio (~0.76), but they are **different crops** (see the framing section below). `Small` is **not** a downscaled `Medium`.
- `Fulllength` is taller (~0.68). It needs its own crop showing more of the body, not the Medium crop scaled up.
- Vanilla textures are slightly different sizes from the mod: `PlayerCleric01_Half` is **332 × 432** (= Medium) and `PlayerCleric01_Portrait` is **184 × 244** (= Small). The game accepts the mod's 330×432 / 185×242, so a couple of pixels either way doesn't matter.

## Head framing (measured from vanilla)

Source: `C:\Users\lndr\mods\pathfinder_mods\exported\portraits\Texture2D\` (`PlayerCleric01_Half.png` → Medium, `PlayerCleric01_Portrait.png` → Small). I measured these by hand on a 10 px grid, so treat them as ±3 px. They come from a single vanilla pair, so use them as targets, not hard rules.

| Landmark | Medium (330×432) px | Medium % of H | Small (185×242) px | Small % of H |
|---|---|---|---|---|
| Top of hair | y ≈ 10 | 2 % | above the frame (cropped) | < 0 % |
| Hairline / top of forehead | y ≈ 47 | 11 % | y ≈ 20 | 8 % |
| Eye line (pupils) | **y ≈ 77** | **18 %** | **y ≈ 75** | **31 %** |
| Nose tip | y ≈ 98 | 23 % | y ≈ 115 | 47 % |
| Mouth | y ≈ 112 | 26 % | y ≈ 142 | 58 % |
| Chin (jaw) | y ≈ 125–128 | 29 % | y ≈ 185–195 | ~78 % |
| Face height, hairline → chin | **≈ 80 px** | 19 % | **≈ 170 px** | 70 % |
| Pupil-to-pupil distance | **≈ 30 px** | 9 % of W | **≈ 59 px** | 32 % of W |
| Face width (cheek to cheek) | ≈ 50 px | 15 % of W | ≈ 105 px | 57 % of W |
| Face centre x | ≈ 192 (slightly right of centre) | 58 % of W | ≈ 86 (centred) | 47 % of W |

What this means:

- **Medium = head-and-torso shot.** The head is small and high in the frame: eyes at ~18 % of the height, and the face takes up only ~1/5 of the image height. Shoulders, arms and gear fill the rest. A little headroom above the hair (~10 px).
- **Small = face close-up.** About **2× the Medium zoom** (59 / 30 px between pupils). The top of the hair is cropped, the eyes sit at ~1/3 of the height, the chin is at ~3/4, and the beard and collar fill the bottom. The face is centred horizontally.
- **Making Small from Medium:** scale the Medium art up about 2×, then crop. In Medium coordinates, the Small frame covers roughly **x 149–241, y 40–162** (92 × 122 px, the same aspect as Small). Resample that region to 185×242.

Targets for a consistent set of custom portraits:

- Medium: eyes at **y ≈ 75–80**, hairline → chin **≈ 75–85 px**, about 30 px between pupils.
- Small: eyes at **y ≈ 72–78**, hairline → chin **≈ 165–180 px**, about 55–60 px between pupils, hair crown cut off by the top edge.


## Install location

Copy the portrait folder(s) into:

```
%USERPROFILE%\AppData\LocalLow\Owlcat Games\Pathfinder Wrath Of The Righteous\Portraits\
```

The final path is `...\Portraits\F-1\Small.png`. Don't nest an extra `Portraits\Portraits\` level when extracting the mod archive. In-game, the portraits show up under **Custom** in the portrait picker during character creation or when you change a portrait (Mirror of Reflections / respec).

## Checklist

- [ ] One folder per portrait, with a unique name
- [ ] `Small.png` 185×242
- [ ] `Medium.png` 330×432
- [ ] `Fulllength.png` 692×1024 (spelled `Fulllength`)
- [ ] Real PNGs, 8-bit RGB (or RGBA)
- [ ] Folder placed directly under `...\Pathfinder Wrath Of The Righteous\Portraits\`
