"""Bake CMU mocap into world-space stickman tracks for engine/ep05_process_instant.html.

usage: python scripts/ep05_bake_motion.py MOCAP_DIR engine/ep05_motion.js
MOCAP_DIR holds the CMU BVH files listed in CLIPS
(raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/NNN/NNN_MM.bvh).
World: x right, y up, z towards the camera. Times are in beats of the song.
"""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'engine3d'))
import mocap as mc

MO, OUT = sys.argv[1], sys.argv[2]
FPS, B, BEATS = 60, 0.65202, 54
T = B * BEATS
F, RUN, X0, NSTEP = 2.8, 4.0, 0.6, 14          # floor height, stair run, right end of the stairs, steps per flight
SHAFT = (3.1, 0.0)
CLIPS = '35_03 07_01 16_15 02_01 08_02 40_10 40_11 49_02 104_13 111_06 69_73 13_30 13_05 13_26 13_10'.split()
C = {c: mc.Clip(f'{MO}/{c}.bvh', fps=FPS) for c in CLIPS}
JN = ['Pelvis', 'KneeL', 'AnkleL', 'ToeL', 'KneeR', 'AnkleR', 'ToeR', 'Chest', 'NeckTop', 'Shoulder',
      'ElbowL', 'WristL', 'ElbowR', 'WristR', 'HeadTop', 'SideL', 'SideR']
J = {n: i for i, n in enumerate(JN)}
HEAD_R, GAP = 0.155, 0.03


def seq(parts, x, z):
    """parts: (clip, yaw_deg, blend_s). Every clip gets its own heading; rotations and root are crossfaded."""
    out = None
    for clip, yaw, bl in parts:
        c = clip.copy(); yaw = yaw + getattr(clip, 'dirfix', 0.0)
        if out is None:
            c.turn_to(math.radians(yaw), 0, x, z); out = c; continue
        k = max(1, int(bl * FPS)); a0 = len(out) - k
        c.turn_to(math.radians(yaw), 0, out.root[a0, 0], out.root[a0, 2])
        w = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))
        rm = out.root[a0:] * (1 - w[:, None]) + c.root[:k] * w[:, None]
        qm = mc.q_slerp(out.rot[a0:], c.rot[:k], np.repeat(w[:, None], out.rot.shape[1], 1))
        # keep what follows the overlap continuous
        out.root = np.concatenate([out.root[:a0], rm, c.root[k:]]); out.rot = np.concatenate([out.rot[:a0], qm, c.rot[k:]])
    out.dirfix = 0.0
    return out


def classic(clip):
    P = mc.fk(mc.ground(clip), blender=False)
    ix = {n: i for i, n in enumerate(clip.names)}; g = lambda n: P[:, ix[n]]
    nk = g('Neck1'); d = g('Head_End') - nk; d /= np.linalg.norm(d, axis=-1, keepdims=True)
    wr = lambda s: g(s + 'Hand') + 0.5 * (g(s + 'HandIndex1') - g(s + 'Hand'))
    return np.stack([g('Hips'), g('LeftLeg'), g('LeftFoot'), g('LeftToeBase'), g('RightLeg'), g('RightFoot'), g('RightToeBase'),
                     g('Spine1'), nk, 0.3 * g('Spine1') + 0.7 * g('Neck'), g('LeftForeArm'), wr('Left'), g('RightForeArm'), wr('Right'),
                     nk + d * (GAP + HEAD_R), g('LeftArm'), g('RightArm')], 1)


def loop_walk(cid, seconds):
    """extend a walk by finding its best-matching full cycle and repeating it."""
    c = C[cid]; n = len(c); best = None
    a = int(0.25 * n)
    for b in range(a + int(0.8 * FPS), min(n - 12, a + int(1.6 * FPS))):
        e = np.abs(np.sum(c.rot[a:a + 10] * c.rot[b:b + 10], -1)).clip(0, 1)
        s = float(np.sum(1 - e))
        if best is None or s < best[0]:
            best = (s, b)
    b = best[1]; k = 10
    cyc = c.cut(a / FPS, (b + k) / FPS); reps = int(seconds * FPS / (b - a)) + 2
    out = seq([(cyc, 0, k / FPS)] * reps, 0, 0).cut(0, seconds)
    d = out.root[(b - a) * (reps - 2)] - out.root[0]  # travel direction when heading is 0
    out.dirfix = -math.degrees(math.atan2(d[0], d[2]))
    return out


