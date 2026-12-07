"""Render an animated SVG banner: the name DUKE as extruded 3D letters,
shaded with ASCII luminance characters (donut.c style), swaying in 3D.
Camera sits at z = -DIST looking toward +z; y is up."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

NAME = "DUKE"
COLS, ROWS = 120, 34
FRAMES = 60
SHADES = ".,-~:;=!*#$@"
ASPECT = 0.6   # glyph width / line height in the SVG

# ---------- 1. rasterize name ----------
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", 72)
l, t, r, b = font.getbbox(NAME)
W, H = r - l + 8, b - t + 8
img = Image.new("L", (W, H), 0)
ImageDraw.Draw(img).text((4 - l, 4 - t), NAME, font=font, fill=255)
img = img.resize((W, int(H * 1.18)), Image.LANCZOS)
mask = np.array(img) > 127
H, W = mask.shape

# ---------- 2. point cloud with normals ----------
DEPTH = 13.0
pts, nrm = [], []
ys, xs = np.nonzero(mask)
for z, nz in ((-DEPTH / 2, -1.0), (DEPTH / 2, 1.0)):
    for dx in (0.25, 0.75):
        for dy in (0.25, 0.75):
            pts.append(np.stack([xs + dx, ys + dy, np.full(xs.shape, z)], 1))
            nrm.append(np.tile([0, 0, nz], (len(xs), 1)))
pad = np.pad(mask, 1).astype(int)
gx = pad[1:-1, 2:] - pad[1:-1, :-2]
gy = pad[2:, 1:-1] - pad[:-2, 1:-1]
ey, ex = np.nonzero(mask & ((gx != 0) | (gy != 0)))
en = np.stack([-gx[ey, ex], -gy[ey, ex], np.zeros(len(ex))], 1).astype(float)
en /= np.linalg.norm(en, axis=1, keepdims=True) + 1e-9
for z in np.arange(-DEPTH / 2 + 0.6, DEPTH / 2 + 0.01, 0.4):
    pts.append(np.stack([ex + 0.5, ey + 0.5, np.full(ex.shape, z)], 1)); nrm.append(en)
P = np.concatenate(pts).astype(float); N = np.concatenate(nrm).astype(float)
P[:, 0] -= W / 2; P[:, 1] = H / 2 - P[:, 1]; N[:, 1] *= -1     # center, y up

LIGHT = np.array([-0.42, 0.48, -0.77]); LIGHT /= np.linalg.norm(LIGHT)
DIST = 700.0
FOCAL = min(0.80 * COLS / W, 19 / (H * ASPECT)) * DIST          # fit width at rest


def render(t):
    ay = math.radians(26) * math.sin(2 * math.pi * t)
    ax = math.radians(12 + 7 * math.sin(4 * math.pi * t + 0.8))
    cy, sy, cx, sx = math.cos(ay), math.sin(ay), math.cos(ax), math.sin(ax)
    R = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    p, n = P @ R.T, N @ R.T
    zc = p[:, 2] + DIST
    c = np.round(COLS / 2 + FOCAL * p[:, 0] / zc).astype(int)
    rr = np.round(ROWS / 2 - ASPECT * FOCAL * p[:, 1] / zc).astype(int)   # glyph aspect
    vis = (n[:, 2] < 0.15) & (c >= 0) & (c < COLS) & (rr >= 0) & (rr < ROWS)
    lum = 0.08 + 0.92 * np.clip(n @ LIGHT, 0, 1)
    idx = np.nonzero(vis)[0]
    idx = idx[np.argsort(zc[idx])[::-1]]           # far first, near overwrites
    grid = np.full((ROWS, COLS), " ", dtype="<U1")
    grid[rr[idx], c[idx]] = np.array(list(SHADES))[np.clip((lum[idx] * (len(SHADES) - 1)).round().astype(int), 0, len(SHADES) - 1)]
    return ["".join(row).rstrip() for row in grid]


frames = [render(i / FRAMES) for i in range(FRAMES)]
_used = [r for fr in frames for r, line in enumerate(fr) if line.strip()]
_r0, _r1 = min(_used), max(_used)
frames = [fr[_r0:_r1 + 1] for fr in frames]
ROWS = _r1 - _r0 + 1

if __name__ == "__main__":
    for k in (0, FRAMES // 4, 3 * FRAMES // 4):
        print("\n".join(frames[k])); print("=" * COLS)
