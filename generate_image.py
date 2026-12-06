#!/usr/bin/env python3
"""Render a one-page broadsheet of Saturday 5 December 2026. Offline, deterministic."""
from PIL import Image, ImageDraw, ImageFont
import math, os

W = H = 1024
FD = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(FD + name, int(size))
SERIF = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANSB = "DejaVuSans-Bold.ttf"

NAVY = (13, 42, 74); NAVY2 = (18, 58, 99); CREAM = (250, 243, 222)
PAPER = (247, 245, 240); INK = (24, 28, 34); MUT = (96, 104, 114)
RED = (196, 38, 38); GOLD = (244, 190, 60); LINE = (205, 208, 210)
WHITE = (255, 255, 255)
CHIP = {"CONFIRMED": (22, 128, 74), "OFFICIAL": (31, 95, 168),
        "REPORTED": (196, 124, 18), "CLAIM": (150, 52, 140)}

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

def tw(text, f):
    return d.textlength(text, font=f)

def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(t, f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def para(text, x, y, f, maxw, lh, fill=INK, maxlines=99):
    for i, ln in enumerate(wrap(text, f, maxw)[:maxlines]):
        d.text((x, y + i * lh), ln, font=f, fill=fill)
    return y + min(len(wrap(text, f, maxw)), maxlines) * lh

def badge(cx, cy, n, r=13):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=WHITE, width=2)
    f = font(SANSB, max(8, r * 1.05) if n < 10 else max(7.5, r * 0.92))
    d.text((cx - tw(str(n), f) / 2, cy - r * 0.62), str(n), font=f, fill=WHITE)

def chip(x_right, y, status):
    f = font(SANSB, 8.5)
    w = tw(status, f) + 12
    d.rounded_rectangle([x_right - w, y, x_right, y + 15], 7, fill=CHIP[status])
    d.text((x_right - w + 6, y + 2.5), status, font=f, fill=WHITE)

# ---------- little drawn scenes (illustrations, not photographs) ----------
def sky(box, top, bot):
    x0, y0, x1, y1 = box
    for i in range(int(y1 - y0)):
        t = i / max(1, (y1 - y0))
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        d.line([x0, y0 + i, x1, y0 + i], fill=c)

def burst(cx, cy, r, col=(255, 214, 110), n=12):
    for a in range(n):
        ang = a * 2 * math.pi / n
        r2 = r * (1.0 if a % 2 == 0 else 0.62)
        d.line([cx, cy, cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)], fill=col, width=max(2, int(r / 7)))
    d.ellipse([cx - r * .34, cy - r * .34, cx + r * .34, cy + r * .34], fill=(255, 244, 190))
    d.ellipse([cx - r * .16, cy - r * .16, cx + r * .16, cy + r * .16], fill=(255, 150, 50))

def trail(xa, ya, xb, yb, lift, col, wd=3, dots=False):
    pts = []
    for i in range(25):
        t = i / 24
        pts.append((xa + (xb - xa) * t, ya + (yb - ya) * t - lift * 4 * t * (1 - t)))
    if dots:
        for px, py in pts[::3]:
            d.ellipse([px - wd / 2, py - wd / 2, px + wd / 2, py + wd / 2], fill=col)
    else:
        d.line(pts, fill=col, width=wd)