def smooth(a, s):
    r = int(3 * s * FPS) + 1; x = np.arange(-r, r + 1) / FPS; k = np.exp(-x * x / (2 * s * s)); k /= k.sum()
    return np.convolve(np.pad(a, r, mode='edge'), k, 'valid')


def stair_h(x, k):
    """floor height under x for someone on flight k (even flights climb to the left, odd to the right)."""
    u = (X0 - x) if k % 2 == 0 else (x - (X0 - RUN))
    return k * F + np.clip(np.floor(u / (RUN / NSTEP)) + 1, 0, NSTEP) * F / NSTEP


def climb(P, k, scale, x_at, i_at, lean=0.10):
    """squeeze the stride along x, plant each foot on a tread, lift the body, re-solve the knees."""
    P = P.copy(); N = len(P); sgn = -1 if k % 2 == 0 else 1
    L1 = np.linalg.norm(P[:, J['KneeL']] - P[:, 0], axis=-1).mean(); L2 = np.linalg.norm(P[:, J['KneeL']] - P[:, J['AnkleL']], axis=-1).mean()
    px = P[:, 0, 0].copy(); npx = x_at + scale * (px - px[i_at])
    feet = {}
    for s in 'LR':
        a, t = J['Ankle' + s], J['Toe' + s]
        toe_off = P[:, t] - P[:, a]
        ax = x_at + scale * (P[:, a, 0] - px[i_at]); ay = P[:, a, 1].copy(); az = P[:, a, 2].copy()
        v = np.abs(np.gradient(P[:, a, 0]) * FPS); v = smooth(v, 0.02)
        st = v < 0.45
        # clean short runs
        runs, i = [], 0
        while i < N:
            j = i
            while j < N and st[j] == st[i]:
                j += 1
            if st[i] and j - i > 5:
                runs.append((i, j))
            i = j
        h = np.zeros(N); lift = np.zeros(N); prev = None
        for (i, j) in runs:
            m = (i + j) // 2; hh = float(stair_h(ax[m] + sgn * 0.09, k)); h[i:j] = hh
            if prev is None:
                h[:i] = hh
            else:
                pi, ph = prev; u = np.linspace(0, 1, i - pi + 2)[1:-1]
                w = np.clip(u / 0.62, 0, 1); w = w * w * (3 - 2 * w); h[pi:i] = ph + (hh - ph) * w
                lift[pi:i] = np.sin(np.pi * u) * 0.07 * (1 if hh != ph else 0)
            prev = (j, hh)
        h[prev[0]:] = prev[1]
        feet[s] = (ax, ay + h + lift, az, toe_off, h)
    base = smooth(0.5 * (feet['L'][4] + feet['R'][4]), 0.16)
    rise = (np.abs(np.gradient(base)) * FPS > 0.05).astype(float); ln = smooth(rise, 0.2) * lean
    py = P[:, 0, 1] + base
    for _ in range(3):
        for s in 'LR':
            ax, ay, az, *_r = feet[s]
            dh = np.hypot(ax - npx, az - P[:, 0, 2]); reach = 0.985 * (L1 + L2)
            py = np.minimum(py, ay + np.sqrt(np.maximum(reach ** 2 - dh ** 2, 0.01)))
        py = smooth(py, 0.05)
    old = P[:, 0].copy(); new = np.stack([npx, py, old[:, 2]], -1)
    up = [J[n] for n in ('Chest', 'NeckTop', 'Shoulder', 'ElbowL', 'WristL', 'ElbowR', 'WristR', 'HeadTop', 'SideL', 'SideR')]
    rel = P[:, up] - old[:, None]; a = (-sgn * ln)[:, None]  # rotate about z
    rx = rel[..., 0] * np.cos(a) - rel[..., 1] * np.sin(a); ry = rel[..., 0] * np.sin(a) + rel[..., 1] * np.cos(a)
    P[:, up] = np.stack([rx, ry, rel[..., 2]], -1) + new[:, None]; P[:, 0] = new
    for s in 'LR':
        ax, ay, az, toe, _h = feet[s]; A = np.stack([ax, ay, az], -1)
        d = A - new; D = np.linalg.norm(d, axis=-1, keepdims=True); D = np.clip(D, 0.05, L1 + L2 - 1e-3); dn = d / np.linalg.norm(d, axis=-1, keepdims=True)
        A = new + dn * D; q = (L1 ** 2 - L2 ** 2 + D ** 2) / (2 * D); r = np.sqrt(np.maximum(L1 ** 2 - q ** 2, 0))
        f = np.array([sgn, 0, 0.0]); b = f - dn * (dn @ f)[:, None]; b /= np.linalg.norm(b, axis=-1, keepdims=True)
        P[:, J['Knee' + s]] = new + dn * q + b * r; P[:, J['Ankle' + s]] = A; P[:, J['Toe' + s]] = A + toe * [scale, 1, 1]
    return P


