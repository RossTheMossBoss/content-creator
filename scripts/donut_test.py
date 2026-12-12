"""Test of the organic + scatter helpers (blendkit: subsurf, shell, solidify, color_variation, noise_bump, scatter),
after Blender Guru's Beginner Donut Tutorial (2026): a matcha donut on a cream cove.
    python -I <skill>/scripts/blend.py donut_test.py OUT_DIR
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import blendkit as bk

OUT = os.path.abspath(sys.argv[-1]) if not sys.argv[-1].endswith(".py") and sys.argv[-1] != "--" \
    else os.path.join(os.environ.get("TEMP", "."), "donut_test")
os.makedirs(OUT, exist_ok=True)

bk.reset(1080, 1350, fps=30, seconds=1, engine="EEVEE", view="AgX", look="AgX - Medium High Contrast", samples=64)
bk.cove("#F7F1E3"); bk.studio("softbox", target=(0, 0, 0.3), power=1.0)
bk.world_color("#FFFFFF", 0.5)

# dough: low-poly torus -> subdivision, uneven bake colour, pores
bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.27, major_segments=40, minor_segments=18,
                                 location=(0, 0, 0.25))
dough = bpy.context.active_object; dough.name = "dough"; dough.scale = (1, 1, 0.88)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bk.subsurf(dough, 1, 2)
dm = bk.mat("dough", "#E2B47A", rough=0.55, sheen=0.3)
bk.color_variation(dm, "#A8663A", scale=3.0, amount=0.5); bk.noise_bump(dm, scale=90, strength=0.25)
bk.assign(dough, dm)

# icing: the top of the dough as a shell with a wavy edge, thickness, smooth
icing = bk.shell(dough, lambda c: c.z > 0.25 + 0.035 * math.sin(math.atan2(c.y, c.x) * 7) + 0.01, name="icing", push=0.006)
bk.solidify(icing, 0.03, 1.0); bk.subsurf(icing, 2, 2)
im = bk.mat("icing", "#86A94B", rough=0.22, coat=0.4)
bk.color_variation(im, "#6F9440", scale=6.0, amount=0.4)
bk.assign(icing, im)

# sprinkles: a collection of capsules in brand colours, long axis on X so they lie flat when aligned
col = bpy.data.collections.new("sprinkles"); bpy.context.scene.collection.children.link(col)
for i, c in enumerate(["#F7F1E3", "#8A4A2B", "#1F3A2A", "#FFFFFF"]):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.011, depth=0.06, vertices=10, location=(0, 0, 0), rotation=(0, math.pi / 2, 0))
    sp = bpy.context.active_object; sp.name = f"sprinkle_{i}"
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)   # operator default applies location too
    bv = sp.modifiers.new("round", "BEVEL"); bv.width = 0.009; bv.segments = 4; bv.limit_method = "NONE"
    for p in sp.data.polygons: p.use_smooth = True
    bk.assign(sp, bk.mat(f"spr{i}", c, rough=0.35, coat=0.3))
    for uc in sp.users_collection: uc.objects.unlink(sp)
    col.objects.link(sp)
bk.scatter(icing, col, density=260, scale=(0.85, 1.15), seed=4, align=True, spin=True, tilt=0.15)

cam = bk.camera(lens=70, loc=(0, -3.9, 3.0), target=(0, 0, 0.2), f_stop=4.0, focus=icing)
bk.render_still(os.path.join(OUT, "donut_test.png"))
bk.save(os.path.join(OUT, "donut_test.blend"))
