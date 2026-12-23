# SPDX-License-Identifier: MIT
"""Wordless cat crime scene: chalk circle, toppled flowerpot, innocent cat.

Pure standard library renderer. Draws at 2x supersampling with scanline
primitives, box-downsamples to 1024x1024, and hand-writes the PNG.
No text or lettering anywhere in the picture.
"""
import math
import os
import struct
import zlib

W = 1024
SS = 2
CW = W * SS
buf = bytearray(CW * CW * 3)


def C(hexstr):
    return (int(hexstr[1:3], 16), int(hexstr[3:5], 16), int(hexstr[5:7], 16))


def span(y, x0, x1, col, alpha=255):
    """Fill one horizontal span in supersampled coordinates."""
    if y < 0 or y >= CW:
        return
    x0 = max(0, int(x0))
    x1 = min(CW - 1, int(x1))
    if x1 < x0:
        return
    base = (y * CW + x0) * 3
    n = x1 - x0 + 1
    if alpha >= 255:
        buf[base:base + n * 3] = bytes(col) * n
    else:
        a = alpha / 255.0
        ia = 1.0 - a
        r, g, b = col
        for i in range(base, base + n * 3, 3):
            buf[i] = int(buf[i] * ia + r * a)
            buf[i + 1] = int(buf[i + 1] * ia + g * a)
            buf[i + 2] = int(buf[i + 2] * ia + b * a)


def rect(x, y, w, h, col, alpha=255):
    for yy in range(int(y * SS), int((y + h) * SS)):
        span(yy, x * SS, (x + w) * SS - 1, col, alpha)


def ellipse(cx, cy, rx, ry, col, alpha=255):
    y0 = int((cy - ry) * SS)
    y1 = int((cy + ry) * SS)
    for yy in range(y0, y1 + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) >= 1.0:
            continue
        dx = rx * math.sqrt(1.0 - t * t)
        span(yy, (cx - dx) * SS, (cx + dx) * SS, col, alpha)


def ellipse_rot(cx, cy, rx, ry, deg, col, alpha=255):
    ang = math.radians(deg)
    ca, sa = math.cos(ang), math.sin(ang)
    ext = math.sqrt(rx * rx + ry * ry)
    y0 = int((cy - ext) * SS)
    y1 = int((cy + ext) * SS)
    x0 = int((cx - ext) * SS)
    x1 = int((cx + ext) * SS)
    for yy in range(y0, y1 + 1):
        py = yy / SS - cy
        run_start = None
        for xx in range(x0, x1 + 2):
            inside = False
            if xx <= x1:
                px = xx / SS - cx
                u = (px * ca + py * sa) / rx
                v = (-px * sa + py * ca) / ry
                inside = u * u + v * v <= 1.0
            if inside and run_start is None:
                run_start = xx
            elif not inside and run_start is not None:
                span(yy, run_start, xx - 1, col, alpha)
                run_start = None


def polygon(points, col, alpha=255):
    ys = [p[1] for p in points]
    y0 = int(min(ys) * SS)
    y1 = int(max(ys) * SS)
    n = len(points)
    for yy in range(y0, y1 + 1):
        py = yy / SS
        nodes = []
        for i in range(n):
            x1, yy1 = points[i]
            x2, yy2 = points[(i + 1) % n]
            if (yy1 <= py < yy2) or (yy2 <= py < yy1):
                nodes.append(x1 + (py - yy1) * (x2 - x1) / (yy2 - yy1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(yy, nodes[i] * SS, nodes[i + 1] * SS, col, alpha)


def capsule(x1, y1, x2, y2, r, col, alpha=255):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist / max(1.0, r * 0.45)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, col, alpha)


def arc_capsules(cx, cy, rx, ry, a0, a1, r, col, alpha=255, dash=None):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / max(1.0, r * 0.5)))
    for i in range(steps + 1):
        t = i / steps
        if dash is not None and (t * dash) % 1.0 > 0.62:
            continue
        ang = a0 + (a1 - a0) * t
        ellipse(cx + rx * math.cos(ang), cy + ry * math.sin(ang), r, r, col, alpha)


