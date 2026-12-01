"""Convert the Blender dump of the Maman Brigitte head into MamanHead mod content.

Usage: python -I convert_maman.py <maman_dump.npz> <comp.npy> <sheet.png> <head.json> <out Content dir> [check dir]

Input dump (from Blender, world space, evaluated mesh): co, ln (corner normals), uv, lv (corner->vertex),
tl (triangle corners). comp.npy = connected component per vertex.
Output: MamanHead.bin (meshes, see read code in MamanHead.cs) + Head/Hair _D/_N/_M PNGs.
"""
import json, struct, sys, collections, pathlib
import numpy as np
from PIL import Image

DUMP, COMP, SHEET, REF, OUT = sys.argv[1:6]
CHECK = sys.argv[6] if len(sys.argv) > 6 else None
OUT = pathlib.Path(OUT); OUT.mkdir(parents=True, exist_ok=True)

FACE_COMP = 172
EYE_COMPS = (17, 19)
HEAD_RECT = (0, 1628, 685, 420)     # atlas rects, base 2048, origin bottom-left
HAIR_RECT = (1465, 1060, 584, 512)
HEAD_TEX = (684, 420)
HAIR_TEX = (584, 512)
SPREAD_R = 0.045                     # neck snap spread radius (m)

d = np.load(DUMP); comp = np.load(COMP)
co, ln, uv, lv, tl = d["co"], d["ln"], d["uv"].astype(np.float64), d["lv"], d["tl"]
uv = uv - np.floor(uv.min(0))
sheet = Image.open(SHEET).convert("RGBA")
SW, SH = sheet.size
ref = json.load(open(REF))
parts = {p["type"]: p for p in ref["parts"]}

def to_unity(a): return np.stack([-a[:, 0], a[:, 2], -a[:, 1]], 1)
P0 = to_unity(co.astype(np.float64))
LN = to_unity(ln.astype(np.float64))

# ---------- classify source vertices ----------
nvs = len(co)
kind = np.full(nvs, "acc", dtype=object)
uvc = {}
for c in range(comp.max() + 1):
    vs = np.where(comp == c)[0]
    u = uv[np.isin(lv, vs)].mean(0)
    if u[1] < 0.17 or (u[0] > 0.92 and u[1] < 0.47):
        kind[vs] = "hair"
kind[comp == FACE_COMP] = "face"
for c in EYE_COMPS:
    vs = comp == c
    # Unity L = -X (character's left)
    kind[vs] = "eye_L" if P0[vs, 0].mean() < 0 else "eye_R"
print("kinds", collections.Counter(kind.tolist()))

# ---------- welded graph helpers ----------
tris_src = lv[tl]                         # source vertex per corner
def weld_map(P, idx):
    key = {}; m = np.arange(len(P))
    for i in idx:
        m[i] = key.setdefault(tuple(np.round(P[i] * 1e4).astype(np.int64)), i)
    return m

def boundary_loops(tris, m):
    ec = collections.Counter()
    for t in tris:
        a, b, c = m[t]
        for e in ((a, b), (b, c), (c, a)):
            if e[0] != e[1]: ec[tuple(sorted(e))] += 1
    adj = collections.defaultdict(list)
    for (a, b), n in ec.items():
        if n == 1: adj[a].append(b); adj[b].append(a)
    seen, out = set(), []
    for s in adj:
        if s in seen: continue
        lp, cur = [s], s; seen.add(s)
        while True:
            nx = [x for x in adj[cur] if x not in seen]
            if not nx: break
            cur = nx[0]; seen.add(cur); lp.append(cur)
        out.append(lp)
    return out

# ---------- neck ring snap ----------
fv = np.where(kind == "face")[0]
fm = weld_map(P0, fv)
ftris = tris_src[np.isin(tris_src[:, 0], fv)]
src_ring = min(boundary_loops(ftris, fm), key=lambda l: P0[l, 1].mean())
HB = parts[536870912]
HBV = np.array(HB["vertices"]); HBT = np.array(HB["triangles"])
hm = weld_map(HBV, range(len(HBV)))
van_ring = min(boundary_loops(HBT, hm), key=lambda l: HBV[l, 1].mean())
print("src ring", len(src_ring), "vanilla ring", len(van_ring))

def ang(p, c): return np.arctan2(p[:, 0] - c[0], p[:, 2] - c[2])   # 0 = front (+z)
sc = P0[src_ring].mean(0); vc = HBV[van_ring].mean(0)
vq = HBV[van_ring]; va = ang(vq, vc); order = np.argsort(va)
va, vq = va[order], vq[order]
va_ext = np.concatenate([va - 2 * np.pi, va, va + 2 * np.pi]); vq_ext = np.concatenate([vq, vq, vq])
def van_at(a):
    return np.array([np.interp(a, va_ext, vq_ext[:, k]) for k in range(3)])