def scene(box, kind):
    x0, y0, x1, y1 = [float(v) for v in box]
    w, h = x1 - x0, y1 - y0
    u = h / 100.0  # unit so the same drawing works big and small
    def X(fx): return x0 + fx * w
    def Y(fy): return y0 + fy * h
    if kind == 1:  # Kyiv night skyline, curved missile trails, burst, pylon, dam + river
        sky(box, (16, 34, 78), (78, 122, 178))
        for sx, sy in [(.14, .08), (.3, .2), (.46, .06), (.6, .14), (.74, .05), (.9, .3)]:
            d.ellipse([X(sx), Y(sy), X(sx) + 3 * u, Y(sy) + 3 * u], fill=(220, 232, 250))
        d.ellipse([X(.86), Y(.06), X(.86) + 24 * u, Y(.06) + 24 * u], fill=(245, 240, 200))
        d.ellipse([X(.875), Y(.045), X(.875) + 20 * u, Y(.045) + 20 * u], fill=(30, 52, 96))
        # curved incoming trails arcing across the sky + dotted drone paths
        trail(X(.13), Y(.34), X(.52), Y(.16), 26 * u, (255, 176, 92), max(2, int(3 * u)))
        trail(X(.2), Y(.42), X(.66), Y(.24), 30 * u, (255, 205, 130), max(2, int(2.5 * u)))
        trail(X(.98), Y(.36), X(.58), Y(.13), 24 * u, (190, 226, 255), max(2, int(2.5 * u)), dots=True)
        trail(X(.06), Y(.2), X(.4), Y(.3), 14 * u, (255, 150, 90), max(2, int(2 * u)), dots=True)
        # skyline (kept clear of the badge corner)
        for fx, fh in [(.01, .42), (.1, .6), (.2, .48), (.31, .68), (.43, .53), (.54, .64), (.79, .58), (.9, .5)]:
            d.rectangle([X(fx), Y(.82 - fh * .72), X(fx) + .08 * w, Y(.82)], fill=(22, 30, 52))
            d.rectangle([X(fx), Y(.82 - fh * .72), X(fx) + .08 * w, Y(.82 - fh * .72) + 3 * u], fill=(52, 72, 112))
            for r in range(4):
                for c in range(2):
                    if (r * 2 + c + int(fx * 20)) % 3:
                        d.rectangle([X(fx) + 5 * u + c * 10 * u, Y(.82 - fh * .72) + 7 * u + r * 11 * u,
                                     X(fx) + 10 * u + c * 10 * u, Y(.82 - fh * .72) + 12 * u + r * 11 * u], fill=GOLD)
        # power pylon with cross-arms, braces and sagging cables
        px = X(.705)
        d.line([px - 16 * u, Y(.82), px, Y(.24)], fill=(205, 222, 242), width=max(2, int(3 * u)))
        d.line([px + 16 * u, Y(.82), px, Y(.24)], fill=(205, 222, 242), width=max(2, int(3 * u)))
        for fy, half in [(.32, 30), (.44, 24), (.58, 17), (.72, 11)]:
            d.line([px - half * u, Y(fy), px + half * u, Y(fy)], fill=(205, 222, 242), width=max(2, int(2.5 * u)))
        for fy, half in [(.44, 24), (.58, 17)]:
            d.line([px - half * u, Y(fy), px + (half - 7) * u, Y(fy + .14)], fill=(150, 176, 210), width=max(1, int(1.6 * u)))
            d.line([px + half * u, Y(fy), px - (half - 7) * u, Y(fy + .14)], fill=(150, 176, 210), width=max(1, int(1.6 * u)))
        trail(px - 30 * u, Y(.32), X(.47), Y(.4), -9 * u, (170, 198, 232), max(1, int(1.8 * u)))
        trail(px + 30 * u, Y(.32), X(.97), Y(.42), -8 * u, (170, 198, 232), max(1, int(1.8 * u)))
        trail(px - 24 * u, Y(.44), X(.5), Y(.52), -8 * u, (140, 170, 210), max(1, int(1.5 * u)))
        trail(px + 24 * u, Y(.44), X(.95), Y(.54), -7 * u, (140, 170, 210), max(1, int(1.5 * u)))
        for dx in (-30, 30):
            d.ellipse([px + dx * u - 3 * u, Y(.32), px + dx * u + 3 * u, Y(.32) + 7 * u], fill=(255, 214, 110))
        # drones with rotors at the head of two trails
        for fx, fy in [(.52, .16), (.66, .24), (.4, .3)]:
            d.line([X(fx) - 13 * u, Y(fy) - 4 * u, X(fx) + 13 * u, Y(fy) - 4 * u], fill=WHITE, width=max(2, int(2 * u)))
            d.line([X(fx) - 9 * u, Y(fy) + 5 * u, X(fx) + 9 * u, Y(fy) + 5 * u], fill=(200, 216, 240), width=max(1, int(1.6 * u)))
            d.ellipse([X(fx) - 5 * u, Y(fy) - 4 * u, X(fx) + 5 * u, Y(fy) + 6 * u], fill=(238, 242, 248))
            d.ellipse([X(fx) - 2.5 * u, Y(fy) - 1 * u, X(fx) + 2.5 * u, Y(fy) + 4 * u], fill=RED)
        # interception flash where the dotted path ends
        burst(X(.575), Y(.135), 21 * u)
        burst(X(.845), Y(.46), 11 * u, (255, 190, 100), 10)
        # dam wall with spillway arches over the river
        d.rectangle([x0, Y(.82), x1, Y(.9)], fill=(158, 166, 174))
        d.rectangle([x0, Y(.82), x1, Y(.845)], fill=(196, 202, 208))
        for i in range(9):
            ax = X(.04 + i * .11)
            d.arc([ax, Y(.845), ax + .07 * w, Y(.915)], 180, 360, fill=(96, 106, 118), width=max(2, int(2.5 * u)))
            d.line([ax + .035 * w, Y(.87), ax + .035 * w, Y(.9)], fill=(120, 132, 146), width=max(1, int(1.6 * u)))
        d.rectangle([x0, Y(.9), x1, y1], fill=(36, 96, 150))
        for i in range(7):
            wx = X(.03 + i * .14)
            d.arc([wx, Y(.925), wx + 30 * u, Y(.925) + 9 * u], 0, 180, fill=(168, 216, 248), width=max(1, int(2 * u)))
        for fx in (.16, .44, .82):
            d.line([X(fx), Y(.905), X(fx) + 16 * u, Y(.905)], fill=(255, 214, 120), width=max(1, int(2 * u)))
    elif kind == 2:  # brick wall, big flag, big target + chair on gravel (no people)
        sky(box, (238, 230, 212), (214, 202, 176))
        # brick courses with staggered vertical joints
        for row in range(7):
            by = Y(.04 + row * .105)
            d.line([x0, by, x1, by], fill=(196, 180, 150), width=max(1, int(1.6 * u)))
            off = 26 * u if row % 2 else 0
            for col in range(7):
                bx = x0 + off + col * 52 * u
                d.line([bx, by, bx, by + .105 * h], fill=(202, 188, 158), width=max(1, int(1.4 * u)))
            for col in range(6):
                if (row + col) % 3 == 0:
                    d.rectangle([x0 + off + col * 52 * u + 3 * u, by + 3 * u,
                                 x0 + off + col * 52 * u + 49 * u, by + .105 * h - 3 * u], fill=(226, 208, 182))
        # ground: gravel yard with shadow pools
        d.rectangle([x0, Y(.78), x1, y1], fill=(158, 144, 118))
        d.rectangle([x0, Y(.78), x1, Y(.805)], fill=(182, 168, 138))
        for i in range(46):
            gx, gy = X((i * 53 % 97) / 100), Y(.83 + (i * 29 % 14) / 100)
            d.ellipse([gx, gy, gx + 4 * u, gy + 2.5 * u], fill=(128, 114, 90) if i % 2 else (196, 182, 150))
        d.ellipse([X(.52), Y(.9), X(.92), Y(.985)], fill=(138, 124, 100))
        d.ellipse([X(.04), Y(.9), X(.42), Y(.97)], fill=(146, 132, 106))
        # big US flag on a pole, waving edge
        d.line([X(.075), Y(.06), X(.075), Y(.9)], fill=(96, 88, 78), width=max(2, int(3.5 * u)))
        d.ellipse([X(.075) - 4 * u, Y(.03), X(.075) + 4 * u, Y(.03) + 8 * u], fill=GOLD)
        fx, fy, fw, fh = X(.085), Y(.09), .36 * w, .52 * h
        for i in range(7):
            wave = 5 * u if i % 2 else 0
            d.polygon([(fx, fy + i * fh / 7), (fx + fw, fy + i * fh / 7 + wave),
                       (fx + fw, fy + (i + 1) * fh / 7 + wave), (fx, fy + (i + 1) * fh / 7)],
                      fill=(178, 34, 52) if i % 2 == 0 else WHITE)
        d.polygon([(fx, fy), (fx + fw * .44, fy), (fx + fw * .44, fy + fh * 4 / 7), (fx, fy + fh * 4 / 7)],
                  fill=(40, 52, 110))
        for r in range(4):
            for c in range(5):
                sx, sy = fx + 6 * u + c * 9.5 * u, fy + 4 * u + r * 6.5 * u
                d.ellipse([sx, sy, sx + 4.5 * u, sy + 4.5 * u], fill=WHITE)
        d.polygon([(fx, fy + fh), (fx + fw, fy + fh), (fx + fw, fy + fh + 4 * u), (fx, fy + fh + 4 * u)],
                  fill=(150, 140, 118))
        # big concentric target, centre-right
        cx, cy = X(.72), Y(.37)
        d.ellipse([cx - 35 * u, cy - 35 * u, cx + 35 * u, cy + 35 * u], fill=(70, 62, 52))
        for rr, col in [(32, RED), (24, WHITE), (17, RED), (10, WHITE), (4.5, RED)]:
            d.ellipse([cx - rr * u, cy - rr * u, cx + rr * u, cy + rr * u], fill=col)
        d.line([cx - 32 * u, cy, cx + 32 * u, cy], fill=(120, 110, 96), width=1)
        d.line([cx, cy - 32 * u, cx, cy + 32 * u], fill=(120, 110, 96), width=1)
        # large wooden chair centred under the target
        d.rectangle([X(.615), Y(.5), X(.645), Y(.76)], fill=(96, 68, 42))
        d.rectangle([X(.795), Y(.5), X(.825), Y(.76)], fill=(96, 68, 42))
        for fy2 in (.52, .6, .68):
            d.rectangle([X(.615), Y(fy2), X(.825), Y(fy2) + 6 * u], fill=(122, 88, 54))
        d.rectangle([X(.6), Y(.74), X(.84), Y(.8)], fill=(110, 78, 48))
        d.rectangle([X(.6), Y(.74), X(.84), Y(.765)], fill=(140, 102, 64))
        for lx in (.615, .8):
            d.rectangle([X(lx), Y(.8), X(lx) + .025 * w, Y(.94)], fill=(96, 68, 42))
        d.line([X(.63), Y(.88), X(.81), Y(.88)], fill=(122, 88, 54), width=max(2, int(3 * u)))
        # low sandbag row along the wall base, left of the chair
        for i in range(4):
            sx = X(.465 + i * .033)
            d.rounded_rectangle([sx, Y(.72), sx + .036 * w, Y(.79)], int(6 * u), fill=(176, 162, 128),
                                outline=(140, 128, 98), width=1)
    elif kind == 3:  # desert mine: headframe, camp tents, truck on dusty road, sun
        sky(box, (252, 206, 138), (253, 238, 198))
        # sun with rays, top right clear of the badge
        scx, scy = X(.9), Y(.26)
        for a in range(12):
            ang = a * math.pi / 6
            d.line([scx + 19 * u * math.cos(ang), scy + 19 * u * math.sin(ang),
                    scx + 25 * u * math.cos(ang), scy + 25 * u * math.sin(ang)],
                   fill=(248, 168, 52), width=max(2, int(3 * u)))
        d.ellipse([scx - 17 * u, scy - 17 * u, scx + 17 * u, scy + 17 * u], fill=(252, 190, 64))
        d.ellipse([scx - 12 * u, scy - 12 * u, scx + 12 * u, scy + 12 * u], fill=(253, 214, 110))
        # layered ridges with shaded faces and scree lines
        d.polygon([(x0, Y(.72)), (X(.24), Y(.26)), (X(.52), Y(.72))], fill=(182, 124, 80))
        d.polygon([(X(.24), Y(.26)), (X(.52), Y(.72)), (X(.3), Y(.72))], fill=(160, 104, 64))
        d.polygon([(X(.4), Y(.72)), (X(.7), Y(.34)), (x1, Y(.72))], fill=(202, 146, 96))
        d.polygon([(X(.7), Y(.34)), (x1, Y(.72)), (X(.76), Y(.72))], fill=(182, 126, 82))
        for fx, fy in [(.16, .48), (.3, .42), (.58, .52), (.82, .5)]:
            d.line([X(fx), Y(fy), X(fx) + 26 * u, Y(fy) + 18 * u], fill=(140, 92, 56), width=max(1, int(2 * u)))
            d.line([X(fx) + 8 * u, Y(fy) - 6 * u, X(fx) + 30 * u, Y(fy) + 10 * u], fill=(226, 178, 124), width=max(1, int(2 * u)))
        d.rectangle([x0, Y(.72), x1, y1], fill=(232, 196, 136))
        # dusty road sweeping in from the lower right
        d.polygon([(X(.52), y1), (X(.86), Y(.74)), (x1, Y(.74)), (x1, y1)], fill=(214, 172, 112))
        trail(X(.6), Y(.99), X(.92), Y(.77), -4 * u, (246, 220, 168), max(2, int(3 * u)), dots=True)
        for i in range(20):
            rx, ry = X((i * 61 % 96) / 100), Y(.76 + (i * 17 % 20) / 100)
            d.ellipse([rx, ry, rx + 5 * u, ry + 3 * u], fill=(198, 158, 102) if i % 2 else (246, 220, 168))
        # mine headframe: legs, cross-braces, sheave wheel, cable + shaft house
        hx = X(.615)
        d.line([hx - 26 * u, Y(.74), hx - 7 * u, Y(.2)], fill=(84, 64, 46), width=max(2, int(4 * u)))
        d.line([hx + 26 * u, Y(.74), hx + 7 * u, Y(.2)], fill=(84, 64, 46), width=max(2, int(4 * u)))
        for fy, half in [(.3, 11), (.44, 16), (.58, 21), (.7, 25)]:
            d.line([hx - half * u, Y(fy), hx + half * u, Y(fy)], fill=(104, 80, 56), width=max(2, int(3 * u)))
        d.line([hx - 11 * u, Y(.3), hx + 16 * u, Y(.44)], fill=(104, 80, 56), width=max(1, int(2 * u)))
        d.line([hx + 11 * u, Y(.3), hx - 16 * u, Y(.44)], fill=(104, 80, 56), width=max(1, int(2 * u)))
        d.line([hx - 16 * u, Y(.44), hx + 21 * u, Y(.58)], fill=(104, 80, 56), width=max(1, int(2 * u)))
        d.line([hx + 16 * u, Y(.44), hx - 21 * u, Y(.58)], fill=(104, 80, 56), width=max(1, int(2 * u)))
        d.ellipse([hx - 13 * u, Y(.13), hx + 13 * u, Y(.13) + 26 * u], outline=(70, 52, 36), width=max(2, int(3.5 * u)))
        d.ellipse([hx - 4 * u, Y(.13) + 9 * u, hx + 4 * u, Y(.13) + 17 * u], fill=(70, 52, 36))
        for a in range(4):
            ang = a * math.pi / 4
            d.line([hx, Y(.13) + 13 * u, hx + 12 * u * math.cos(ang), Y(.13) + 13 * u + 12 * u * math.sin(ang)],
                   fill=(70, 52, 36), width=max(1, int(2 * u)))
        d.line([hx, Y(.13) + 13 * u, hx, Y(.66)], fill=(60, 46, 32), width=max(1, int(2 * u)))
        d.rectangle([hx - 9 * u, Y(.66), hx + 9 * u, Y(.74)], fill=(120, 96, 66), outline=(70, 52, 36), width=1)
        d.line([hx + 12 * u, Y(.16), X(.8), Y(.6)], fill=(90, 70, 50), width=max(1, int(1.8 * u)))
        # camp tents with doors, guy ropes and little flags
        for fx, s, col in [(.03, 1.15, (244, 240, 228)), (.2, .95, (236, 226, 204)), (.36, 1.05, (244, 240, 228))]:
            twd, tht = .15 * w * s, .24 * h * s
            d.polygon([(X(fx), Y(.9)), (X(fx) + twd / 2, Y(.9) - tht), (X(fx) + twd, Y(.9))],
                      fill=col, outline=(150, 136, 112))
            d.polygon([(X(fx) + twd / 2, Y(.9) - tht), (X(fx) + twd, Y(.9)), (X(fx) + twd * .72, Y(.9))],
                      fill=(222, 210, 186))
            d.polygon([(X(fx) + twd * .4, Y(.9)), (X(fx) + twd / 2, Y(.9) - tht * .55), (X(fx) + twd * .6, Y(.9))],
                      fill=(96, 84, 66))
            d.line([X(fx) + twd / 2, Y(.9) - tht, X(fx) + twd / 2, Y(.9) - tht - 10 * u], fill=(90, 76, 58), width=max(1, int(2 * u)))
            d.polygon([(X(fx) + twd / 2, Y(.9) - tht - 10 * u), (X(fx) + twd / 2 + 13 * u, Y(.9) - tht - 6 * u),
                       (X(fx) + twd / 2, Y(.9) - tht - 2 * u)], fill=RED)
        # small truck kicking up dust on the road
        tx, ty = X(.79), Y(.75)
        for dx, dy, rr in [(-30, 12, 9), (-18, 16, 7), (-42, 16, 6)]:
            d.ellipse([tx + dx * u, ty + dy * u, tx + (dx + rr * 2) * u, ty + (dy + rr) * u], fill=(240, 214, 164))
        d.rectangle([tx, ty, tx + 34 * u, ty + 15 * u], fill=(196, 90, 50))
        d.rectangle([tx + 34 * u, ty + 4 * u, tx + 52 * u, ty + 15 * u], fill=(240, 238, 232))
        d.rectangle([tx + 38 * u, ty + 6 * u, tx + 48 * u, ty + 11 * u], fill=(140, 190, 220))
        d.rectangle([tx + 3 * u, ty - 6 * u, tx + 30 * u, ty], fill=(150, 104, 64))
        for wx in (8, 42):
            d.ellipse([tx + wx * u, ty + 12 * u, tx + (wx + 11) * u, ty + 23 * u], fill=(30, 30, 34))
            d.ellipse([tx + (wx + 3) * u, ty + 15 * u, tx + (wx + 8) * u, ty + 20 * u], fill=(200, 204, 210))
    elif kind == 4:  # flooded tents in rain
        sky(box, (140, 165, 190), (190, 208, 224))
        for i in range(26):
            rx = X((i * 37 % 100) / 100)
            d.line([rx, Y(.05 + (i * 13 % 40) / 100), rx - 6 * u, Y(.22 + (i * 13 % 40) / 100)],
                   fill=(90, 130, 180), width=max(1, int(2 * u)))
        d.rectangle([x0, Y(.68), x1, y1], fill=(74, 128, 168))
        for fx, s in [(.04, 1), (.3, 1.25), (.6, 1), (.82, .8)]:
            twd = .2 * w * s
            d.polygon([(X(fx), Y(.74)), (X(fx) + twd / 2, Y(.74) - .34 * h * s), (X(fx) + twd, Y(.74))],
                      fill=(238, 234, 220), outline=(140, 140, 130))
            d.polygon([(X(fx) + twd * .4, Y(.74)), (X(fx) + twd / 2, Y(.74) - .18 * h * s), (X(fx) + twd * .6, Y(.74))], fill=(90, 90, 96))
        for i in range(8):
            d.arc([X(.05 + i * .12), Y(.8), X(.05 + i * .12) + 26 * u, Y(.8) + 10 * u], 0, 180, fill=(190, 220, 240), width=2)
    elif kind == 5:  # big colour marble drums + voter queue in front
        sky(box, (252, 242, 208), (250, 228, 180))
        d.ellipse([X(.88), Y(.05), X(.88) + 26 * u, Y(.05) + 26 * u], fill=(252, 196, 72))
        d.rectangle([x0, Y(.82), x1, y1], fill=(196, 160, 110))
        for i, col in enumerate([(36, 140, 76), (210, 44, 44), (36, 96, 190), (244, 178, 36)]):
            fx = .155 + i * .215
            # tall drum: coloured lid + band, big marble emblem, slot
            d.rounded_rectangle([X(fx), Y(.16), X(fx) + .19 * w, Y(.86)], int(10 * u),
                                fill=(246, 246, 242), outline=(110, 110, 108), width=2)
            d.rectangle([X(fx), Y(.16), X(fx) + .19 * w, Y(.3)], fill=col)
            d.rectangle([X(fx), Y(.72), X(fx) + .19 * w, Y(.8)], fill=col)
            d.ellipse([X(fx) + .045 * w, Y(.36), X(fx) + .145 * w, Y(.36) + .3 * h], fill=col, outline=WHITE, width=2)
            d.ellipse([X(fx) + .065 * w, Y(.4), X(fx) + .09 * w, Y(.4) + .09 * h], fill=WHITE)
            d.rectangle([X(fx) + .07 * w, Y(.2), X(fx) + .12 * w, Y(.26)], fill=(40, 40, 44))
        # marble dropping into the second drum, with motion ticks
        mxp = X(.465)
        for dy in (0, 9, 18):
            d.line([mxp - 8 * u, Y(.02) + dy * u, mxp - 8 * u, Y(.02) + (dy + 5) * u], fill=(170, 140, 90), width=2)
            d.line([mxp + 8 * u, Y(.02) + dy * u, mxp + 8 * u, Y(.02) + (dy + 5) * u], fill=(170, 140, 90), width=2)
        d.ellipse([mxp - 9 * u, Y(.06), mxp + 9 * u, Y(.06) + 18 * u], fill=RED, outline=WHITE, width=2)
        d.ellipse([mxp - 4 * u, Y(.09), mxp + 1 * u, Y(.09) + 6 * u], fill=WHITE)
        # queue of voters (heads + bright shirts) along the front
        for i, shirt in enumerate([(240, 130, 40), (60, 160, 200), (220, 80, 140), (90, 190, 110),
                                   (250, 200, 60), (150, 110, 220), (240, 90, 70)]):
            qx = X(.17 + i * .125)
            d.ellipse([qx - 8 * u, Y(.72), qx + 8 * u, Y(.72) + 16 * u], fill=(120, 80, 54))
            d.pieslice([qx - 14 * u, Y(.84), qx + 14 * u, Y(.84) + 30 * u], 180, 360, fill=shirt)
    elif kind == 6:  # village houses, fire and smoke
        sky(box, (250, 222, 190), (238, 200, 168))
        d.rectangle([x0, Y(.8), x1, y1], fill=(150, 140, 96))
        for fx, burning in [(.05, True), (.34, True), (.63, False), (.84, True)]:
            d.rectangle([X(fx), Y(.58), X(fx) + .15 * w, Y(.82)], fill=(226, 206, 178))
            d.polygon([(X(fx) - 4 * u, Y(.58)), (X(fx) + .075 * w, Y(.4)), (X(fx) + .15 * w + 4 * u, Y(.58))],
                      fill=(120, 70, 44))
            if burning:
                for k, col in enumerate([(240, 110, 30), (250, 170, 40), (252, 214, 90)]):
                    d.polygon([(X(fx) + (2 + k * 4) * u + k * 8 * u, Y(.52)),
                               (X(fx) + (8 + k * 4) * u + k * 8 * u, Y(.52) - (26 - k * 6) * u),
                               (X(fx) + (14 + k * 4) * u + k * 8 * u, Y(.52))], fill=col)
                for s in range(3):
                    d.ellipse([X(fx) + s * 14 * u, Y(.14) - s * 2 * u, X(fx) + s * 14 * u + 24 * u, Y(.14) + 16 * u],
                              fill=(120, 118, 116))
    elif kind == 7:  # missile intercepted over Riyadh + pier
        sky(box, (24, 38, 84), (84, 110, 158))
        for fx, fh in [(0, .4), (.12, .55), (.26, .44), (.55, .5), (.7, .62), (.86, .46)]:
            d.rectangle([X(fx), Y(1 - fh), X(fx) + .1 * w, Y(.9)], fill=(26, 34, 58))
        d.polygon([(X(.4), Y(.9)), (X(.46), Y(.18)), (X(.52), Y(.9)), (X(.48), Y(.9)), (X(.46), Y(.42)), (X(.44), Y(.9))],
                  fill=(30, 40, 66))
        d.line([X(.1), Y(.14), X(.44), Y(.34)], fill=(255, 190, 100), width=max(1, int(3 * u)))
        d.line([X(.78), Y(.78), X(.46), Y(.36)], fill=(170, 220, 255), width=max(1, int(3 * u)))
        for a in range(8):
            ang = a * math.pi / 4
            d.line([X(.45), Y(.35), X(.45) + 22 * u * math.cos(ang), Y(.35) + 22 * u * math.sin(ang)],
                   fill=(255, 214, 110), width=max(1, int(3 * u)))
        d.ellipse([X(.45) - 8 * u, Y(.35) - 8 * u, X(.45) + 8 * u, Y(.35) + 8 * u], fill=(255, 240, 180))
        d.rectangle([x0, Y(.9), x1, y1], fill=(40, 90, 140))
    elif kind == 8:  # tanker in strait, explosion, big ?
        sky(box, (196, 224, 238), (226, 240, 246))
        d.polygon([(x0, Y(.62)), (X(.3), Y(.34)), (X(.42), Y(.62))], fill=(190, 164, 120))
        d.polygon([(X(.72), Y(.62)), (X(.9), Y(.4)), (x1, Y(.62))], fill=(190, 164, 120))
        d.rectangle([x0, Y(.62), x1, y1], fill=(52, 116, 160))
        d.polygon([(X(.18), Y(.72)), (X(.82), Y(.72)), (X(.74), Y(.86)), (X(.26), Y(.86))], fill=(70, 76, 88))
        for i in range(4):
            d.rectangle([X(.3 + i * .11), Y(.6), X(.3 + i * .11) + .09 * w, Y(.72)],
                                fill=(196, 90, 50), outline=(140, 60, 36))
        d.rectangle([X(.76), Y(.5), X(.82), Y(.72)], fill=(236, 238, 240))
        for a in range(10):
            ang = a * math.pi / 5
            d.line([X(.5), Y(.52), X(.5) + 26 * u * math.cos(ang), Y(.52) + 26 * u * math.sin(ang)],
                   fill=(244, 130, 40), width=max(1, int(4 * u)))
        d.ellipse([X(.5) - 12 * u, Y(.52) - 12 * u, X(.5) + 12 * u, Y(.52) + 12 * u], fill=(252, 200, 80))
        f = font(SERIF, max(20, 52 * u))
        d.text((X(.06), Y(.04)), "?", font=f, fill=(150, 52, 140))
    elif kind == 9:  # Doha forum: domed hall, side towers, big flags, palms
        sky(box, (150, 204, 242), (222, 242, 250))
        d.ellipse([X(.9), Y(.04), X(.9) + 24 * u, Y(.04) + 24 * u], fill=(252, 206, 84))
        # side towers with lit windows
        for fx, fh, col in [(.16, .62, (206, 222, 238)), (.8, .72, (196, 216, 236))]:
            d.rectangle([X(fx), Y(.86 - fh), X(fx) + .11 * w, Y(.86)], fill=col, outline=(140, 164, 190))
            d.polygon([(X(fx), Y(.86 - fh)), (X(fx) + .055 * w, Y(.86 - fh) - 12 * u), (X(fx) + .11 * w, Y(.86 - fh))],
                      fill=(120, 20, 50))
            for r in range(4):
                for c in range(2):
                    d.rectangle([X(fx) + 5 * u + c * 12 * u, Y(.86 - fh) + 6 * u + r * 13 * u,
                                 X(fx) + 11 * u + c * 12 * u, Y(.86 - fh) + 12 * u + r * 13 * u], fill=(90, 150, 200))
        # central forum hall: dome, glass front, entrance arch
        d.pieslice([X(.36), Y(.02), X(.64), Y(.02) + .52 * h], 180, 360, fill=(120, 20, 50))
        d.line([X(.5), Y(.02), X(.5), Y(.02) - 2 * u], fill=(120, 20, 50), width=2)
        d.polygon([(X(.3), Y(.86)), (X(.36), Y(.28)), (X(.64), Y(.28)), (X(.7), Y(.86))],
                  fill=(240, 242, 246), outline=(140, 160, 182))
        for i in range(5):
            d.line([X(.355 + i * .072), Y(.84), X(.395 + i * .052), Y(.31)], fill=(110, 172, 218), width=max(2, int(4 * u)))
        d.line([X(.34), Y(.56), X(.66), Y(.56)], fill=(170, 196, 220), width=max(1, int(3 * u)))
        d.pieslice([X(.455), Y(.6), X(.545), Y(.6) + .42 * h], 180, 360, fill=(70, 96, 130))
        d.rectangle([X(.455), Y(.72), X(.545), Y(.86)], fill=(70, 96, 130))
        # plaza + palms
        d.rectangle([x0, Y(.86), x1, y1], fill=(226, 204, 160))
        d.line([x0, Y(.93), x1, Y(.93)], fill=(200, 176, 128), width=2)
        for fx in (.3, .68):
            d.line([X(fx), Y(.88), X(fx) + 4 * u, Y(.58)], fill=(130, 96, 60), width=max(2, int(4 * u)))
            for a in range(5):
                ang = math.pi * (0.08 + a * 0.21)
                d.line([X(fx) + 4 * u, Y(.58), X(fx) + 4 * u + 30 * u * math.cos(ang), Y(.58) - 16 * u * math.sin(ang)],
                       fill=(42, 156, 84), width=max(2, int(3.5 * u)))
        # big waving flags on poles (kept right of the badge)
        for fx, col in [(.2, (120, 20, 50)), (.74, (36, 96, 190)), (.86, (36, 150, 84))]:
            d.line([X(fx), Y(.9), X(fx), Y(.18)], fill=(88, 88, 96), width=max(2, int(3 * u)))
            d.polygon([(X(fx), Y(.18)), (X(fx) + .11 * w, Y(.26)), (X(fx) + .11 * w, Y(.44)), (X(fx), Y(.38))], fill=col)
            d.polygon([(X(fx), Y(.18)), (X(fx) + .035 * w, Y(.21)), (X(fx) + .035 * w, Y(.4)), (X(fx), Y(.38))], fill=WHITE)
    elif kind == 10:  # big convoy cars, flying stones, shrine tower behind
        sky(box, (186, 224, 248), (238, 246, 240))
        d.polygon([(x0, Y(.68)), (X(.3), Y(.36)), (X(.62), Y(.68))], fill=(138, 180, 118))
        d.polygon([(X(.48), Y(.68)), (X(.8), Y(.4)), (x1, Y(.68))], fill=(116, 164, 104))
        for fx in (.2, .44, .66):
            d.ellipse([X(fx), Y(.44), X(fx) + 26 * u, Y(.44) + 20 * u], fill=(74, 148, 84))
            d.rectangle([X(fx) + 11 * u, Y(.58), X(fx) + 15 * u, Y(.7)], fill=(120, 88, 56))
        # shrine tower, right background
        d.rectangle([X(.86), Y(.3), X(.94), Y(.68)], fill=(246, 240, 226), outline=(170, 156, 128))
        d.polygon([(X(.845), Y(.3)), (X(.9), Y(.08)), (X(.955), Y(.3))], fill=(178, 70, 52))
        d.pieslice([X(.875), Y(.4), X(.925), Y(.4) + .3 * h], 180, 360, fill=(90, 70, 54))
        d.rectangle([X(.875), Y(.52), X(.925), Y(.68)], fill=(90, 70, 54))
        # road with dashes + dust
        d.rectangle([x0, Y(.68), x1, y1], fill=(92, 94, 102))
        for i in range(6):
            d.rectangle([X(.03 + i * .17), Y(.9), X(.03 + i * .17) + .09 * w, Y(.95)], fill=(250, 214, 90))
        # three large convoy cars (white-black-white), windows, lights, big wheels
        for fx, col, glass in [(.02, (244, 244, 246), (120, 180, 220)), (.35, (38, 42, 54), (150, 200, 232)),
                               (.68, (244, 244, 246), (120, 180, 220))]:
            cw = .3 * w
            d.rounded_rectangle([X(fx), Y(.56), X(fx) + cw, Y(.84)], int(8 * u), fill=col, outline=(70, 74, 84), width=1)
            d.polygon([(X(fx) + .05 * w, Y(.58)), (X(fx) + .09 * w, Y(.36)), (X(fx) + .21 * w, Y(.36)),
                       (X(fx) + .26 * w, Y(.58))], fill=col, outline=(70, 74, 84))
            d.polygon([(X(fx) + .085 * w, Y(.56)), (X(fx) + .11 * w, Y(.4)), (X(fx) + .145 * w, Y(.4)),
                       (X(fx) + .145 * w, Y(.56))], fill=glass)
            d.polygon([(X(fx) + .155 * w, Y(.56)), (X(fx) + .155 * w, Y(.4)), (X(fx) + .2 * w, Y(.4)),
                       (X(fx) + .235 * w, Y(.56))], fill=glass)
            d.rectangle([X(fx) + .265 * w, Y(.64), X(fx) + .295 * w, Y(.72)], fill=(252, 214, 90))
            d.rectangle([X(fx) + .005 * w, Y(.64), X(fx) + .03 * w, Y(.72)], fill=RED)
            d.line([X(fx) + .02 * w, Y(.78), X(fx) + .28 * w, Y(.78)], fill=(150, 156, 166), width=2)
            for wx in (.045, .215):
                d.ellipse([X(fx + wx), Y(.74), X(fx + wx) + 26 * u, Y(.74) + 26 * u], fill=(20, 20, 26))
                d.ellipse([X(fx + wx) + 7 * u, Y(.74) + 7 * u, X(fx + wx) + 19 * u, Y(.74) + 19 * u], fill=(206, 210, 216))
        # cracked windscreen star on the middle car
        ccx, ccy = X(.545), Y(.48)
        for a in range(7):
            ang = a * 2 * math.pi / 7
            d.line([ccx, ccy, ccx + 13 * u * math.cos(ang), ccy + 10 * u * math.sin(ang)], fill=WHITE, width=1)
        # big flying stones with trails, arcing over the convoy
        for fx, fy, rr in [(.28, .2, 11), (.52, .1, 13), (.72, .24, 10), (.9, .14, 9), (.4, .3, 8)]:
            trail(X(fx) - 34 * u, Y(fy) - 12 * u, X(fx), Y(fy) + 4 * u, 6 * u, (160, 152, 140), 2, dots=True)
            d.polygon([(X(fx), Y(fy)), (X(fx) + rr * u, Y(fy) - rr * .5 * u), (X(fx) + rr * 1.7 * u, Y(fy) + rr * .4 * u),
                       (X(fx) + rr * .8 * u, Y(fy) + rr * 1.1 * u), (X(fx) - rr * .3 * u, Y(fy) + rr * .7 * u)],
                      fill=(126, 116, 106), outline=(92, 84, 76))
            d.ellipse([X(fx) + rr * .3 * u, Y(fy), X(fx) + rr * .8 * u, Y(fy) + rr * .4 * u], fill=(168, 158, 146))
    elif kind == 11:  # stadium, scoreboard, red card
        sky(box, (30, 60, 110), (70, 120, 170))
        d.rectangle([X(.16), Y(.14), X(.96), Y(.52)], fill=(20, 26, 44), outline=GOLD, width=2)
        f = font(SANSB, min(13, max(8.5, 26 * u)))
        t = "CHE 3-0 LIV"
        d.text((X(.56) - tw(t, f) / 2, Y(.22)), t, font=f, fill=WHITE)
        f2 = font(SANSB, min(9, max(6.5, 14 * u)))
        d.text((X(.56) - tw("STAMFORD BRIDGE", f2) / 2, Y(.42)), "STAMFORD BRIDGE", font=f2, fill=GOLD)
        d.rectangle([x0, Y(.62), x1, y1], fill=(52, 150, 76))
        d.ellipse([X(.38), Y(.68), X(.62), Y(.98)], outline=WHITE, width=2)
        d.line([X(.5), Y(.62), X(.5), y1], fill=WHITE, width=2)
        d.rectangle([X(.8), Y(.56), X(.8) + 20 * u, Y(.56) + 30 * u], fill=RED, outline=WHITE, width=2)
    elif kind == 12:  # big F1 car, tyre smoke, chequered flag, POLE
        sky(box, (252, 188, 128), (253, 230, 192))
        d.ellipse([X(.58), Y(.04), X(.58) + 30 * u, Y(.04) + 30 * u], fill=(252, 170, 64))
        # grandstand stripes on the horizon
        for i, col in enumerate([(196, 70, 60), (240, 240, 244), (60, 110, 190), (240, 240, 244)]):
            d.rectangle([x0, Y(.52 + i * .055), x1, Y(.575 + i * .055)], fill=col)
        d.rectangle([x0, Y(.74), x1, y1], fill=(66, 68, 78))
        for i in range(5):
            d.rectangle([X(.04 + i * .2), Y(.9), X(.04 + i * .2) + .11 * w, Y(.96)], fill=WHITE)
        d.rectangle([x0, Y(.74), x1, Y(.775)], fill=RED)
        # tyre smoke billowing behind the rear wheel
        for dx, dy, rr, col in [(.02, .52, 34, (226, 228, 232)), (.09, .6, 40, (240, 242, 246)),
                                (.0, .68, 30, (206, 210, 218)), (.14, .68, 34, (232, 234, 238)),
                                (.06, .42, 24, (244, 246, 248))]:
            d.ellipse([X(dx), Y(dy), X(dx) + rr * u, Y(dy) + rr * .72 * u], fill=col)
        # speed lines
        for fy in (.34, .44, .54):
            d.line([X(.16), Y(fy), X(.3), Y(fy)], fill=(255, 244, 220), width=max(2, int(3.5 * u)))
        # big car: nose right, rear wing left, halo + helmet
        d.polygon([(X(.16), Y(.7)), (X(.34), Y(.56)), (X(.6), Y(.56)), (X(.88), Y(.66)), (X(.96), Y(.72)),
                   (X(.96), Y(.8)), (X(.16), Y(.8))], fill=(28, 96, 205))
        d.polygon([(X(.34), Y(.56)), (X(.6), Y(.56)), (X(.88), Y(.66)), (X(.6), Y(.68)), (X(.34), Y(.68))],
                  fill=(64, 140, 232))
        d.rectangle([X(.2), Y(.72), X(.92), Y(.76)], fill=(252, 190, 60))
        d.polygon([(X(.42), Y(.57)), (X(.48), Y(.4)), (X(.62), Y(.4)), (X(.68), Y(.57))], fill=(22, 58, 128))
        d.arc([X(.47), Y(.34), X(.65), Y(.34) + .34 * h], 180, 360, fill=(22, 58, 128), width=max(2, int(5 * u)))
        d.ellipse([X(.525), Y(.4), X(.525) + 22 * u, Y(.4) + 22 * u], fill=(250, 210, 60))
        d.rectangle([X(.545), Y(.47), X(.59), Y(.53)], fill=(40, 44, 56))
        d.rectangle([X(.12), Y(.34), X(.17), Y(.62)], fill=(22, 58, 128))
        d.rectangle([X(.08), Y(.3), X(.21), Y(.38)], fill=(28, 96, 205))
        d.rectangle([X(.08), Y(.3), X(.21), Y(.34)], fill=(252, 190, 60))
        d.polygon([(X(.86), Y(.72)), (X(.99), Y(.76)), (X(.99), Y(.84)), (X(.86), Y(.82))], fill=(22, 58, 128))
        for fx in (.22, .72):
            d.ellipse([X(fx), Y(.62), X(fx) + 38 * u, Y(.62) + 38 * u], fill=(16, 16, 22))
            d.ellipse([X(fx) + 5 * u, Y(.62) + 5 * u, X(fx) + 33 * u, Y(.62) + 33 * u], outline=(90, 96, 108), width=2)
            d.ellipse([X(fx) + 12 * u, Y(.62) + 12 * u, X(fx) + 26 * u, Y(.62) + 26 * u], fill=(206, 210, 216))
            d.ellipse([X(fx) + 16 * u, Y(.62) + 16 * u, X(fx) + 22 * u, Y(.62) + 22 * u], fill=RED)
        # chequered flag, top right
        for r in range(3):
            for c in range(5):
                d.rectangle([X(.8) + c * 10 * u, Y(.05) + r * 10 * u, X(.8) + (c + 1) * 10 * u, Y(.05) + (r + 1) * 10 * u],
                            fill=(20, 20, 24) if (r + c) % 2 == 0 else WHITE, outline=(180, 180, 186))
        f = font(SANSB, max(10, 24 * u))
        d.text((X(.2), Y(.06)), "POLE", font=f, fill=NAVY)
    elif kind == 13:  # Pacific island, palm, medical cross
        sky(box, (150, 216, 244), (220, 244, 250))
        d.rectangle([x0, Y(.66), x1, y1], fill=(40, 140, 190))
        d.ellipse([X(.14), Y(.6), X(.86), Y(.84)], fill=(244, 222, 170))
        d.line([X(.42), Y(.68), X(.48), Y(.3)], fill=(130, 96, 60), width=max(1, int(5 * u)))
        for a in range(6):
            ang = math.pi * (0.05 + a * 0.18)
            d.line([X(.48), Y(.3), X(.48) + 40 * u * math.cos(ang), Y(.3) - 22 * u * math.sin(ang)],
                   fill=(40, 150, 80), width=max(1, int(4 * u)))
        d.rounded_rectangle([X(.68), Y(.12), X(.68) + 44 * u, Y(.12) + 44 * u], int(8 * u), fill=WHITE, outline=RED, width=2)
        cx, cy = X(.68) + 22 * u, Y(.12) + 22 * u
        d.rectangle([cx - 5 * u, cy - 15 * u, cx + 5 * u, cy + 15 * u], fill=RED)
        d.rectangle([cx - 15 * u, cy - 5 * u, cx + 15 * u, cy + 5 * u], fill=RED)

