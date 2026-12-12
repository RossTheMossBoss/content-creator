"""meshfix: import and clean AI-generated 3D models (Tripo, Meshy, Hunyuan, Rodin...) in Blender 5.3, headless.

Use inside a Blender script (needs bpy), next to blendkit:

    import sys; sys.path.insert(0, r"<skill>/scripts")
    import blendkit as bk, meshfix as mf
    m = mf.import_model(r"C:\\job\\model.glb", height=1.2)    # joined, transforms applied, standing on the floor
    print(mf.report(m))                                       # what is wrong (numbers)
    orig = mf.clean(m)                                        # merge, loose bits, fragments, normals, holes, quads
    mf.decimate(m, target_faces=60000)                        # light enough for EEVEE / animation
    # When the mesh is broken or needs even topology: remesh a copy, then bake the colour back from the original.
    low = mf.remesh(mf.duplicate(m, "low"), voxel=0.01); mf.unwrap(low); mf.bake(orig, low, "DIFFUSE")

Order follows the usual clean-up guides and "How to Fix AI Generated 3D Models - Vol. 1" (YouTube O6G6taj5M14):
inspect -> remove junk and fix normals -> topology / poly count -> UVs and bake. What only a person can do well
(sculpting holes shut with the inflate brush, retopology with good edge loops for rigging, separate eyes and mouth
for a face rig) is out of scope: regenerate the part in the AI tool instead (generate parts separately = more detail).
Verified with Blender 5.3.1 on a deliberately broken test mesh: see meshfix_test.py.
"""
import bpy, bmesh, math, os
from mathutils import Matrix, Vector


def _sel(objs, active):
    """Select exactly objs and make `active` active (operators that need a selection)."""
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


def _apply_world(o):
    """Bake the object's world matrix (parents included) into the mesh: scale (1,1,1), no parent, origin at world 0."""
    mw = o.matrix_world.copy()
    o.parent = None
    o.data.transform(mw)
    o.matrix_world = Matrix.Identity(4)


# ---------------------------------------------------------------------------------------------- import
def import_model(path, name=None, height=None, floor=True, center=True):
    """Import .glb/.gltf/.obj/.fbx/.stl/.ply. All meshes are joined into one object with transforms applied
    (AI exports often arrive under a rotated, scaled empty). height: scale to this many metres tall.
    floor/center: lowest point on z=0, centred on x/y. Empties, cameras and lights from the file are removed."""
    ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".stl":
        bpy.ops.wm.stl_import(filepath=path)
    elif ext == ".ply":
        bpy.ops.wm.ply_import(filepath=path)
    else:
        raise ValueError("unsupported model format: " + ext)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("no mesh in " + path)
    for o in meshes:
        if o.data.users > 1:
            o.data = o.data.copy()           # instanced data would be transformed twice
        _apply_world(o)
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    m = meshes[0]
    if len(meshes) > 1:
        _sel(meshes, m)
        bpy.ops.object.join()
    m.name = name or os.path.splitext(os.path.basename(path))[0]
    fit(m, height=height, floor=floor, center=center)
    return m


