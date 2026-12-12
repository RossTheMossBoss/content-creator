"""blendkit: reusable scene, light, camera, material and render helpers for Blender 5.3, run headless.

Use inside a script that Blender runs (never import it in normal Python: it needs bpy):

    import sys; sys.path.insert(0, r"<skill>/scripts"); import blendkit as bk
    bk.reset(1080, 1920, fps=30, seconds=4, engine="EEVEE")
    bk.cove("#F7F1E3"); bk.studio("softbox")
    card = bk.photo_plane(r"...\\product.png", height=1.0)
    cam = bk.camera(lens=50, loc=(0, -4, 0.6), target=(0, 0, 0.5), f_stop=2.8, focus=card)
    bk.key(cam, "location", 1, (0, -4, 0.6)); bk.key(cam, "location", 120, (0, -3, 0.6), ease="EASE_IN_OUT")
    bk.render_frames(r"...\\out\\f_####.png")            # PNG sequence (alpha if transparent=True)

Run:  python -I <skill>/scripts/blend.py scene.py [args]   (finds Blender, shows errors)

Verified with Blender 5.3.1 on Windows 11.
API notes for 5.x (differs from most tutorials, which are 2.8-4.x):
  - EEVEE id is "BLENDER_EEVEE" (not BLENDER_EEVEE_NEXT); Cycles "CYCLES".
  - Animation: Actions are layered/slotted: fcurves live in action.layers[0].strips[0].channelbags[i].fcurves
    (action.fcurves is gone). keyframe_insert() still works; use _fcurves() here to set interpolation/easing.
  - Compositor: scene.compositing_node_group = bpy.data.node_groups.new(name, "CompositorNodeTree")
    (scene.node_tree is gone). 5.3 also has scene.compositor_effects (Bloom, Grain, Vignette...).
  - Video output: image_settings.media_type = "VIDEO", file_format "FFMPEG"; ffmpeg.format "MPEG4", codec "H264".
  - Sequencer: scene.sequence_editor.strips (not .sequences).
  - Images as planes is core: bpy.ops.image.import_as_mesh_planes (we build planes by hand for exact control).
"""
import bpy, math, os
from mathutils import Vector

SKILL = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------------------------------------- basics
def hex_rgb(h, alpha=None):
    """'#F7F1E3' -> linear RGB(A) tuple (Blender colours are linear; sRGB hex must be converted)."""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return tuple(lin + ([alpha] if alpha is not None else []))


def reset(w=1920, h=1080, fps=30, seconds=4.0, engine="EEVEE", transparent=False, view="AgX", look="None",
          samples=None, motion_blur=False):
    """Empty scene with render settings. engine: EEVEE (fast, default) | CYCLES (true GI, caustics, shadow catcher).
    view: "AgX" for 3D scenes (natural highlights); "Standard" when real photos/brand colours must stay exact."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.fps, r.fps_base = int(fps), 1.0
    sc.frame_start, sc.frame_end = 1, max(1, int(round(seconds * fps)))
    r.film_transparent = transparent
    r.use_motion_blur = motion_blur
    if engine.upper().startswith("CYC"):
        r.engine = "CYCLES"
        use_gpu()
        sc.cycles.samples = samples or 128
        sc.cycles.use_adaptive_sampling = True
        sc.cycles.use_denoising = True
    else:
        r.engine = "BLENDER_EEVEE"
        sc.eevee.taa_render_samples = samples or 64
        sc.eevee.use_raytracing = True          # screen-space reflections/GI: better contact and gloss
        sc.eevee.use_shadows = True
    sc.view_settings.view_transform = view
    sc.view_settings.look = look
    world = bpy.data.worlds.new("World"); sc.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = hex_rgb("#FFFFFF", 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.3
    return sc


def use_gpu():
    """Cycles on whatever graphics card is there (NVIDIA, AMD, Apple, Intel); CPU when there is none."""
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
        try:
            prefs.compute_device_type = kind                  # raises when this Blender build doesn't have it
            prefs.get_devices()
        except Exception:  # noqa
            continue
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind
            bpy.context.scene.cycles.device = "GPU"
            print("blendkit: Cycles on GPU,", kind)
            return
    print("blendkit: no supported graphics card found, rendering on the CPU")


def world_color(hexc, strength=1.0):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = hex_rgb(hexc, 1); bg.inputs["Strength"].default_value = strength


def hdri(path, strength=1.0, rotate_deg=0):
    """Environment lighting from an .hdr/.exr (e.g. a Poly Haven studio HDRI the user downloaded)."""
    nt = bpy.context.scene.world.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(path)
    mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord")
    mp.inputs["Rotation"].default_value[2] = math.radians(rotate_deg)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    bg = nt.nodes["Background"]; nt.links.new(env.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength


def link(obj):
    bpy.context.scene.collection.objects.link(obj); return obj


def look_at(obj, target):
    t = Vector(target.location if hasattr(target, "location") else target)
    d = t - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


# ---------------------------------------------------------------------------------------------- materials
def mat(name, color="#CCCCCC", rough=0.5, metal=0.0, coat=0.0, sheen=0.0, transmission=0.0, ior=1.45, emission=None,
        emission_strength=1.0, alpha=1.0):
    """Principled BSDF material. Presets: cloth (rough .9, sheen .6), ceramic (rough .15, coat .5),
    plastic (rough .35), metal (metal 1, rough .25), glass (transmission 1, rough 0)."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = hex_rgb(color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Sheen Weight"].default_value = sheen
    p.inputs["Transmission Weight"].default_value = transmission
    p.inputs["IOR"].default_value = ior
    p.inputs["Alpha"].default_value = alpha
    if emission:
        p.inputs["Emission Color"].default_value = hex_rgb(emission, 1)
        p.inputs["Emission Strength"].default_value = emission_strength
    return m