# ---------- masthead ----------
d.rectangle([0, 0, W, 104], fill=NAVY)
d.rectangle([0, 100, W, 104], fill=GOLD)
d.text((16, 10), "THE WORLD IN ONE DAY · EVERY STORY HAPPENED OR WAS FIRST REPORTED SAT 5 DEC 2026",
       font=font(SANSB, 12.5), fill=GOLD)
d.text((14, 28), "Saturday 5 December 2026", font=font(SERIF, 42), fill=WHITE)
d.text((16, 80), "Russian strikes kill 12 in Ukraine · Fort Hood gunman executed · Reko Diq siege ends · Gambia counts marbles",
       font=font(SANS, 13.5), fill=(214, 228, 242))
d.rounded_rectangle([792, 14, 1008, 92], 8, outline=GOLD, width=2)
for i, t in enumerate(["37 STORIES", "13 DRAWN SCENES", "ALL DATED 5 DEC 2026"]):
    f = font(SANSB, 15 if i < 2 else 12)
    d.text((900 - tw(t, f) / 2, 22 + i * 24), t, font=f, fill=WHITE if i < 2 else GOLD)

# ---------- numbers strip ----------
d.rectangle([0, 104, W, 162], fill=CREAM)
d.text((16, 107), "SATURDAY IN NUMBERS", font=font(SANSB, 11), fill=RED)
nums = [("12", "killed, Ukraine strikes (1)"), ("1961", "previous US execution (2)"),
        ("8", "hostages, Reko Diq (3)"), ("62", "Plateau toll, Sat (6)"),
        ("1.15m", "Gambia voters (5)"), ("3-0", "Chelsea v Liverpool (11)"),
        ("6,943", "US measles cases (29)")]
