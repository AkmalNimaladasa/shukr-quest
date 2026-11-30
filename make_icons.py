#!/usr/bin/env python3
"""Generate Shukr Quest app icons (violet->teal radial, white crescent + star, gold check)."""
from PIL import Image, ImageDraw, ImageFilter
import math, pathlib
out = pathlib.Path(__file__).parent / 'icons'; out.mkdir(exist_ok=True)

def make(size, pad=0.0):
    S = 1024
    img = Image.new('RGB', (S, S))
    px = img.load()
    c1, c2 = (92, 44, 170), (240, 78, 106)
    for y in range(S):
        for x in range(S):
            t = min(1, math.hypot(x - S * 0.3, y - S * 0.25) / (S * 1.05))
            px[x, y] = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    d = ImageDraw.Draw(img)
    k = 1 - pad * 2
    cx, cy, r = S / 2, S / 2, S * 0.30 * k
    # crescent
    moon = Image.new('L', (S, S), 0); md = ImageDraw.Draw(moon)
    md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    off = r * 0.42
    md.ellipse([cx - r + off, cy - r - off * 0.55, cx + r + off, cy + r - off * 0.55], fill=0)
    img.paste((255, 255, 255), (0, 0), moon)
    # gold star
    sx, sy, sr = cx + r * 0.45, cy - r * 0.05, r * 0.30
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = sr if i % 2 == 0 else sr * 0.45
        pts.append((sx + rr * math.cos(a), sy + rr * math.sin(a)))
    d.polygon(pts, fill=(245, 196, 81))
    return img.resize((size, size), Image.LANCZOS)

make(512).save(out / 'icon-512.png')
make(192).save(out / 'icon-192.png')
make(180).save(out / 'apple-touch-icon.png')
make(512, pad=0.1).save(out / 'icon-maskable-512.png')
print('icons ok')