def frame(P):
    up = P[:, J['NeckTop']] - P[:, 0]; up /= np.linalg.norm(up, axis=-1, keepdims=True)
    sd = P[:, J['SideL']] - P[:, J['SideR']]; sd /= np.linalg.norm(sd, axis=-1, keepdims=True)
    fw = np.cross(sd, up); fw /= np.linalg.norm(fw, axis=-1, keepdims=True); return up, sd, fw


def ik_arm(P, s, target, w):
    """pull one wrist to target (N,3) with weight w (N); elbow drops down and out."""
    up, sd, fw = frame(P); sh = P[:, J['Shoulder']]; w = np.asarray(w)[:, None]; a = b = 0.29
    tgt = P[:, J['Wrist' + s]] * (1 - w) + target * w
    d = tgt - sh; D = np.linalg.norm(d, axis=-1, keepdims=True); dn = d / D; D = np.minimum(D, a + b - 0.005)
    r = np.sqrt(np.maximum(a * a - (D / 2) ** 2, 0)); pole = -up + (0.7 if s == 'L' else -0.7) * sd
    pole = pole - dn * np.sum(pole * dn, -1, keepdims=True); pole /= np.linalg.norm(pole, axis=-1, keepdims=True)
    P[:, J['Elbow' + s]] = P[:, J['Elbow' + s]] * (1 - w) + (sh + dn * D / 2 + pole * r) * w; P[:, J['Wrist' + s]] = P[:, J['Wrist' + s]] * (1 - w) + (sh + dn * D) * w
    return P


def bow(P, amt):
    amt = np.broadcast_to(np.asarray(amt, float), (len(P),))[:, None]; up, sd, fw = frame(P); d = up * (1 - 0.35 * amt) + fw * 0.75 * amt; d /= np.linalg.norm(d, axis=-1, keepdims=True)
    P[:, J['HeadTop']] = P[:, J['NeckTop']] + d * (GAP + HEAD_R); return P


def phone(P):
    up, sd, fw = frame(P); sh = P[:, J['Shoulder']]; one = np.ones(len(P))
    ik_arm(P, 'R', sh + fw * 0.30 - up * 0.13 + sd * -0.03, one); ik_arm(P, 'L', sh + fw * 0.29 - up * 0.17 + sd * 0.03, one)
    return bow(P, 0.8)


TR = {}


def put(name, b0, P, y=0.0, dur=None):
    if dur:
        P = P[:int(round(dur * B * FPS)) + 1]
    P = P.copy(); P[..., 1] += y
    TR[name] = (b0 * B, P); print(f'{name:10s} b{b0:5.1f}..{b0 + len(P) / FPS / B:5.1f}  start {P[0, 0].round(2)} end {P[-1, 0].round(2)}')
    return P


def at(P, x=None, z=None, i=0):
    P = P.copy()
    if x is not None: P[..., 0] += x - P[i, 0, 0]
    if z is not None: P[..., 2] += z - P[i, 0, 2]
    return P


def ramp(n, *kf):
    """smooth weights from (beat, value) keys, beat relative to the start."""
    t = np.arange(n) / FPS / B; out = np.full(n, kf[0][1], float)
    for (b0, v0), (b1, v1) in zip(kf, kf[1:]):
        u = np.clip((t - b0) / (b1 - b0), 0, 1); u = u * u * (3 - 2 * u); out = np.where(t >= b0, v0 + (v1 - v0) * u, out)
    return out


# ---- 1. the walk that ends the video and also starts it: lift platform -> stairs -> up flight 0 ----
PRE, POST = 4.2, 9.0
w = classic(seq([(loop_walk('35_03', (PRE + POST) * B), -90, 0)], 0, 0.3))
i0 = int(round(PRE * B * FPS))
W_ = climb(w, 0, 0.62, 1.0, i0)
W_[..., 2] += (0.55 - W_[i0, 0, 2])
W_[..., 2] += (np.interp(np.arange(len(W_)), [0, i0], [SHAFT[1] - 0.55 + 0.1, 0]))[:, None]
put('proc0', 0, W_[i0:])