for i, (big, lab) in enumerate(nums):
    cx = 80 + i * 144
    f = font(SERIF, 29)
    d.text((cx - tw(big, f) / 2, 118), big, font=f, fill=NAVY)
    f2 = font(SANS, 9.5)
    d.text((cx - tw(lab, f2) / 2, 148), lab, font=f2, fill=(70, 74, 80))
    if i:
        d.line([cx - 72, 116, cx - 72, 156], fill=(228, 216, 188), width=1)

# ---------- timeline ----------
d.rectangle([0, 162, W, 198], fill=WHITE)
d.text((16, 166), "THE DAY", font=font(SANSB, 11), fill=RED)
d.text((16, 180), "IN UTC", font=font(SANSB, 11), fill=RED)
times = [("03:59", "Tianwen-2 asteroid sample"), ("04:56", "tanker hit off Fujairah"),
         ("08:00", "Gambia polls open"), ("12:30", "Chelsea-Liverpool kick-off"),
         ("17:00", "Gambia polls close"), ("19:17", "Hasan pronounced dead")]
d.line([120, 182, 1004, 182], fill=(170, 178, 188), width=2)
for i, (t, lab) in enumerate(times):
    cx = 178 + i * 152
    d.ellipse([cx - 5, 177, cx + 5, 187], fill=RED)
    f = font(SANSB, 13)
    d.text((cx - tw(t, f) / 2, 164), t, font=f, fill=NAVY)
    f2 = font(SANS, 9.5)
    d.text((cx - tw(lab, f2) / 2, 188), lab, font=f2, fill=MUT)