PRESETS = {"cloth": dict(rough=0.9, sheen=0.6), "ceramic": dict(rough=0.15, coat=0.5), "plastic": dict(rough=0.35),
           "metal": dict(metal=1.0, rough=0.25), "glass": dict(transmission=1.0, rough=0.0), "paper": dict(rough=0.85)}


def preset(kind, color, name=None):
    return mat(name or kind, color, **PRESETS[kind])


def assign(obj, m):
    obj.data.materials.clear(); obj.data.materials.append(m); return obj


# ---------------------------------------------------------------------------------------------- objects
def cove(color="#F7F1E3", width=30, front=10, back=2.0, height=10, curve=1.2, rough=0.8, shadow_catcher=False):
    """Seamless 'infinity' backdrop: a floor (from `front` m in front of the subject to `back` m behind it) that bends
    up in a quarter circle of radius `curve` into a wall `height` m tall, so there is no horizon line.
    Lit by studio(power=1) the floor renders at the cream's own value (#F7F1E3 -> ~(247,234,214), measured).
    shadow_catcher=True (Cycles only, with transparent=True): only the shadows render, to lay over EffectCraft."""
    prof = [(-front, 0.0), (back, 0.0)]
    for i in range(1, 17):
        a = (math.pi / 2) * i / 16
        prof.append((back + curve * math.sin(a), curve * (1 - math.cos(a))))
    prof.append((back + curve, height))
    verts, faces = [], []
    for x in (-width / 2, width / 2):
        verts += [(x, y, z) for y, z in prof]
    n = len(prof)
    faces = [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)]
    me = bpy.data.meshes.new("cove"); me.from_pydata(verts, [], faces); me.update()
    for poly in me.polygons: poly.use_smooth = True
    fl = link(bpy.data.objects.new("cove", me))
    if fl.data.polygons[0].normal.z < 0:                 # make the floor face up
        me.flip_normals()
    assign(fl, mat("cove", color, rough=rough))
    if shadow_catcher:
        fl.is_shadow_catcher = True
    return fl