# ---- 2. INSTANT at the button; the same track is the newcomer at the end of the loop ----
idle = C['40_10'].cut(1.0, 12.0)
N_IN = 5.2
walk_in = loop_walk('07_01', 4.6 * B)
dx, dz = SHAFT[0] - 1.95, SHAFT[1] - 1.0
c = seq([(walk_in, math.degrees(math.atan2(-1.5, -3.4)), 0), (idle.cut(0, (0.6 + 2.6) * B + .4), 90, 0.4)], 0, 0)
c1 = seq([(c, math.degrees(c.heading(0)), 0), (loop_walk('16_15', 1.45), math.degrees(math.atan2(dx, dz)), 0.35), (idle.cut(3, 9), 15, 0.4)], 0, 0)
I = classic(c1); iT = int(round(N_IN * B * FPS)); I = at(I, 1.95, 1.0, iT)
t = np.arange(len(I)) / FPS / B - N_IN
w = np.interp(t, [-.7, -.15, .9, 1.4], [0, 1, 1, 0]); w = w * w * (3 - 2 * w)
btn = np.broadcast_to(np.array([2.36, 1.28, 1.02]), (len(I), 3)); ik_arm(I, 'R', btn, w)
print('INSTANT pelvis on platform', I[int((N_IN + 5) * B * FPS), 0].round(2))
# slide the ending so he stands in the middle of the platform
end = I[int((N_IN + 5) * B * FPS), 0]; g = np.interp(t, [2.2, 4.6], [0, 1])
I[..., 0] += ((SHAFT[0] - end[0]) * g)[:, None]; I[..., 2] += ((SHAFT[1] - end[2]) * g)[:, None]
put('inst0', 0, I[iT:], dur=8.2); put('newcomer', BEATS - N_IN, I[:iT + 1])

