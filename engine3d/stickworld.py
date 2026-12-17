"""Blender (bpy) scene kit for DarkPsychologi 3D stickman videos.

Builds: Cycles render setup, wet night ground, engraved watermark wall, city backdrop,
street lamps, fog volume, rain, and mocap-driven stick figures (capsule limbs + ball head).
"""
import math, os
import numpy as np
import bpy
from mathutils import Vector, Quaternion
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
TEX_DIR = '/tmp/stickworld_tex'


def reset(fps=30, res=(1080, 1920), samples=40):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 3
    sc.cycles.diffuse_bounces = 1
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.cycles.volume_bounces = 0
    sc.cycles.transparent_max_bounces = 6
    sc.cycles.volume_step_rate = 4.0
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.fps = fps
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.5
    sc.render.use_persistent_data = True
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 94
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.cycles.film_exposure = 1.0
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.006, 0.009, 0.018, 1); bg.inputs[1].default_value = 1.0
    return sc


# ---------------- materials ----------------
def mat_principled(name, color, rough=0.5, metal=0.0, emit=None, emit_strength=0.0, spec=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = emit_strength
    return m


def mat_emission(name, color, strength, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = strength
    if alpha < 1:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs[0].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
    else:
        nt.links.new(em.outputs[0], out.inputs[0])
    return m


def img_tex_node(nt, path, noncolor=False):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(path)
    if noncolor:
        n.image.colorspace_settings.name = 'Non-Color'
    return n


FOG = {'density': 0.03, 'color': (0.04, 0.062, 0.11), 'strength': 1.0}


def fogify(m):
    """cheap atmospheric depth: blend the surface toward a glowing fog colour by camera distance."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    if not out.inputs['Surface'].links:
        return m
    src = out.inputs['Surface'].links[0].from_socket
    cam = nt.nodes.new('ShaderNodeCameraData')
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = -FOG['density']
    ex = nt.nodes.new('ShaderNodeMath'); ex.operation = 'EXPONENT'
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(cam.outputs['View Distance'], mul.inputs[0]); nt.links.new(mul.outputs[0], ex.inputs[0]); nt.links.new(ex.outputs[0], inv.inputs[1])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*FOG['color'], 1); em.inputs[1].default_value = FOG['strength']
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(inv.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


def fogify_all(skip=('RainMat', 'Bulb')):
    for m in bpy.data.materials:
        if m.use_nodes and not any(m.name.startswith(k) for k in skip):
            fogify(m)
    w = bpy.context.scene.world.node_tree.nodes['Background']
    w.inputs[0].default_value = (*FOG['color'], 1); w.inputs[1].default_value = FOG['strength']


# ---------------- procedural textures (PIL) ----------------
def make_wall_textures(text='DarkPsychologi', w=4096, h=1280, seed=3, font_px=120, brick=(256, 96), tag='wall', base=(62, 64, 70), ink=(30, 32, 37)):
    os.makedirs(TEX_DIR, exist_ok=True)
    rng = np.random.default_rng(seed)
    col = Image.new('RGB', (w, h), (58, 60, 66)); hgt = Image.new('L', (w, h), 200)
    dc, dh = ImageDraw.Draw(col), ImageDraw.Draw(hgt)
    bw, bh = brick
    for row in range(h // bh + 1):
        for i in range(-1, w // bw + 2):
            x = i * bw + (row % 2) * bw // 2; y = row * bh
            v = int(rng.integers(-14, 14))
            dc.rectangle([x + 5, y + 5, x + bw - 5, y + bh - 5], fill=(base[0] + v, base[1] + v, base[2] + v))
            dh.rectangle([x + 5, y + 5, x + bw - 5, y + bh - 5], fill=int(215 + rng.integers(-12, 12)))
    # mortar lines are the darker gaps already; add grime noise
    noise = (rng.random((h // 8, w // 8)) * 40).astype('uint8')
    ni = Image.fromarray(noise).resize((w, h), Image.BILINEAR)
    col = Image.composite(col, Image.new('RGB', (w, h), (30, 32, 36)), ni.point(lambda p: 255 - p))
    # engraved text: carved into the height map, slightly darker in colour (reads ~0.27 opacity)
    font = ImageFont.truetype(FONT, font_px)
    tw = dc.textlength(text, font=font)
    tx, ty = (w - tw) / 2, h * 0.5 - font_px * 0.62
    mask = Image.new('L', (w, h), 0); ImageDraw.Draw(mask).text((tx, ty), text, font=font, fill=255)
    hgt.paste(120, (0, 0), mask)
    hgt = hgt.filter(ImageFilter.GaussianBlur(2))
    dark = Image.new('RGB', (w, h), ink)
    col = Image.composite(dark, col, mask.point(lambda p: int(p * 0.55)))
    col.save(f'{TEX_DIR}/{tag}_col.png'); hgt.save(f'{TEX_DIR}/{tag}_h.png')
    return f'{TEX_DIR}/{tag}_col.png', f'{TEX_DIR}/{tag}_h.png'


def make_window_texture(seed, w=512, h=1024):
    os.makedirs(TEX_DIR, exist_ok=True)
    rng = np.random.default_rng(seed)
    im = Image.new('RGB', (w, h), (0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(24, h - 40, 64):
        for x in range(20, w - 40, 56):
            if rng.random() < 0.3:
                c = (255, int(160 + rng.random() * 60), int(80 + rng.random() * 50))
                k = 0.5 + rng.random() * 0.5
                d.rectangle([x, y, x + 32, y + 40], fill=tuple(int(v * k) for v in c))
            else:
                d.rectangle([x, y, x + 32, y + 40], fill=(10, 13, 20))
    p = f'{TEX_DIR}/win_{seed}.png'; im.save(p); return p


# ---------------- set pieces ----------------
def add_box(name, size, loc, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    o.data.materials.append(mat); return o


def wet_ground(size=80):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0)); g = bpy.context.object; g.name = 'Ground'
    m = bpy.data.materials.new('WetGround'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.03, 0.033, 0.04, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 3
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.42; ramp.color_ramp.elements[0].color = (0.16, 0.16, 0.16, 1)
    ramp.color_ramp.elements[1].position = 0.6; ramp.color_ramp.elements[1].color = (0.42, 0.42, 0.42, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Roughness'])
    # paving tiles as a faint bump
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.2
    br.inputs['Mortar Size'].default_value = 0.01
    nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.3
    nt.links.new(br.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    g.data.materials.append(m); return g


def wm_wall(loc, width=14, height=4.4, rot_z=0.0, tex=None, cap=True):
    cp, hp = tex or make_wall_textures()
    m = bpy.data.materials.new('WallWM'); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = 0.85
    ci = img_tex_node(nt, cp); hi = img_tex_node(nt, hp, True)
    nt.links.new(ci.outputs['Color'], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; bump.inputs['Distance'].default_value = 0.02
    nt.links.new(hi.outputs['Color'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(math.pi / 2, 0, rot_z))
    o = bpy.context.object; o.name = 'WMWall'; o.scale = (width, height, 1); o.data.materials.append(m)
    # thickness/cap so it reads as a real wall
    if cap:
        add_box('WallCap', (width + 0.2, 0.5, 0.18), (loc[0], loc[1] + 0.2, loc[2] + height / 2 + 0.09), mat_principled('Cap', (0.03, 0.032, 0.036), 0.7))
    return o


def city(seed=1, n=10, y0=16):
    rng = np.random.default_rng(seed)
    for i in range(n):
        w, h, d = 4 + rng.random() * 5, 9 + rng.random() * 16, 5
        x = -22 + i * 4.8 + rng.random() * 1.5
        y = y0 + rng.random() * 8
        p = make_window_texture(seed * 100 + i)
        m = bpy.data.materials.new(f'Bld{i}'); m.use_nodes = True; nt = m.node_tree
        b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.012, 0.013, 0.017, 1); b.inputs['Roughness'].default_value = 0.9
        tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (w / 6, h / 12, 1)
        ti = img_tex_node(nt, p)
        nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], ti.inputs['Vector'])
        nt.links.new(ti.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.2
        add_box(f'Bld{i}', (w, d, h), (x, y, h / 2), m)


def street_lamp(x, y, power=350, h=4.2, color=(1.0, 0.62, 0.32)):
    pm = mat_principled('Pole', (0.01, 0.01, 0.012), 0.4, 0.7)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=h, location=(x, y, h / 2)); bpy.context.object.data.materials.append(pm)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(x, y, h + 0.05))
    bpy.context.object.data.materials.append(mat_emission('Bulb', color, 25))
    bpy.ops.object.light_add(type='POINT', location=(x, y, h - 0.1))
    L = bpy.context.object.data; L.energy = power; L.color = color; L.shadow_soft_size = 0.15
    return bpy.context.object


def fog(size=(50, 50, 14), density=0.02, color=(0.55, 0.65, 0.85)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 6, size[2] / 2)); o = bpy.context.object; o.name = 'Fog'; o.scale = size
    m = bpy.data.materials.new('FogVol'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); v = nt.nodes.new('ShaderNodeVolumePrincipled')
    v.inputs['Density'].default_value = density; v.inputs['Color'].default_value = (*color, 1); v.inputs['Anisotropy'].default_value = 0.35
    nt.links.new(v.outputs[0], out.inputs['Volume']); o.data.materials.append(m)
    o.visible_shadow = False
    return o


def rain(frames, fps, area=(-10, 10, -3.0, 12), n=9000, speed=9.0, seed=5):
    rng = np.random.default_rng(seed)
    H = speed * frames / fps + 8
    xs = rng.uniform(area[0], area[1], n); ys = rng.uniform(area[2], area[3], n); zs = rng.uniform(0, H, n)
    L, Wd = 0.22, 0.0035
    verts, faces = [], []
    for i in range(n):
        x, y, z = xs[i], ys[i], zs[i]
        k = len(verts)
        verts += [(x - Wd, y, z), (x + Wd, y, z), (x + Wd + 0.02, y, z + L), (x - Wd + 0.02, y, z + L)]
        faces.append((k, k + 1, k + 2, k + 3))
    me = bpy.data.meshes.new('Rain'); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new('Rain', me); bpy.context.collection.objects.link(o)
    o.data.materials.append(mat_emission('RainMat', (0.6, 0.7, 0.9), 0.5))
    o.visible_shadow = False
    o.location.z = 0; o.keyframe_insert('location', index=2, frame=0)
    o.location.z = -speed * frames / fps; o.keyframe_insert('location', index=2, frame=frames)
    _linear(o)
    return o


def _linear(o):
    ad = o.animation_data
    if not ad or not ad.action:
        return
    try:
        fcs = ad.action.fcurves
    except AttributeError:  # Blender 5 layered actions
        fcs = [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'


# ---------------- stick figures ----------------
SEGS = [('LeftUpLeg', 'LeftLeg', 1), ('LeftLeg', 'LeftFoot', 1), ('LeftFoot', 'LeftToeBase', 0.9),
        ('RightUpLeg', 'RightLeg', 1), ('RightLeg', 'RightFoot', 1), ('RightFoot', 'RightToeBase', 0.9),
        ('LeftUpLeg', 'RightUpLeg', 1.1), ('Hips', 'Spine1', 1.35), ('Spine1', 'Neck1', 1.35), ('Neck1', 'Head', 0.9),
        ('Neck', 'LeftArm', 0.9), ('Neck', 'RightArm', 0.9),
        ('LeftArm', 'LeftForeArm', 1), ('LeftForeArm', 'LeftHand', 0.95), ('LeftHand', 'LeftHandIndex1', 0.9),
        ('RightArm', 'RightForeArm', 1), ('RightForeArm', 'RightHand', 0.95), ('RightHand', 'RightHandIndex1', 0.9)]
JOINTS = ['LeftLeg', 'LeftFoot', 'RightLeg', 'RightFoot', 'LeftUpLeg', 'RightUpLeg', 'Hips', 'Spine1', 'Neck1', 'Neck',
          'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'LeftHand', 'RightHand', 'LeftToeBase', 'RightToeBase',
          'LeftHandIndex1', 'RightHandIndex1', 'Head']

_UNIT = {}


def _unit_meshes():
    if not _UNIT:
        bpy.ops.mesh.primitive_cylinder_add(radius=1, depth=2, vertices=20)
        c = bpy.context.object; _UNIT['cyl'] = c.data; bpy.data.objects.remove(c)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=14)
        s = bpy.context.object
        for p in s.data.polygons:
            p.use_smooth = True
        _UNIT['sph'] = s.data; bpy.data.objects.remove(s)
        for p in _UNIT['cyl'].polygons:
            p.use_smooth = True
    return _UNIT


# classic stickman: one torso line, legs from one pelvis point, arms from one shoulder point, big round head
CSEGS = [('Pelvis', 'KneeL', 1), ('KneeL', 'AnkleL', 1), ('AnkleL', 'ToeL', 0.9), ('Pelvis', 'KneeR', 1), ('KneeR', 'AnkleR', 1), ('AnkleR', 'ToeR', 0.9),
         ('Pelvis', 'Chest', 1.05), ('Chest', 'NeckTop', 1.05), ('Shoulder', 'ElbowL', 1), ('ElbowL', 'WristL', 1),
         ('Shoulder', 'ElbowR', 1), ('ElbowR', 'WristR', 1)]
CJOINTS = ['Pelvis', 'KneeL', 'AnkleL', 'KneeR', 'AnkleR', 'Chest', 'NeckTop', 'Shoulder', 'ElbowL', 'ElbowR', 'WristL', 'WristR', 'ToeL', 'ToeR']


def classic(P, names, head_r=0.14, gap=0.03):
    ix = {n: i for i, n in enumerate(names)}
    g = lambda n: P[:, ix[n]]
    nk = g('Neck1'); hd = g('Head_End'); d = hd - nk; d /= np.linalg.norm(d, axis=-1, keepdims=True)
    V = {'Pelvis': g('Hips'), 'KneeL': g('LeftLeg'), 'AnkleL': g('LeftFoot'), 'ToeL': g('LeftToeBase'),
         'KneeR': g('RightLeg'), 'AnkleR': g('RightFoot'), 'ToeR': g('RightToeBase'),
         'Chest': g('Spine1'), 'NeckTop': nk, 'Shoulder': 0.3 * g('Spine1') + 0.7 * g('Neck'),
         'ElbowL': g('LeftForeArm'), 'WristL': g('LeftHand') + 0.5 * (g('LeftHandIndex1') - g('LeftHand')),
         'ElbowR': g('RightForeArm'), 'WristR': g('RightHand') + 0.5 * (g('RightHandIndex1') - g('RightHand')),
         'Head': nk, 'Head_End': nk + d * (gap + head_r) * 4 / 3, 'SideL': g('LeftArm'), 'SideR': g('RightArm')}
    n2 = list(V.keys())
    return np.stack([V[k] for k in n2], 1), n2


FACE_SKIN = {'hero': (255, 255, 255), 'crowd': (128, 135, 148)}


def make_face(expr, skin=(255, 255, 255), ink=(8, 8, 10), tag='f'):
    """comic face painted on an equirect texture; UV-sphere front (-Y) is u=0.25, v=0.5."""
    os.makedirs(TEX_DIR, exist_ok=True)
    S = 2; Wt, Ht = 1024 * S, 512 * S
    im = Image.new('RGB', (Wt, Ht), skin); d = ImageDraw.Draw(im)
    k = Wt / (2 * math.pi)
    FS = 1.4  # feature scale (bigger = more readable at small sizes)
    X = lambda th: Wt * 0.25 + th * k * FS
    Y = lambda ph: Ht * 0.5 - ph * k * FS
    lw = int(0.05 * k * FS)

    def dot(th, ph, r, ry=None):
        ry = ry or r
        d.ellipse([X(th) - r * k * FS, Y(ph) - ry * k * FS, X(th) + r * k * FS, Y(ph) + ry * k * FS], fill=ink)

    def line(pts, w=lw, col=ink):
        P = [(X(a), Y(b)) for a, b in pts]
        d.line(P, fill=col, width=w, joint='curve')
        for p in (P[0], P[-1]):
            d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=col)

    def arc(cx, cy, wdt, bend, n=16):  # bend>0 smile, <0 frown
        return [(cx + wdt * (i / n * 2 - 1), cy + bend * (1 - (i / n * 2 - 1) ** 2)) for i in range(n + 1)]

    E = 0.29
    if expr == 'worried':
        for s_ in (-1, 1):
            dot(s_ * E, 0.10, 0.085, 0.1)
            line([(s_ * 0.14, 0.40), (s_ * 0.44, 0.30)])
        line([(-0.18 + 0.36 * i / 12, -0.33 + 0.035 * math.sin(i * 1.6)) for i in range(13)])
        dp = [(0.66, 0.5), (0.6, 0.3), (0.64, 0.22), (0.72, 0.3)]
        d.polygon([(X(a), Y(b)) for a, b in dp], fill=(150, 205, 255))
        d.ellipse([X(0.60), Y(0.31), X(0.725), Y(0.19)], fill=(150, 205, 255))
    elif expr == 'sad':
        for s_ in (-1, 1):
            dot(s_ * E, 0.02, 0.07, 0.08)
            line([(s_ * 0.13, 0.30), (s_ * 0.42, 0.22)])
        line(arc(0, -0.36, 0.17, 0.06))
    elif expr == 'judge':
        for s_ in (-1, 1):
            line([(s_ * 0.17, 0.08), (s_ * 0.41, 0.10)], w=int(lw * 1.4))
            line([(s_ * 0.12, 0.22), (s_ * 0.45, 0.36)], w=int(lw * 1.2))
        line([(-0.16, -0.32), (0.10, -0.32), (0.19, -0.27)])
    elif expr == 'phone':
        for s_ in (-1, 1):
            dot(s_ * E, -0.04, 0.06, 0.07)
            line([(s_ * 0.15, 0.24), (s_ * 0.42, 0.24)])
        line([(-0.08, -0.38), (0.08, -0.38)])
    elif expr == 'shock':
        for s_ in (-1, 1):
            dot(s_ * E, 0.12, 0.095, 0.11)
            line([(s_ * 0.14, 0.42), (s_ * 0.44, 0.40)])
        d.ellipse([X(-0.07), Y(-0.22), X(0.07), Y(-0.42)], fill=ink)
    elif expr == 'smile':
        for s_ in (-1, 1):
            line(arc(s_ * E, 0.08, 0.08, 0.05))
        line(arc(0, -0.36, 0.2, -0.1)[::-1])
    else:
        for s_ in (-1, 1):
            dot(s_ * E, 0.08, 0.07, 0.08)
        line([(-0.12, -0.32), (0.12, -0.32)])
    im = im.resize((Wt // S, Ht // S), Image.LANCZOS)
    p = f'{TEX_DIR}/face_{tag}_{expr}.png'; im.save(p); return p


def face_mat(name, expr, skin, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = strength
    ti = img_tex_node(nt, make_face(expr, skin, tag=name)); ti.interpolation = 'Cubic'
    nt.links.new(ti.outputs['Color'], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
    return m


def flat_mat(name, color, strength):
    """unlit, poster-flat look (like a drawn stickman placed in a 3D world)."""
    return mat_emission(name, color, strength)


def stick_figure(name, P, names, mat, r=0.034, head_r=0.115, frame0=1, step=1, segs=None, joints=None, head_mat=None):
    """P: [N, J, 3] world joint positions (Blender coords). Creates keyed capsule limbs + ball head."""
    U = _unit_meshes()
    ix = {n: i for i, n in enumerate(names)}
    col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(col)
    objs = []
    for a, b, k in (segs or SEGS):
        o = bpy.data.objects.new(f'{name}_{a}_{b}', U['cyl']); col.objects.link(o)
        objs.append(('seg', o, ix[a], ix[b], r * k))
    for j in (joints or JOINTS):
        o = bpy.data.objects.new(f'{name}_j_{j}', U['sph']); col.objects.link(o)
        rr = r * (1.35 if j in ('Hips', 'Spine1', 'Neck1') and not segs else 1.0) * (1.0 if 'Index' not in j else 0.9)
        objs.append(('jnt', o, ix[j], None, rr))
    hd = bpy.data.objects.new(f'{name}_head', U['sph']); col.objects.link(hd)
    objs.append(('head', hd, ix['Head'], ix['Head_End'], head_r))
    # per-object material via object-linked slot so figures can differ
    for kind, o, *_ in objs:
        if len(o.material_slots) == 0:
            o.data.materials.append(None)
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = head_mat if (kind == 'head' and head_mat) else mat
    z = Vector((0, 0, 1))
    N = P.shape[0]
    for f in range(0, N, step):
        fr = frame0 + f
        for kind, o, ia, ib, rr in objs:
            pa = Vector(P[f, ia])
            if kind == 'seg':
                pb = Vector(P[f, ib]); d = pb - pa; L = max(d.length, 1e-4)
                o.location = (pa + pb) / 2; o.rotation_mode = 'QUATERNION'
                o.rotation_quaternion = z.rotation_difference(d.normalized()); o.scale = (rr, rr, L / 2)
                o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_quaternion', frame=fr); o.keyframe_insert('scale', frame=fr)
            elif kind == 'jnt':
                o.location = pa; o.scale = (rr, rr, rr); o.keyframe_insert('location', frame=fr)
                if f == 0:
                    o.keyframe_insert('scale', frame=fr)
            else:
                pe = Vector(P[f, ib]); c = pa + (pe - pa) * 0.75
                o.location = c; o.scale = (rr, rr, rr * 1.08); o.keyframe_insert('location', frame=fr)
                if 'SideL' in ix:
                    up = (pe - pa).normalized(); side = Vector(P[f, ix['SideL']]) - Vector(P[f, ix['SideR']])
                    fwd = side.cross(up).normalized(); Yl = -fwd; Xl = Yl.cross(up).normalized(); Zl = Xl.cross(Yl)
                    from mathutils import Matrix
                    o.rotation_mode = 'QUATERNION'
                    o.rotation_quaternion = Matrix((Xl, Yl, Zl)).transposed().to_quaternion()
                    o.keyframe_insert('rotation_quaternion', frame=fr)
                if f == 0:
                    o.keyframe_insert('scale', frame=fr)
    for _, o, *_ in objs:
        o.visible_shadow = True
    return col


def camera(lens=40, fstop=2.2):
    bpy.ops.object.camera_add(); cam = bpy.context.object; cam.data.lens = lens
    cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24 * 16 / 9 * 0.75
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop
    bpy.context.scene.camera = cam
    return cam


def key_camera(cam, frames_pos, frames_look, frames_focus, frame0=1):
    """lists of (x,y,z) per frame; aims the camera with a quaternion each frame."""
    for f, (p, l, fd) in enumerate(zip(frames_pos, frames_look, frames_focus)):
        cam.location = p
        d = Vector(l) - Vector(p)
        cam.rotation_mode = 'QUATERNION'
        cam.rotation_quaternion = d.to_track_quat('-Z', 'Y')
        cam.data.dof.focus_distance = fd
        cam.keyframe_insert('location', frame=frame0 + f); cam.keyframe_insert('rotation_quaternion', frame=frame0 + f)
        cam.data.keyframe_insert('dof.focus_distance', frame=frame0 + f)


def _tube(verts, faces, a, b, ra, rb, sides=7):
    a, b = Vector(a), Vector(b); d = (b - a).normalized()
    t = d.orthogonal().normalized(); u = d.cross(t)
    k = len(verts)
    for i in range(sides):
        ang = 2 * math.pi * i / sides; o = t * math.cos(ang) + u * math.sin(ang)
        verts.append(tuple(a + o * ra)); verts.append(tuple(b + o * rb))
    for i in range(sides):
        j = (i + 1) % sides
        faces.append((k + 2 * i, k + 2 * j, k + 2 * j + 1, k + 2 * i + 1))


def bare_tree(name, base, height, mat, seed=0, depth=4):
    rng = np.random.default_rng(seed)
    verts, faces = [], []

    def grow(p, d, L, r, lvl):
        q = Vector(p) + d * L
        _tube(verts, faces, p, q, r, r * 0.68)
        if lvl == 0:
            return
        n = 2 if lvl < depth else 3
        for i in range(n):
            ax = Vector((rng.normal(), rng.normal(), 0)).normalized()
            nd = Quaternion(ax, rng.uniform(0.35, 0.8)) @ d
            nd = (nd + Vector((0, 0, 0.25))).normalized()
            grow(q, nd, L * rng.uniform(0.55, 0.75), r * 0.62, lvl - 1)
        if lvl > 1 and rng.random() < 0.7:
            grow(q, (d + Vector((0, 0, 0.3))).normalized(), L * 0.7, r * 0.66, lvl - 1)

    lean = Vector((rng.normal() * 0.08, rng.normal() * 0.08, 1)).normalized()
    grow(base, lean, height * 0.38, height * 0.025, depth)
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.data.materials.append(mat)
    return o


def rock(name, loc, size, mat, seed=0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=loc)
    o = bpy.context.object; o.name = name
    rng = np.random.default_rng(seed)
    for v in o.data.vertices:
        v.co *= 1 + rng.uniform(-0.25, 0.25)
    o.scale = (size[0], size[1], size[2]); o.rotation_euler = (0, 0, rng.uniform(0, 6.28))
    o.data.materials.append(mat); return o


def label_positions(cam, objs_by_label, frames, lift=0.32):
    """screen-space (0..1, y down) for labels above given head objects, per frame."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene; out = {}
    for lab, ob in objs_by_label.items():
        pts = []
        for f in frames:
            sc.frame_set(f)
            p = ob.matrix_world.translation + Vector((0, 0, lift))
            v = world_to_camera_view(sc, cam, p)
            pts.append((v.x, 1 - v.y))
        out[lab] = pts
    return out