def fit(o, height=None, floor=True, center=True):
    """Scale to `height` metres (in the mesh data, so scale stays 1) and put it on the floor, centred."""
    vs = [v.co for v in o.data.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    s = (height / max(hi.z - lo.z, 1e-9)) if height else 1.0
    off = Vector(((lo.x + hi.x) / 2 if center else 0, (lo.y + hi.y) / 2 if center else 0, lo.z if floor else 0))
    o.data.transform(Matrix.Diagonal((s, s, s, 1)) @ Matrix.Translation(-off))
    o.data.update()
    return o


def duplicate(o, name=None, hide=False):
    d = o.copy(); d.data = o.data.copy(); d.name = name or o.name + "_copy"
    for c in o.users_collection:
        c.objects.link(d)
    d.hide_render = hide; d.hide_viewport = hide
    return d


# ---------------------------------------------------------------------------------------------- inspect
def report(o, merge_dist=0.0001):
    """Numbers that say what is wrong. Same checks as the viewport's Statistics and Face Orientation overlays:
    duplicates (would merge), loose verts/edges, islands (parts), holes (boundary edges), non-manifold edges,
    faces facing inward (flipped against their neighbours), unapplied scale, tris/quads/ngons, UVs."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    tris = sum(1 for f in bm.faces if len(f.verts) == 3)
    quads = sum(1 for f in bm.faces if len(f.verts) == 4)
    dup = len(bmesh.ops.find_doubles(bm, verts=bm.verts, dist=merge_dist)["targetmap"])
    loose_v = sum(1 for v in bm.verts if not v.link_edges)
    loose_e = sum(1 for e in bm.edges if not e.link_faces)
    boundary = sum(1 for e in bm.edges if e.is_boundary)
    nonman = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    # islands by face connectivity
    seen, islands, sizes = set(), 0, []
    for f in bm.faces:
        if f.index in seen:
            continue
        islands += 1; stack = [f]; seen.add(f.index); n = 0
        while stack:
            g = stack.pop(); n += 1
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); stack.append(h)
        sizes.append(n)
    # inward faces: compare each normal with a recalculated (consistent, outward) copy
    before = [f.normal.copy() for f in bm.faces]
    bm2 = bm.copy(); bmesh.ops.remove_doubles(bm2, verts=bm2.verts, dist=merge_dist)
    flipped = 0
    if len(bm2.faces) == len(bm.faces):
        bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
        bm2.faces.ensure_lookup_table()
        flipped = sum(1 for a, f in zip(before, bm2.faces) if a.dot(f.normal) < 0)
    else:
        flipped = None                      # topology changed by the merge: count after clean() instead
    bm2.free()
    dims = o.dimensions
    r = dict(verts=len(bm.verts), faces=len(bm.faces), tris=tris, quads=quads,
             ngons=len(bm.faces) - tris - quads, duplicates=dup, loose_verts=loose_v, loose_edges=loose_e,
             islands=islands, biggest_island=max(sizes) if sizes else 0, holes_edges=boundary,
             nonmanifold_edges=nonman, inward_faces=flipped,
             scale_applied=tuple(round(s, 4) for s in o.scale) == (1.0, 1.0, 1.0) and o.parent is None,
             size_m=tuple(round(d, 3) for d in dims), uv=bool(o.data.uv_layers), materials=len(o.data.materials))
    bm.free()
    return r


# ---------------------------------------------------------------------------------------------- clean
def clean(o, merge_dist=0.0001, min_island=0.01, fill_holes=12, quads=True, shade="auto", keep_original=True):
    """One pass of the safe fixes, in order:
      1 apply transforms (scale 1, no parent)        2 merge by distance (small: keeps real detail)
      3 delete loose verts/edges                     4 delete fragments: islands under `min_island` of the faces
      5 recalculate normals outward (Shift+N)        6 fill holes up to `fill_holes` edges (F); 0 = any size
      7 triangles -> quads where clean (Alt+J)       8 shading: "auto" (smooth by angle 30 deg) / "smooth" / None
    keep_original: hide an untouched copy first (named <name>_orig) and return it, as the high-poly source for
    bake(). Returns that copy (or None)."""
    orig = duplicate(o, o.name + "_orig", hide=True) if keep_original else None
    _apply_world(o)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=merge_dist)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_edges], context="VERTS")
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES_FACES")
    bmesh.ops.dissolve_degenerate(bm, dist=merge_dist, edges=bm.edges)
    if min_island > 0 and bm.faces:
        bm.faces.ensure_lookup_table()
        total, seen, kill = len(bm.faces), set(), []
        for f in bm.faces:
            if f in seen:
                continue
            stack, isl = [f], []; seen.add(f)
            while stack:
                g = stack.pop(); isl.append(g)
                for e in g.edges:
                    for h in e.link_faces:
                        if h not in seen:
                            seen.add(h); stack.append(h)
            if len(isl) < min_island * total:
                kill += isl
        if kill:
            bmesh.ops.delete(bm, geom=kill, context="FACES")
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if fill_holes is not None and fill_holes >= 0:
        bound = [e for e in bm.edges if e.is_boundary]
        if bound:
            new = bmesh.ops.holes_fill(bm, edges=bound, sides=fill_holes)["faces"]
            if new:                                  # big caps as ngons shade badly: fan them into triangles
                bmesh.ops.triangulate(bm, faces=[f for f in new if len(f.verts) > 4])
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if quads:
        bmesh.ops.join_triangles(bm, faces=[f for f in bm.faces if len(f.verts) == 3],
                                 angle_face_threshold=math.radians(40), angle_shape_threshold=math.radians(40))
    bm.to_mesh(o.data); bm.free(); o.data.update()
    shade_mesh(o, shade)
    return orig


def shade_mesh(o, shade="auto", angle=30):
    if not shade:
        return
    for p in o.data.polygons:
        p.use_smooth = True
    if shade == "auto":
        _sel([o], o)
        try:
            bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
        except Exception:                            # older API: leave fully smooth
            pass


# ---------------------------------------------------------------------------------------------- topology / poly count
def _apply_mod(o, mod):
    _sel([o], o)
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier=mod.name)


def decimate(o, ratio=None, target_faces=None, apply=True):
    """Collapse decimate: fastest fix for props and stills; keeps UVs and texture. Too low = messy triangles.
    Give ratio (0-1) or target_faces. Rig-able in Mixamo: under ~700k faces (video above)."""
    n = len(o.data.polygons)
    if ratio is None:
        ratio = min(1.0, (target_faces or n) / max(n, 1))
    m = o.modifiers.new("decimate", "DECIMATE"); m.decimate_type = "COLLAPSE"; m.ratio = ratio
    if apply:
        _apply_mod(o, m)
    return o


def remesh(o, voxel=0.01, smooth=True, apply=True):
    """Voxel remesh: even, watertight geometry (closes holes and removes the inner double layer). Destroys UVs and
    small detail below `voxel` metres: bake colour back from the original afterwards. Start with ~1/150 of height."""
    m = o.modifiers.new("remesh", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel; m.use_smooth_shade = smooth
    if apply:
        _apply_mod(o, m)
    return o


def quadriflow(o, faces=8000, sharp=True):
    """QuadriFlow remesh (Kaizen tip): clean all-quad topology that follows the shape, unlike the voxel grid.
    Needs a watertight, manifold mesh (run clean() first). Destroys UVs like remesh()."""
    _sel([o], o)
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.quadriflow_remesh(target_faces=faces, use_preserve_sharp=sharp, use_mesh_symmetry=False)
    return o


def unwrap(o, angle=66, margin=0.004):
    """Smart UV Project (the quick option; seams + angle-based unwrap by hand is better for characters)."""
    _sel([o], o)
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], edit_object=o):
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin)
        bpy.ops.object.mode_set(mode="OBJECT")
    return o


# ---------------------------------------------------------------------------------------------- bake
def bake(high, low, kind="DIFFUSE", size=2048, extrusion=0.02, path=None, samples=8, margin=16):
    """Bake from the original (`high`) onto the cleaned/remeshed `low` (needs UVs: unwrap()), Cycles
    Selected-to-Active with a small cage extrusion. kind: DIFFUSE (colour only), EMIT (unlit/emission models),
    NORMAL (detail as a normal map), AO. Wires the result into `low`'s material and saves a PNG if path is given.
    Restores the render engine afterwards."""
    sc = bpy.context.scene
    prev_engine, prev_samples = sc.render.engine, getattr(sc.cycles, "samples", 64)
    sc.render.engine = "CYCLES"; sc.cycles.samples = samples
    try:
        sc.cycles.device = "CPU"
    except Exception:
        pass
    img = bpy.data.images.new(low.name + "_" + kind.lower(), size, size, alpha=False, float_buffer=(kind == "NORMAL"))
    if kind in ("NORMAL", "AO"):
        img.colorspace_settings.name = "Non-Color" if kind == "NORMAL" else "sRGB"
    mat = low.data.materials[0] if low.data.materials else None
    if mat is None or mat.users > 1 or mat == (high.data.materials[0] if high.data.materials else None):
        mat = bpy.data.materials.new(low.name + "_baked"); mat.use_nodes = True
        low.data.materials.clear(); low.data.materials.append(mat)
    nt = mat.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img
    for n in nt.nodes:
        n.select = False
    tex.select = True; nt.nodes.active = tex
    was_hidden = (high.hide_render, high.hide_viewport)
    high.hide_render = False; high.hide_viewport = False
    _sel([high, low], low)
    kw = dict(type=kind, use_selected_to_active=True, cage_extrusion=extrusion, margin=margin)
    if kind == "DIFFUSE":
        kw["pass_filter"] = {"COLOR"}
    bpy.ops.object.bake(**kw)
    high.hide_render, high.hide_viewport = was_hidden
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        if kind in ("DIFFUSE", "EMIT"):
            nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        elif kind == "NORMAL":
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nt.links.new(tex.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if path:
        img.filepath_raw = path; img.file_format = "PNG"; img.save()
    sc.render.engine = prev_engine
    if prev_engine == "CYCLES":
        sc.cycles.samples = prev_samples
    return img


def export_glb(o, path):
    _sel([o], o)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB")
    return path
