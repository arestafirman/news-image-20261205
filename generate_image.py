#!/usr/bin/env python3
"""Render entry.png: the world news of Saturday 5 December 2026 in one image.

Offline and deterministic: PIL only, no network, no randomness, no clock.
All facts come from the locked story list for 5 Dec 2026 (29 stories).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
NAVY = (15, 42, 68)
NAVY2 = (23, 58, 92)
CREAM = (250, 246, 236)
PAPER = (255, 253, 247)
INK = (26, 26, 26)
MUTED = (92, 88, 80)
RED = (179, 55, 46)
GOLD = (217, 164, 65)
YELLOW = (250, 204, 84)
TEAL = (31, 122, 116)
GREEN = (46, 125, 50)
AMBER = (176, 116, 18)
PURPLE = (106, 61, 140)
LINE = (214, 206, 188)
SKY = (168, 205, 232)
SEA = (64, 128, 178)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

_cache = {}


def font(size, kind="sans"):
    key = (size, kind)
    if key not in _cache:
        path = {"serif": SERIF_B, "sans": SANS, "bold": SANS_B}[kind]
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def tw(draw, text, fnt):
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0]


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if tw(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_font(draw, text, max_w, max_lines, start, kind="serif", floor=12):
    size = start
    while size > floor:
        fnt = font(size, kind)
        if len(wrap(draw, text, fnt, max_w)) <= max_lines:
            return fnt
        size -= 1
    return font(floor, kind)


def block(draw, x, y, text, fnt, fill, max_w, leading, max_lines=99, align="left"):
    lines = wrap(draw, text, fnt, max_w)[:max_lines]
    for i, line in enumerate(lines):
        lx = x
        if align == "center":
            lx = x + (max_w - tw(draw, line, fnt)) / 2
        draw.text((lx, y + i * leading), line, font=fnt, fill=fill)
    return y + len(lines) * leading, len(lines)


def chip(draw, x, y, text, bg, fg=(255, 255, 255), size=10):
    fnt = font(size, "bold")
    w = tw(draw, text, fnt) + 12
    draw.rounded_rectangle([x, y, x + w, y + size + 7], 4, fill=bg)
    draw.text((x + 6, y + 3), text, font=fnt, fill=fg)
    return w


def badge(draw, x, y, n, r=13):
    draw.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED, outline=(255, 255, 255), width=2)
    fnt = font(14 if n < 10 else 12, "bold")
    draw.text((x + r - tw(draw, str(n), fnt) / 2, y + r - 8), str(n),
              font=fnt, fill=(255, 255, 255))


def card(draw, box, fill=PAPER):
    draw.rounded_rectangle(box, 8, fill=fill, outline=LINE, width=1)


# ---------------------------------------------------------------- scenes
def sky(draw, box, top, bottom):
    x0, y0, x1, y1 = box
    steps = 24
    for i in range(steps):
        t = i / (steps - 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        draw.rectangle([x0, y0 + (y1 - y0) * i / steps,
                        x1, y0 + (y1 - y0) * (i + 1) / steps + 1], fill=col)


def clip_scene(img, box, painter):
    """Paint a scene on its own layer so nothing spills outside the box.

    Scenes are painted at a fixed 0.36 aspect and fitted into the box, so a
    short tile scene still shows the whole scene instead of a crop.
    """
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0
    # Fixed-size canvas: scene proportions stay as designed at any box size.
    layer = Image.new("RGB", (320, 115), CREAM)
    d = ImageDraw.Draw(layer)
    painter(d, (0, 0, 320, 115))
    img.paste(layer.resize((w, h), Image.LANCZOS), (x0, y0))
    d2 = ImageDraw.Draw(img)
    d2.rounded_rectangle([x0, y0, x1 - 1, y1 - 1], 6, outline=LINE, width=1)
    return d2


def buildings(d, box, base, colour, lit=(250, 214, 120), seed=3, max_h=0.62):
    x0, y0, x1, y1 = box
    w = x1 - x0
    x = x0 + 2
    i = 0
    while x < x1 - 8:
        bw = 14 + ((i * 37 + seed * 11) % 22)
        bh = (y1 - y0) * max_h * (0.45 + ((i * 53 + seed * 7) % 55) / 100)
        d.rectangle([x, base - bh, min(x + bw, x1 - 2), base], fill=colour)
        for wy in range(int(base - bh) + 5, int(base) - 6, 9):
            for wx in range(int(x) + 3, int(min(x + bw, x1 - 2)) - 4, 7):
                if (wx * 7 + wy * 13 + seed) % 5 in (0, 1):
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=lit)
        x += bw + 3
        i += 1


def person(d, x, y, s, colour):
    d.ellipse([x - s * 0.16, y - s, x + s * 0.16, y - s * 0.68], fill=colour)
    d.line([x, y - s * 0.68, x, y - s * 0.3], fill=colour, width=max(2, int(s * 0.14)))
    d.line([x, y - s * 0.3, x - s * 0.2, y], fill=colour, width=max(2, int(s * 0.12)))
    d.line([x, y - s * 0.3, x + s * 0.2, y], fill=colour, width=max(2, int(s * 0.12)))


def tent(d, x, y, w, h, colour, flap):
    d.polygon([(x, y), (x + w / 2, y - h), (x + w, y)], fill=colour)
    d.polygon([(x + w * 0.38, y), (x + w / 2, y - h * 0.62), (x + w * 0.62, y)], fill=flap)


def flame(d, x, y, s):
    d.polygon([(x - s * 0.4, y), (x, y - s), (x + s * 0.4, y)], fill=(232, 116, 32))
    d.polygon([(x - s * 0.2, y), (x, y - s * 0.62), (x + s * 0.2, y)], fill=(250, 204, 84))


def scene_ukraine(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (16, 28, 58), (84, 72, 92))
    d.ellipse([x1 - 52, y0 + 10, x1 - 26, y0 + 36], fill=(240, 236, 210))
    for i in range(26):  # stars / drone specks
        sx = x0 + 8 + (i * 61) % max(10, x1 - x0 - 16)
        sy = y0 + 6 + (i * 29) % 34
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(220, 226, 240))
    # missile trails
    for i, sx in enumerate((x0 + 30, x0 + 120, x0 + 210)):
        d.line([sx, y0 + 8, sx + 66, y0 + 58], fill=(250, 190, 90), width=2)
        d.ellipse([sx + 62, y0 + 54, sx + 72, y0 + 64], fill=(255, 150, 60))
    # drone silhouette
    cx, cy = x0 + (x1 - x0) * 0.62, y0 + 26
    d.line([cx - 16, cy - 8, cx + 16, cy + 8], fill=(10, 12, 20), width=3)
    d.line([cx - 16, cy + 8, cx + 16, cy - 8], fill=(10, 12, 20), width=3)
    for dx, dy in ((-16, -8), (16, 8), (-16, 8), (16, -8)):
        d.ellipse([cx + dx - 5, cy + dy - 2, cx + dx + 5, cy + dy + 2], fill=(10, 12, 20))
    buildings(d, box, y1 - 26, (24, 30, 48), seed=5)
    # power pylon
    px = x0 + 34
    d.line([px - 14, y1 - 26, px, y0 + 30], fill=(8, 10, 16), width=3)
    d.line([px + 14, y1 - 26, px, y0 + 30], fill=(8, 10, 16), width=3)
    d.line([px - 20, y0 + 40, px + 20, y0 + 40], fill=(8, 10, 16), width=3)
    d.line([px - 16, y0 + 54, px + 16, y0 + 54], fill=(8, 10, 16), width=2)
    # dam + river
    d.rectangle([x0, y1 - 26, x1, y1], fill=(38, 84, 120))
    d.rectangle([x0 + (x1 - x0) * 0.55, y1 - 38, x1 - 6, y1 - 24], fill=(120, 124, 130))
    for i in range(6):
        gx = x0 + (x1 - x0) * 0.57 + i * 20
        d.rectangle([gx, y1 - 36, gx + 8, y1 - 25], fill=(70, 76, 84))
    flame(d, x0 + (x1 - x0) * 0.8, y1 - 38, 30)


def scene_mine(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (250, 214, 150), (238, 168, 104))
    d.ellipse([x0 + 18, y0 + 8, x0 + 52, y0 + 42], fill=(252, 226, 140))
    w = x1 - x0
    # jagged desert ridges (not pyramids): several peaks with shaded faces
    ridge = [(x0, y1 - 30), (x0 + w * 0.14, y0 + 44), (x0 + w * 0.26, y0 + 58),
             (x0 + w * 0.4, y0 + 30), (x0 + w * 0.52, y0 + 52),
             (x0 + w * 0.68, y0 + 24), (x0 + w * 0.8, y0 + 48),
             (x0 + w * 0.92, y0 + 36), (x1, y1 - 30)]
    d.polygon(ridge, fill=(156, 96, 62))
    for i in range(1, len(ridge) - 1, 2):  # shaded faces
        d.polygon([ridge[i], ridge[i + 1], (ridge[i + 1][0], y1 - 30)],
                  fill=(128, 76, 50))
    # copper-gold seam band across the ridge
    d.line([(x0 + w * 0.08, y1 - 44), (x0 + w * 0.44, y0 + 52),
            (x0 + w * 0.72, y0 + 44), (x1 - 12, y1 - 48)],
           fill=(217, 164, 65), width=4)
    d.rectangle([x0, y1 - 30, x1, y1], fill=(222, 178, 118))
    # mine headframe
    hx = x0 + w * 0.5
    d.line([hx - 30, y1 - 28, hx, y0 + 26], fill=(48, 36, 28), width=6)
    d.line([hx + 30, y1 - 28, hx, y0 + 26], fill=(48, 36, 28), width=6)
    d.line([hx - 21, y1 - 54, hx + 21, y1 - 54], fill=(48, 36, 28), width=4)
    d.line([hx - 26, y1 - 40, hx + 26, y1 - 40], fill=(48, 36, 28), width=3)
    d.ellipse([hx - 11, y0 + 19, hx + 11, y0 + 41], outline=(48, 36, 28), width=4)
    d.line([hx, y0 + 41, hx, y1 - 46], fill=(48, 36, 28), width=3)
    d.rectangle([hx - 14, y1 - 46, hx + 14, y1 - 28], fill=(90, 64, 44))
    # camp tents + truck
    for i, tx in enumerate((x0 + 10, x0 + 66, x1 - 122, x1 - 64)):
        tent(d, tx, y1 - 16, 54, 30, (236, 228, 208), (120, 104, 84))
    d.rectangle([x0 + w * 0.68, y1 - 32, x0 + w * 0.68 + 34, y1 - 20], fill=(70, 90, 110))
    d.ellipse([x0 + w * 0.68 + 4, y1 - 22, x0 + w * 0.68 + 13, y1 - 13], fill=(30, 30, 30))
    d.ellipse([x0 + w * 0.68 + 22, y1 - 22, x0 + w * 0.68 + 31, y1 - 13], fill=(30, 30, 30))


def scene_gaza(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (70, 84, 104), (140, 152, 164))
    for i in range(7):  # storm clouds
        cx = x0 + 26 + i * (x1 - x0 - 40) / 6
        d.ellipse([cx - 34, y0 + 2, cx + 34, y0 + 34], fill=(52, 62, 78))
        d.ellipse([cx - 20, y0 + 16, cx + 24, y0 + 42], fill=(64, 76, 92))
    for i in range(46):  # rain
        rx = x0 + 6 + (i * 47) % max(10, x1 - x0 - 12)
        ry = y0 + 34 + (i * 31) % 40
        d.line([rx, ry, rx - 5, ry + 12], fill=(196, 220, 240), width=2)
    # flooded ground
    d.rectangle([x0, y1 - 42, x1, y1], fill=(86, 118, 138))
    for i in range(10):
        ry = y1 - 36 + (i % 3) * 9
        rx = x0 + 8 + i * (x1 - x0 - 60) / 9
        d.arc([rx, ry, rx + 44, ry + 10], 0, 180, fill=(170, 205, 226), width=2)
    for i in range(6):  # tents standing in water
        tx = x0 + 10 + i * (x1 - x0 - 70) / 5
        tent(d, tx, y1 - 30, 56, 38, (232, 224, 204) if i % 2 else (206, 196, 172),
             (110, 96, 78))
        d.rectangle([tx + 4, y1 - 32, tx + 52, y1 - 28], fill=(120, 152, 170))


def scene_execution(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (196, 214, 232), (232, 228, 214))
    d.rectangle([x0, y1 - 26, x1, y1], fill=(150, 140, 122))
    # prison wall
    wx = x0 + (x1 - x0) * 0.52
    d.rectangle([wx, y0 + 14, x1 - 6, y1 - 26], fill=(168, 152, 132))
    for ry in range(int(y0) + 22, int(y1) - 30, 10):
        d.line([wx, ry, x1 - 6, ry], fill=(140, 124, 106), width=1)
    # US flag on pole
    fx = x0 + 16
    d.line([fx, y0 + 8, fx, y1 - 26], fill=(70, 70, 70), width=3)
    fw, fh = 62, 34
    for i in range(7):
        d.rectangle([fx + 2, y0 + 8 + i * fh / 7, fx + 2 + fw, y0 + 8 + (i + 1) * fh / 7],
                    fill=(178, 52, 52) if i % 2 == 0 else (248, 246, 240))
    d.rectangle([fx + 2, y0 + 8, fx + 2 + fw * 0.42, y0 + 8 + fh * 4 / 7], fill=(38, 58, 110))
    for r in range(3):
        for c in range(4):
            d.ellipse([fx + 6 + c * 6, y0 + 12 + r * 6, fx + 9 + c * 6, y0 + 15 + r * 6],
                      fill=(255, 255, 255))
    # target + post
    tx, ty = wx + (x1 - wx) / 2, y0 + (y1 - y0) * 0.44
    for r, col in ((19, (248, 246, 240)), (13, RED), (8, (248, 246, 240)), (3, RED)):
        d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=col)
    d.rectangle([tx - 3, ty + 16, tx + 3, y1 - 26], fill=(90, 70, 50))


def scene_gambia(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (150, 205, 238), (226, 240, 244))
    d.ellipse([x1 - 44, y0 + 6, x1 - 16, y0 + 34], fill=(252, 224, 120))
    d.rectangle([x0, y1 - 30, x1, y1], fill=(196, 168, 116))
    # polling station
    bx = x0 + (x1 - x0) * 0.44
    d.rectangle([bx, y0 + 24, x1 - 10, y1 - 30], fill=(244, 238, 222))
    d.polygon([(bx - 4, y0 + 24), ((bx + x1 - 10) / 2, y0 + 8), (x1 - 6, y0 + 24)],
              fill=(150, 84, 52))
    d.rectangle([bx + 12, y0 + 36, bx + 34, y1 - 30], fill=(90, 70, 54))
    d.rectangle([x1 - 44, y0 + 36, x1 - 20, y0 + 54], fill=(120, 170, 200))
    # marble drum
    dx, dy = x0 + 42, y1 - 32
    d.ellipse([dx - 24, dy - 52, dx + 24, dy - 38], fill=(90, 90, 96))
    d.rectangle([dx - 24, dy - 45, dx + 24, dy], fill=(120, 122, 130))
    d.ellipse([dx - 24, dy - 8, dx + 24, dy + 2], fill=(90, 90, 96))
    cols = [RED, GOLD, TEAL, NAVY2, (240, 240, 240), GREEN]
    for i in range(14):
        mx = dx - 16 + (i * 11) % 34
        my = dy - 40 + (i * 17) % 30
        d.ellipse([mx, my, mx + 8, my + 8], fill=cols[i % len(cols)])
    # queue of voters
    for i in range(4):
        person(d, bx - 14 - i * 17, y1 - 30, 32, (52, 52, 66) if i % 2 else (120, 60, 50))


def scene_nigeria(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (120, 104, 96), (214, 176, 140))
    for i in range(6):  # smoke
        cx = x0 + 24 + i * (x1 - x0 - 40) / 5
        d.ellipse([cx - 20, y0 + 2 + (i % 2) * 8, cx + 20, y0 + 26 + (i % 2) * 8],
                  fill=(86, 80, 78))
    d.rectangle([x0, y1 - 28, x1, y1], fill=(140, 108, 72))
    for i in range(4):  # huts, some burning
        hx = x0 + 8 + i * (x1 - x0 - 20) / 4
        hw = (x1 - x0 - 20) / 4 - 8
        d.rectangle([hx, y1 - 50, hx + hw, y1 - 28], fill=(188, 152, 108))
        d.polygon([(hx - 3, y1 - 50), (hx + hw / 2, y1 - 72), (hx + hw + 3, y1 - 50)],
                  fill=(120, 84, 48) if i % 2 else (74, 58, 44))
        d.rectangle([hx + hw / 2 - 5, y1 - 42, hx + hw / 2 + 5, y1 - 28], fill=(70, 50, 36))
        if i in (0, 2, 3):
            flame(d, hx + hw * 0.3, y1 - 48, 32)
            flame(d, hx + hw * 0.72, y1 - 44, 24)


def scene_riyadh(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (24, 36, 72), (96, 88, 110))
    d.ellipse([x0 + 12, y0 + 6, x0 + 34, y0 + 28], fill=(240, 236, 210))
    # intercepted missile arc + burst
    pts = []
    for i in range(21):
        t = i / 20
        px = x0 + 14 + t * (x1 - x0) * 0.62
        py = y1 - 30 - math.sin(t * math.pi * 0.72) * (y1 - y0 - 26)
        pts.append((px, py))
    d.line(pts, fill=(250, 196, 96), width=2)
    bx, by = pts[-1]
    for a in range(8):
        ang = a * math.pi / 4
        d.line([bx, by, bx + math.cos(ang) * 15, by + math.sin(ang) * 15],
               fill=(255, 170, 70), width=3)
    d.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=(255, 220, 150))
    buildings(d, (x0, y0, x0 + (x1 - x0) * 0.72, y1), y1 - 30, (30, 40, 64), seed=9)
    # pier + water
    d.rectangle([x0 + (x1 - x0) * 0.72, y1 - 30, x1, y1], fill=(44, 96, 138))
    d.rectangle([x0 + (x1 - x0) * 0.74, y1 - 38, x1 - 4, y1 - 30], fill=(150, 140, 124))
    for i in range(3):
        px = x0 + (x1 - x0) * 0.78 + i * 16
        d.rectangle([px, y1 - 30, px + 4, y1 - 18], fill=(110, 100, 86))
    flame(d, x1 - 22, y1 - 38, 20)


def tanker(d, box, fire=True):
    x0, y0, x1, y1 = box
    sky(d, box, (170, 208, 234), (226, 238, 240))
    d.rectangle([x0, y1 - 38, x1, y1], fill=(52, 116, 160))
    for i in range(6):
        ry = y1 - 32 + (i % 2) * 9
        rx = x0 + 6 + i * (x1 - x0 - 50) / 5
        d.arc([rx, ry, rx + 40, ry + 9], 0, 180, fill=(170, 210, 235), width=2)
    # hull
    hy = y1 - 46
    d.polygon([(x0 + 14, hy), (x1 - 30, hy), (x1 - 14, hy + 12), (x0 + 26, hy + 12)],
              fill=(52, 58, 68))
    d.rectangle([x0 + 14, hy - 4, x1 - 30, hy], fill=(150, 60, 48))
    for i in range(4):  # deck tanks / pipes
        tx = x0 + 34 + i * (x1 - x0 - 90) / 3
        d.rectangle([tx, hy - 14, tx + 16, hy - 4], fill=(196, 200, 204))
    d.rectangle([x1 - 48, hy - 26, x1 - 32, hy - 4], fill=(238, 238, 234))
    d.rectangle([x1 - 45, hy - 23, x1 - 35, hy - 17], fill=(90, 140, 180))
    if fire:
        flame(d, x0 + (x1 - x0) * 0.42, hy - 12, 34)
        d.ellipse([x0 + (x1 - x0) * 0.42 - 16, y0 + 4, x0 + (x1 - x0) * 0.42 + 20, y0 + 26],
                  fill=(96, 92, 90))


def scene_tanker(d, box):
    tanker(d, box, fire=True)
    x0, y0, x1, y1 = box
    fnt = font(34, "serif")
    d.text((x1 - 36, y0 + 2), "?", font=fnt, fill=RED)
    chip(d, x0 + 104, y0 + 6, "UNVERIFIED", PURPLE, size=11)


def scene_doha(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (140, 196, 232), (230, 240, 242))
    buildings(d, box, y1 - 30, (150, 168, 186), lit=(220, 232, 240), seed=4, max_h=0.5)
    # forum hall with dome
    cx = (x0 + x1) / 2
    d.rectangle([cx - 52, y1 - 58, cx + 52, y1 - 30], fill=(244, 238, 224))
    d.pieslice([cx - 40, y1 - 92, cx + 40, y1 - 44], 180, 360, fill=(38, 110, 130))
    d.line([cx, y1 - 92, cx, y1 - 102], fill=(90, 90, 90), width=2)
    for i in range(5):
        d.rectangle([cx - 42 + i * 19, y1 - 52, cx - 32 + i * 19, y1 - 30], fill=(120, 170, 200))
    d.rectangle([x0, y1 - 30, x1, y1], fill=(120, 160, 110))
    # flags row
    cols = [RED, TEAL, GOLD, NAVY2, GREEN, PURPLE]
    for i in range(6):
        fx = x0 + 14 + i * (x1 - x0 - 28) / 5
        d.line([fx, y1 - 30, fx, y1 - 56], fill=(80, 80, 80), width=2)
        d.polygon([(fx, y1 - 56), (fx + 15, y1 - 51), (fx, y1 - 46)], fill=cols[i])


def scene_convoy(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (158, 206, 236), (236, 240, 232))
    # shrine hill
    d.polygon([(x1 - 86, y1 - 40), (x1 - 40, y0 + 18), (x1, y1 - 40)], fill=(128, 158, 104))
    d.rectangle([x1 - 52, y0 + 22, x1 - 30, y0 + 42], fill=(248, 244, 232))
    d.polygon([(x1 - 55, y0 + 22), (x1 - 41, y0 + 10), (x1 - 27, y0 + 22)], fill=(170, 80, 56))
    d.rectangle([x0, y1 - 40, x1, y1], fill=(96, 96, 100))
    for i in range(6):
        d.rectangle([x0 + 8 + i * (x1 - x0) / 6, y1 - 28, x0 + 26 + i * (x1 - x0) / 6, y1 - 25],
                    fill=(250, 220, 120))
    # cars
    for i, cx in enumerate((x0 + 16, x0 + 78)):
        cy = y1 - 40
        d.rounded_rectangle([cx, cy - 16, cx + 52, cy - 2], 5,
                            fill=(240, 240, 238) if i == 0 else (60, 70, 90))
        d.polygon([(cx + 10, cy - 16), (cx + 18, cy - 26), (cx + 38, cy - 26), (cx + 44, cy - 16)],
                  fill=(140, 180, 205))
        for wx in (cx + 10, cx + 38):
            d.ellipse([wx, cy - 8, wx + 11, cy + 3], fill=(26, 26, 26))
    # flying stones + crowd
    for i in range(5):
        sx = x0 + 118 + i * 13
        sy = y0 + 30 + (i % 3) * 9
        d.ellipse([sx, sy, sx + 6, sy + 6], fill=(110, 104, 96))
        d.arc([sx - 26, sy - 6, sx + 8, sy + 26], 300, 60, fill=(150, 146, 138), width=1)
    for i in range(5):
        person(d, x0 + 132 + i * 15, y1 - 40, 28, (90, 60, 50) if i % 2 else (52, 64, 84))


def scene_football(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (30, 44, 84), (70, 90, 130))
    # stands with crowd dots
    d.rectangle([x0, y0 + 16, x1, y1 - 42], fill=(44, 58, 96))
    cols = [(240, 240, 240), (60, 90, 200), (220, 60, 60), (250, 220, 140)]
    for i in range(90):
        cx = x0 + 5 + (i * 37) % max(10, x1 - x0 - 10)
        cy = y0 + 20 + (i * 23) % max(8, y1 - y0 - 68)
        d.ellipse([cx, cy, cx + 4, cy + 4], fill=cols[i % 4])
    # floodlights
    for fx in (x0 + 18, x1 - 18):
        d.line([fx, y0 + 16, fx, y0 + 4], fill=(200, 205, 215), width=2)
        d.ellipse([fx - 7, y0 + 1, fx + 7, y0 + 9], fill=(255, 250, 210))
    # pitch
    d.rectangle([x0, y1 - 42, x1, y1], fill=(52, 140, 70))
    d.line([x0, y1 - 42, x1, y1 - 42], fill=(240, 248, 240), width=2)
    d.ellipse([(x0 + x1) / 2 - 24, y1 - 42, (x0 + x1) / 2 + 24, y1 - 14],
              outline=(240, 248, 240), width=2)
    # scoreboard + red card
    fnt = font(19, "bold")
    label = "CHE 3-0 LIV"
    sw = tw(d, label, fnt) + 18
    d.rounded_rectangle([(x0 + x1 - sw) / 2, y0 + 16, (x0 + x1 + sw) / 2, y0 + 46], 4,
                        fill=(12, 16, 28), outline=GOLD, width=2)
    d.text(((x0 + x1 - tw(d, label, fnt)) / 2, y0 + 21), label, font=fnt, fill=YELLOW)
    d.rectangle([x1 - 34, y1 - 72, x1 - 16, y1 - 44], fill=(214, 40, 36))
    person(d, x0 + 36, y1 - 26, 38, (240, 240, 240))
    person(d, x0 + 68, y1 - 26, 38, (200, 40, 40))


def scene_f1(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (250, 196, 140), (238, 150, 110))  # Abu Dhabi dusk
    d.ellipse([x1 - 50, y0 + 8, x1 - 20, y0 + 38], fill=(252, 226, 150))
    buildings(d, (x0, y0, x0 + (x1 - x0) * 0.5, y1), y1 - 40, (120, 96, 110),
              lit=(250, 220, 150), seed=6, max_h=0.55)
    # track
    d.rectangle([x0, y1 - 40, x1, y1], fill=(70, 70, 76))
    d.rectangle([x0, y1 - 40, x1, y1 - 34], fill=(214, 40, 36))
    for i in range(8):
        if i % 2 == 0:
            d.rectangle([x0 + i * (x1 - x0) / 8, y1 - 40, x0 + (i + 1) * (x1 - x0) / 8, y1 - 34],
                        fill=(248, 248, 248))
    # F1 car
    cx, cy = x0 + (x1 - x0) * 0.3, y1 - 46
    d.polygon([(cx, cy), (cx + 26, cy - 12), (cx + 58, cy - 13), (cx + 92, cy - 4),
               (cx + 104, cy)], fill=(30, 44, 110))
    d.polygon([(cx + 30, cy - 12), (cx + 42, cy - 24), (cx + 58, cy - 24), (cx + 62, cy - 13)],
              fill=(24, 32, 80))
    d.ellipse([cx + 44, cy - 30, cx + 56, cy - 19], fill=(250, 220, 90))  # helmet
    d.rectangle([cx - 6, cy - 26, cx + 4, cy - 8], fill=(30, 44, 110))     # rear wing
    d.rectangle([cx - 10, cy - 28, cx + 6, cy - 23], fill=(214, 40, 36))
    d.rectangle([cx + 96, cy - 6, cx + 112, cy - 1], fill=(24, 32, 80))    # front wing
    for wx in (cx + 12, cx + 76):
        d.ellipse([wx, cy - 9, wx + 20, cy + 11], fill=(18, 18, 18))
        d.ellipse([wx + 6, cy - 3, wx + 14, cy + 5], fill=(200, 200, 205))
    # chequered flag + POLE
    fx, fy = x1 - 58, y0 + 8
    d.line([fx, fy, fx, fy + 44], fill=(70, 70, 70), width=2)
    for r in range(4):
        for c in range(6):
            d.rectangle([fx + 2 + c * 7, fy + r * 6, fx + 9 + c * 7, fy + 6 + r * 6],
                        fill=(20, 20, 20) if (r + c) % 2 else (250, 250, 250))
    chip(d, x1 - 62, y1 - 66, "POLE", NAVY, fg=YELLOW, size=14)


def scene_nauru(d, box):
    x0, y0, x1, y1 = box
    sky(d, box, (140, 208, 238), (224, 244, 244))
    d.ellipse([x0 + 14, y0 + 6, x0 + 42, y0 + 34], fill=(252, 226, 130))
    d.rectangle([x0, y1 - 40, x1, y1], fill=(52, 150, 180))
    for i in range(6):
        ry = y1 - 34 + (i % 2) * 10
        rx = x0 + 6 + i * (x1 - x0 - 50) / 5
        d.arc([rx, ry, rx + 40, ry + 9], 0, 180, fill=(190, 230, 240), width=2)
    # island
    cx = (x0 + x1) / 2
    d.pieslice([cx - 78, y1 - 74, cx + 78, y1 - 16], 180, 360, fill=(240, 224, 180))
    d.pieslice([cx - 64, y1 - 78, cx + 64, y1 - 24], 180, 360, fill=(96, 168, 96))
    # palms
    for px, ph in ((cx - 46, 42), (cx + 40, 48)):
        d.line([px, y1 - 44, px + 6, y1 - 44 - ph], fill=(120, 88, 54), width=4)
        for a in (-2.6, -2.0, -1.4, -0.8, -0.2):
            ex = px + 6 + math.cos(a) * 25
            ey = y1 - 44 - ph + math.sin(a) * 13
            d.line([px + 6, y1 - 44 - ph, ex, ey], fill=(44, 132, 66), width=3)
    # clinic sign with cross
    sx = cx - 17
    d.rectangle([sx, y1 - 78, sx + 36, y1 - 48], fill=(250, 250, 248), outline=LINE)
    d.rectangle([sx + 14, y1 - 74, sx + 22, y1 - 52], fill=RED)
    d.rectangle([sx + 8, y1 - 67, sx + 28, y1 - 59], fill=RED)
    chip(d, cx - 38, y0 + 5, "HIV TEST", RED, size=12)


SCENES = {
    "ukraine": scene_ukraine, "mine": scene_mine, "gaza": scene_gaza,
    "execution": scene_execution, "gambia": scene_gambia, "nigeria": scene_nigeria,
    "riyadh": scene_riyadh, "tanker": scene_tanker, "doha": scene_doha,
    "convoy": scene_convoy, "football": scene_football, "f1": scene_f1,
    "nauru": scene_nauru,
}

STATUS = {"CONFIRMED": GREEN, "OFFICIAL": NAVY2, "REPORTED": AMBER, "CLAIM": PURPLE}

HEROES = [
    dict(n=1, scene="ukraine", tag="UKRAINE · WAR", stat="12 DEAD",
         head="Russian strikes kill at least 12 across Ukraine",
         body="123 drones + 25 cruise missiles; all cruise missiles downed. "
              "Ballistics hit Kyiv + Kaniv dam. Deaths: Kyiv, Zaporizhzhia, "
              "Balabyne, Rivne, Izium; power cuts.",
         why="Grid strikes leave cities dark in winter.",
         src="5 Dec · Reuters · Al Jazeera", status="CONFIRMED"),
    dict(n=2, scene="mine", tag="PAKISTAN · SECURITY", stat="8 HOSTAGES DEAD",
         head="Mine siege ends: 8 hostages and 7 gunmen dead",
         body="Troops cleared the BLF raid on Barrick's Reko Diq copper-gold camp, "
              "Chagai. Dead: 5 Pakistanis, 2 South Africans, 1 Australian, "
              "1 soldier; 1,000+ evacuated.",
         why="The raid hits a giant untapped copper-gold deposit.",
         src="5 Dec · AP · Barrick", status="CONFIRMED"),
    dict(n=3, scene="gaza", tag="GAZA · HUMANITARIAN", stat="12 CAMPS FLOODED",
         head="Storms flood 12 Gaza camps; WHO warns on meningitis",
         body="Rain swamped 12 displacement camps, 4,000+ people; about 1.4 "
              "million still live in tents. WHO warned Friday: 570 meningitis "
              "cases since mid-Oct.",
         why="Floodwater spreads disease in the camps.",
         src="5 Dec · Al Jazeera · WHO", status="REPORTED"),
]

TILES = [
    dict(n=4, scene="execution", tag="UNITED STATES · JUSTICE",
         head="Firing squad executes Fort Hood gunman",
         body="Hasan killed 13 at Fort Hood in 2009; dead 19:17 UTC. First US "
              "military execution since 1961.",
         src="Army · AP", status="CONFIRMED"),
    dict(n=5, scene="gambia", tag="THE GAMBIA · ELECTION",
         head="Polls close; Gambia counts marble votes",
         body="Barrow vs six rivals incl. Darboe; 1,146,474 registered, 1,773 "
              "stations. Results due Sunday.",
         src="IEC · Reuters", status="OFFICIAL"),
    dict(n=6, scene="nigeria", tag="NIGERIA · VIOLENCE",
         head="Plateau village toll rises to 62, group says",
         body="Berom youth group raised toll from 30: 58 residents + 4 security "
              "killed Thu–Fri; 1,000+ houses burnt.",
         src="Reuters · BusinessDay", status="REPORTED"),
    dict(n=7, scene="riyadh", tag="SAUDI ARABIA · YEMEN",
         head="Riyadh missile downed; Houthis hit Farasan pier",
         body="Missile toward Riyadh intercepted, third night running; Farasan "
              "pier hit, no casualties.",
         src="Reuters · SPA", status="OFFICIAL"),
    dict(n=8, scene="tanker", tag="IRAN · GULF",
         head="IRGC says 5 tankers exploded in the Gulf",
         body="Claims blasts hit ships in eastern Hormuz oil transfers; no names, "
              "no independent confirmation.",
         src="IRGC via Al Jazeera · AP", status="CLAIM"),
    dict(n=9, scene="doha", tag="QATAR · DIPLOMACY",
         head="Doha Forum opens on 'global trust'",
         body="6,750 people, 126 countries. Guterres pitches Hormuz deal; "
              "Araghchi: war or diplomacy.",
         src="Doha Forum · Reuters", status="OFFICIAL"),
    dict(n=10, scene="convoy", tag="VENEZUELA · POLITICS",
         head="Stones and bottles thrown at Machado convoy",
         body="Unhurt en route to Coromoto shrine; ~400 pro-government "
              "protesters; González joined.",
         src="Reuters · AFP", status="CONFIRMED"),
    dict(n=11, scene="football", tag="ENGLAND · FOOTBALL",
         head="Chelsea beat 10-man Liverpool 3–0",
         body="Caicedo 17'; Barcola sent off on the hour; Emegha 82' + Estêvão "
              "87' sealed it at Stamford Bridge.",
         src="Sky · Guardian", status="CONFIRMED"),
    dict(n=12, scene="f1", tag="UAE · FORMULA 1",
         head="Hadjar takes maiden F1 pole in Abu Dhabi",
         body="Red Bull's Isack Hadjar 1:23.956, +0.117 ahead of Antonelli; "
              "Russell third for Sunday's finale.",
         src="F1 · Reuters", status="CONFIRMED"),
    dict(n=13, scene="nauru", tag="NAURU · HEALTH",
         head="Nauru orders HIV tests for Fiji arrivals",
         body="Travellers 13+ from Fiji need an official test (in force since "
              "1 Dec) amid Fiji's HIV emergency.",
         src="ABC · AFP", status="CONFIRMED"),
]

NUMBERS = [
    ("12", "killed in strikes on Ukraine", 1),
    ("8", "hostages dead, Reko Diq mine", 2),
    ("62", "Plateau toll reported Sat", 6),
    ("1961", "previous US military execution", 4),
    ("1.15m", "Gambia voter roll", 5),
    ("3–0", "Chelsea beat 10-man Liverpool", 11),
]

TIMELINE = [
    ("03:59", "Tianwen-2 asteroid samples"),
    ("04:56", "Tanker hit off Fujairah"),
    ("08:00", "Gambia polls open"),
    ("12:30", "Chelsea–Liverpool kick-off"),
    ("14:00", "Abu Dhabi qualifying"),
    ("17:00", "Gambia polls close"),
    ("19:17", "Hasan pronounced dead"),
    ("23:30", "Canada–Jamaica kick-off"),
]

BRIEFS = [
    (14, "CHINA·SPACE", "Tianwen-2 grabs first asteroid samples 03:59 UTC", "CNSA"),
    (15, "UKRAINE", "Truce lets crews restore Zaporizhzhia plant power", "IAEA"),
    (16, "UAE·GULF", "Tanker hit off Fujairah 04:56 UTC; 33 crew safe", "UKMTO"),
    (17, "UGANDA", "Bus–taxi crash in Kassanda kills 10, 6 critical", "Police"),
    (18, "GREECE", "Cyberattack takes tax portal offline ~3 hours", "BBC"),
    (19, "INDIA", "SpiceJet halts scheduled flights 5–10 Dec", "PTI"),
    (20, "AUSTRALIA", "Heatwave day two: high fire danger in Sydney", "Reuters"),
    (21, "MARKETS", "Bitcoin steadies, closes $45,028 after Friday plunge", "CoinDesk"),
    (22, "ITALY", "Meloni promises €2.5bn energy-bills package at Atreju", "LaPresse"),
    (23, "LEBANON", "Hezbollah chief launches protest campaign", "Reuters"),
    (24, "US", "Mangione asks for 25 years max; prosecutors seek life", "Reuters"),
    (25, "EUROPE", "Seven teams book Women's World Cup places; Iceland first", "AP"),
    (26, "CANADA", "Canada beat Jamaica 3–1, first CONCACAF crown since 2010", "AP"),
    (27, "GHANA", "Ghana thrash Papua New Guinea 7–0; South Africa advance", "FIFA"),
    (28, "US", "'Chicago Med' star Marlyne Barrett dies at 48", "NBC"),
    (29, "US", "Measles cases hit 6,943, highest since 1991", "Xinhua"),
]

# Simplified continent outlines as (lon, lat) polygons for the locator map.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 62),
     (-78, 58), (-65, 50), (-55, 47), (-65, 44), (-70, 42), (-74, 39), (-76, 35),
     (-80, 32), (-81, 26), (-84, 30), (-89, 30), (-94, 29), (-97, 26), (-97, 22),
     (-94, 18), (-87, 21), (-88, 16), (-83, 9), (-79, 9), (-86, 13), (-92, 15),
     (-97, 16), (-102, 18), (-105, 20), (-110, 24), (-114, 29), (-117, 33),
     (-122, 37), (-124, 42), (-124, 47), (-130, 54), (-140, 60), (-152, 60),
     (-162, 61), (-168, 66)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3), (-35, -8),
     (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-58, -39), (-62, -41),
     (-65, -45), (-67, -50), (-68, -54), (-71, -54), (-74, -50), (-73, -44),
     (-73, -37), (-71, -30), (-70, -20), (-70, -18), (-75, -15), (-79, -8),
     (-81, -4), (-80, 1), (-77, 4), (-79, 9)],
    # Africa
    [(-6, 35), (10, 37), (20, 32), (30, 31), (33, 27), (36, 22), (39, 20),
     (43, 12), (48, 11), (51, 12), (48, 5), (42, -2), (40, -10), (36, -20),
     (33, -26), (28, -33), (20, -35), (17, -32), (14, -22), (12, -15), (13, -10),
     (9, -1), (9, 4), (4, 6), (-3, 5), (-8, 5), (-13, 8), (-17, 15), (-16, 21),
     (-15, 25), (-10, 29), (-6, 35)],
    # Europe
    [(-9, 43), (-2, 44), (0, 46), (-2, 49), (2, 51), (5, 53), (8, 55), (8, 57),
     (12, 56), (18, 56), (21, 55), (24, 58), (28, 59), (30, 60), (25, 66),
     (18, 69), (12, 65), (5, 61), (5, 59), (10, 59), (12, 54), (14, 50),
     (18, 48), (23, 48), (28, 46), (30, 46), (28, 41), (23, 40), (22, 37),
     (19, 40), (16, 40), (16, 38), (12, 44), (8, 44), (3, 43), (0, 39),
     (-2, 37), (-6, 36), (-9, 37), (-9, 43)],
    # Britain
    [(-5, 50), (-2, 51), (1, 52), (0, 54), (-2, 57), (-4, 58), (-6, 57),
     (-5, 54), (-3, 53), (-5, 51), (-5, 50)],
    # Asia
    [(30, 60), (40, 64), (55, 68), (70, 72), (90, 75), (110, 74), (130, 72),
     (150, 70), (170, 67), (178, 65), (162, 60), (156, 52), (142, 50),
     (140, 40), (129, 38), (126, 34), (122, 31), (120, 25), (110, 20),
     (108, 12), (104, 8), (100, 6), (98, 10), (94, 17), (91, 22), (88, 22),
     (80, 15), (77, 8), (72, 20), (66, 25), (61, 25), (57, 27), (59, 22),
     (55, 17), (52, 15), (45, 12), (43, 12), (42, 20), (39, 21), (36, 28),
     (34, 31), (36, 36), (30, 36), (27, 37), (30, 41), (33, 42), (36, 41),
     (40, 43), (47, 42), (50, 44), (48, 47), (40, 47), (33, 46), (30, 46),
     (30, 60)],
    # Indonesia / SE Asia islands (rough)
    [(95, 5), (104, -3), (110, -7), (119, -9), (131, -4), (141, -3), (146, -6),
     (141, -8), (132, -8), (120, -10), (106, -8), (97, 2), (95, 5)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (118, -35), (124, -33), (130, -32),
     (136, -35), (140, -38), (145, -38), (150, -37), (153, -30), (153, -25),
     (150, -22), (146, -19), (143, -15), (142, -11), (141, -13), (136, -15),
     (135, -12), (132, -11), (126, -14), (122, -17), (118, -20), (113, -22)],
    # New Zealand
    [(167, -46), (171, -42), (174, -39), (178, -37), (176, -38), (174, -41),
     (170, -44), (167, -46)],
]

# Pin positions (lon, lat); Gulf cluster nudged apart so numbers stay readable.
PINS = {1: (31, 49), 2: (64, 29), 3: (34, 31), 4: (-98, 31), 5: (-16, 13),
        6: (9, 9), 7: (41, 21), 8: (58, 29), 9: (50, 26), 10: (-66, 8),
        11: (-1, 52), 12: (56, 22), 13: (167, -1)}


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 8, fill=(186, 218, 236), outline=LINE, width=1)

    def proj(lon, lat):
        px = x0 + 6 + (lon + 180) / 360 * (x1 - x0 - 12)
        py = y0 + 6 + (78 - lat) / 140 * (y1 - y0 - 12)
        return px, py

    for poly in CONTINENTS:
        draw.polygon([proj(lon, lat) for lon, lat in poly],
                     fill=(238, 226, 196), outline=(176, 158, 118))
    for n, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        r = 8
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                     outline=(255, 255, 255), width=1)
        fnt = font(10, "bold")
        draw.text((px - tw(draw, str(n), fnt) / 2, py - 6), str(n),
                  font=fnt, fill=(255, 255, 255))


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    M = 14
    CW = W - 2 * M

    # ---------------------------------------------------------- masthead
    d.rectangle([0, 0, W, 96], fill=NAVY)
    d.rectangle([0, 92, W, 96], fill=GOLD)
    d.text((M, 7), "THE WORLD IN ONE DAY · EVERY STORY HAPPENED OR WAS FIRST "
                    "REPORTED SAT 5 DEC 2026", font=font(12, "bold"), fill=YELLOW)
    d.text((M, 23), "Saturday 5 December 2026", font=font(46, "serif"),
           fill=(255, 255, 255))
    d.text((M, 74), "Russian strikes kill 12 in Ukraine · Reko Diq siege ends · "
                    "Fort Hood gunman executed · Gambia counts marbles",
           font=font(13), fill=(214, 226, 240))
    bx = W - M - 216
    d.rounded_rectangle([bx, 24, W - M, 88], 8, fill=NAVY2, outline=GOLD, width=1)
    block(d, bx + 12, 30, "29 STORIES", font(21, "serif"), YELLOW, 192, 24, align="center")
    block(d, bx + 12, 56, "6 CONTINENTS + SPACE", font(11, "bold"),
          (255, 255, 255), 192, 14, align="center")
    block(d, bx + 12, 71, "ALL DATED 5 DEC 2026", font(11, "bold"),
          (214, 226, 240), 192, 14, align="center")

    # ---------------------------------------------------------- numbers
    y = 102
    d.text((M, y), "SATURDAY IN NUMBERS", font=font(12, "bold"), fill=RED)
    d.line([M + 168, y + 8, W - M, y + 8], fill=LINE, width=1)
    y = 118
    cell = CW / 6
    for i, (num, label, story) in enumerate(NUMBERS):
        cx = M + i * cell
        if i:
            d.line([cx, y, cx, y + 38], fill=LINE, width=1)
        nf = font(27, "serif")
        d.text((cx + 6, y + 2), num, font=nf, fill=NAVY)
        badge(d, cx + cell - 24, y, story, r=9)
        lx = cx + 12 + tw(d, num, nf)
        block(d, lx, y + 1, label, font(10), MUTED, cx + cell - 26 - lx, 11,
              max_lines=4)

    # ---------------------------------------------------------- timeline
    y = 162
    d.text((M, y), "THE DAY IN UTC", font=font(12, "bold"), fill=RED)
    d.line([M + 118, y + 8, W - M, y + 8], fill=LINE, width=1)
    ty = y + 34
    d.line([M + 8, ty, W - M - 8, ty], fill=NAVY2, width=2)
    step = (CW - 16) / 8
    for i, (hhmm, label) in enumerate(TIMELINE):
        cx = M + 8 + step * i + step / 2
        d.ellipse([cx - 5, ty - 5, cx + 5, ty + 5], fill=RED, outline=(255, 255, 255), width=1)
        fnt = font(13, "bold")
        d.text((cx - tw(d, hhmm, fnt) / 2, ty - 22), hhmm, font=fnt, fill=NAVY)
        block(d, cx - step / 2 + 3, ty + 8, label, font(10), INK, step - 6, 11,
              max_lines=2, align="center")

    # ---------------------------------------------------------- heroes
    hy = 228
    hero_h = 232
    col_w = (CW - 16) / 3
    for i, hero in enumerate(HEROES):
        x = M + i * (col_w + 8)
        card(d, [x, hy, x + col_w, hy + hero_h])
        d = clip_scene(img, (x + 6, hy + 6, x + col_w - 6, hy + 94),
                       SCENES[hero["scene"]])
        badge(d, x + 12, hy + 12, hero["n"])
        sw = tw(d, hero["stat"], font(11, "bold")) + 12
        chip(d, x + col_w - 12 - sw, hy + 12, hero["stat"], RED, size=11)
        chip(d, x + 12, hy + 74, hero["src"], NAVY, size=9)
        cw_ = tw(d, hero["status"], font(9, "bold")) + 12
        chip(d, x + col_w - 12 - cw_, hy + 74, hero["status"],
             STATUS[hero["status"]], size=9)
        ty2 = hy + 100
        d.text((x + 10, ty2), hero["tag"], font=font(11, "bold"), fill=RED)
        ty2 += 15
        hf = fit_font(d, hero["head"], col_w - 20, 2, 21)
        ty2, _ = block(d, x + 10, ty2, hero["head"], hf, INK, col_w - 20, 23, max_lines=2)
        ty2 += 2
        block(d, x + 10, ty2, hero["body"], font(11), (52, 50, 46),
              col_w - 20, 13, max_lines=3)
        wy = hy + hero_h - 30
        d.rectangle([x + 10, wy, x + 13, wy + 24], fill=GOLD)
        block(d, x + 19, wy, "WHY IT MATTERS: " + hero["why"], font(10, "bold"),
              NAVY, col_w - 29, 12, max_lines=2)

    # ---------------------------------------------------------- tiles
    ty0 = hy + hero_h + 8
    tile_h = 130
    tile_w = (CW - 4 * 6) / 5
    for i, tile in enumerate(TILES):
        row, col = divmod(i, 5)
        x = M + col * (tile_w + 6)
        y = ty0 + row * (tile_h + 6)
        card(d, [x, y, x + tile_w, y + tile_h])
        d = clip_scene(img, (x + 5, y + 5, x + tile_w - 5, y + 49), SCENES[tile["scene"]])
        badge(d, x + 9, y + 9, tile["n"], r=10)
        cw_ = tw(d, tile["status"], font(8, "bold")) + 10
        chip(d, x + tile_w - 9 - cw_, y + 33, tile["status"],
             STATUS[tile["status"]], size=8)
        ty2 = y + 52
        d.text((x + 8, ty2), tile["tag"], font=font(9, "bold"), fill=RED)
        ty2 += 12
        hf = fit_font(d, tile["head"], tile_w - 16, 2, 14, floor=12)
        ty2, _ = block(d, x + 8, ty2, tile["head"], hf, INK, tile_w - 16, 15, max_lines=2)
        block(d, x + 8, ty2 + 1, tile["body"], font(10), (52, 50, 46),
              tile_w - 16, 11, max_lines=3)
        chip(d, x + 9, y + 33, tile["src"], NAVY, size=8)

    # ---------------------------------------------------------- map + briefs
    by = ty0 + 2 * tile_h + 6 + 8
    map_w, map_h = 332, 126
    d.text((M, by), "WHERE IT HAPPENED", font=font(12, "bold"), fill=RED)
    draw_map(d, (M, by + 18, M + map_w, by + 18 + map_h))
    d.text((M, by + 148), "Pins match stories 1–13 · 6 continents + space",
           font=font(11, "bold"), fill=NAVY)
    d.text((M, by + 164), "Gulf pins 7–9 and 12 nudged apart to stay readable.",
           font=font(10), fill=MUTED)

    bx = M + map_w + 12
    bw = W - M - bx
    d.text((bx, by), "ALSO ON SATURDAY — 14 TO 29", font=font(12, "bold"), fill=RED)
    d.line([bx + 232, by + 8, W - M, by + 8], fill=LINE, width=1)
    colw = (bw - 10) / 2
    for i, (n, region, text, src) in enumerate(BRIEFS):
        col, row = divmod(i, 8)
        x = bx + col * (colw + 10)
        y = by + 18 + row * 21
        d.text((x, y), str(n), font=font(11, "bold"), fill=RED)
        full = region + "  " + text + " — " + src
        lines = wrap(d, full, font(10), colw - 30)[:2]
        for j, line in enumerate(lines):
            if j == 0 and line.startswith(region):
                d.text((x + 24, y), region, font=font(10, "bold"), fill=NAVY)
                rest = line[len(region):]
                d.text((x + 24 + tw(d, region, font(10, "bold")), y), rest,
                       font=font(10), fill=INK)
            else:
                d.text((x + 24, y + j * 11), line, font=font(10), fill=INK)

    # ---------------------------------------------------------- date check
    dy = by + 192
    d.rounded_rectangle([M, dy, W - M, dy + 42], 8, fill=(244, 236, 214),
                        outline=GOLD, width=1)
    d.text((M + 10, dy + 4), "DATE CHECK", font=font(12, "bold"), fill=NAVY)
    half = (CW - 30) / 2
    block(d, M + 10, dy + 19,
          "LEFT OUT — NOT 5 DEC: Sydney 41.7°C + fire bans (Fri) · Bitcoin "
          "$42,000 low (Fri) · chess Game 9 (Fri) · Mauritania boat (1 Dec) · "
          "KZN gales (Fri) · Iran 3-tanker claim (Fri)",
          font(10), INK, half, 12, max_lines=2)
    block(d, M + 20 + half, dy + 19,
          "FLAGGED IN PLACE: WHO meningitis warning was Friday (story 3) · "
          "Nauru HIV-test order in force since 1 Dec (story 13). The rest "
          "happened or was first reported Sat 5 Dec.",
          font(10), INK, half, 12, max_lines=2)

    # ---------------------------------------------------------- footer
    fy = dy + 46
    d.rectangle([0, fy, W, H], fill=NAVY)
    x = M
    d.text((x, fy + 8), "HOW SURE ARE WE?", font=font(11, "bold"), fill=YELLOW)
    x += 128
    for label, meaning in (("CONFIRMED", "2+ outlets"), ("OFFICIAL", "govt / agency"),
                           ("REPORTED", "one wire / group"), ("CLAIM", "unverified")):
        x += chip(d, x, fy + 5, label, STATUS[label], size=9) + 5
        d.text((x, fy + 8), meaning, font=font(10), fill=(214, 226, 240))
        x += tw(d, meaning, font(10)) + 14
    d.text((M, fy + 27), "Scenes are illustrations, not photographs.  ·  "
                         "Sources named on every story.  ·  One image, one day: "
                         "Saturday 5 December 2026.",
           font=font(11), fill=(214, 226, 240))
    return img


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    render().save(out, "PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
