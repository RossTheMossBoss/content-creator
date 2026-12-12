"""Test for meshfix.py: build a deliberately broken 'AI export', round-trip it through GLB, clean it, decimate it,
remesh + bake, and render a before/after sheet.
    python -I <skill>/scripts/blend.py meshfix_test.py OUT_DIR
Sheet columns: 1 broken (face orientation: blue out, red in) | 2 cleaned (orientation) | 3 original texture |
4 voxel remesh + colour baked back from the original."""
import sys, os, math, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import blendkit as bk, meshfix as mf

OUT = os.path.abspath(sys.argv[-1]) if sys.argv[-1] not in ("--",) and not sys.argv[-1].endswith(".py") else os.path.join(os.environ.get("TEMP", "."), "meshfix_test")
os.makedirs(OUT, exist_ok=True)
random.seed(3)

# ---- 1. a broken model, as an AI tool might export it
bk.reset(1600, 520, fps=30, seconds=1, engine="EEVEE", view="Standard", samples=32)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1.0)
s = bpy.context.active_object; s.name = "ai_model"
grid = bpy.data.images.new("grid", 1024, 1024); grid.generated_type = "COLOR_GRID"
mt = bpy.data.materials.new("tex"); mt.use_nodes = True
tx = mt.node_tree.nodes.new("ShaderNodeTexImage"); tx.image = grid
mt.node_tree.links.new(tx.outputs["Color"], mt.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
s.data.materials.append(mt)
bm = bmesh.new(); bm.from_mesh(s.data); bm.faces.ensure_lookup_table()
# two holes: one small (2 faces), one 3x3 patch (12 boundary edges), both on the front (-y) side
def face_at(ring, seg): return bm.faces[ring * 64 + seg] if ring * 64 + seg < len(bm.faces) else None
kill = {face_at(14, 48), face_at(14, 49)} | {face_at(r, c) for r in (18, 19, 20) for c in (44, 45, 46)}
bmesh.ops.delete(bm, geom=[f for f in kill if f], context="FACES")
bmesh.ops.triangulate(bm, faces=bm.faces)                                         # AI exports are all triangles
bmesh.ops.reverse_faces(bm, faces=random.sample(list(bm.faces), len(bm.faces) // 3))  # a third face inward
bmesh.ops.split_edges(bm, edges=bm.edges)                                         # every vertex duplicated
for k in range(5):                                                                # floating fragments
    r = bmesh.ops.create_cube(bm, size=0.06)
    bmesh.ops.translate(bm, verts=r["verts"], vec=Vector((random.uniform(-1.6, 1.6), random.uniform(-0.3, 0.3), random.uniform(-1.2, 1.2))))
bm.to_mesh(s.data); bm.free()
holder = bpy.data.objects.new("Armature_root", None); bk.link(holder)              # cm export: scale 0.01, Y-up
holder.scale = (0.01, 0.01, 0.01); holder.rotation_euler = (math.radians(90), 0, 0)
s.parent = holder; s.scale = (100, 100, 100)
glb = os.path.join(OUT, "broken.glb")
for o in bpy.context.view_layer.objects: o.select_set(o in (s, holder))
bpy.ops.export_scene.gltf(filepath=glb, use_selection=True, export_format="GLB")

# ---- 2. fresh scene, import it like a downloaded model
bk.reset(1600, 520, fps=30, seconds=1, engine="EEVEE", view="Standard", samples=32)
m = mf.import_model(glb, name="model", height=1.4)
bm = bmesh.new(); bm.from_mesh(m.data)                                            # loose verts/edges (glTF drops them)
for k in range(20):
    bm.verts.new((random.uniform(-0.7, 0.7), random.uniform(-0.7, 0.7), random.uniform(0, 1.4)))
a, b = bm.verts.new((0.9, 0, 0.2)), bm.verts.new((1.0, 0, 0.3)); bm.edges.new((a, b))
bm.to_mesh(m.data); bm.free()
res = {"import": mf.report(m)}

orig = mf.clean(m)
res["clean"] = mf.report(m)
dec = mf.decimate(mf.duplicate(m, "decimated"), ratio=0.4)
res["decimate_0.4"] = {k: mf.report(dec)[k] for k in ("faces", "holes_edges", "inward_faces")}
bpy.data.objects.remove(dec, do_unlink=True)
low = mf.remesh(mf.duplicate(m, "low"), voxel=0.02)
mf.unwrap(low)
mf.bake(orig, low, "DIFFUSE", size=1024, path=os.path.join(OUT, "low_baked_color.png"))
res["remesh_0.02"] = {k: mf.report(low)[k] for k in ("faces", "quads", "holes_edges", "inward_faces", "islands", "uv")}
print("MESHFIX_REPORT " + json.dumps(res))

# ---- 3. before/after sheet
def orient_mat():
    om = bpy.data.materials.new("orient"); om.use_nodes = True; nt = om.node_tree; nt.nodes.clear()
    g = nt.nodes.new("ShaderNodeNewGeometry"); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
    mx.inputs["A"].default_value = (0.15, 0.35, 1.0, 1); mx.inputs["B"].default_value = (1.0, 0.12, 0.1, 1)
    em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(g.outputs["Backfacing"], mx.inputs["Factor"]); nt.links.new(mx.outputs["Result"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"]); om.use_backface_culling = False
    return om
om = orient_mat()
broken_view = mf.duplicate(orig, "broken_view"); broken_view.hide_render = False; broken_view.hide_viewport = False
clean_view = mf.duplicate(m, "clean_view")
for o in (broken_view, clean_view):
    o.data.materials.clear(); o.data.materials.append(om)
tex_view = mf.duplicate(orig, "tex_view"); tex_view.hide_render = False; tex_view.hide_viewport = False
for o, x in ((broken_view, -3.3), (clean_view, -1.1), (tex_view, 1.1), (low, 3.3)):
    o.location = (x, 0, 0)
m.hide_render = True; orig.hide_render = True
bk.world_color("#FFFFFF", 0.8); bk.studio("softbox", target=(0, 0, 0.7))
cam = bk.camera(lens=50, loc=(0, -9.0, 0.7), target=(0, 0, 0.7))
cam.data.type = "ORTHO"; cam.data.ortho_scale = 9.0
bk.render_still(os.path.join(OUT, "meshfix_sheet.png"))
bk.save(os.path.join(OUT, "meshfix_test.blend"))
