"""Style frames (stills) for the reference-like look: thin flat-white stickman, small in a wide,
tiered night world (wet street below, stone cliff with engraved WM, bare forest above, moon, fog).
usage: python style_test.py SHOT OUTDIR      SHOT in A, B, C
"""
import sys, os, math, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mocap as mc

MO = '/tmp/mocap/'
CLIFF_Y, CLIFF_H = 4.0, 2.4


def pose(clip_id, t, yaw_deg, x, y, z=0.0, cut=0.15):
    c = mc.Clip(MO + clip_id + '.bvh').cut(cut)
    c.turn_to(math.radians(yaw_deg), 0, x, -y)
    mc.ground(c)
    P = mc.fk(c)
    f = min(int(t * 30), len(c) - 1)
    P = P[f:f + 1].copy()
    # re-centre at the requested spot (clip may have walked away from frame 0)
    P[..., 0] += x - P[0, 0, 0]; P[..., 1] += y - P[0, 0, 1]; P[..., 2] += z
    return P, c.names


def face(P, names, target):
    """rotate a single-frame pose about its hips so it faces target (x,y)."""
    i = names.index('Hips'); c = P[0, i, :2].copy()
    ls, rs = P[0, names.index('LeftArm'), :2], P[0, names.index('RightArm'), :2]
    side = ls - rs; fwd = np.array([side[1], -side[0]])  # facing direction (left x up)
    cur = math.atan2(fwd[1], fwd[0]); want = math.atan2(target[1] - c[1], target[0] - c[0])
    d = want - cur; R = np.array([[math.cos(d), -math.sin(d)], [math.sin(d), math.cos(d)]])
    P[0, :, :2] = (P[0, :, :2] - c) @ R.T + c
    return P


def frame_of(P, n):
    ix = {k: i for i, k in enumerate(n)}; g = lambda k: P[0, ix[k]]
    up = g('NeckTop') - g('Pelvis'); up /= np.linalg.norm(up)
    side = g('SideL') - g('SideR'); side /= np.linalg.norm(side)
    fwd = np.cross(side, up); fwd /= np.linalg.norm(fwd)
    return ix, g, up, side, fwd


def set_pt(P, ix, k, v):
    P[0, ix[k]] = v


def phone_pose(P, n):
    """both hands hold a phone at chest height, head bowed to it. returns phone position + facing."""
    ix, g, up, side, fwd = frame_of(P, n)
    sh = g('Shoulder')
    eR = sh - side * 0.12 - up * 0.27 + fwd * 0.05; wR = eR + fwd * 0.21 + up * 0.13 + side * 0.06
    eL = sh + side * 0.12 - up * 0.27 + fwd * 0.05; wL = eL + fwd * 0.21 + up * 0.13 - side * 0.06
    for k, v in (('ElbowR', eR), ('WristR', wR), ('ElbowL', eL), ('WristL', wL)):
        set_pt(P, ix, k, v)
    L = np.linalg.norm(g('Head_End') - g('NeckTop')); dd = up * 0.72 + fwd * 0.6; dd /= np.linalg.norm(dd)
    set_pt(P, ix, 'Head_End', g('NeckTop') + dd * L); set_pt(P, ix, 'Head', g('NeckTop'))
    return (wR + wL) / 2 + up * 0.03, fwd, up


def arms_crossed(P, n):
    ix, g, up, side, fwd = frame_of(P, n); sh = g('Shoulder')
    set_pt(P, ix, 'ElbowL', sh + side * 0.15 - up * 0.24 + fwd * 0.1); set_pt(P, ix, 'WristL', sh - side * 0.13 - up * 0.17 + fwd * 0.15)
    set_pt(P, ix, 'ElbowR', sh - side * 0.15 - up * 0.26 + fwd * 0.1); set_pt(P, ix, 'WristR', sh + side * 0.13 - up * 0.2 + fwd * 0.16)


def point_at(P, n, target):
    ix, g, up, side, fwd = frame_of(P, n); sh = g('Shoulder')
    d = np.array(target) - sh; d /= np.linalg.norm(d)
    set_pt(P, ix, 'ElbowR', sh + d * 0.27 - up * 0.03 - side * 0.04); set_pt(P, ix, 'WristR', sh + d * 0.55 - side * 0.04)


def sheepish(P, n):
    """hand rubbing the back of the head, head slightly down, shoulders in."""
    ix, g, up, side, fwd = frame_of(P, n); sh = g('Shoulder')
    L = np.linalg.norm(g('Head_End') - g('NeckTop')); dd = up * 0.85 + fwd * 0.42; dd /= np.linalg.norm(dd)
    set_pt(P, ix, 'Head_End', g('NeckTop') + dd * L)
    hc = g('NeckTop') + dd * L * 0.75
    set_pt(P, ix, 'ElbowR', sh - side * 0.3 + up * 0.05 + fwd * 0.12); set_pt(P, ix, 'WristR', hc - side * 0.13 - fwd * 0.05 + up * 0.02)
    set_pt(P, ix, 'ElbowL', sh + side * 0.1 - up * 0.27 + fwd * 0.06); set_pt(P, ix, 'WristL', sh + side * 0.02 - up * 0.5 + fwd * 0.12)