# ---------- heroes ----------
heroes = [
    (1, "UKRAINE · WAR", "Russian strikes kill 12 across Ukraine",
     "123 drones, 25 cruise missiles overnight; all cruise missiles shot down. Ballistic hits on Kyiv and Kaniv dam halted traffic. Deaths in Kyiv, Zaporizhzhia, Balabyne, Rivne, Izium; blackouts.",
     "Grid attacks darken winter cities.", "Reuters · Al Jazeera", "CONFIRMED"),
    (2, "UNITED STATES · JUSTICE", "Fort Hood gunman executed by firing squad",
     "Nidal Hasan, who killed 13 in the 2009 Fort Hood shooting, was pronounced dead at 19:17 UTC. First US military execution since 1961: a 14-soldier squad, 4 live rounds and 9 blanks.",
     "Ends a 65-year moratorium.", "US Army · AP", "CONFIRMED"),
    (3, "PAKISTAN · SECURITY", "Reko Diq siege ends, 8 hostages dead",
     "Eight hostages and seven BLF attackers killed, one soldier dead, as Barrick's Chagai camp was cleared and 1,000+ evacuated. Hostages: 5 Pakistani, 2 South African, 1 Australian.",
     "Hits giant unmined copper-gold.", "AP · Barrick", "CONFIRMED"),
]
for i, (n, tag, head, body, why, src, st) in enumerate(heroes):
    x = 12 + i * 336; y = 202; w = 326; h = 266
    d.rounded_rectangle([x, y, x + w, y + h], 8, fill=WHITE, outline=LINE, width=1)
    scene((x + 1, y + 1, x + w - 1, y + 104), n)
    badge(x + 20, y + 20, n)
    d.text((x + 12, y + 110), tag, font=font(SANSB, 10.5), fill=RED)
    yy = para(head, x + 12, y + 124, font(SERIF, 20), w - 24, 23, NAVY, 2)
    yy = para(body, x + 12, yy + 3, font(SANS, 11), w - 24, 13.5, INK, 4)
    d.text((x + 12, y + h - 42), "WHY IT MATTERS  ", font=font(SANSB, 9.5), fill=RED)
    d.text((x + 12 + tw("WHY IT MATTERS  ", font(SANSB, 9.5)), y + h - 43), why,
           font=font(SANS, 10.5), fill=(60, 66, 74))
    d.line([x + 12, y + h - 24, x + w - 12, y + h - 24], fill=LINE, width=1)
    d.text((x + 12, y + h - 19), "5 Dec · " + src, font=font(SANSB, 10), fill=MUT)
    chip(x + w - 10, y + h - 21, st)

