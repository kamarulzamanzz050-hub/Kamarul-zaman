"""6-second look test: a white stickman stumbles through a rainy night plaza while dark
commuters pass by. Real CMU mocap, Cycles, fog, wet ground, DOF, motion blur.
usage: python test_clip.py build OUT.blend
       python test_clip.py render OUT.blend FRAMEDIR first last
"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mocap as mc

MO = '/tmp/mocap/'
FPS, DUR = 30, 6.0
NF = int(FPS * DUR)


def walk_loop(ids, n_frames):
    clips = [mc.Clip(MO + i + '.bvh').cut(0.15) for i in ids]
    seq = [clips[k % len(clips)] for k in range(6)]
    c = mc.chain(*seq, blend=0.3)
    while len(c) < n_frames:
        c = mc.chain(c, clips[0], blend=0.3)
    return c.cut(0, n_frames / FPS)


def performances():
    out = []
    hero = mc.chain(mc.Clip(MO + '104_13.bvh').cut(0.05), mc.Clip(MO + '82_10.bvh').cut(0.5), blend=0.4).cut(0, DUR)
    hero.turn_to(math.radians(90), 0, -2.6, 0.0)
    out.append(('hero', mc.fk(mc.ground(hero)), hero.names))
    rng = np.random.default_rng(4)
    pool = ['35_03', '16_15', '39_01', '02_01', '07_01', '08_02']
    lanes = [(2.2, 1, -5.5), (3.4, -1, 5.0), (4.6, 1, -1.5), (5.8, -1, 2.0), (1.4, -1, 6.5), (6.4, 1, -7.0), (-1.9, 1, -7.5)]
    for i, (depth, d, x0) in enumerate(lanes):
        c = walk_loop([pool[i % 6], pool[(i + 2) % 6]], NF)
        c = c.cut(rng.random() * 0.5, None)
        c.turn_to(math.radians(90 if d > 0 else -90), 0, x0, -depth)
        out.append((f'crowd{i}', mc.fk(mc.ground(c)), c.names))
    return out


def build(path):
    import bpy
    import stickworld as sw
    from mathutils import Vector
    sc = sw.reset(FPS, res=(810, 1440), samples=12)
    sc.frame_start, sc.frame_end = 1, NF
    sw.wet_ground()
    sw.wm_wall((2.0, 7.0, 2.2), width=16)
    sw.city(seed=2, y0=15)
    for x, y, c in [(-3.2, 3.0, (1.0, 0.62, 0.32)), (3.6, 2.4, (0.75, 0.85, 1.0)), (9.0, 4.2, (1.0, 0.62, 0.32)), (-8.5, 5.0, (0.75, 0.85, 1.0)), (1.2, 5.6, (0.75, 0.85, 1.0))]:
        sw.street_lamp(x, y, color=c)
    bpy.ops.object.light_add(type='SUN', rotation=(math.radians(55), 0, math.radians(200)))
    sun = bpy.context.object.data; sun.energy = 0.9; sun.color = (0.55, 0.68, 1.0); sun.angle = 0.05
    hero_m = sw.mat_principled('Hero', (0.9, 0.91, 0.93), 0.32)
    crowd_m = sw.mat_principled('Crowd', (0.03, 0.032, 0.037), 0.38)
    perf = performances()
    for name, P, names in perf:
        sw.stick_figure(name, P, names, hero_m if name == 'hero' else crowd_m)
    # camera tracks the hero's smoothed hips, slow push in, gentle handheld drift
    H = perf[0][1][:, perf[0][2].index('Hips')]
    k = 15
    Hs = np.stack([np.convolve(np.pad(H[:, i], (k, k), mode='edge'), np.ones(2 * k + 1) / (2 * k + 1), 'valid') for i in range(3)], -1)
    cam = sw.camera(lens=38, fstop=2.0)
    pos, look, foc = [], [], []
    for f in range(NF):
        t = f / FPS
        hx, hy = Hs[f, 0], Hs[f, 1]
        n = (0.03 * math.sin(t * 1.7) + 0.02 * math.sin(t * 3.1 + 1), 0.02 * math.sin(t * 2.3 + 2))
        p = (hx - 1.2 + 0.15 * t + n[0], hy - 5.4 + 0.35 * t, 1.15 + n[1])
        l = (hx + 0.35, hy, 0.95)
        pos.append(p); look.append(l); foc.append((Vector(l) - Vector(p)).length)
    sw.key_camera(cam, pos, look, foc)
    sw.fogify_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path))


def render(path, outdir, a, b):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(path))
    sc = bpy.context.scene
    os.makedirs(outdir, exist_ok=True)
    for f in range(a, b + 1):
        out = os.path.join(outdir, f'f{f:04d}.jpg')
        if os.path.exists(out):
            continue
        sc.frame_set(f)
        sc.render.filepath = out
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        build(sys.argv[2])
    else:
        render(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
