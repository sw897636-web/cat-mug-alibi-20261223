#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

A fresh flat-vector scene drawn with the pure standard library:
a grey tabby sits bolt upright beside a toppled red mug, one paw
frozen halfway to its mouth, staring very hard at nothing at all
while a river of coffee (complete with paw prints) gives it away.
"""
import math
import os
import struct
import zlib

W = 1024
SS = 2
S = W * SS
buf = bytearray(S * S * 3)


def put(x, y, c):
    # the whole scene is mirrored at write time: evidence first on
    # the left, the denial lands last on the right
    x = S - 1 - x
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def blend(x, y, c, a):
    x = S - 1 - x
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0 * SS), int(y0 * SS), int(x1 * SS), int(y1 * SS)
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, y0), min(S, y1)):
        i = (y * S + max(0, x0)) * 3
        buf[i:i + len(row)] = row


def vgrad(y0, y1, top, bot):
    for y in range(int(y0 * SS), int(y1 * SS)):
        t = (y / SS - y0) / max(1.0, y1 - y0)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        i = y * S * 3
        buf[i:i + S * 3] = bytes(c) * S


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + 2
    for yy in range(int((cy - R) * SS), int((cy + R) * SS)):
        y = yy / SS
        for xx in range(int((cx - R) * SS), int((cx + R) * SS)):
            x = xx / SS
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                put(xx, yy, c)


def ring(cx, cy, rx, ry, width, c, a0=0.0, a1=6.2832, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + width + 2
    for yy in range(int((cy - R) * SS), int((cy + R) * SS)):
        y = yy / SS
        for xx in range(int((cx - R) * SS), int((cx + R) * SS)):
            x = xx / SS
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            d = math.sqrt(u * u + v * v)
            ang = math.atan2(v, u) % 6.2832
            lo, hi = a0 % 6.2832, a1 % 6.2832
            inside = lo <= ang <= hi if lo <= hi else (ang >= lo or ang <= hi)
            if inside and abs(d - 1.0) * min(rx, ry) <= width / 2:
                put(xx, yy, c)


def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for xx in range(int(nodes[i] * SS), int(nodes[i + 1] * SS) + 1):
                put(xx, yy, c)


def capsule(x1, y1, x2, y2, w, c):
    R = w / 2 + 2
    for yy in range(int((min(y1, y2) - R) * SS), int((max(y1, y2) + R) * SS)):
        y = yy / SS
        for xx in range(int((min(x1, x2) - R) * SS), int((max(x1, x2) + R) * SS)):
            x = xx / SS
            vx, vy = x2 - x1, y2 - y1
            t = max(0.0, min(1.0, ((x - x1) * vx + (y - y1) * vy) / (vx * vx + vy * vy)))
            dx, dy = x - (x1 + vx * t), y - (y1 + vy * t)
            if dx * dx + dy * dy <= (w / 2) ** 2:
                put(xx, yy, c)


def blob(cx, cy, rx, ry, c, wob=0.16, seed=1.0):
    pts = []
    for i in range(48):
        a = i / 48 * 6.2832
        r = 1 + wob * math.sin(a * 3 + seed) + wob * 0.6 * math.sin(a * 5 + seed * 2)
        pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    poly(pts, c)


INK = (52, 44, 48)
FUR = (141, 148, 160)
FUR_D = (105, 112, 126)
FUR_L = (196, 201, 210)
CREAM = (244, 238, 228)
PINK = (232, 150, 158)
COFFEE = (74, 42, 26)
COFFEE_L = (122, 76, 44)
RED = (198, 52, 48)
RED_D = (150, 34, 34)


def backdrop():
    vgrad(0, 700, (250, 226, 190), (240, 203, 158))
    # window light, upper left
    rect(70, 60, 380, 430, (253, 240, 205))
    rect(70, 60, 380, 430, (253, 240, 205))
    for x in (70, 215, 366):
        rect(x, 60, x + 14, 430, (214, 172, 122))
    rect(70, 60, 380, 76, (214, 172, 122))
    rect(70, 414, 380, 430, (214, 172, 122))
    rect(70, 238, 380, 252, (214, 172, 122))
    ellipse(724, 150, 46, 46, (255, 214, 110))
    # hanging pans silhouette (coords pre-mirror: they land upper right)
    capsule(148, 40, 148, 120, 10, (150, 110, 80))
    ellipse(148, 185, 68, 68, (120, 128, 140))
    ellipse(148, 185, 50, 50, (150, 158, 170))
    capsule(62, 40, 62, 100, 10, (150, 110, 80))
    ellipse(62, 152, 52, 52, (120, 128, 140))
    ellipse(62, 152, 37, 37, (150, 158, 170))
    # countertop
    vgrad(700, 1024, (196, 138, 92), (160, 104, 64))
    rect(0, 694, 1024, 708, (222, 168, 116))
    for i in range(7):
        y = 745 + i * 42
        capsule(-20, y, 1044, y + 8, 3, (150, 98, 58))
    # old dried coffee ring: this has happened before
    ring(150, 800, 78, 26, 9, (140, 92, 52))
    ring(150, 800, 78, 26, 4, (112, 70, 40))


def spill():
    # soft contact shadows so nobody floats
    ellipse(400, 962, 240, 34, (146, 94, 56))
    ellipse(800, 872, 190, 40, (146, 94, 56))
    # the fresh river, running from the mug mouth toward the viewer
    blob(735, 855, 235, 92, COFFEE, 0.20, 2.0)
    blob(700, 845, 190, 68, COFFEE_L, 0.18, 4.0)
    blob(640, 905, 150, 52, COFFEE, 0.22, 1.0)
    blob(560, 950, 95, 34, COFFEE, 0.25, 3.0)
    blob(905, 790, 80, 34, COFFEE, 0.25, 5.0)
    for (x, y, r) in [(470, 880, 13), (505, 925, 9), (905, 905, 12),
                      (950, 845, 8), (430, 940, 7), (855, 955, 9)]:
        ellipse(x, y, r, r * 0.55, COFFEE)
    # glossy highlights
    ellipse(660, 828, 70, 13, (196, 140, 92), -0.12)
    ellipse(790, 878, 46, 9, (196, 140, 92), 0.1)
    # paw prints in the coffee, leading straight to the suspect;
    # drawn pale, as if the paw lifted the coffee clean off the wood
    for (x, y, a) in [(660, 908, -0.5), (578, 946, -0.4), (706, 856, -0.55)]:
        ellipse(x, y, 18, 13, (206, 150, 100), a)
        for k in (-1, 0, 1):
            ellipse(x + k * 16 - 6, y - 19, 7, 8.5, (206, 150, 100), a)


def mug():
    # tipped on its side, mouth facing lower-left toward the spill;
    # short and wide so it reads as a mug, not a bottle
    capsule(862, 712, 762, 788, 168, INK)
    capsule(862, 712, 764, 786, 152, RED)
    capsule(842, 692, 792, 736, 46, (224, 92, 82))
    # handle looped up at the back, clear of the body
    ring(918, 652, 52, 72, 30, INK, 3.2, 6.9, 0.45)
    ring(918, 652, 52, 72, 20, RED_D, 3.2, 6.9, 0.45)
    # open mouth: rim, dark coffee inside, dribble over the lip
    ellipse(748, 800, 46, 78, INK, 0.72)
    ellipse(748, 800, 38, 69, CREAM, 0.72)
    ellipse(750, 802, 30, 58, COFFEE, 0.72)
    ellipse(742, 782, 12, 26, COFFEE_L, 0.72)
    capsule(724, 838, 700, 872, 20, COFFEE)
    # one last drip still falling from the lip: this just happened
    ellipse(694, 884, 9, 14, COFFEE)
    ellipse(694, 878, 4, 6, COFFEE_L)


def cat():
    cx = 400
    # tail curling round the front, tip flicking up in outrage
    capsule(250, 800, 210, 900, 62, INK)
    capsule(210, 900, 330, 952, 58, INK)
    capsule(330, 952, 520, 940, 54, INK)
    capsule(252, 798, 216, 894, 48, FUR_D)
    capsule(216, 894, 332, 940, 44, FUR_D)
    capsule(332, 940, 512, 928, 40, FUR_D)
    for (x, y) in [(238, 862), (300, 922), (392, 938), (472, 930)]:
        capsule(x, y - 16, x + 8, y + 16, 12, INK)
    # haunches and pear body, sitting very upright and proper
    ellipse(cx, 760, 215, 205, INK)
    ellipse(cx, 752, 202, 194, FUR)
    ellipse(268, 835, 92, 105, INK, 0.25)
    ellipse(268, 830, 80, 94, FUR_D, 0.25)
    ellipse(532, 835, 92, 105, INK, -0.25)
    ellipse(532, 830, 80, 94, FUR_D, -0.25)
    # cream chest
    ellipse(cx, 720, 108, 165, CREAM)
    # body stripes
    for (x, y, a) in [(262, 660, 0.5), (252, 730, 0.3), (538, 660, -0.5),
                      (548, 730, -0.3)]:
        capsule(x, y, x + 42 * math.cos(a + 1.57), y + 42, 13, FUR_D)
    # planted front leg, straight as a witness stand
    capsule(348, 700, 342, 918, 74, INK)
    capsule(348, 700, 342, 918, 60, FUR)
    ellipse(342, 928, 52, 30, INK)
    ellipse(342, 924, 44, 24, FUR_L)
    for dx in (-18, 0, 18):
        capsule(342 + dx, 912, 342 + dx, 934, 5, INK)
    # one paw held up beside the face, pads out: "wasn't me"
    capsule(498, 736, 624, 640, 72, INK)
    capsule(624, 640, 656, 512, 66, INK)
    capsule(498, 736, 620, 644, 58, FUR)
    capsule(620, 644, 652, 520, 52, FUR)
    ellipse(660, 482, 48, 56, INK, 0.18)
    ellipse(660, 482, 40, 48, FUR_L, 0.18)
    for (x, y) in [(634, 446), (660, 436), (686, 446)]:
        ellipse(x, y, 11, 14, PINK)
    ellipse(660, 490, 16, 13, PINK)
    # ears, swivelled back a touch
    poly([(268, 330), (238, 168), (392, 238)], INK)
    poly([(532, 330), (562, 168), (408, 238)], INK)
    poly([(282, 318), (262, 196), (378, 248)], FUR)
    poly([(518, 318), (538, 196), (422, 248)], FUR)
    poly([(292, 300), (282, 222), (356, 256)], PINK)
    poly([(508, 300), (518, 222), (444, 256)], PINK)
    # big round head
    ellipse(cx, 400, 205, 185, INK)
    ellipse(cx, 394, 193, 174, FUR)
    ellipse(cx - 118, 452, 74, 62, FUR_L)
    ellipse(cx + 118, 452, 74, 62, FUR_L)
    # forehead stripes
    for dx in (-62, 0, 62):
        capsule(cx + dx, 238, cx + dx * 0.8, 300, 15, FUR_D)
    capsule(238, 392, 292, 404, 13, FUR_D)
    capsule(562, 392, 508, 404, 13, FUR_D)
    # enormous innocent eyes, staring hard up-left, away from the mug
    for ex in (cx - 88, cx + 88):
        ellipse(ex, 398, 56, 64, INK)
        ellipse(ex, 398, 49, 57, (255, 252, 246))
        ellipse(ex - 16, 378, 30, 36, (216, 146, 44))
        ellipse(ex - 18, 376, 15, 24, (30, 26, 28))
        ellipse(ex - 27, 360, 9, 12, (255, 255, 255))
        ellipse(ex - 6, 392, 5, 6, (255, 255, 255))
        # heavy, unbothered eyelids: a slow blink in progress
        ellipse(ex, 336, 52, 28, FUR)
        capsule(ex - 46, 354, ex + 46, 354, 8, INK)
        # raised brows: who, me?
        ring(ex, 322, 44, 26, 10, INK, 3.5, 5.9)
    # muzzle, tiny nose, small round mouth of surprise
    ellipse(cx, 492, 86, 56, CREAM)
    poly([(cx - 22, 462), (cx + 22, 462), (cx, 488)], (214, 96, 110))
    # flat, serene little mouth: nothing to see here, officer
    capsule(cx - 26, 518, cx + 20, 518, 9, INK)
    capsule(cx + 20, 518, cx + 34, 508, 9, INK)
    # whiskers, swept forward
    for (y, dy) in [(470, -16), (492, 2), (514, 20)]:
        capsule(cx - 70, y, cx - 215, y + dy, 5, (250, 248, 244))
        # shorter on the raised-paw side so no whisker crosses it
        capsule(cx + 70, y, cx + 148, y + dy, 5, (250, 248, 244))
    # blush of pure innocence
    for bx in (cx - 148, cx + 148):
        for yy in range(int(462 * SS), int(512 * SS)):
            for xx in range(int((bx - 42) * SS), int((bx + 42) * SS)):
                dx = (xx / SS - bx) / 42
                dy = (yy / SS - 487) / 25
                if dx * dx + dy * dy <= 1:
                    blend(xx, yy, PINK, 0.35)


def sparkles():
    # halo of innocence, tilted slightly: it slipped, like the mug
    ring(400, 122, 132, 36, 18, (250, 196, 64), 0.0, 6.28, -0.10)
    ring(400, 122, 132, 36, 9, (255, 226, 130), 0.0, 6.28, -0.10)
    for (x, y, r) in [(150, 520, 16), (660, 300, 14), (700, 470, 11),
                      (120, 640, 11)]:
        poly([(x, y - r), (x + r * 0.32, y - r * 0.32), (x + r, y),
              (x + r * 0.32, y + r * 0.32), (x, y + r),
              (x - r * 0.32, y + r * 0.32), (x - r, y),
              (x - r * 0.32, y - r * 0.32)], (255, 220, 120))


def downscale():
    out = bytearray(W * W * 3)
    for y in range(W):
        for x in range(W):
            i = (y * W + x) * 3
            a = ((y * SS) * S + x * SS) * 3
            b = a + 3
            c2 = a + S * 3
            d = c2 + 3
            for k in range(3):
                out[i + k] = (buf[a + k] + buf[b + k] + buf[c2 + k]
                              + buf[d + k]) // 4
    return out


def write_png(path, px):
    raw = bytearray()
    for y in range(W):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    backdrop()
    spill()
    mug()
    cat()
    sparkles()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downscale())


if __name__ == "__main__":
    main()