disp = {}
for i in src_ring:
    a = ang(P0[i:i + 1], sc)[0]
    disp[i] = van_at(a) - P0[i]
mv = np.array([np.linalg.norm(v) for v in disp.values()])
print("ring move mm min %.1f max %.1f" % (mv.min() * 1000, mv.max() * 1000))

# harmonic spread over the welded face graph
reps = np.unique(fm[fv])
rid = {r: k for k, r in enumerate(reps)}
nbr = [set() for _ in reps]
for t in ftris:
    a, b, c = (rid[fm[x]] for x in t)
    for x, y in ((a, b), (b, c), (c, a)):
        if x != y: nbr[x].add(y); nbr[y].add(x)
RP = P0[reps]
ring_r = np.array(sorted({rid[fm[i]] for i in src_ring}))
D = np.zeros((len(reps), 3))
for i, v in disp.items(): D[rid[fm[i]]] = v
fixed = np.zeros(len(reps), bool); fixed[ring_r] = True
dist_ring = np.min(np.linalg.norm(RP[:, None, :] - RP[ring_r][None], axis=2), axis=1)
far = dist_ring > SPREAD_R
fixed |= far
for _ in range(600):
    ND = D.copy()
    for k in np.where(~fixed)[0]:
        ND[k] = D[list(nbr[k])].mean(0)
    D = ND
P = P0.copy()
face_disp = np.zeros((len(P0), 3))
for i in fv:
    face_disp[i] = D[rid[fm[i]]]
P[fv] += face_disp[fv]
print("face verts moved >0.5mm:", int((np.linalg.norm(face_disp[fv], axis=1) > 5e-4).sum()))
def tri_n(Q, T):
    return np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]])
n0, n1 = tri_n(P0, ftris), tri_n(P, ftris)
cosang = (n0 * n1).sum(1) / (np.linalg.norm(n0, axis=1) * np.linalg.norm(n1, axis=1) + 1e-20)
area = np.linalg.norm(n1, axis=1) / (np.linalg.norm(n0, axis=1) + 1e-20)
moved = np.linalg.norm(face_disp[ftris], axis=2).max(1) > 5e-4
print("neck snap: %d tris touched, flipped %d, normal turn >60deg %d, area ratio %.2f-%.2f" % (
    moved.sum(), (cosang[moved] < 0).sum(), (cosang[moved] < 0.5).sum(), area[moved].min(), area[moved].max()))

# accessories (necklace etc.) follow the nearest face vertex, fading out 1-4 cm away from it
acc = np.where(kind == "acc")[0]
FP0 = P0[fv]
for i in acc:
    dd = np.linalg.norm(FP0 - P0[i], axis=1); j = np.argmin(dd)
    w = np.clip((0.04 - dd[j]) / 0.03, 0, 1)
    P[i] += w * face_disp[fv[j]]
ring_set = set(src_ring)
ring_all = [i for i in fv if fm[i] in {fm[r] for r in src_ring}]
res = max(np.linalg.norm(P[i] - van_at(ang(P0[i:i + 1], sc)[0])) for i in ring_all)
print("ring residual mm %.3f" % (res * 1000))

# ---------- unique output vertices ----------
nl = len(lv)
keys = {}
lmap = np.zeros(nl, int)
srcv = []
for l in range(nl):
    k = (int(lv[l]), round(uv[l, 0], 5), round(uv[l, 1], 5), tuple(np.round(LN[l], 3)))
    if k not in keys:
        keys[k] = len(srcv); srcv.append(l)
    lmap[l] = keys[k]
srcv = np.array(srcv)
ov = lv[srcv]
OP = P[ov]; ON = LN[srcv]; OUV = uv[srcv]; OK = kind[ov]
OT = lmap[tl][:, [0, 2, 1]]          # mirror X -> flip winding
print("output verts", len(ov), "tris", len(OT))

# ---------- weights ----------
bindpose = {}
for p in ref["parts"]:
    for b, m in zip(p["bones"], p["bindposes"]):
        bindpose.setdefault(b, np.array(m, dtype=np.float64))
BONES = list(parts[2048]["bones"]) + ["L_eye", "R_eye"]
BI = {b: i for i, b in enumerate(BONES)}
LIDBROW = {"L_eyelish_top", "L_eyelish_bottom", "R_eyelish_top", "R_eyelish_bottom", "L_eyebrow", "R_eyebrow"}
RV, RW = [], []
for t in (2048, 536870912, 1073741824):
    p = parts[t]
    for v, bi, bw in zip(p["vertices"], p["bone_indices"], p["bone_weights"]):
        w = collections.defaultdict(float)
        for i, x in zip(bi, bw):
            if x > 0:
                b = p["bones"][i]
                w["Face_Scale" if b in LIDBROW else b] += x
        RV.append(v); RW.append(dict(w))
