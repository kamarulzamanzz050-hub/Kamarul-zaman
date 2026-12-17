"""Post pass for rendered frames: upscale to 1080x1920, bloom, 2D rain, vignette, film grain, then H.264.
usage: python post.py FRAMEDIR OUT.mp4 [--fps 30] [--rain 1] [--stills 10,50]
"""
import sys, os, glob, subprocess, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1080, 1920


def rain_layer(t, seed=11, far=380, near=110):
    rng = np.random.default_rng(seed)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for n, sp, ln, al, wd in ((far, (1300, 1800), (16, 30), (40, 75), 1), (near, (2400, 3300), (45, 95), (60, 115), 2)):
        xs = rng.uniform(-60, W + 60, n); ys = rng.uniform(0, H, n); sps = rng.uniform(*sp, n)
        lns = rng.uniform(*ln, n); als = rng.uniform(*al, n)
        for x, y0, s, L, a in zip(xs, ys, sps, lns, als):
            y = (y0 + s * t) % (H + L) - L
            dx = 0.12 * L
            d.line([(x, y), (x + dx, y + L)], fill=(200, 215, 240, int(a)), width=wd)
    return lay


def process(img, t, rain=True, idx=0):
    im = img.convert('RGB').resize((W, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    # bloom
    lum = a.mean(-1, keepdims=True)
    br = np.clip((lum - 0.55) / 0.45, 0, 1) * a
    small = Image.fromarray((br * 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR)
    bl = np.asarray(small.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    bl2 = np.asarray(small.filter(ImageFilter.GaussianBlur(28)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    a = a + 0.45 * bl + 0.35 * bl2
    # vignette
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.5) / (H * 0.62)) ** 2)
    a *= (1 - 0.45 * np.clip(r - 0.45, 0, 1) ** 1.4)[..., None]
    # grain
    g = np.random.default_rng(1000 + idx).normal(0, 0.007, (H // 2, W // 2)).astype(np.float32)
    g = np.asarray(Image.fromarray(((g + 0.5) * 255).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255 - 0.5
    a += g[..., None]
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    if rain:
        out = Image.alpha_composite(out.convert('RGBA'), rain_layer(t)).convert('RGB')
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--fps', type=int, default=30); ap.add_argument('--rain', type=int, default=1)
    ap.add_argument('--stills', default=None)
    A = ap.parse_args()
    files = sorted(glob.glob(os.path.join(A.src, 'f*.jpg')))
    if A.stills:
        os.makedirs(A.out, exist_ok=True)
        for k in map(int, A.stills.split(',')):
            f = os.path.join(A.src, f'f{k:04d}.jpg')
            process(Image.open(f), (k - 1) / A.fps, A.rain, k).save(os.path.join(A.out, f't_{(k - 1) / A.fps:.2f}.jpg'), quality=92)
        sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(A.fps), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', A.out], stdin=subprocess.PIPE)
    for i, f in enumerate(files):
        ff.stdin.write(process(Image.open(f), i / A.fps, A.rain, i + 1).tobytes())
    ff.stdin.close(); ff.wait()
