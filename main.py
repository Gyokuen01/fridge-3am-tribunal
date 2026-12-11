#!/usr/bin/env python3
"""The Fridge at 3 A.M. -- the leftovers' tribunal.

One deterministic image, drawn with the standard library only:
inside a dark fridge, the leftovers hold an emergency meeting around
a bottle-cap table. The cake slice stands accused in the middle --
a bite is missing, frosting is on its mouth, yet it wears a halo and
sunglasses and holds both hands up, pleading innocent. The milk
carton stands guard at the door, flashlight trained on the cake.
A wall clock says three o'clock. Nobody is asleep in here.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2                      # supersample factor, averaged down at the end
CW, CH = W * SS, H * SS
px = bytearray(CW * CH * 3)

INK = (24, 26, 48)          # deep navy outline
NIGHT = (13, 18, 43)
WALL = (31, 45, 84)
WALL2 = (24, 35, 68)
SHELF = (86, 116, 166)
SHELF_TOP = (150, 188, 228)
GLOW = (255, 240, 178)
CREAM = (255, 246, 220)
PINK = (255, 122, 162)
PINK_D = (226, 74, 122)
CHEESE = (255, 196, 64)
CRUST = (214, 138, 62)
PEPPER = (196, 48, 52)
PICKLE = (92, 176, 84)
PICKLE_D = (52, 128, 58)
EGG = (255, 252, 242)
YOLK = (255, 170, 40)
MILK = (245, 248, 255)
MILK_BLUE = (64, 120, 220)
RED = (220, 60, 70)
GREEN = (70, 190, 110)
BROWN = (122, 78, 44)
GREY = (150, 162, 190)


def _set(x, y, c):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        px[i], px[i + 1], px[i + 2] = c


def _blend(x, y, c, a):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        px[i] = int(px[i] * (1 - a) + c[0] * a)
        px[i + 1] = int(px[i + 1] * (1 - a) + c[1] * a)
        px[i + 2] = int(px[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * SS), int(y0 * SS), int(x1 * SS), int(y1 * SS)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(CH, y1)):
        i = (y * CW + max(0, x0)) * 3
        px[i:i + len(row)] = row[:max(0, (min(CW, x1) - max(0, x0)) * 3)]


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = int(cx - dx), int(cx + dx)
        row = bytes(c) * max(0, x1 - x0)
        if 0 <= y < CH:
            i = (y * CW + max(0, x0)) * 3
            px[i:i + len(row)] = row


def ring(cx, cy, rx, ry, thick, c):
    steps = 220
    for s in range(steps + 1):
        a = 2 * math.pi * s / steps
        disc(cx + rx * math.cos(a), cy + ry * math.sin(a), thick, c)


def disc(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            x0, x1 = int(nodes[i]), int(nodes[i + 1])
            row = bytes(c) * max(0, x1 - x0)
            if 0 <= y < CH and x1 > x0:
                j = (y * CW + max(0, x0)) * 3
                px[j:j + len(row)] = row


def line(x0, y0, x1, y1, thick, c):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist * 2))
    for s in range(steps + 1):
        t = s / steps
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick / 2, c)


def outlined_poly(points, fill, thick=7):
    poly(points, fill)
    for i in range(len(points)):
        a, b = points[i], points[(i + 1) % len(points)]
        line(a[0], a[1], b[0], b[1], thick, INK)


def outlined_ellipse(cx, cy, rx, ry, fill, thick=7):
    ellipse(cx, cy, rx, ry, fill)
    ring(cx, cy, rx, ry, thick / 2, INK)


def rrect(x0, y0, x1, y1, r, c):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        disc(cx, cy, r, c)


def outlined_rrect(x0, y0, x1, y1, r, fill, thick=7):
    rrect(x0, y0, x1, y1, r, fill)
    line(x0 + r, y0, x1 - r, y0, thick, INK)
    line(x0 + r, y1, x1 - r, y1, thick, INK)
    line(x0, y0 + r, x0, y1 - r, thick, INK)
    line(x1, y0 + r, x1, y1 - r, thick, INK)
    for cx, cy, a0 in ((x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270),
                       (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)):
        for s in range(31):
            a = math.radians(a0 + 90 * s / 30)
            disc(cx + r * math.cos(a), cy + r * math.sin(a), thick / 2, INK)


def glow(cx, cy, r, c, strength=0.55):
    for y in range(int((cy - r) * SS), int((cy + r) * SS)):
        for x in range(int((cx - r) * SS), int((cx + r) * SS)):
            d = math.hypot(x / SS - cx, y / SS - cy) / r
            if d < 1:
                _blend(x, y, c, strength * (1 - d) ** 2)


def beam(x0, y0, x1, y1, half_w, c=(255, 238, 160), alpha=0.30):
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy)
    nx, ny = -dy / ln, dx / ln
    pts = [(x0, y0), (x1 + nx * half_w, y1 + ny * half_w),
           (x1 - nx * half_w, y1 - ny * half_w)]
    minx = int(min(p[0] for p in pts) * SS); maxx = int(max(p[0] for p in pts) * SS)
    miny = int(min(p[1] for p in pts) * SS); maxy = int(max(p[1] for p in pts) * SS)
    (ax, ay), (bx, by), (cx, cy) = [(p[0] * SS, p[1] * SS) for p in pts]
    den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    for y in range(miny, maxy):
        for x in range(minx, maxx):
            w0 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / den
            w1 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / den
            if w0 >= 0 and w1 >= 0 and w0 + w1 <= 1:
                _blend(x, y, c, alpha)


def eye(cx, cy, r=11, look=(0, 0), lid=False):
    disc(cx, cy, r, (255, 255, 255))
    ring(cx, cy, r, r, 2.2, INK)
    disc(cx + look[0], cy + look[1], r * 0.45, INK)
    disc(cx + look[0] + 2, cy + look[1] - 2, r * 0.16, (255, 255, 255))
    if lid:
        line(cx - r, cy - r * 0.55, cx + r, cy - r * 0.55, 5, INK)


def brow(x0, y0, x1, y1):
    line(x0, y0, x1, y1, 7, INK)


def mouth_arc(cx, cy, r, flip=False, thick=6):
    for s in range(41):
        a = math.pi * (s / 40) * (1 if not flip else -1)
        disc(cx + r * math.cos(a), cy + r * 0.62 * math.sin(a), thick / 2, INK)


def arm(x0, y0, x1, y1, c=INK):
    line(x0, y0, x1, y1, 13, c)
    disc(x1, y1, 13, c)
    for da in (-0.7, 0, 0.7):
        a = math.atan2(y1 - y0, x1 - x0) + da
        line(x1, y1, x1 + 20 * math.cos(a), y1 + 20 * math.sin(a), 7, c)


def shoe(cx, cy, flip=1):
    ellipse(cx, cy, 30, 13, INK)
    ellipse(cx + 12 * flip, cy - 4, 20, 11, INK)


# ---------------------------------------------------------------- scene
def background():
    rect(0, 0, W, H, NIGHT)
    # fridge cavity with a soft vertical gradient
    for y in range(40, 984):
        t = (y - 40) / 944
        c = tuple(int(WALL[i] * (1 - t) + WALL2[i] * t) for i in range(3))
        rect(56, y, 968, y + 1, c)
    # door frame + gasket
    outlined_rrect(40, 24, 984, 1000, 36, (0, 0, 0), 0) if False else None
    for (x0, y0, x1, y1) in ((40, 24, 984, 56), (40, 968, 984, 1000),
                             (40, 24, 72, 1000), (952, 24, 984, 1000)):
        rect(x0, y0, x1, y1, (196, 214, 238))
    rect(56, 40, 968, 56, (140, 168, 205))
    rect(56, 952, 968, 968, (140, 168, 205))
    # back-wall vent slits and a frost patch
    for i in range(5):
        rrect(430, 96 + i * 18, 594, 106 + i * 18, 5, (18, 28, 58))
    glow(512, 150, 430, GLOW, 0.50)
    # top shelf (background jars, sleeping)
    rect(72, 300, 952, 322, SHELF)
    rect(72, 300, 952, 310, SHELF_TOP)
    sleeping_jar(300, 300, (240, 120, 90), "jam")
    sleeping_bottle(700, 300, (220, 70, 70))
    sleeping_bottle(790, 300, (240, 190, 60))
    # egg carton of sleeping eggs, far left of the shelf
    outlined_rrect(380, 252, 570, 302, 12, (196, 164, 120), 6)
    for i, ex in enumerate((418, 475, 532)):
        outlined_ellipse(ex, 248, 27, 34, EGG, 5)
        line(ex - 13, 248, ex - 2, 248, 5, INK)      # closed eye
        line(ex + 3, 248, ex + 14, 248, 5, INK)
        if i == 1:
            disc(ex, 262, 6, PINK)                   # one snoring
    # main shelf the meeting stands on
    rect(72, 862, 952, 900, SHELF)
    rect(72, 862, 952, 874, SHELF_TOP)
    rect(72, 900, 952, 952, (52, 74, 120))
    # crisper drawer below, one carrot peeking out
    outlined_rrect(120, 908, 560, 950, 10, (70, 100, 150), 5)
    outlined_rrect(600, 908, 904, 950, 10, (70, 100, 150), 5)


def sleeping_jar(cx, base, fill, _kind):
    outlined_rrect(cx - 42, base - 118, cx + 42, base, 16, fill, 6)
    outlined_rrect(cx - 46, base - 140, cx + 46, base - 112, 8, GREY, 6)
    line(cx - 22, base - 70, cx - 8, base - 70, 5, INK)
    line(cx + 8, base - 70, cx + 22, base - 70, 5, INK)
    mouth_arc(cx, base - 44, 12)
    disc(cx - 26, base - 52, 8, (255, 170, 170))
    disc(cx + 26, base - 52, 8, (255, 170, 170))


def sleeping_bottle(cx, base, fill):
    outlined_rrect(cx - 30, base - 128, cx + 30, base, 18, fill, 6)
    poly([(cx - 30, base - 110), (cx - 12, base - 168),
          (cx + 12, base - 168), (cx + 30, base - 110)], fill)
    outlined_rrect(cx - 14, base - 188, cx + 14, base - 164, 5, INK, 4)
    line(cx - 16, base - 64, cx - 5, base - 64, 5, INK)
    line(cx + 5, base - 64, cx + 16, base - 64, 5, INK)
    disc(cx, base - 42, 7, INK)                      # little o mouth


def clock():
    cx, cy, r = 168, 168, 86
    disc(cx + 6, cy + 8, r, (10, 14, 34))
    outlined_ellipse(cx, cy, r, r, CREAM, 9)
    for h in range(12):
        a = math.radians(h * 30 - 90)
        big = h % 3 == 0
        line(cx + (r - (20 if big else 13)) * math.cos(a),
             cy + (r - (20 if big else 13)) * math.sin(a),
             cx + (r - 7) * math.cos(a), cy + (r - 7) * math.sin(a),
             8 if big else 5, INK)
    line(cx, cy, cx + 52, cy, 11, INK)               # hour hand -> 3
    line(cx, cy, cx, cy - 64, 8, RED)                # minute hand -> 12
    disc(cx, cy, 11, INK)
    # moon + stars beside it: it is night in here
    disc(292, 118, 30, GLOW)
    disc(308, 106, 27, WALL)
    for sx, sy in ((352, 96), (368, 168), (322, 140)):
        for a in (0, math.pi / 2):
            line(sx - 13 * math.cos(a), sy - 13 * math.sin(a),
                 sx + 13 * math.cos(a), sy + 13 * math.sin(a), 6, GLOW)


def bulb():
    line(512, 56, 512, 96, 10, INK)
    glow(512, 150, 190, GLOW, 0.75)
    outlined_ellipse(512, 148, 44, 52, (255, 248, 200), 7)
    line(496, 138, 512, 164, 6, (240, 180, 60))
    line(512, 164, 528, 138, 6, (240, 180, 60))
    outlined_rrect(494, 88, 530, 106, 5, GREY, 5)


def table():
    # overturned bottle-cap table, ballot papers and a gavel on top
    ellipse(452, 806, 252, 62, (12, 16, 38))          # shadow
    outlined_poly([(268, 742), (636, 742), (676, 820), (228, 820)],
                  (176, 92, 60), 8)
    ellipse(452, 742, 184, 40, (214, 128, 84))
    ring(452, 742, 184, 40, 4, INK)
    for i in range(9):                                # bottle-cap ridges
        x = 262 + i * 48
        line(x, 782, x - 12, 818, 7, (140, 66, 40))
    # papers with tally marks (the vote: who gets eaten tomorrow)
    for (x, y, ang) in ((330, 724, -0.2), (560, 716, 0.25)):
        pts = []
        for dx, dy in ((-52, -30), (52, -30), (52, 30), (-52, 30)):
            pts.append((x + dx * math.cos(ang) - dy * math.sin(ang),
                        y + dx * math.sin(ang) + dy * math.cos(ang)))
        outlined_poly(pts, (255, 252, 240), 5)
        for r in range(3):
            line(x - 34, y - 14 + r * 15, x + 30, y - 14 + r * 15, 5, GREY)
    # gavel resting by the chairperson
    line(600, 742, 660, 700, 13, BROWN)
    outlined_rrect(636, 664, 700, 700, 10, (160, 104, 58), 6)


def pizza():
    # chairperson: last slice, pointing at the accused
    shoe(140, 856)
    shoe(214, 856)
    line(156, 800, 148, 848, 15, INK)
    line(200, 800, 206, 848, 15, INK)
    outlined_poly([(92, 492), (268, 492), (180, 812)], CHEESE, 8)
    # crust along the top
    for s in range(41):
        t = s / 40
        disc(92 + 176 * t, 492 - 26 * math.sin(math.pi * t), 29, CRUST)
    line(92, 484, 268, 484, 8, INK)
    for cx, cy in ((132, 640), (226, 628), (180, 726)):
        disc(cx, cy, 25, PEPPER)
        ring(cx, cy, 25, 25, 3.5, INK)
        disc(cx - 8, cy - 8, 7, (232, 110, 110))
    for cx, cy in ((180, 668), (146, 690), (216, 692)):
        disc(cx, cy, 9, GREEN)
    eye(152, 540, 15, look=(5, 2))
    eye(206, 540, 15, look=(5, 2))
    brow(134, 514, 166, 524)                          # stern, angled
    brow(224, 514, 192, 524)
    ellipse(179, 592, 16, 20, INK)                    # shouting the verdict
    ellipse(179, 600, 9, 10, (190, 80, 90))
    arm(240, 612, 306, 572)                           # accusing point
    arm(122, 624, 66, 684)


def pickle():
    # juror pickle, arms crossed, unimpressed
    shoe(664, 856)
    shoe(724, 856)
    line(676, 812, 672, 848, 15, INK)
    line(712, 812, 716, 848, 15, INK)
    outlined_ellipse(694, 640, 62, 196, PICKLE, 8)
    ellipse(668, 640, 22, 168, (126, 206, 116))
    for cx, cy in ((716, 520), (728, 620), (710, 730), (742, 560)):
        disc(cx, cy, 8, PICKLE_D)
    eye(672, 540, 14, look=(-5, 0), lid=True)
    eye(716, 540, 14, look=(-5, 0), lid=True)
    line(676, 592, 712, 586, 7, INK)                  # flat mouth
    line(640, 664, 744, 622, 17, PICKLE_D)            # crossed arms
    line(744, 664, 640, 622, 17, PICKLE_D)
    disc(744, 622, 14, PICKLE_D)
    disc(640, 622, 14, PICKLE_D)


def cheese():
    # small juror cheese wedge on a stool, taking notes
    outlined_rrect(96, 760, 196, 790, 8, BROWN, 6)
    line(116, 790, 108, 856, 13, BROWN)
    line(176, 790, 184, 856, 13, BROWN)
    outlined_poly([(84, 762), (232, 762), (232, 640)], (255, 210, 80), 8)
    for cx, cy, r in ((196, 716, 20), (150, 738, 13), (214, 672, 12)):
        disc(cx, cy, r, (240, 176, 52))
        ring(cx, cy, r, r, 3, (200, 140, 40))
    eye(196, 700, 12, look=(4, -3))
    mouth_arc(196, 724, 13)
    arm(214, 742, 262, 716)
    outlined_rrect(248, 688, 306, 740, 6, (255, 252, 240), 5)
    line(260, 704, 294, 704, 5, GREY)
    line(260, 718, 294, 718, 5, GREY)


def cake():
    # THE ACCUSED: stands on the table, bite missing, frosting on its
    # mouth, halo + sunglasses on, hands up. Totally innocent.
    cx = 452
    ellipse(cx, 736, 104, 20, (240, 240, 248))        # plate
    ring(cx, 736, 104, 20, 3.5, INK)
    line(cx - 34, 700, cx - 38, 730, 13, INK)
    line(cx + 34, 700, cx + 38, 730, 13, INK)
    shoe(cx - 46, 734)
    shoe(cx + 46, 734)
    # slice body: wedge pointing right, layers visible
    outlined_poly([(cx - 96, 700), (cx - 96, 520), (cx + 118, 612)],
                   (255, 226, 170), 8)
    poly([(cx - 96, 640), (cx + 60, 612), (cx - 96, 700)], PINK)
    poly([(cx - 96, 572), (cx + 34, 600), (cx - 96, 622)], (255, 240, 200))
    line(cx - 96, 640, cx + 60, 612, 6, INK)
    line(cx - 96, 572, cx + 34, 600, 6, INK)
    # frosting dripping down the back edge
    for i, fy in enumerate((528, 566, 604, 642, 678)):
        disc(cx - 96, fy, 21 - (i % 2) * 5, PINK)
    rect(cx - 118, 500, cx - 74, 700, PINK)
    ring(cx - 96, 520, 22, 22, 3.5, INK)
    # the missing bite, top corner -- scalloped
    for bx, by, br in ((cx - 78, 506, 30), (cx - 44, 512, 26),
                       (cx - 14, 528, 22)):
        disc(bx, by, br, WALL2)
    for bx, by, br in ((cx - 78, 506, 30), (cx - 44, 512, 26),
                       (cx - 14, 528, 22)):
        ring(bx, by, br, br, 3, INK)
    disc(cx - 78, 506, 26, WALL2)
    disc(cx - 44, 512, 22, WALL2)
    # cherry on top, stem up like an antenna of innocence
    line(cx - 60, 500, cx - 44, 462, 7, (70, 140, 70))
    disc(cx - 64, 512, 24, RED)
    ring(cx - 64, 512, 24, 24, 3.5, INK)
    disc(cx - 72, 503, 7, (255, 180, 180))
    # halo, slightly crooked
    ring(cx + 6, 452, 58, 17, 7, (255, 214, 80))
    # sunglasses
    outlined_rrect(cx - 52, 556, cx + 2, 596, 14, INK, 4)
    outlined_rrect(cx + 16, 556, cx + 70, 596, 14, INK, 4)
    line(cx + 2, 570, cx + 16, 570, 8, INK)
    line(cx - 44, 588, cx - 24, 562, 7, (120, 170, 230))
    line(cx + 24, 588, cx + 44, 562, 7, (120, 170, 230))
    # frosting moustache + crumbs: the evidence
    ellipse(cx + 8, 636, 34, 13, PINK)
    ellipse(cx - 18, 630, 20, 11, PINK)
    ellipse(cx + 34, 630, 20, 11, PINK)
    mouth_arc(cx + 8, 648, 16)
    for cxr, cyr in ((cx - 40, 668), (cx + 52, 664), (cx + 4, 682)):
        disc(cxr, cyr, 6, PINK_D)
    disc(cx - 66, 612, 13, (255, 170, 170))           # blush
    # hands up
    arm(cx - 84, 640, cx - 152, 566)
    arm(cx + 66, 636, cx + 140, 560)
    # sweat drops of a liar
    for sx, sy in ((cx - 128, 520), (cx + 118, 512), (cx + 142, 556)):
        poly([(sx, sy - 20), (sx - 11, sy + 8), (sx + 11, sy + 8)],
             (140, 210, 255))
        disc(sx, sy + 8, 11, (140, 210, 255))


def cake_slice():
    # THE ACCUSED, front and centre on the table: a tall slice with
    # pink frosting, a bite taken out of its top corner, frosting on
    # its mouth, a crooked halo, sunglasses, both hands up.
    cx = 468
    ellipse(cx, 738, 118, 22, (240, 240, 248))        # plate
    ring(cx, 738, 118, 22, 3.5, INK)
    line(cx - 36, 702, cx - 40, 732, 13, INK)
    line(cx + 36, 702, cx + 40, 732, 13, INK)
    shoe(cx - 50, 736)
    shoe(cx + 50, 736)
    # wedge body, point down, cream sponge
    outlined_poly([(cx - 118, 452), (cx + 118, 452), (cx, 716)],
                   (255, 230, 178), 8)
    # sponge layers
    poly([(cx - 96, 540), (cx + 96, 540), (cx + 74, 596), (cx - 74, 596)],
         PINK)
    poly([(cx - 62, 622), (cx + 62, 622), (cx + 40, 672), (cx - 40, 672)],
         (255, 244, 205))
    line(cx - 96, 540, cx + 96, 540, 6, INK)
    line(cx - 74, 596, cx + 74, 596, 6, INK)
    # frosting cap with drips along the top edge
    rect(cx - 118, 424, cx + 118, 470, PINK)
    for i in range(7):
        disc(cx - 100 + i * 34, 470, 19 - (i % 2) * 6, PINK)
    line(cx - 118, 424, cx + 118, 424, 8, INK)
    line(cx - 118, 424, cx - 118, 470, 8, INK)
    line(cx + 118, 424, cx + 118, 470, 8, INK)
    # sprinkles on the frosting
    for sx, sy, sc in ((cx - 84, 444, (255, 255, 255)), (cx - 40, 438, CHEESE),
                       (cx + 6, 448, (120, 220, 255)), (cx - 62, 458, GREEN)):
        line(sx - 8, sy, sx + 8, sy - 6, 6, sc)
    # THE BITE: two scallops cut out of the top edge, wall showing
    # through -- no outline rings, just the missing frosting
    for bx, br in ((cx + 76, 22), (cx + 112, 25)):
        disc(bx, 428, br, (45, 56, 85))
    line(cx + 48, 424, cx + 60, 424, 8, INK)
    # cherry, left of the bite, stem up
    line(cx - 70, 424, cx - 54, 388, 7, (70, 140, 70))
    disc(cx - 74, 434, 25, RED)
    ring(cx - 74, 434, 25, 25, 3.5, INK)
    disc(cx - 82, 425, 7, (255, 180, 180))
    # crooked halo
    ring(cx - 8, 372, 62, 18, 8, (255, 214, 80))
    # sunglasses, cool and guilty
    outlined_rrect(cx - 64, 492, cx - 6, 534, 15, INK, 4)
    outlined_rrect(cx + 10, 492, cx + 68, 534, 15, INK, 4)
    line(cx - 6, 506, cx + 10, 506, 9, INK)
    line(cx - 54, 526, cx - 32, 498, 8, (140, 190, 240))
    line(cx + 20, 526, cx + 42, 498, 8, (140, 190, 240))
    # frosting moustache + innocent smile + crumbs (the evidence)
    ellipse(cx, 572, 38, 14, PINK_D)
    ellipse(cx - 30, 566, 22, 12, PINK_D)
    ellipse(cx + 30, 566, 22, 12, PINK_D)
    mouth_arc(cx, 584, 17)
    for cxr, cyr in ((cx - 52, 640), (cx + 48, 648), (cx - 6, 664)):
        disc(cxr, cyr, 7, PINK_D)
    disc(cx - 84, 556, 14, (255, 170, 170))
    disc(cx + 84, 556, 14, (255, 170, 170))
    # hands up, surrendering
    arm(cx - 88, 596, cx - 146, 492)
    arm(cx + 88, 596, cx + 146, 492)
    # sweat drops of a liar
    for sx, sy in ((cx - 150, 452), (cx + 152, 446)):
        poly([(sx, sy - 22), (sx - 12, sy + 9), (sx + 12, sy + 9)],
             (140, 210, 255))
        disc(sx, sy + 9, 12, (140, 210, 255))


def milk_guard():
    # the milk stands guard at the door, flashlight on the cake
    cx = 862
    ellipse(cx, 866, 96, 18, (12, 16, 38))
    shoe(cx - 40, 856)
    shoe(cx + 44, 856)
    line(cx - 30, 806, cx - 34, 848, 16, INK)
    line(cx + 34, 806, cx + 38, 848, 16, INK)
    # carton body with folded top
    outlined_poly([(cx - 78, 812), (cx - 78, 470), (cx, 398),
                   (cx + 78, 470), (cx + 78, 812)], MILK, 8)
    poly([(cx, 398), (cx + 78, 470), (cx + 78, 812), (cx, 812)],
         (214, 228, 248))
    line(cx, 398, cx, 812, 6, (170, 190, 220))
    line(cx - 78, 470, cx + 78, 470, 7, INK)
    outlined_rrect(cx - 26, 372, cx + 26, 404, 8, MILK_BLUE, 6)   # cap
    # label band with a cow spot
    rect(cx - 78, 640, cx + 78, 724, MILK_BLUE)
    line(cx - 78, 640, cx + 78, 640, 6, INK)
    line(cx - 78, 724, cx + 78, 724, 6, INK)
    ellipse(cx - 30, 682, 30, 20, (255, 255, 255))
    ellipse(cx + 38, 694, 22, 15, (255, 255, 255))
    # guard cap + stern face
    poly([(cx - 66, 508), (cx + 66, 508), (cx + 52, 466), (cx - 52, 466)],
         (38, 52, 110))
    line(cx - 66, 508, cx + 66, 508, 9, INK)
    disc(cx, 486, 11, (255, 214, 80))
    eye(cx - 30, 548, 15, look=(-6, 1))
    eye(cx + 30, 548, 15, look=(-6, 1))
    brow(cx - 50, 522, cx - 14, 534)
    brow(cx + 50, 522, cx + 14, 534)
    line(cx - 20, 596, cx + 20, 596, 8, INK)          # flat, serious
    # badge on the chest
    disc(cx - 48, 612, 15, (255, 214, 80))
    ring(cx - 48, 612, 15, 15, 3, INK)
    disc(cx - 48, 612, 6, (255, 240, 180))
    # arm holding the flashlight toward the cake
    arm(cx - 72, 620, cx - 196, 448)
    arm(cx + 72, 660, cx + 100, 736)
    # flashlight, held high and clear of the pickle juror's head
    fx, fy = cx - 214, 438
    outlined_poly([(fx + 34, fy - 16), (fx - 6, fy - 30),
                   (fx - 6, fy + 30), (fx + 34, fy + 16)], (70, 80, 105), 6)
    ellipse(fx - 8, fy, 10, 30, (255, 246, 190))
    ring(fx - 8, fy, 10, 30, 3, INK)


def foreground():
    # stray crumbs + a dropped cherry stem on the shelf
    for cx, cy, r in ((300, 848, 7), (560, 852, 6), (620, 842, 8),
                      (180, 850, 5)):
        disc(cx, cy, r, (255, 226, 170))
    # cold mist curling along the shelf
    for mx, my, mr in ((160, 838, 54), (420, 846, 66), (760, 840, 58)):
        glow(mx, my, mr, (190, 220, 255), 0.35)


def draw():
    background()
    clock()
    bulb()
    beam(636, 438, 486, 566, 140, alpha=0.13)         # flashlight beam
    table()
    pizza()
    pickle()
    cake_slice()
    milk_guard()
    foreground()


def downscale():
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += px[i]
                    g += px[i + 1]
                    b += px[i + 2]
            j = (y * W + x) * 3
            n = SS * SS
            out[j], out[j + 1], out[j + 2] = r // n, g // n, b // n
    return bytes(out)


def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    rgb = downscale()
    out_dir = "/output" if os.path.isdir("/output") else "."
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, rgb)
    print(f"wrote {path}: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
