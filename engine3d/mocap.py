"""Mocap toolkit for the DarkPsychologi 3D stickman engine.

Loads CMU BVH clips (cgspeed conversion), resamples them, chains several clips into one
continuous performance (aligning position and heading, crossfading joint rotations), places
them in the world, and runs forward kinematics to get joint positions per frame.
BVH is Y-up and faces +Z; world output is Blender Z-up (x, -z, y).
"""
import numpy as np

SCALE = 0.056  # CMU BVH units -> metres (hips ~0.95 m)


# ---------------- quaternions (w, x, y, z) ----------------
def q_mul(a, b):
    w1, x1, y1, z1 = np.moveaxis(a, -1, 0)
    w2, x2, y2, z2 = np.moveaxis(b, -1, 0)
    return np.stack([w1*w2 - x1*x2 - y1*y2 - z1*z2, w1*x2 + x1*w2 + y1*z2 - z1*y2,
                     w1*y2 - x1*z2 + y1*w2 + z1*x2, w1*z2 + x1*y2 - y1*x2 + z1*w2], -1)


def q_axis(axis, ang):
    ang = np.asarray(ang, float)
    v = {'X': (1, 0, 0), 'Y': (0, 1, 0), 'Z': (0, 0, 1)}[axis]
    s = np.sin(ang / 2)
    return np.stack([np.cos(ang / 2), v[0] * s, v[1] * s, v[2] * s], -1)