RV = np.array(RV)

def top4(w):
    it = sorted(w.items(), key=lambda kv: -kv[1])[:4]
    s = sum(x for _, x in it)
    it = [(BI[b], x / s) for b, x in it]
    while len(it) < 4: it.append((0, 0.0))
    return it

def transfer(p, n=4):
    dd = np.linalg.norm(RV - p, axis=1); idx = np.argsort(dd)[:n]
    w = collections.defaultdict(float)
    for j in idx:
        f = 1.0 / (dd[j] + 0.003) ** 2
        for b, x in RW[j].items(): w[b] += f * x
    return w

# vanilla ring weights for ring vertices
van_ring_w = {}
OW = []
ring_out = set(np.where(np.isin(ov, ring_all))[0])
for k in range(len(ov)):
    kk = OK[k]
    if kk == "hair": w = {"Head_ADJ": 1.0}
    elif kk == "eye_L": w = {"L_eye": 1.0}
    elif kk == "eye_R": w = {"R_eye": 1.0}
    elif k in ring_out: w = transfer(OP[k], n=2)
    else: w = transfer(OP[k])
    OW.append(top4(w))
tot = collections.defaultdict(float)
for row in OW:
    for b, x in row: tot[BONES[b]] += x
print("weight totals", {b: round(x, 1) for b, x in tot.items() if x > 0})

# ---------- UV islands, packing, textures ----------
def islands(tri_idx):
    par = {}
    def f(x):
        while par.setdefault(x, x) != x:
            par[x] = par[par[x]]; x = par[x]
        return x
    uk = {}
    def ukey(v): return uk.setdefault((round(OUV[v, 0], 4), round(OUV[v, 1], 4)), v)
    for t in OT[tri_idx]:
        a, b, c = (ukey(v) for v in t)
        par[f(b)] = f(a); par[f(c)] = f(a)
    groups = collections.defaultdict(set)
    for t in OT[tri_idx]:
        for v in t: groups[f(ukey(v))].add(v)
    return list(groups.values())

def pack(tri_idx, W, H, name, prio):
    PAD = 3
    isl = islands(tri_idx)
    rects = []   # [x0,y0,x1,y1] sheet px (top-down), set of verts, priority
    for vs in isl:
        vs = np.array(sorted(vs)); u = OUV[vs]
        x0, x1 = u[:, 0].min() * SW, u[:, 0].max() * SW
        y0, y1 = (1 - u[:, 1].max()) * SH, (1 - u[:, 1].min()) * SH
        rects.append([x0 - PAD, y0 - PAD, x1 + PAD, y1 + PAD, set(vs.tolist()), max(prio(v) for v in vs)])
    changed = True
    while changed:       # merge overlapping rects
        changed = False
        for i in range(len(rects)):
            for j in range(i + 1, len(rects)):
                a, b = rects[i], rects[j]
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                    rects[i] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3]), a[4] | b[4], max(a[5], b[5])]
                    del rects[j]; changed = True; break
            if changed: break
    rects = [[max(0, r[0]), max(0, r[1]), min(SW, r[2]), min(SH, r[3]), r[4], r[5]] for r in rects]
    def try_pack(s):
        items = sorted(range(len(rects)), key=lambda i: -(rects[i][3] - rects[i][1]) * s * rects[i][5])
        x = y = sh = 0; pl = {}
        for i in items:
            r = rects[i]; sc = s * r[5]
            w = int(np.ceil((r[2] - r[0]) * sc)) + 1; h = int(np.ceil((r[3] - r[1]) * sc)) + 1
            if w > W or h > H: return None
            if x + w > W: x, y, sh = 0, y + sh, 0
            if y + h > H: return None
            pl[i] = (x, y, sc); x += w; sh = max(sh, h)
        return pl
    lo, hi = 0.01, 4.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if try_pack(mid): lo = mid
        else: hi = mid
    pl = try_pack(lo)
    print("%s: %d rects, scale %.3f" % (name, len(rects), lo))
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    newuv = {}
    for i, (px, py, sc) in pl.items():
        r = rects[i]
        box = tuple(int(round(v)) for v in r[:4])
        crop = sheet.crop(box)
        w = max(1, int(round((box[2] - box[0]) * sc))); h = max(1, int(round((box[3] - box[1]) * sc)))
        canvas.paste(crop.resize((w, h), Image.LANCZOS), (px, py))
        sx, sy = w / (box[2] - box[0]), h / (box[3] - box[1])
        for v in r[4]:
            cx = px + (OUV[v, 0] * SW - box[0]) * sx
            cy = py + ((1 - OUV[v, 1]) * SH - box[1]) * sy
            newuv[v] = (cx / W, 1 - cy / H)
    return canvas, newuv

