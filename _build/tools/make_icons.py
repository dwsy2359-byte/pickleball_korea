"""Draw the PWA and favicon icons into _build/icons (court blue square, yellow ball). Run once; build.py copies them."""
import os
from PIL import Image, ImageDraw
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'icons')
BLUE, BALL, LINE = (23, 69, 122), (228, 240, 60), (255, 255, 255)

def icon(size, ball=0.56, rounded=True):
    s = size * 4  # draw large, then shrink for smooth edges
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    g = ImageDraw.Draw(im)
    if rounded: g.rounded_rectangle([0, 0, s - 1, s - 1], radius=s // 5, fill=BLUE)
    else: g.rectangle([0, 0, s, s], fill=BLUE)
    w = max(4, s // 40)
    g.line([(0, s * 0.80), (s, s * 0.80)], fill=LINE, width=w)  # court baseline
    r = s * ball / 2; cx, cy = s / 2, s * 0.46
    g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BALL)
    hr = r * 0.11
    for dx, dy in [(-.42, -.38), (.05, -.55), (.45, -.25), (-.55, .1), (-.05, -.05), (.4, .22), (-.3, .45), (.15, .5)]:
        hx, hy = cx + dx * r, cy + dy * r
        g.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=(190, 200, 40))
    return im.resize((size, size), Image.LANCZOS)

os.makedirs(OUT, exist_ok=True)
icon(192).save(os.path.join(OUT, 'icon-192.png'))
icon(512).save(os.path.join(OUT, 'icon-512.png'))
icon(512, ball=0.44, rounded=False).save(os.path.join(OUT, 'icon-maskable-512.png'))
icon(180, rounded=False).convert('RGB').save(os.path.join(OUT, 'apple-touch-icon.png'))
icon(48).save(os.path.join(OUT, 'favicon-48.png'))
icon(48).save(os.path.join(OUT, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])  # /favicon.ico for browsers and search
print('ok')