# ---------- tiles 4-13 ----------
tiles = [
    (4, "GAZA · HUMANITARIAN", "Storm floods Gaza camps",
     "12 camps flooded, 4,000+ affected, ~1.4m in tents. WHO Fri: 570 meningitis cases.", "Al Jazeera · WHO", "REPORTED"),
    (5, "THE GAMBIA · ELECTION", "Gambia marble vote count",
     "1,146,474 voters, 1,773 stations. Barrow vs Darboe + 5; result due Sunday.", "IEC · Reuters", "OFFICIAL"),
    (6, "NIGERIA · VIOLENCE", "Plateau toll rises to 62",
     "Berom group: 58 residents + 4 security killed in Barkin Ladi; 1,000+ homes burned.", "Reuters · BusinessDay", "REPORTED"),
    (7, "SAUDI ARABIA · YEMEN", "Riyadh missile stopped",
     "Third straight night; another hit Farasan port pier, no casualties. Coalition retaliated.", "Reuters · SPA", "OFFICIAL"),
    (8, "IRAN · GULF", "5 tankers exploded?",
     "During oil transfer east of Hormuz Sat; no ship names, no independent confirmation.", "IRGC via Al Jazeera · AP", "CLAIM"),
    (9, "QATAR · DIPLOMACY", "Doha Forum opens",
     "6,750 from 126 countries on 'global trust'; Guterres floats Hormuz swap.", "Doha Forum · Reuters", "OFFICIAL"),
    (10, "VENEZUELA · POLITICS", "Machado convoy stoned",
     "Rocks/bottles at Coromoto shrine convoy, Guanare; unhurt. ~400 pro-govt protesters.", "Reuters · AFP", "CONFIRMED"),
    (11, "ENGLAND · FOOTBALL", "Chelsea 3-0 Liverpool",
     "10 men: Caicedo 17', Barcola off 60', Emegha 82', Estêvão 87', Stamford Bridge.", "Sky · Guardian", "CONFIRMED"),
    (12, "UAE · FORMULA 1", "Hadjar's first F1 pole",
     "Abu Dhabi: 1:23.956, +0.117 over Antonelli, Russell third, for Sunday's finale.", "F1 · Reuters", "CONFIRMED"),
    (13, "NAURU · HEALTH", "Nauru HIV test order",
     "Fiji arrivals aged 13+, effective 1 Dec, reported Sat, amid Fiji HIV emergency.", "ABC · AFP", "CONFIRMED"),
]
for i, (n, tag, head, body, src, st) in enumerate(tiles):
    col, row = i % 5, i // 5
    x = 12 + col * 200; y = 474 + row * 132; w = 192; h = 126
    d.rounded_rectangle([x, y, x + w, y + h], 7, fill=WHITE, outline=LINE, width=1)
    scene((x + 1, y + 1, x + w - 1, y + 40), n)
    badge(x + 15, y + 15, n, 11)
    d.text((x + 9, y + 44), tag, font=font(SANSB, 8.5), fill=RED)
    yy = para(head, x + 9, y + 55, font(SERIF, 12.5), w - 18, 15, NAVY, 1)
    para(body, x + 9, yy + 2, font(SANS, 10), w - 18, 12.5, INK, 3)
    d.text((x + 9, y + h - 16), src, font=font(SANSB, 8), fill=MUT)
    chip(x + w - 8, y + h - 18, st)