def add_phone(sw, bpy, name, pos, fwd, up):
    from mathutils import Vector, Matrix
    scr = sw.mat_emission('PhoneScreen', (0.75, 0.88, 1.0), 6)
    bpy.ops.mesh.primitive_cube_add(size=1, location=tuple(pos)); o = bpy.context.object; o.name = name
    f = Vector(fwd); u = Vector(up); n = (u * 0.8 - f * 0.6).normalized()  # screen faces the face
    y = f.cross(n).normalized() if False else (u - n * u.dot(n)).normalized(); x = y.cross(n)
    o.matrix_world = Matrix.Translation(Vector(pos)) @ Matrix((x, y, n)).transposed().to_4x4() @ Matrix.Diagonal((0.075, 0.14, 0.012, 1))
    o.data.materials.append(scr)


def build(shot):
    import bpy
    import stickworld as sw
    from mathutils import Vector
    sc = sw.reset(30, res=(810, 1440), samples=16)
    sc.render.use_motion_blur = False
    sw.FOG.update(density=0.028, color=(0.05, 0.075, 0.13))
    # ---- world ----
    sw.wet_ground(size=60)
    g = bpy.data.objects['Ground']; g.location = (0, CLIFF_Y - 30, 0)
    tex = sw.make_wall_textures(w=6144, h=492, font_px=118, brick=(330, 123), tag='cliff', base=(92, 96, 104), ink=(38, 40, 46))
    sw.wm_wall((0, CLIFF_Y, CLIFF_H / 2), width=30, height=CLIFF_H, tex=tex, cap=False)
    up = sw.mat_principled('Upper', (0.03, 0.035, 0.045), 0.9)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, CLIFF_Y + 25, CLIFF_H)); u = bpy.context.object; u.scale = (60, 50, 1); u.data.materials.append(up)
    edge = sw.mat_principled('Edge', (0.06, 0.065, 0.075), 0.8)
    sw.add_box('Ledge', (30, 0.35, 0.12), (0, CLIFF_Y + 0.12, CLIFF_H + 0.04), edge)
    bark = sw.mat_principled('Bark', (0.008, 0.009, 0.011), 0.85)
    rng = np.random.default_rng(7)
    for i in range(22):
        x = rng.uniform(-16, 16); y = rng.uniform(CLIFF_Y + 3.5, CLIFF_Y + 30)
        if abs(x) < 2.5 and y < CLIFF_Y + 7:
            continue
        sw.bare_tree(f'Tree{i}', (x, y, CLIFF_H), rng.uniform(6, 11), bark, seed=i)
    for i, (x, y) in enumerate([(-7.5, -3.0), (8.0, -5.0)]):
        sw.bare_tree(f'FTree{i}', (x, y, 0), 9, bark, seed=50 + i)
    stone = sw.mat_principled('Stone', (0.035, 0.038, 0.045), 0.75)
    for i, (x, y, s) in enumerate([(5.5, 1.5, 0.7), (-9, 2.5, 1.0), (3.2, 3.4, 0.35), (-2.2, 3.5, 0.3)]):
        sw.rock(f'Rock{i}', (x, y, s * 0.3), (s, s * 0.8, s * 0.6), stone, seed=i)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=7, location=(-28, 160, 52)); bpy.context.object.data.materials.append(sw.mat_emission('Moon', (0.85, 0.9, 1.0), 6))
    sw.street_lamp(2.8, 2.6, power=320, color=(1.0, 0.66, 0.36))
    sw.street_lamp(-5.0, CLIFF_Y + 2.5, power=300, h=4.0, color=(0.7, 0.82, 1.0))
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(-55), 0, math.radians(20)))
    sun = bpy.context.object.data; sun.energy = 1.2; sun.color = (0.55, 0.68, 1.0); sun.angle = 0.03
    # ---- people ----
    hero_m = sw.flat_mat('HeroFlat', (1, 1, 1), 2.2)
    crowd_m = sw.flat_mat('CrowdFlat', (0.5, 0.53, 0.58), 0.55)
    walks = ['35_03', '16_15', '39_01', '02_01', '07_01', '08_02']
    hero_xy = (0.4, -0.6)
    crowd, cexpr, phones = [], [], []
    if shot == 'A':
        P, n = pose('82_10', 1.6, -90, *hero_xy); hexpr = 'sad'
        P, n = sw.classic(P, n)
        for i in range(9):
            x = -6 + i * 1.5 + rng.uniform(-0.4, 0.4); y = CLIFF_Y + 1.2 + rng.uniform(0, 3.5)
            Q, m = sw.classic(*pose(walks[i % 6], rng.uniform(0.4, 2.5), 90 if i % 2 else -90, x, y, CLIFF_H))
            phones.append(phone_pose(Q, m)); crowd.append((Q, m)); cexpr.append('phone')
    elif shot == 'B':
        P, n = pose('91_14', 3.0, 0, *hero_xy)
        P = face(P, n, (3.0, -6.0)); P, n = sw.classic(P, n); sheepish(P, n); hexpr = 'worried'
        hero_head = P[0, n.index('Head_End')]
        for i in range(9):
            x = -4.2 + i * 1.05; y = CLIFF_Y + 0.55 + abs(i - 4) * 0.12
            Q, m = pose(walks[i % 6], 0.1 + i * 0.13, 180, x, y, CLIFF_H)
            Q, m = sw.classic(face(Q, m, hero_xy), m)
            if i == 3:
                point_at(Q, m, hero_head)
            elif i % 2 == 0:
                arms_crossed(Q, m)
            crowd.append((Q, m)); cexpr.append('judge')
    else:
        P, n = pose('69_75', 4.2, -90, *hero_xy); P, n = sw.classic(P, n); hexpr = 'shock'
        glow = sw.mat_emission('Cone', (0.75, 0.85, 1.0), 0.35, alpha=0.12)
        for i in range(9):
            x = -6 + i * 1.5 + rng.uniform(-0.4, 0.4); y = CLIFF_Y + 1.2 + rng.uniform(0, 3.5)
            Q, m = sw.classic(*pose(walks[i % 6], rng.uniform(0.4, 2.5), 90 if i % 2 else -90, x, y, CLIFF_H))
            phones.append(phone_pose(Q, m)); crowd.append((Q, m)); cexpr.append('phone')
            bpy.ops.object.light_add(type='SPOT', location=(x, y, CLIFF_H + 4.5))
            L = bpy.context.object.data; L.energy = 160; L.spot_size = 0.42; L.spot_blend = 0.35; L.color = (0.8, 0.88, 1.0)
            bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.75, radius2=0.04, depth=4.4, end_fill_type='NOTHING', location=(x, y, CLIFF_H + 2.2))
            c = bpy.context.object; c.data.materials.append(glow); c.visible_shadow = False
    hm = sw.face_mat('HeroFlatFace', hexpr, sw.FACE_SKIN['hero'], 2.2)
    sw.stick_figure('hero', P, n, hero_m, r=0.024, head_r=0.14, segs=sw.CSEGS, joints=sw.CJOINTS, head_mat=hm)
    fmats = {}
    for i, (Q, m) in enumerate(crowd):
        e = cexpr[i]
        if e not in fmats:
            fmats[e] = sw.face_mat(f'CrowdFace_{e}', e, sw.FACE_SKIN['crowd'], 0.55 / 0.5)
        sw.stick_figure(f'crowd{i}', Q, m, crowd_m, r=0.022, head_r=0.13, segs=sw.CSEGS, joints=sw.CJOINTS, head_mat=fmats[e])
    for i, (pp, ff, uu) in enumerate(phones):
        add_phone(sw, bpy, f'Phone{i}', pp, ff, uu)
    # ---- camera ----
    cam = sw.camera(lens=32 if shot != 'B' else 26, fstop=9)
    if shot == 'A':
        p, l = (-2.0, -12.5, 8.2), (0.3, 2.6, 1.3)
    elif shot == 'B':
        p, l = (1.5, -5.4, 1.15), (0.3, 4.0, 2.7)
    else:
        p, l = (3.5, -6.0, 13.0), (0.0, 5.0, 1.2)
    foc = (Vector(hero_xy + (0.8,)) - Vector(p)).length
    sw.key_camera(cam, [p], [l], [foc])
    sw.fogify_all(skip=('RainMat', 'Bulb', 'Moon', 'HeroFlat', 'PhoneScreen', 'Cone'))
    sc.frame_set(1)
    head = bpy.data.objects['hero_head']
    labs = {'YOU': head}
    lab_crowd = 'THEM' if shot == 'B' else 'EVERYONE ELSE'
    labs[lab_crowd] = bpy.data.objects['crowd4_head']
    return sc, sw.label_positions(cam, labs, [1], lift=0.38)


if __name__ == '__main__':
    import bpy
    shot, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    sc, labs = build(shot)
    sc.render.filepath = os.path.join(out, f'shot_{shot}.jpg')
    bpy.ops.render.render(write_still=True)
    json.dump({k: v[0] for k, v in labs.items()}, open(os.path.join(out, f'shot_{shot}.json'), 'w'))