def leaf(cx, cy, length, deg, col):
    ellipse_rot(cx, cy, length, length * 0.34, deg, col)
    ang = math.radians(deg)
    capsule(cx - length * 0.8 * math.cos(ang), cy - length * 0.8 * math.sin(ang),
            cx + length * 0.85 * math.cos(ang), cy + length * 0.85 * math.sin(ang),
            2.2, C("#2F6B2E"))


def pawprint(cx, cy, scale, deg):
    col = C("#4A2E1E")
    ellipse_rot(cx, cy, 17 * scale, 13 * scale, deg, col, 215)
    ang = math.radians(deg)
    for off in (-0.85, 0.0, 0.85):
        tx = cx + (26 * math.cos(ang) - off * 20 * math.sin(ang)) * scale
        ty = cy + (26 * math.sin(ang) + off * 20 * math.cos(ang)) * scale - 6 * scale
        ellipse(tx, ty, 6.5 * scale, 8 * scale, col, 215)


def draw():
    # ---- room: teal wall, warm wooden floor -------------------------------
    for y in range(0, 648, 4):
        t = y / 648.0
        col = (int(34 + 26 * t), int(92 + 34 * t), int(96 + 30 * t))
        rect(0, y, W, 4, col)
    for y in range(648, W, 4):
        t = (y - 648) / 376.0
        col = (int(176 - 34 * t), int(122 - 26 * t), int(74 - 18 * t))
        rect(0, y, W, 4, col)
    rect(0, 626, W, 24, C("#E8DCC4"))            # baseboard
    rect(0, 626, W, 5, C("#C9B892"))
    for y in (700, 772, 856, 952):               # plank seams
        rect(0, y, W, 4, C("#8A5A33"), 150)
    for x, y in ((180, 652), (560, 652), (880, 652), (340, 704), (760, 704),
                 (120, 776), (520, 776), (900, 776), (300, 860), (700, 860),
                 (160, 956), (600, 956)):
        rect(x, y, 4, 44, C("#8A5A33"), 120)
    ellipse(512, 300, 560, 330, C("#FFFFFF"), 26)   # soft room light

    # ---- crooked picture frame on the wall (collateral damage) ------------
    polygon([(96, 128), (356, 92), (382, 330), (122, 368)], C("#7A4A26"))
    polygon([(118, 148), (340, 116), (362, 312), (142, 344)], C("#F4E9CF"))
    ellipse(300, 190, 34, 34, C("#F2B544"))
    polygon([(128, 330), (210, 232), (286, 330)], C("#5E8F5A"))
    polygon([(226, 330), (306, 248), (356, 330)], C("#47744A"))
    capsule(112, 120, 150, 84, 3, C("#3A3A3A"))      # hanging wire, askew

    # ---- shadows -----------------------------------------------------------
    ellipse(345, 842, 300, 74, C("#2A1608"), 70)
    ellipse(778, 928, 205, 52, C("#2A1608"), 80)

    # ---- chalk circle around the evidence ---------------------------------
    arc_capsules(310, 812, 292, 126, 0, math.tau, 6.5, C("#FFFFFF"), 235, dash=26)

    # ---- soil spill ---------------------------------------------------------
    soil = C("#4A2E1E")
    soil2 = C("#5D3B26")
    ellipse(428, 806, 196, 60, soil)
    ellipse(352, 772, 140, 52, soil2)
    ellipse(500, 786, 118, 44, soil)
    ellipse(430, 748, 104, 46, soil2)
    for x, y, r in ((300, 800, 13), (382, 826, 16), (470, 838, 12),
                    (548, 812, 14), (262, 838, 10), (516, 756, 10),
                    (352, 720, 11), (452, 712, 9), (586, 846, 9),
                    (214, 792, 9), (604, 792, 7)):
        ellipse(x, y, r, r * 0.62, soil if r % 2 else soil2)
    for x, y in ((330, 768), (408, 792), (486, 800), (372, 742), (452, 730)):
        ellipse(x, y, 7, 5, C("#7A5638"))

    # ---- overturned terracotta flowerpot, mouth spilling right ------------
    polygon([(176, 678), (392, 630), (392, 820), (176, 772)], C("#C65B39"))
    ellipse(176, 725, 24, 47, C("#A84A2E"))          # narrow base end
    ellipse(176, 725, 13, 32, C("#8F3E26"))
    capsule(202, 690, 374, 654, 13, C("#DE8455"), 190)   # top highlight
    capsule(204, 762, 374, 796, 11, C("#9C4529"), 170)   # bottom shade
    capsule(356, 642, 356, 808, 9, C("#B5502F"), 200)    # rim lip band
    ellipse(396, 725, 42, 97, C("#D9774F"))          # rim
    ellipse(396, 725, 29, 81, C("#8F3E26"))
    ellipse(400, 725, 22, 70, soil)                  # soil still inside
    ellipse(404, 690, 16, 34, soil2)
    polygon([(150, 700), (196, 714), (158, 742)], C("#E8DCC4"), 90)  # chip

    # ---- the plant, drooping out of the spill ------------------------------
    capsule(420, 730, 492, 700, 5, C("#3E7A38"))
    capsule(430, 748, 516, 748, 5, C("#3E7A38"))
    capsule(414, 714, 462, 660, 5, C("#3E7A38"))
    leaf(512, 692, 44, -24, C("#4E9B47"))
    leaf(540, 750, 48, 14, C("#57A84E"))
    leaf(474, 646, 40, -52, C("#4E9B47"))
    leaf(496, 716, 36, 38, C("#3E8A3C"))
    leaf(448, 786, 38, 64, C("#57A84E"))

    # ---- broken shard kicked outside the circle ----------------------------
    polygon([(404, 934), (470, 920), (478, 958), (422, 970)], C("#C65B39"))
    polygon([(416, 938), (462, 928), (466, 952), (430, 960)], C("#D9774F"))
    polygon([(352, 962), (386, 954), (380, 978)], C("#B5502F"))

    # ---- muddy pawprint trail: from the soil straight to the cat ----------
    pawprint(505, 898, 1.2, 24)
    pawprint(578, 924, 1.25, 10)

    # ---- front chalk arc redrawn over the spill's lower edge ---------------
    arc_capsules(310, 812, 292, 126, math.radians(18), math.radians(162),
                 6.5, C("#FFFFFF"), 235, dash=7.2)

    # ============================ THE CAT ==================================
    orange = C("#F29A3C")
    orange_d = C("#C96A24")
    cream = C("#FFF1DC")
    pink = C("#F2A0A0")

    # haunches and upright, chest-out body
    ellipse(778, 806, 168, 142, orange)
    ellipse(778, 688, 130, 182, orange)
    ellipse(778, 736, 84, 128, cream)                # chest / belly
    for x, y, a in ((664, 640, 24), (658, 706, 12), (894, 640, -24),
                    (900, 706, -12)):
        ellipse_rot(x, y, 34, 10, a, orange_d)       # flank stripes

    # tail curling around the front of the haunches, tip at the evidence
    tail_pts = [(922, 846), (944, 898), (884, 936), (788, 950),
                (696, 944), (640, 920)]
    for i in range(len(tail_pts) - 1):
        capsule(tail_pts[i][0], tail_pts[i][1], tail_pts[i + 1][0],
                tail_pts[i + 1][1], 29, orange_d)
    for i in range(len(tail_pts) - 1):
        capsule(tail_pts[i][0], tail_pts[i][1], tail_pts[i + 1][0],
                tail_pts[i + 1][1], 25, orange)
    for x, y, a in ((934, 880, 66), (866, 932, 14), (758, 948, -6),
                    (670, 934, -32)):
        ellipse_rot(x, y, 9, 24, a, orange_d)
    ellipse(634, 918, 29, 23, cream)                 # tail tip

    # one front leg planted straight down, paw muddy
    capsule(722, 742, 722, 896, 33, orange_d)
    capsule(722, 742, 722, 896, 29, orange)
    ellipse(722, 910, 43, 25, orange_d)
    ellipse(722, 908, 40, 23, C("#FFE3C0"))
    for dx in (-17, 0, 17):
        capsule(722 + dx, 892, 722 + dx, 918, 3, orange_d)
    for x, y, r in ((700, 918, 9), (724, 924, 7), (744, 916, 6)):
        ellipse(x, y, r, r * 0.6, soil, 205)         # mud speckles on paw
    ellipse_rot(902, 902, 52, 30, -18, orange_d)     # hind foot, distinct
    ellipse_rot(902, 900, 48, 27, -18, orange)
    for dx in (-24, 0, 24):
        capsule(902 + dx, 884, 906 + dx, 908, 3, orange_d)

    # head held high, chin lifted
    polygon([(652, 372), (660, 214), (756, 302)], orange)   # left ear
    polygon([(904, 372), (896, 214), (800, 302)], orange)   # right ear
    polygon([(676, 340), (682, 252), (730, 304)], pink)
    polygon([(880, 340), (874, 252), (826, 304)], pink)
    ellipse(778, 432, 150, 142, orange)
    polygon([(640, 470), (606, 540), (668, 522)], orange)   # cheek fluff
    polygon([(916, 470), (950, 540), (888, 522)], orange)
    for dx in (-44, 0, 44):                          # forehead stripes
        capsule(778 + dx, 300, 778 + dx, 336, 8, orange_d)
    for x, y, a in ((652, 452, 14), (648, 492, 4), (904, 452, -14),
                    (908, 492, -4)):
        ellipse_rot(x, y, 30, 9, a, orange_d)

    # a leaf stuck on the head: the evidence nobody mentioned
    leaf(798, 248, 60, -42, C("#57A84E"))

    # muzzle, nose, flat innocent mouth
    ellipse(778, 508, 90, 64, cream)
    polygon([(762, 478), (794, 478), (778, 498)], C("#E87A7A"))
    capsule(778, 498, 778, 510, 3.5, C("#8A4A2A"))
    capsule(752, 512, 778, 522, 3.5, C("#8A4A2A"))   # satisfied smile,
    capsule(778, 522, 804, 512, 3.5, C("#8A4A2A"))   # smirk tip lifted
    capsule(804, 512, 814, 504, 3.5, C("#8A4A2A"))
    ellipse(724, 540, 9, 6, soil, 190)               # soil speck on cheek
    ellipse(812, 648, 8, 6, soil, 170)               # soil speck on chest

    # smug half-lidded eyes, pupils slid away from the mess: proud, unbothered
    for ex in (714, 842):
        ellipse(ex, 432, 37, 43, C("#FFFFFF"))
        ellipse(ex + 14, 434, 20, 25, C("#3E8A5A"))
        ellipse(ex + 17, 434, 10, 16, C("#1C1C22"))
        ellipse(ex + 10, 422, 6, 8, C("#FFFFFF"))
        ellipse(ex, 398, 41, 28, orange)             # heavy proud eyelid
        capsule(ex - 35, 418, ex + 35, 418, 4.5, orange_d)

    # whiskers
    for x1, y1, x2, y2 in ((700, 502, 624, 484), (698, 522, 628, 526),
                           (702, 540, 640, 562), (856, 502, 918, 486),
                           (858, 522, 920, 526), (854, 540, 912, 560)):
        capsule(x1, y1, x2, y2, 2.0, C("#FFF6E8"), 220)

    # other front paw raised beside the head in surrender: "not me"
    capsule(862, 626, 928, 540, 32, orange_d)
    capsule(862, 626, 928, 540, 28, orange)
    capsule(928, 540, 936, 478, 29, orange_d)
    capsule(928, 540, 936, 478, 25, orange)
    ellipse_rot(898, 584, 27, 10, -52, orange_d)
    ellipse(938, 446, 40, 46, orange_d)              # raised paw outline
    ellipse(938, 446, 37, 43, orange)
    ellipse(938, 455, 24, 27, cream)
    ellipse(938, 473, 13, 11, pink)                  # pads facing viewer
    for dx, dy in ((-17, 433), (0, 426), (17, 433)):
        ellipse(938 + dx, dy, 7, 9, pink)


def downsample():
    out = bytearray(W * W * 3)
    row = CW * 3
    for y in range(W):
        top = (2 * y) * row
        bot = top + row
        obase = y * W * 3
        for x in range(W):
            i = top + x * 6
            j = bot + x * 6
            o = obase + x * 3
            out[o] = (buf[i] + buf[i + 3] + buf[j] + buf[j + 3] + 2) >> 2
            out[o + 1] = (buf[i + 1] + buf[i + 4] + buf[j + 1] + buf[j + 4] + 2) >> 2
            out[o + 2] = (buf[i + 2] + buf[i + 5] + buf[j + 2] + buf[j + 5] + 2) >> 2
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(W):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw()
    pixels = downsample()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), pixels)


if __name__ == "__main__":
    main()