# ---------- world map with pins 1-13 ----------
mx, my, mw, mh = 12, 740, 300, 186
d.rounded_rectangle([mx, my, mx + mw, my + mh], 7, fill=(196, 222, 240), outline=LINE, width=1)
continents = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80), (-85, 70), (-80, 62), (-65, 50), (-55, 47),
     (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-117, 33), (-125, 40), (-124, 48), (-150, 60)],
    [(-80, 9), (-72, 12), (-62, 8), (-50, 0), (-44, -3), (-35, -8), (-40, -20), (-48, -28), (-58, -38),
     (-65, -45), (-68, -54), (-72, -50), (-73, -37), (-70, -20), (-75, -15), (-80, -5)],
    [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (32, 31), (35, 24), (43, 12), (51, 12), (48, 5),
     (40, -8), (36, -20), (28, -33), (18, -34), (12, -18), (9, -2), (9, 4), (-8, 5)],
    [(-9, 43), (-2, 49), (0, 51), (8, 55), (18, 56), (24, 60), (30, 70), (45, 68), (60, 69), (80, 73),
     (110, 74), (140, 72), (170, 67), (178, 65), (160, 55), (142, 50), (135, 35), (122, 31), (110, 20),
     (104, 8), (100, 6), (97, 16), (92, 21), (88, 22), (80, 13), (76, 8), (72, 20), (66, 25), (57, 27),
     (50, 29), (48, 30), (44, 29), (42, 15), (39, 21), (35, 29), (36, 36), (27, 37), (22, 37), (15, 38),
     (10, 44), (3, 43), (-2, 37), (-9, 37)],
    [(113, -22), (122, -17), (132, -11), (136, -12), (142, -11), (146, -19), (150, -22), (153, -27),
     (150, -37), (144, -38), (138, -35), (130, -32), (124, -33), (118, -35), (114, -28)],
    [(167, -45), (172, -41), (174, -37), (176, -38), (174, -41), (169, -46)],
]
def proj(lon, lat):
    return (mx + (lon + 180) / 360 * mw, my + (84 - lat) / 150 * mh)
