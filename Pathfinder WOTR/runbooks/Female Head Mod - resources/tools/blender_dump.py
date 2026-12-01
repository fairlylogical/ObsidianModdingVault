"""Dump one Blender mesh object (evaluated: modifiers/pose applied, world space) for convert_maman.py.

Run inside Blender (Text editor, or the Blender MCP execute tool):
    OBJ = "unnamed.001"; OUT = r"C:\\path\\to\\tools"; exec(open(r"<this file>").read())
Writes OUT/maman_dump.npz, OUT/comp.npy (connected component per vertex), OUT/maman_sheet.png
(the material's first image texture), and prints a per-component table to pick face/eye ids.
"""
import bpy, numpy as np, os

o = bpy.data.objects[OBJ]
dg = bpy.context.evaluated_depsgraph_get()
oe = o.evaluated_get(dg)
me = oe.to_mesh(preserve_all_data_layers=True, depsgraph=dg)
me.calc_loop_triangles()
mw = np.array(o.matrix_world)
nv = len(me.vertices); nl = len(me.loops); nt = len(me.loop_triangles)
co = np.zeros(nv * 3, np.float32); me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
ln = np.zeros(nl * 3, np.float32)
(me.corner_normals.foreach_get("vector", ln) if hasattr(me, "corner_normals") else me.loops.foreach_get("normal", ln))
ln = ln.reshape(-1, 3) @ np.linalg.inv(mw[:3, :3])
ln /= np.linalg.norm(ln, axis=1, keepdims=True)
uv = np.zeros(nl * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv)
lv = np.zeros(nl, np.int32); me.loops.foreach_get("vertex_index", lv)
tl = np.zeros(nt * 3, np.int32); me.loop_triangles.foreach_get("loops", tl); tl = tl.reshape(-1, 3)
np.savez(os.path.join(OUT, "maman_dump.npz"), co=co, ln=ln, uv=uv, lv=lv, tl=tl)

# connected components (union-find over triangles)
par = np.arange(nv)
def f(x):
    while par[x] != x:
        par[x] = par[par[x]]; x = par[x]
    return x
for t in lv[tl]:
    a = f(t[0]); par[f(t[1])] = a; par[f(t[2])] = a
comp = np.unique([f(i) for i in range(nv)], return_inverse=True)[1]
np.save(os.path.join(OUT, "comp.npy"), comp)

uvn = uv.reshape(-1, 2) - np.floor(uv.reshape(-1, 2).min(0))
print("comp  verts  uv-centroid  world-min  world-max (Blender coords)")
for c in sorted(range(comp.max() + 1), key=lambda c: -(comp == c).sum())[:60]:
    vs = np.where(comp == c)[0]
    print(c, len(vs), uvn[np.isin(lv, vs)].mean(0).round(3), co[vs].min(0).round(3), co[vs].max(0).round(3))

img = next(n.image for n in o.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
cp = img.copy(); cp.filepath_raw = os.path.join(OUT, "maman_sheet.png"); cp.file_format = "PNG"; cp.save()
bpy.data.images.remove(cp)
oe.to_mesh_clear()
print("dumped", nv, "verts", nt, "tris; sheet", img.name, tuple(img.size))