def q_slerp(a, b, t):
    t = np.asarray(t, float)[..., None]
    d = np.sum(a * b, -1, keepdims=True)
    b = np.where(d < 0, -b, b)
    d = np.abs(d)
    lin = d > 0.9995
    th = np.arccos(np.clip(d, -1, 1))
    s = np.sin(th) + 1e-12
    out = np.where(lin, a + t * (b - a), (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / s)
    return out / np.linalg.norm(out, axis=-1, keepdims=True)


def q_to_m(q):
    w, x, y, z = np.moveaxis(q, -1, 0)
    return np.stack([np.stack([1 - 2*(y*y + z*z), 2*(x*y - z*w), 2*(x*z + y*w)], -1),
                     np.stack([2*(x*y + z*w), 1 - 2*(x*x + z*z), 2*(y*z - x*w)], -1),
                     np.stack([2*(x*z - y*w), 2*(y*z + x*w), 1 - 2*(x*x + y*y)], -1)], -2)


# ---------------- BVH ----------------
class Clip:
    """names[j], parent[j], offset[j] (m), root[N,3] (m), rot[N,J,4]; end sites kept as extra joints."""

    def __init__(self, path=None, fps=30):
        if path:
            self._load(path, fps)

    def _load(self, path, fps):
        txt = open(path).read()
        head, motion = txt.split('MOTION')
        tok = head.split()
        names, parent, offset, chans = [], [], [], []
        stack, i = [], 0
        while i < len(tok):
            t = tok[i]
            if t in ('ROOT', 'JOINT'):
                names.append(tok[i + 1]); parent.append(stack[-1] if stack else -1); i += 2
            elif t == 'End':
                names.append(names[stack[-1]] + '_End'); parent.append(stack[-1]); chans.append([]); i += 2
            elif t == '{':
                stack.append(len(names) - 1); i += 1
            elif t == '}':
                stack.pop(); i += 1
            elif t == 'OFFSET':
                offset.append([float(v) for v in tok[i + 1:i + 4]]); i += 4
            elif t == 'CHANNELS':
                n = int(tok[i + 1]); chans.append(tok[i + 2:i + 2 + n]); i += 2 + n
            else:
                i += 1
        lines = motion.strip().split('\n')
        ft = float(lines[1].split(':')[1])
        data = np.array([[float(v) for v in l.split()] for l in lines[2:] if l.strip()])
        data = data[1:]  # frame 1 is the added T-pose
        src_fps = 1 / ft
        n_out = int(len(data) / src_fps * fps)
        idx = np.clip(np.arange(n_out) * src_fps / fps, 0, len(data) - 1)
        J = len(names)
        self.names, self.parent = names, np.array(parent)
        self.offset = np.array(offset) * SCALE
        rot = np.zeros((len(data), J, 4)); rot[..., 0] = 1
        root = np.zeros((len(data), 3))
        c = 0
        for j in range(J):
            q = np.zeros((len(data), 4)); q[:, 0] = 1
            for ch in chans[j]:
                v = data[:, c]; c += 1
                if ch.endswith('position'):
                    root[:, 'XYZ'.index(ch[0])] = v * SCALE
                else:
                    q = q_mul(q, q_axis(ch[0], np.radians(v)))
            rot[:, j] = q
        # resample (slerp between neighbouring source frames)
        i0 = np.floor(idx).astype(int); i1 = np.minimum(i0 + 1, len(data) - 1); f = idx - i0
        self.root = root[i0] * (1 - f[:, None]) + root[i1] * f[:, None]
        self.rot = q_slerp(rot[i0], rot[i1], np.repeat(f[:, None], J, 1))
        self.fps = fps

    def copy(self):
        c = Clip(); c.__dict__.update({k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in self.__dict__.items()})
        return c

    def __len__(self):
        return len(self.root)

    def cut(self, a, b=None, speed=1.0):
        """seconds a..b, optional speed change (resampled)."""
        c = self.copy()
        n = len(self)
        b = n / self.fps if b is None else b
        idx = np.arange(a * self.fps, b * self.fps, speed)
        idx = np.clip(idx, 0, n - 1)
        i0 = np.floor(idx).astype(int); i1 = np.minimum(i0 + 1, n - 1); f = idx - i0
        c.root = self.root[i0] * (1 - f[:, None]) + self.root[i1] * f[:, None]
        c.rot = q_slerp(self.rot[i0], self.rot[i1], np.repeat(f[:, None], self.rot.shape[1], 1))
        return c

    def heading(self, i):
        fwd = q_to_m(self.rot[i, 0]) @ np.array([0, 0, 1.0])
        return np.arctan2(fwd[0], fwd[2])

    def turn_to(self, yaw, at=0, x=None, z=None):
        """rotate the whole clip about Y so frame `at` faces `yaw`; optionally move frame `at` root to x,z."""
        d = yaw - self.heading(at)
        qy = q_axis('Y', d)
        p0 = self.root[at].copy()
        rel = self.root - p0
        ca, sa = np.cos(d), np.sin(d)
        self.root = np.stack([p0[0] + ca * rel[:, 0] + sa * rel[:, 2], self.root[:, 1],
                              p0[2] - sa * rel[:, 0] + ca * rel[:, 2]], -1)
        self.rot[:, 0] = q_mul(np.broadcast_to(qy, self.rot[:, 0].shape), self.rot[:, 0])
        if x is not None:
            self.root[:, 0] += x - self.root[at, 0]
        if z is not None:
            self.root[:, 2] += z - self.root[at, 2]
        return self

    def hold(self, seconds):
        """freeze the last frame for `seconds` (with a tiny breathing sway so it never looks dead)."""
        n = int(seconds * self.fps)
        c = self.copy()
        t = np.arange(n) / self.fps
        r = np.repeat(self.root[-1:], n, 0); r[:, 1] += 0.004 * np.sin(t * 2.2)
        c.root = np.concatenate([self.root, r]); c.rot = np.concatenate([self.rot, np.repeat(self.rot[-1:], n, 0)])
        return c


def chain(*clips, blend=0.35):
    """play clips back to back; each next clip is aligned to where the previous one is `blend` s before
    its end, then joint rotations and root are crossfaded over that overlap."""
    out = clips[0].copy()
    for nxt in clips[1:]:
        k = max(1, int(blend * out.fps))
        a0 = len(out) - k
        b = nxt.copy().turn_to(out.heading(a0), 0, out.root[a0, 0], out.root[a0, 2])
        w = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))
        root_mix = out.root[a0:] * (1 - w[:, None]) + b.root[:k] * w[:, None]
        rot_mix = q_slerp(out.rot[a0:], b.rot[:k], np.repeat(w[:, None], out.rot.shape[1], 1))
        out.root = np.concatenate([out.root[:a0], root_mix, b.root[k:]])
        out.rot = np.concatenate([out.rot[:a0], rot_mix, b.rot[k:]])
    return out


def ground(clip, foot_names=('LeftToeBase_End', 'RightToeBase_End', 'LeftFoot', 'RightFoot'), floor=0.0):
    """shift each frame vertically (smoothed) so the lowest foot point rests on the floor."""
    P = fk(clip, blender=False)
    ids = [clip.names.index(n) for n in foot_names if n in clip.names]
    low = P[:, ids, 1].min(1)
    k = 9
    pad = np.pad(low, (k, k), mode='edge')
    sm = np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), 'valid')
    off = floor - np.minimum(low, sm)  # never sink below the floor
    clip.root[:, 1] += off
    return clip


def fk(clip, blender=True):
    """world joint positions [N, J, 3]."""
    N, J = len(clip), len(clip.names)
    M = q_to_m(clip.rot)  # N,J,3,3
    Rw = np.zeros((N, J, 3, 3)); Pw = np.zeros((N, J, 3))
    for j in range(J):
        p = clip.parent[j]
        if p < 0:
            Rw[:, j] = M[:, j]; Pw[:, j] = clip.root + clip.offset[j]
        else:
            Rw[:, j] = Rw[:, p] @ M[:, j]
            Pw[:, j] = Pw[:, p] + (Rw[:, p] @ clip.offset[j])
    if blender:
        return np.stack([Pw[..., 0], -Pw[..., 2], Pw[..., 1]], -1)
    return Pw