for poly in continents:
    d.polygon([proj(lon, lat) for lon, lat in poly], fill=(216, 206, 160), outline=(170, 160, 116))
pins = {1: (31, 49), 2: (-98, 31), 3: (62, 29), 4: (34, 31), 5: (-17, 13), 6: (9, 9), 7: (45, 24),
        8: (57, 27), 9: (51, 25), 10: (-69, 9), 11: (0, 52), 12: (54, 23), 13: (167, -1)}
offsets = {3: (12, -12), 4: (-16, -4), 7: (-12, 12), 8: (14, -10), 9: (2, 16), 12: (18, 10), 1: (9, -7), 11: (-11, -7)}
for n, (lon, lat) in pins.items():
    px, py = proj(lon, lat)
    ox, oy = offsets.get(n, (0, 0))
    badge(px + ox, py + oy, n, 9)
d.text((mx + 10, my + mh - 18), "Pins match stories 1-13", font=font(SANSB, 10.5), fill=NAVY)

# ---------- also on Saturday 14-37 ----------
briefs = [
    (14, "CHINA·SPACE", "Tianwen-2 first asteroid sample 03:59 UTC", "CNSA"),
    (15, "UKRAINE", "Ceasefire restores Zaporizhzhia plant power", "IAEA"),
    (16, "UAE·GULF", "Tanker hit off Fujairah 04:56 UTC; 33 crew safe", "UKMTO"),
    (17, "UGANDA", "Bus-taxi crash in Kassanda kills 10, 6 critical", "Police"),
    (18, "GREECE", "Cyberattack downs tax portal ~3 hours", "BBC"),
    (19, "INDIA", "SpiceJet halts scheduled flights 5-10 Dec", "PTI"),
    (20, "AUSTRALIA", "Heatwave day two, high Sydney fire danger", "Reuters"),
    (21, "MARKETS", "Bitcoin steadies, closes $45,028 after Fri plunge", "CoinDesk"),
    (22, "ITALY", "Meloni pledges €2.5bn energy-bill package", "LaPresse"),
    (23, "LEBANON", "Hezbollah leader launches protest campaign", "Reuters"),
    (24, "US", "Mangione seeks max 25 years; prosecutors life", "Reuters"),
    (25, "EUROPE", "Seven teams chase Women's World Cup places", "AP"),
    (26, "CANADA", "Canada beat Jamaica 3-1, first title since 2010", "AP"),
    (27, "GHANA", "Ghana rout Papua New Guinea 7-0; S. Africa through", "FIFA"),
    (28, "US", "'Chicago Med' star Marlyne Barrett dies aged 48", "NBC"),
    (29, "US", "Measles cases reach 6,943, highest since 1991", "Xinhua"),
    (30, "INDIA", "Modi joins 700+ police chiefs in Tirupati", "PIB · PTI"),
    (31, "GREECE·UAE", "Mitsotakis starts Gulf tour in Abu Dhabi", "WAM · Kathimerini"),
    (32, "SERBIA", "Students: next govt must halt arms to Israel", "Al Jazeera"),
    (33, "JAPAN·JUDO", "Abe disqualified; Keldiyorova takes -52kg gold", "IJF"),
    (34, "NZ·SEVENS", "Black Ferns Sevens rout Australia 32-12", "RugbyPass"),
    (35, "ECUADOR", "Floods swamp San Vicente; 1 dead, ~1,800 hit", "El Universo · AFP"),
    (36, "SOUTH AFRICA", "Six killed in truck crash at KwaMbonambi", "Daily Star"),
    (37, "AFGHANISTAN", "Rockslide kills 3 in Kunar, reported Saturday", "AIP · Xinhua"),
]
ax = 326
d.text((ax, 736), "ALSO ON SATURDAY — STORIES 14-37", font=font(SANSB, 12), fill=RED)
for i, (n, reg, text, src) in enumerate(briefs):
    col, row = i // 12, i % 12
    x = ax + col * 348; y = 756 + row * 14.6
    head = f"{n} {reg} "
    size = 10.0
    while size > 8.4 and tw(head, font(SANSB, size)) + tw(text, font(SANS, size)) + tw(src, font(SANS, 9.5)) + 8 > 340:
        size -= 0.4
    d.text((x, y), head, font=font(SANSB, size), fill=NAVY)
    d.text((x + tw(head, font(SANSB, size)), y), text, font=font(SANS, size), fill=INK)
    f = font(SANS, 9.5)
    d.text((x + 340 - tw(src, f), y), src, font=f, fill=MUT)
    if row < 11:
        d.line([x, y + 13.4, x + 340, y + 13.4], fill=(228, 228, 224), width=1)

# ---------- date check ----------
d.rounded_rectangle([12, 934, 1012, 966], 6, fill=(255, 248, 226), outline=(220, 196, 130), width=1)
d.text((20, 938), "DATE CHECK — NOT 5 DEC, LEFT OUT: Sydney fire bans + 41.7°C (Fri) · Bitcoin $42,000 low (Fri) · "
       "chess Game 9 (Fri, Sat rest day) · Mauritania migrant boat (1 Dec) · KZN gales (Fri)",
       font=font(SANS, 10), fill=(92, 74, 30))
d.text((20, 951), "FLAGGED IN PLACE: WHO meningitis warning (Fri, story 4) · Nauru order effective 1 Dec (13) · "
       "Serbia pledge said Fri, reported Sat (32) · Sydney 41.7°C was Fri (20)",
       font=font(SANS, 10), fill=(92, 74, 30))

# ---------- footer ----------
d.rectangle([0, 970, W, H], fill=NAVY)
lx = 16
for st, expl in [("CONFIRMED", "2+ outlets"), ("OFFICIAL", "govt/agency"),
                 ("REPORTED", "one wire/group"), ("CLAIM", "unverified")]:
    chip(lx + tw(st, font(SANSB, 8.5)) + 12, 978, st)
    lx += tw(st, font(SANSB, 8.5)) + 18
    d.text((lx, 979), expl, font=font(SANS, 10.5), fill=(214, 228, 242))
    lx += tw(expl, font(SANS, 10.5)) + 22
d.text((16, 1000), "Scenes are illustrations, not photographs. Every story happened or was first reported Sat 5 Dec 2026.",
       font=font(SANS, 11.5), fill=WHITE)
t = "37 dated stories · sources on every card"
d.text((W - 16 - tw(t, font(SANSB, 11.5)), 1000), t, font=font(SANSB, 11.5), fill=GOLD)

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
img.save(out, optimize=True)
print("wrote", out, img.size, os.path.getsize(out), "bytes")
