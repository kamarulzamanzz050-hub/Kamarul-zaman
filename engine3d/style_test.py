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
    side = ls - rs; fwd = np.array([-side[1], side[0]])  # perpendicular
    cur = math.atan2(fwd[1], fwd[0]); want = math.atan2(target[1] - c[1], target[0] - c[0])
    d = want - cur; R = np.array([[math.cos(d), -math.sin(d)], [math.sin(d), math.cos(d)]])
    P[0, :, :2] = (P[0, :, :2] - c) @ R.T + c
    return P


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
    labels = {}
    walks = ['35_03', '16_15', '39_01', '02_01', '07_01', '08_02']
    hero_xy = (0.4, -0.6)
    if shot == 'A':
        P, n = pose('82_10', 1.6, -90, *hero_xy)
        crowd = []
        for i in range(9):
            x = -6 + i * 1.5 + rng.uniform(-0.4, 0.4); y = CLIFF_Y + 1.2 + rng.uniform(0, 3.5)
            crowd.append(pose(walks[i % 6], rng.uniform(0.4, 2.5), 90 if i % 2 else -90, x, y, CLIFF_H))
    elif shot == 'B':
        P, n = pose('91_14', 3.0, 0, *hero_xy)
        P = face(P, n, (0.4, 6))
        crowd = []
        for i in range(9):
            x = -4.2 + i * 1.05; y = CLIFF_Y + 0.55 + abs(i - 4) * 0.12
            Q, m = pose('13_05', 0.2, 180, x, y, CLIFF_H)
            Q2, m2 = pose(walks[i % 6], 0.1 + i * 0.13, 180, x, y, CLIFF_H)
            crowd.append((face(Q2, m2, hero_xy), m2))
    else:  # C: everyone in their own small light, busy with their own thing
        P, n = pose('69_75', 4.2, -90, *hero_xy)
        crowd = []
        for i in range(9):
            x = -6 + i * 1.5 + rng.uniform(-0.4, 0.4); y = CLIFF_Y + 1.2 + rng.uniform(0, 3.5)
            crowd.append(pose(walks[i % 6], rng.uniform(0.4, 2.5), 90 if i % 2 else -90, x, y, CLIFF_H))
            bpy.ops.object.light_add(type='SPOT', location=(x, y, CLIFF_H + 4.5))
            L = bpy.context.object.data; L.energy = 120; L.spot_size = 0.45; L.spot_blend = 0.4; L.color = (0.8, 0.88, 1.0)
    P2, n2 = sw.classic(P, n)
    sw.stick_figure('hero', P2, n2, hero_m, r=0.024, head_r=0.14, segs=sw.CSEGS, joints=sw.CJOINTS)
    for i, (Q, m) in enumerate(crowd):
        Q2, m2 = sw.classic(Q, m)
        sw.stick_figure(f'crowd{i}', Q2, m2, crowd_m, r=0.022, head_r=0.13, segs=sw.CSEGS, joints=sw.CJOINTS)
    # ---- camera ----
    cam = sw.camera(lens=32 if shot != 'B' else 26, fstop=9)
    if shot == 'A':
        p, l = (-2.0, -12.5, 8.2), (0.3, 2.6, 1.3)
    elif shot == 'B':
        p, l = (1.6, -5.2, 0.9), (0.2, 4.0, 3.2)
    else:
        p, l = (3.5, -6.0, 13.0), (0.0, 5.0, 1.2)
    foc = (Vector(hero_xy + (0.8,)) - Vector(p)).length
    sw.key_camera(cam, [p], [l], [foc])
    sw.fogify_all(skip=('RainMat', 'Bulb', 'Moon', 'HeroFlat'))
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