# ---- 3. rooftop party on the platform ----
put('inst1', 7.6, at(classic(seq([(C['49_02'].cut(4.2, 7.8), 10, 0)], 0, 0)), *SHAFT), y=5 * F, dur=4)
b2 = classic(seq([(C['40_10'].cut(11.0, 16.5), 15, 0)], 0, 0)); b2 = at(b2, *SHAFT); put('inst2', 29.4, bow(b2, ramp(len(b2), (1.5, 0), (2.4, .5))), y=5 * F, dur=4.8)
fl = classic(seq([(C['104_13'].cut(1.2, 4.3, speed=0.75), 25, 0)], 0, 0)); fl[..., 0] -= fl[:, :1, 0] - SHAFT[0]; fl[..., 2] -= fl[:, :1, 2] - SHAFT[1]
put('inst3', 34, fl, dur=6)
gu = classic(seq([(C['111_06'].cut(8.0, 10.4, speed=0.8), 20, 0), (idle.cut(4.5, 9.5), -20, .5)], 0, 0))
gu = at(gu, *SHAFT, i=len(gu) // 2)
# finish on the first frame of the closing walk (crossfade)
n = int(round((BEATS - PRE - 39.6) * B * FPS)); gu = gu[:n + 1]
gu = np.concatenate([gu, np.repeat(gu[-1:], max(0, n + 1 - len(gu)), 0)])
k = int(.45 * FPS); j = np.linspace(0, 1, k)[:, None, None]; j = j * j * (3 - 2 * j); tail = W_[:1]
gu[-k:] = gu[-k:] * (1 - j) + tail * j
close = np.concatenate([gu[:-1], W_[:i0 + 1]]); put('inst4', 39.6, close)

# ---- 4. the climb, floor by floor ----
s = classic(seq([(C['69_73'].cut(1.0, 5.2, speed=1.3), 90, 0)], 0, 0)); s = at(s, -0.65, -1.35)
S = put('skill', 11, s, y=F, dur=3.6); print('  book frame', [(round(q / FPS / B, 1), S[q, J['WristR']].round(2).tolist(), S[q, J['WristL']].round(2).tolist()) for q in range(0, len(S), 15)])
s = classic(seq([(C['104_13'].cut(0.25, 2.0), -90, 0), (C['111_06'].cut(6.6, 10.6, speed=1.45), -90, 0.35)], 0, 0)); s = at(s, -1.45, -1.4)
put('fail', 14.5, s, y=2 * F, dur=4.1)
s = classic(seq([(C['13_30'].cut(12.0, 16.2, speed=1.25), 25, 0)], 0, 0)); s = at(s, 0.75, -1.5)
up, sd, fw = frame(s); bar = s[:, J['Shoulder']] + up * 0.06 - fw * 0.06
ik_arm(s, 'L', bar + sd * 0.42, np.ones(len(s))); ik_arm(s, 'R', bar - sd * 0.42, np.ones(len(s)))
put('strong', 18.5, s, y=3 * F, dur=3.6)
s = classic(seq([(C['13_05'].cut(7.2, 12.0, speed=1.5), 35, 0)], 0, 0)); s = at(s, -2.8, -1.55); put('patient', 22, s, y=4 * F, dur=4.1)
w = classic(seq([(loop_walk('35_03', 14 * B), -90, 0)], 0, 0.55))
put('climb', 26, at(climb(w, 4, 0.62, 1.1, 0), z=.55), dur=4.1)
i1 = int(5.4 * B * FPS)
wk = climb(w, 4, 0.62, -0.5, 0)
end = np.argmax(wk[:, 0, 0] < -3.5); wk = at(wk[:end], z=.55)
vic = classic(seq([(C['35_03'].cut(.6, 1.1), -90, 0), (C['13_10'].cut(10.9, 13.2, speed=.8), 10, .4), (C['13_10'].cut(12.6, 13.6, speed=.35), 10, .5)], 0, 0)); vic[..., 1] += 5 * F
vic = at(vic, wk[-1, 0, 0], wk[-1, 0, 2]); k = 18; j = np.linspace(0, 1, k)[:, None, None]
vic[:k] = (wk[-1:] + (vic[:k] - vic[:1]) * [1, 1, 1]) * (1 - j) + vic[:k] * j
put('dark', 34, np.concatenate([wk, vic]))

# ---- 5. extras ----
spots = [(-3.0, -1.0), (-1.9, -2.0), (-0.9, -1.0), (0.1, -2.1), (0.9, -1.0), (1.7, -1.9), (1.75, .35)]
for i, (x, z) in enumerate(spots):
    src = C['13_26'].cut(1 + i * 3.1, 5.2 + i * 3.1) if i % 3 else C['49_02'].cut(4.3 + .2 * i, 8.4 + .2 * i)
    yaw = math.degrees(math.atan2(SHAFT[0] - x, .6 - z)) * .75
    put(f'cheer{i}', 7.6, at(classic(seq([(src, yaw, 0)], 0, 0)), x, z), y=5 * F, dur=4)
    wc = classic(seq([(idle.cut(i * .7, i * .7 + (0.1 + .35 * i) * B + .5), yaw, 0), (loop_walk(['07_01', '16_15', '02_01', '08_02'][i % 4], 4.6 * B), -100 if i % 2 else -80, .4)], 0, 0))
    wc = at(wc, x, min(z, -1.0)); put(f'leave{i}', 29.4, phone(wc), y=5 * F, dur=4.8)
n = int(round(T * FPS)) + 1
for i, (x, z) in enumerate([(4.75, 1.3), (5.6, 1.45), (6.4, 1.2), (7.3, 1.5)]):
    q = classic(seq([(C['40_11'].cut(1 + i * 2.5, 1 + i * 2.5 + T + .2), -80, 0)], 0, 0))[:n]
    q[..., 0] -= .75 * (q[:, :1, 0] - q[:1, :1, 0]); q[..., 2] -= .75 * (q[:, :1, 2] - q[:1, :1, 2])
    q = phone(at(q, x, z)); k = int(.8 * FPS); j = np.linspace(0, 1, k)[:, None, None]; j = j * j * (3 - 2 * j); q[-k:] = q[-k:] * (1 - j) + q[:1] * j
    put(f'queue{i}', 0, q)

js = {k: {'t0': round(t0, 4), 'n': len(P), 'd': (P * 1000).round().astype(int).reshape(-1).tolist()} for k, (t0, P) in TR.items()}
open(OUT, 'w').write('// baked by scripts/ep05_bake_motion.py (source motion: CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu)\nconst MOTION=' + json.dumps({'fps': FPS, 'joints': JN, 'tracks': js}, separators=(',', ':')) + ';\n')
print(os.path.getsize(OUT) // 1024, 'KB')