def photo_plane(path, height=1.0, loc=(0, 0, 0), unlit=True, shadow=True, name=None):
    """A real photo/cut-out PNG as a plane, standing up, bottom edge at loc z. unlit=True: the pixels render exactly
    as in the file (emission, use with view='Standard') - right for brand product photos. Casts a shadow from alpha."""
    img = bpy.data.images.load(path, check_existing=True)
    w, h = img.size
    bpy.ops.mesh.primitive_plane_add(size=1, location=(loc[0], loc[1], loc[2] + height / 2))
    pl = bpy.context.active_object; pl.name = name or os.path.basename(path)
    pl.scale = (height * w / h, height, 1)
    pl.rotation_euler = (math.radians(90), 0, 0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    m = bpy.data.materials.new("photo_" + pl.name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = img; tex.interpolation = "Cubic"
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    if unlit:
        sh = nt.nodes.new("ShaderNodeEmission"); nt.links.new(tex.outputs["Color"], sh.inputs["Color"])
    else:
        sh = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(tex.outputs["Color"], sh.inputs["Base Color"])
        sh.inputs["Roughness"].default_value = 0.8
    nt.links.new(tex.outputs["Alpha"], mix.inputs["Fac"])
    nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(sh.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m.surface_render_method = "DITHERED"         # EEVEE: correct alpha-cut shadows
    assign(pl, m)
    pl.visible_shadow = shadow
    return pl


def box(size=(1, 1, 1), loc=(0, 0, 0), m=None, bevel=0.02, name="box"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)   # keep the origin at the box centre
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 3
    bpy.ops.object.shade_smooth()
    if m: assign(o, m)
    return o


def text3d(s, font=None, size=1.0, extrude=0.08, bevel=0.01, m=None, loc=(0, 0, 0), align="CENTER", name="text"):
    """Extruded 3D text standing up (facing -Y, the default camera side). font: a .ttf/.otf path
    (a variable font loads its default instance)."""
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size; cu.extrude = extrude; cu.bevel_depth = bevel; cu.bevel_resolution = 4
    cu.align_x = align; cu.align_y = "BOTTOM_BASELINE"
    o = link(bpy.data.objects.new(name, cu)); o.location = loc; o.rotation_euler = (math.radians(90), 0, 0)
    if m: o.data.materials.append(m)
    return o


# ---------------------------------------------------------------------------------------------- lights
def area(name, loc, target=(0, 0, 0.5), power=300, size=2.0, color="#FFFFFF", shape="RECTANGLE", spread=180):
    ld = bpy.data.lights.new(name, "AREA"); ld.energy = power; ld.size = size; ld.color = hex_rgb(color)
    ld.shape = shape; ld.spread = math.radians(spread)
    o = link(bpy.data.objects.new(name, ld)); o.location = loc; look_at(o, target); return o


def studio(kind="softbox", target=(0, 0, 0.5), power=1.0, warm="#FFF1E0", cool="#E8F0FF"):
    """Lighting rigs (watts calibrated 2026-12-10 so power=1 renders a cream cove at its own colour in view "Standard"):
    softbox: one big soft key above-front-left + a low fill + a rim from behind-right. Calm product look.
    three_point: classic key/fill/rim, harder key. rim: dark mood, only edges lit (logo reveals)."""
    if kind == "softbox":
        return [area("key", (-2.2, -2.4, 3.0), target, 120 * power, 3.0, warm),
                area("fill", (2.6, -2.0, 1.0), target, 24 * power, 3.0, cool),
                area("rim", (1.8, 2.2, 2.4), target, 70 * power, 1.2, "#FFFFFF")]
    if kind == "three_point":
        return [area("key", (-2.5, -2.5, 2.5), target, 100 * power, 0.8, warm),
                area("fill", (2.5, -2.5, 1.5), target, 30 * power, 2.0, cool),
                area("rim", (0.5, 2.5, 2.5), target, 100 * power, 0.6)]
    if kind == "rim":
        return [area("rimL", (-2.5, 1.5, 1.5), target, 140 * power, 0.5, cool),
                area("rimR", (2.5, 1.5, 1.5), target, 140 * power, 0.5, warm)]
    raise ValueError(kind)


def sun(angle_deg=(50, 0, 30), strength=3.0, softness_deg=8, color="#FFF4E5"):
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = strength; ld.angle = math.radians(softness_deg); ld.color = hex_rgb(color)
    o = link(bpy.data.objects.new("sun", ld)); o.rotation_euler = [math.radians(a) for a in angle_deg]; return o


# ---------------------------------------------------------------------------------------------- camera
def camera(lens=50, loc=(0, -5, 1), target=(0, 0, 0.5), f_stop=None, focus=None, name="cam"):
    """lens: 24-35 wide/dynamic, 50 natural, 85-135 product/portrait (flatter, less distortion).
    f_stop: 1.4-2.8 = shallow depth of field (needs focus = an object or a distance in m); None = all sharp."""
    cd = bpy.data.cameras.new(name); cd.lens = lens
    o = link(bpy.data.objects.new(name, cd)); o.location = loc; look_at(o, target)
    bpy.context.scene.camera = o
    if f_stop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = f_stop
        if isinstance(focus, (int, float)): cd.dof.focus_distance = focus
        elif focus is not None: cd.dof.focus_object = focus
    return o


def target_empty(loc=(0, 0, 0.5), name="aim"):
    e = link(bpy.data.objects.new(name, None)); e.location = loc; return e


def track(cam, target):
    """Keep the camera pointed at an object (an empty you can animate) during any move."""
    c = cam.constraints.new("TRACK_TO"); c.target = target; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"; return c


def orbit(cam, center=(0, 0, 0.5), radius=4.0, height=1.0, a0=-20, a1=20, f0=1, f1=None, ease="EASE_IN_OUT"):
    """Camera circles the subject from angle a0 to a1 (degrees; 0 = in front, on -Y), keyed every 4 frames."""
    f1 = f1 or bpy.context.scene.frame_end
    aim = target_empty(center); track(cam, aim)
    n = max(2, (f1 - f0) // 4)
    for i in range(n + 1):
        t = i / n
        e = t * t * (3 - 2 * t) if ease == "EASE_IN_OUT" else t
        a = math.radians(a0 + (a1 - a0) * e)
        cam.location = (center[0] + radius * math.sin(a), center[1] - radius * math.cos(a), center[2] + height)
        cam.keyframe_insert("location", frame=int(round(f0 + (f1 - f0) * t)))
    linear(cam)
    return aim


# ---------------------------------------------------------------------------------------------- animation
def _fcurves(obj):
    """All F-curves of an object's action (Blender 5 layered actions)."""
    ad = obj.animation_data
    if not ad or not ad.action: return []
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out


def key(obj, path, frame, value=None, interp="BEZIER", ease="AUTO", index=-1):
    """Set a value and key it. interp: BEZIER (smooth), LINEAR, CONSTANT (hold), BACK (overshoot), ELASTIC,
    BOUNCE, SINE, CUBIC, EXPO... ease: AUTO | EASE_IN | EASE_OUT | EASE_IN_OUT (for the segment AFTER this key)."""
    if value is not None:
        setattr(obj, path, value)
    obj.keyframe_insert(path, frame=frame, index=index)
    for fc in _fcurves(obj):
        if fc.data_path == path:
            for kp in fc.keyframe_points:
                if abs(kp.co.x - frame) < 0.01:
                    kp.interpolation = interp; kp.easing = ease
    return obj


def linear(obj):
    for fc in _fcurves(obj):
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"


def loop(obj):
    """Make the animation cycle forever (seamless loops for reels/backgrounds)."""
    for fc in _fcurves(obj):
        fc.modifiers.new("CYCLES")


def pop_in(obj, frame, dur=12, overshoot=True):
    """Scale 0 -> full with a back-ease overshoot (the 3D twin of EK.spring)."""
    s = tuple(obj.scale)
    obj.scale = (0, 0, 0); key(obj, "scale", frame - 1, interp="CONSTANT")
    obj.scale = (0, 0, 0); key(obj, "scale", frame, interp="BACK" if overshoot else "BEZIER", ease="EASE_OUT")
    obj.scale = s; key(obj, "scale", frame + dur)


def fly_in(obj, frame, offset=(0, 0, 3), dur=18, spin_deg=0, interp="BACK"):
    """Arrive from loc+offset (with an optional spin) and land on its current place: 3D card deal."""
    end, rot = tuple(obj.location), tuple(obj.rotation_euler)
    obj.location = tuple(e + o for e, o in zip(end, offset)); obj.rotation_euler = (rot[0], rot[1], rot[2] + math.radians(spin_deg))
    key(obj, "location", frame, interp=interp, ease="EASE_OUT"); key(obj, "rotation_euler", frame, interp="BEZIER", ease="EASE_OUT")
    obj.location, obj.rotation_euler = end, rot
    key(obj, "location", frame + dur); key(obj, "rotation_euler", frame + dur)


def turntable(obj, frames=None, turns=1.0):
    """Rotate an object around Z at constant speed (loopable product spin)."""
    f0, f1 = bpy.context.scene.frame_start, frames or bpy.context.scene.frame_end
    obj.rotation_euler[2] = 0; key(obj, "rotation_euler", f0, interp="LINEAR", index=2)
    obj.rotation_euler[2] = math.radians(360 * turns); key(obj, "rotation_euler", f1 + 1, interp="LINEAR", index=2)


# ---------------------------------------------------------------------------------------------- physics
def rigid(obj, active=True, mass=1.0, bounce=0.2, friction=0.6, shape="CONVEX_HULL"):
    """Rigid body: active objects fall and collide; passive ones (floor, cove: shape="MESH") stay put.
    Headless Blender does NOT simulate during render: call simulate() after building the scene (verified)."""
    bpy.context.view_layer.objects.active = obj; obj.select_set(True)
    bpy.ops.rigidbody.object_add(type="ACTIVE" if active else "PASSIVE")
    rb = obj.rigid_body; rb.mass = mass; rb.restitution = bounce; rb.friction = friction; rb.collision_shape = shape
    obj.select_set(False)
    return rb


def simulate():
    """Run rigid-body / cloth caches by stepping through every frame once, then go back to the start.
    Required before render_* in background mode, or physics objects stay frozen where they were placed."""
    sc = bpy.context.scene
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
    sc.frame_set(sc.frame_start)


def cloth(obj, quality=6, pin_group=None, stiffness=15):
    """Cloth on a subdivided plane (draped reveal cloth, flags). Colliders need .modifiers.new('c','COLLISION')."""
    m = obj.modifiers.new("cloth", "CLOTH"); s = m.settings
    s.quality = quality; s.tension_stiffness = stiffness; s.compression_stiffness = stiffness; s.bending_stiffness = 0.5
    if pin_group: s.vertex_group_mass = pin_group
    return m


# ---------------------------------------------------------------------------------------------- organic + scatter
# From Blender Guru's Beginner Donut Tutorial (2026, youtube z-Xl9tGqH14): subdivision for soft shapes, a solidified
# shell for a layer on top (icing), procedural colour variation and bump so nothing looks CG-clean, and geometry-node
# scattering for many small objects (sprinkles). Verified 2026-12-11 in scripts/donut_test.py.
def subsurf(obj, levels=2, render_levels=None):
    """Subdivision Surface: low-poly cage -> smooth organic shape. Shade smooth too."""
    m = obj.modifiers.new("subsurf", "SUBSURF"); m.levels = levels; m.render_levels = render_levels or levels
    for p in obj.data.polygons: p.use_smooth = True
    return m


def solidify(obj, thickness=0.02, offset=1.0):
    """Give a surface thickness (icing, a label, a paper card with an edge). offset 1 = grows outward."""
    m = obj.modifiers.new("solidify", "SOLIDIFY"); m.thickness = thickness; m.offset = offset
    m.use_even_offset = True
    return m


def shell(obj, keep, name="shell", push=0.004):
    """Copy the faces of obj where keep(face_centre_in_world_space) is True as a new object, pushed out along the normals:
    the base of a layer that sits on the surface (icing on the top half of a donut, snow on a roof).
    Add solidify() + subsurf() on it."""
    import bmesh
    me = obj.data.copy(); o = link(bpy.data.objects.new(name, me)); o.matrix_world = obj.matrix_world.copy()
    bm = bmesh.new(); bm.from_mesh(me)
    mw = obj.matrix_world
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(mw @ f.calc_center_median())], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    for v in bm.verts: v.co += v.normal * push
    bm.to_mesh(me); bm.free()
    o.modifiers.clear()
    return o


def color_variation(m, color2, scale=4.0, amount=0.6, detail=4):
    """Blend a second colour in with low-frequency noise (baked edges, uneven dye): kills the flat CG look."""
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    base = tuple(p.inputs["Base Color"].default_value)
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])   # same scale on any shape
    ramp = nt.nodes.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
    el[0].position, el[1].position = 0.5 - amount / 2, 0.5 + amount / 2
    el[0].color = base; el[1].color = hex_rgb(color2, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return m


def noise_bump(m, scale=60.0, strength=0.15, detail=8, distance=0.02):
    """Fine procedural bump (dough pores, paper fibre, matte plastic). Chains with an existing Normal input."""
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = detail
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    if p.inputs["Normal"].is_linked:
        nt.links.new(p.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    nt.links.new(nz.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def _exclude(col):
    """Exclude a collection from the view layer (the checkbox in the outliner): not rendered, still instanceable."""
    def walk(lc):
        if lc.collection == col:
            lc.exclude = True; return True
        return any(walk(c) for c in lc.children)
    if col not in list(bpy.context.scene.collection.children_recursive):
        bpy.context.scene.collection.children.link(col)
    walk(bpy.context.view_layer.layer_collection)


def scatter(target, source, density=300.0, scale=(0.8, 1.2), seed=0, align=True, spin=True, tilt=0.0,
            mask=None, name="scatter"):
    """Geometry Nodes scatter: instances of `source` (an object, or a collection = picks a random child per point,
    e.g. sprinkles in several colours) over the faces of `target`, `density` per square metre.
    align: lie along the surface normal; spin: random turn around the normal; tilt: extra random tilt (radians).
    mask: a vertex-group name on target (painted 1 = scatter, 0 = none). Returns the modifier.
    The sources are moved out of the view layer (an excluded collection), so only the instances render. Hiding a
    source with hide_render would hide its instances too (seen 2026-12-11). Instances stay instances (fast)."""
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes.new; L = ng.links.new
    gi = N("NodeGroupInput"); go = N("NodeGroupOutput")
    dist = N("GeometryNodeDistributePointsOnFaces"); dist.distribute_method = "RANDOM"
    dist.inputs["Density"].default_value = density; dist.inputs["Seed"].default_value = seed
    L(gi.outputs[0], dist.inputs["Mesh"])
    if mask:
        na = N("GeometryNodeInputNamedAttribute"); na.data_type = "FLOAT"; na.inputs["Name"].default_value = mask
        cmp = N("FunctionNodeCompare"); cmp.data_type = "FLOAT"; cmp.operation = "GREATER_THAN"
        cmp.inputs[1].default_value = 0.5
        L(na.outputs["Attribute"], cmp.inputs[0]); L(cmp.outputs[0], dist.inputs["Selection"])
    inst = N("GeometryNodeInstanceOnPoints")
    L(dist.outputs["Points"], inst.inputs["Points"])
    if isinstance(source, bpy.types.Collection):
        ci = N("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = source
        ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
        ci.transform_space = "ORIGINAL"
        L(ci.outputs[0], inst.inputs["Instance"]); inst.inputs["Pick Instance"].default_value = True
        ri = N("FunctionNodeRandomValue"); ri.data_type = "INT"; ri.inputs["Min"].default_value = 0
        ri.inputs["Max"].default_value = max(0, len(source.all_objects) - 1); ri.inputs["Seed"].default_value = seed + 7
        L(ri.outputs[0] if ri.outputs[0].enabled else ri.outputs["Value"], inst.inputs["Instance Index"])
        _exclude(source)
    else:
        oi = N("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = source; oi.transform_space = "ORIGINAL"
        L(oi.outputs["Geometry"], inst.inputs["Instance"])
        hold = bpy.data.collections.get("scatter_sources") or bpy.data.collections.new("scatter_sources")
        if hold not in list(bpy.context.scene.collection.children_recursive):
            bpy.context.scene.collection.children.link(hold)
        for uc in list(source.users_collection): uc.objects.unlink(source)
        hold.objects.link(source); _exclude(hold)
    # rotation: surface normal, then a random turn around the local normal and an optional tilt
    rv = N("FunctionNodeRandomValue"); rv.data_type = "FLOAT_VECTOR"; rv.inputs["Seed"].default_value = seed + 3
    rv.inputs[0].default_value = (-tilt, -tilt, 0.0)
    rv.inputs[1].default_value = (tilt, tilt, 2 * math.pi if spin else 0.0)
    vec_out = [o for o in rv.outputs if o.type == "VECTOR"][0]
    e2r = N("FunctionNodeEulerToRotation"); L(vec_out, e2r.inputs[0])
    if align:
        rr = N("FunctionNodeRotateRotation"); rr.rotation_space = "LOCAL"
        L(dist.outputs["Rotation"], rr.inputs["Rotation"]); L(e2r.outputs[0], rr.inputs["Rotate By"])
        L(rr.outputs[0], inst.inputs["Rotation"])
    else:
        L(e2r.outputs[0], inst.inputs["Rotation"])
    rs = N("FunctionNodeRandomValue"); rs.data_type = "FLOAT"; rs.inputs["Seed"].default_value = seed + 5
    fin = [i for i in rs.inputs if i.type == "VALUE" and i.enabled]
    fin[0].default_value, fin[1].default_value = scale
    fout = [o for o in rs.outputs if o.type == "VALUE" and o.enabled][0]
    L(fout, inst.inputs["Scale"])
    join = N("GeometryNodeJoinGeometry")
    L(gi.outputs[0], join.inputs[0]); L(inst.outputs["Instances"], join.inputs[0]); L(join.outputs[0], go.inputs[0])
    mod = target.modifiers.new(name, "NODES"); mod.node_group = ng
    return mod


# ---------------------------------------------------------------------------------------------- props + shot tools
# From three tip videos studied 2026-12-11 (CG Boost "100+ Tips to Boost Modeling", Bryson McBee "Beginner Blender 3D
# Tips", Kaizen "34 Blender Tips in 12 Minutes"): only what works headless and helps an ad. Tested in props_test.py.
def lathe(profile, name="lathe", steps=64, m=None, smooth=True):
    """Round objects from a side profile, like a potter's wheel (Screw modifier around Z): teacup, mug, saucer,
    teapot body, vase, jar. profile = [(radius, z), ...] in metres, going up the OUTSIDE then back down the INSIDE
    for a wall with thickness (end at radius 0 to close the bottom). Origin at the base centre."""
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((r, 0.0, z)) for r, z in profile]
    for a, b in zip(vs, vs[1:]):
        bm.edges.new((a, b))
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    sc = o.modifiers.new("lathe", "SCREW"); sc.axis = "Z"; sc.angle = 2 * math.pi
    sc.steps = steps; sc.render_steps = steps; sc.use_merge_vertices = True; sc.merge_threshold = 0.0005
    sc.use_normal_calculate = True; sc.use_smooth_shade = smooth
    if m: o.data.materials.append(m)
    return o


def bevel_hard(obj, width=0.01, segments=3, angle=30):
    """Hard-surface finish: bevel only the sharp edges (angle limit) + harden normals + weighted normals,
    so flat faces stay flat and edges catch a highlight (boxes, tins, signs)."""
    b = obj.modifiers.new("bevel", "BEVEL"); b.width = width; b.segments = segments
    b.limit_method = "ANGLE"; b.angle_limit = math.radians(angle); b.harden_normals = True
    w = obj.modifiers.new("weighted", "WEIGHTED_NORMAL"); w.keep_sharp = True
    for p in obj.data.polygons: p.use_smooth = True
    return b


def ring(objs, radius=1.5, center=(0, 0, 0), face_out=True, name="ring"):
    """Arrange objects (e.g. 8 product photo planes) evenly on a circle, parented to an empty you can spin
    (turntable(empty) / key its rotation) for a carousel shot. Photo planes face outward."""
    e = target_empty(center, name)
    n = len(objs)
    for i, o in enumerate(objs):                       # local to the empty; no parent-inverse (a new empty's
        a = 2 * math.pi * i / n                        # matrix_world is not updated yet, seen 2026-12-11)
        o.parent = e; o.matrix_parent_inverse.identity()
        o.location = (radius * math.sin(a), -radius * math.cos(a), o.location[2] - center[2])
        if face_out:
            o.rotation_euler = (o.rotation_euler[0], o.rotation_euler[1], a)
    return e


def squash(obj, frame, amount=0.18, dur=8):
    """Cartoon squash-and-stretch landing on props (keys scale around the origin: put it at the base).
    Volume kept: z shrinks by amount, x/y grow. Not on the real product photo (it would distort the product)."""
    a = amount
    key(obj, "scale", frame - 2, (1 - a / 3, 1 - a / 3, 1 + a / 2))
    key(obj, "scale", frame, (1 + a / 2, 1 + a / 2, 1 - a))
    key(obj, "scale", frame + dur // 2, (1 - a / 6, 1 - a / 6, 1 + a / 4))
    key(obj, "scale", frame + dur, (1, 1, 1))


def kelvin(k):
    """Colour temperature -> RGB (Tanner Helland's fit, 1000-40000 K). 2700 tungsten, 3200 warm lamp,
    4000 neutral-warm, 5600 daylight, 6500 overcast, 8000+ blue shade. Use: light.data.color = kelvin(3200)."""
    t = k / 100.0
    r = 255 if t <= 66 else 329.698727446 * ((t - 60) ** -0.1332047592)
    g = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * ((t - 60) ** -0.0755148492)
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307)
    c = [min(255, max(0, v)) / 255.0 for v in (r, g, b)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)   # sRGB -> linear


def bubble_mat(name="bubble", thickness=480):
    """Soap-bubble / iridescent film (Principled thin film, 4.2+): glass with rainbow fringes. Steam bubbles,
    a glossy sticker, a dreamy end-card prop."""
    m = mat(name, "#FFFFFF", rough=0.0, transmission=1.0, ior=1.33)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Thin Film Thickness"].default_value = thickness; p.inputs["Thin Film IOR"].default_value = 1.33
    if hasattr(m, "use_raytrace_refraction"):          # EEVEE: see through it instead of a grey disc
        m.use_raytrace_refraction = True
    if hasattr(m, "thickness_mode"):
        m.thickness_mode = "SLAB"                      # a thin film, not a solid glass ball
    return m


def animate_noise(m, speed=0.02):
    """Make every Noise texture in material m move over time (4D noise, W driven by the frame): shimmer, steam,
    flowing liquid, a living background. No keyframes needed."""
    n = 0
    for nd in m.node_tree.nodes:
        if nd.bl_idname == "ShaderNodeTexNoise":
            nd.noise_dimensions = "4D"
            d = nd.inputs["W"].driver_add("default_value").driver
            d.type = "SCRIPTED"; d.expression = f"frame*{speed}"
            n += 1
    return n


def cuts(shots):
    """Several cameras in one render: shots = [(frame, camera), ...]. Timeline markers bound to cameras, so
    render_frames() switches camera on those frames (one Blender render = a whole edited sequence).
    For a still at frame f, render_still(path, f) picks the right camera too."""
    sc = bpy.context.scene
    for f, cam in shots:
        mk = sc.timeline_markers.new(f"cam_{f}", frame=f); mk.camera = cam
    sc.camera = shots[0][1]


def clay(on=True, color="#D9D4CC"):
    """Clay render: one matte material on everything (view-layer material override). For checking light and form,
    or as a deliberate look. Photo planes turn grey too: switch it off for the final."""
    vl = bpy.context.view_layer
    vl.material_override = mat("clay", color, rough=0.8) if on else None


def region(x0, y0, x1, y1):
    """Render only part of the frame (0-1 from bottom-left), for fast checks of one detail."""
    r = bpy.context.scene.render
    r.use_border = True; r.use_crop_to_border = True
    r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = x0, y0, x1, y1


# ---------------------------------------------------------------------------------------------- post + output
# Finishing (grain, vignette, glow, colour) is done in EffectCraft, where it is verified (effectcraft-effects.md).
# Blender 5.3's scene.compositor_effects.new(name, effect) wants a node-group pointer, not an enum: not used here.


def render_still(path, frame=1):
    sc = bpy.context.scene; sc.frame_set(frame)
    sc.render.image_settings.media_type = "IMAGE"; sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA" if sc.render.film_transparent else "RGB"
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def render_frames(pattern, f0=None, f1=None):
    """PNG sequence, e.g. r'...\frames\f_####.png' -> f_0001.png... The bridge to EffectCraft: EK.seq(first_png, x, y).
    RGBA when reset(transparent=True); with cove(shadow_catcher=True) under Cycles the shadows come through too."""
    sc = bpy.context.scene
    if f0: sc.frame_start = f0
    if f1: sc.frame_end = f1
    sc.render.image_settings.media_type = "IMAGE"; sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA" if sc.render.film_transparent else "RGB"
    sc.render.filepath = pattern
    bpy.ops.render.render(animation=True)


def render_mp4(path, crf="HIGH"):
    """H.264 MP4 straight from Blender (no alpha). For alpha use render_frames."""
    sc = bpy.context.scene; im = sc.render.image_settings
    im.media_type = "VIDEO"; im.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"; sc.render.ffmpeg.constant_rate_factor = crf
    sc.render.ffmpeg.audio_codec = "NONE"
    sc.render.filepath = path
    bpy.ops.render.render(animation=True)


def save(path):
    """Keep the .blend so the user can open the scene in Blender and tweak it by hand."""
    bpy.ops.wm.save_as_mainfile(filepath=path)