tri_kind = OK[OT[:, 0]]
head_tris = np.where(tri_kind != "hair")[0]
hair_tris = np.where(tri_kind == "hair")[0]
prio_head = lambda v: 1.0 if OK[v] in ("face", "eye_L", "eye_R") else 0.65
head_img, head_uv = pack(head_tris, *HEAD_TEX, "head", prio_head)
hair_img, hair_uv = pack(hair_tris, *HAIR_TEX, "hair", lambda v: 1.0)

def bleed(img, n=6):
    """Dilate colour into empty texels (keeps alpha) so filtering has no dark fringes."""
    a = np.array(img).astype(np.float32)
    filled = a[..., 3] > 0
    rgb = a[..., :3].copy()
    for _ in range(n):
        acc = np.zeros_like(rgb); cnt = np.zeros(filled.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            m = np.roll(filled, (dy, dx), (0, 1)); c = np.roll(rgb, (dy, dx), (0, 1))
            acc += c * m[..., None]; cnt += m
        new = (~filled) & (cnt > 0)
        rgb[new] = acc[new] / cnt[new][:, None]; filled = filled | new
    a[..., :3] = rgb
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")

def write_set(img, base, size):
    img = bleed(img)
    a = np.array(img)
    print("%s alpha<77 (cut-out) %.1f%% of used texels" % (base, 100 * (a[..., 3][a[..., 3] > 0] < 77).mean()))
    img.save(OUT / (base + "_D.png"))
    n = np.zeros((size[1], size[0], 4), np.uint8); n[...] = (255, 128, 128, 128)
    Image.fromarray(n, "RGBA").save(OUT / (base + "_N.png"))
    m = np.zeros((size[1], size[0], 4), np.uint8); m[...] = (188, 0, 0, 148)
    Image.fromarray(m, "RGBA").save(OUT / (base + "_M.png"))
write_set(head_img, "MamanHead_Head", HEAD_TEX)
write_set(hair_img, "MamanHead_Hair", HAIR_TEX)

# ---------- write parts ----------
def atlas_uv(local, rect):
    x, y, w, h = rect
    return ((x + local[0] * w) / 2048.0, (y + local[1] * h) / 2048.0)

def build_part(tris, uvmap, rect):
    tv = np.unique(OT[tris]); remap = {v: i for i, v in enumerate(tv)}
    T = np.vectorize(remap.get)(OT[tris])
    U = np.array([atlas_uv(uvmap[v], rect) for v in tv])
    return tv, T, U

def wstr(f, s):
    b = s.encode("utf-8"); f.write(struct.pack("<i", len(b))); f.write(b)

with open(OUT / "MamanHead.bin", "wb") as f:
    f.write(b"MHB1")
    f.write(struct.pack("<i", len(BONES)))
    for b in BONES:
        wstr(f, b); f.write(np.asarray(bindpose[b], "<f4").reshape(16).tobytes())
    f.write(struct.pack("<i", 2))
    for name, tris, uvmap, rect in (("Head", head_tris, head_uv, HEAD_RECT), ("Hair", hair_tris, hair_uv, HAIR_RECT)):
        tv, T, U = build_part(tris, uvmap, rect)
        wstr(f, name)
        f.write(struct.pack("<i", len(tv)))
        f.write(OP[tv].astype("<f4").tobytes())
        N = ON[tv] / np.linalg.norm(ON[tv], axis=1, keepdims=True)
        f.write(N.astype("<f4").tobytes())
        f.write(U.astype("<f4").tobytes())
        f.write(np.array([[b for b, _ in OW[v]] for v in tv], "<i4").tobytes())
        f.write(np.array([[x for _, x in OW[v]] for v in tv], "<f4").tobytes())
        f.write(struct.pack("<i", len(T)))
        f.write(T.astype("<i4").tobytes())
        q = OP[tv]
        print("part %s verts %d tris %d min %s max %s uv u %.3f-%.3f v %.3f-%.3f" % (
            name, len(tv), len(T), q.min(0).round(3), q.max(0).round(3), U[:, 0].min(), U[:, 0].max(), U[:, 1].min(), U[:, 1].max()))
        if CHECK:   # OBJ back in Blender space for a visual check
            with open(pathlib.Path(CHECK) / ("check_%s.obj" % name), "w") as o:
                for p in q: o.write("v %f %f %f\n" % (-p[0], -p[2], p[1]))
                for t in T: o.write("f %d %d %d\n" % (t[0] + 1, t[2] + 1, t[1] + 1))
lt = [OW[k] for k in range(len(ov)) if any(BONES[b] == "L_eye" and x > 0 for b, x in OW[k])]
print("L_eye verts mean x %.4f (must be negative)" % OP[[k for k in range(len(ov)) if any(BONES[b] == 'L_eye' and x > 0 for b, x in OW[k])], 0].mean())
