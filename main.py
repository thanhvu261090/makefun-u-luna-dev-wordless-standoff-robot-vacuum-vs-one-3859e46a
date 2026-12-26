#!/usr/bin/env python3
"""Wordless Standoff: Robot Vacuum vs. One Stubborn Sock.

Draws a single 1024x1024 wordless cartoon PNG using only the Python
standard library (hand-rolled PNG encoder, no Pillow).

The joke is told entirely by posture: the vacuum's lidar turret doubles
as a cowboy hat and its side brush hovers like a gunslinger's hand,
while the sock stands upright and defiant on the rug. A dust tumbleweed
crosses the gap between them, long noon shadows rake the floor, and
there is no text, letter, or caption anywhere in the frame. The scene
is rendered at 2x supersampling and box-downsampled, so edges stay
clean and the output bytes are identical on every run.
"""
import math
import os
import struct
import zlib

W = H = 1024
SS = 2                 # supersampling factor for anti-aliasing
SW, SH = W * SS, H * SS

# canvas: list of bytearray rows, RGB
px = [bytearray(SW * 3) for _ in range(SH)]


def _blend(x, y, color, alpha):
    if 0 <= x < SW and 0 <= y < SH:
        row = px[y]
        i = x * 3
        if alpha >= 255:
            row[i], row[i + 1], row[i + 2] = color
        elif alpha > 0:
            a = alpha / 255.0
            row[i] = int(row[i] * (1 - a) + color[0] * a)
            row[i + 1] = int(row[i + 1] * (1 - a) + color[1] * a)
            row[i + 2] = int(row[i + 2] * (1 - a) + color[2] * a)


def S(v):
    return v * SS


def rect(x0, y0, x1, y1, color, alpha=255):
    x0, y0, x1, y1 = S(x0), S(y0), S(x1), S(y1)
    for y in range(max(0, y0), min(SH, y1)):
        if alpha >= 255:
            row = px[y]
            seg = bytes(color) * (min(SW, x1) - max(0, x0))
            row[max(0, x0) * 3:min(SW, x1) * 3] = seg
        else:
            for x in range(max(0, x0), min(SW, x1)):
                _blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=255):
    cx, cy, rx, ry = S(cx), S(cy), S(rx), S(ry)
    for y in range(max(0, cy - ry), min(SH, cy + ry + 1)):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        if alpha >= 255:
            row = px[y]
            x0, x1 = max(0, cx - dx), min(SW, cx + dx + 1)
            row[x0 * 3:x1 * 3] = bytes(color) * (x1 - x0)
        else:
            for x in range(max(0, cx - dx), min(SW, cx + dx + 1)):
                _blend(x, y, color, alpha)


def polygon(points, color, alpha=255):
    pts = [(S(x), S(y)) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(max(0, min(ys)), min(SH, max(ys) + 1)):
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(int(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            x0, x1 = max(0, nodes[i]), min(SW, nodes[i + 1] + 1)
            if alpha >= 255:
                px[y][x0 * 3:x1 * 3] = bytes(color) * (x1 - x0)
            else:
                for x in range(x0, x1):
                    _blend(x, y, color, alpha)


def line(x1, y1, x2, y2, width, color, alpha=255):
    """Thick round-capped line (capsule)."""
    x1, y1, x2, y2, r = S(x1), S(y1), S(x2), S(y2), S(width) / 2.0
    minx = int(min(x1, x2) - r - 1); maxx = int(max(x1, x2) + r + 1)
    miny = int(min(y1, y2) - r - 1); maxy = int(max(y1, y2) + r + 1)
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1
    for y in range(max(0, miny), min(SH, maxy + 1)):
        for x in range(max(0, minx), min(SW, maxx + 1)):
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / length2))
            ddx = x - (x1 + t * dx); ddy = y - (y1 + t * dy)
            if ddx * ddx + ddy * ddy <= r * r:
                _blend(x, y, color, alpha)


def arc(cx, cy, rx, ry, a0, a1, width, color, alpha=255):
    steps = 64
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], width, color, alpha)
        prev = p


def outline_ellipse(cx, cy, rx, ry, width, color, alpha=255):
    arc(cx, cy, rx, ry, 0, math.tau, width, color, alpha)


# ---------------------------------------------------------------- scene
INK = (43, 32, 38)


def background():
    # wall: warm noon gradient
    for y in range(0, S(540)):
        t = y / S(540)
        c = (int(250 - 28 * t), int(226 - 42 * t), int(178 - 48 * t))
        px[y][:] = bytes(c) * SW
    # floor: wood
    for y in range(S(540), SH):
        t = (y - S(540)) / (SH - S(540))
        c = (int(176 - 46 * t), int(116 - 34 * t), int(70 - 22 * t))
        px[y][:] = bytes(c) * SW
    # floor plank seams (perspective-ish horizontals + a few verticals)
    for yy in (585, 645, 720, 815, 925):
        rect(0, yy, 1024, yy + 4, (120, 76, 44), 120)
    for xx in (120, 360, 640, 880):
        line(xx, 545, xx - 90, 1024, 4, (120, 76, 44), 90)
    # window light shaft from upper left
    polygon([(90, 0), (430, 0), (760, 700), (330, 760)], (255, 244, 190), 70)
    polygon([(150, 0), (330, 0), (620, 680), (400, 720)], (255, 250, 215), 55)
    # skirting board
    rect(0, 505, 1024, 545, (238, 222, 196))
    rect(0, 505, 1024, 514, (206, 184, 150))
    rect(0, 536, 1024, 545, (190, 164, 126))
    # picture frame hint (no text, just abstract sun) upper right wall
    rect(742, 70, 952, 250, (94, 64, 48))
    rect(758, 86, 936, 234, (250, 238, 210))
    ellipse(847, 150, 42, 42, (244, 166, 60))
    polygon([(758, 234), (830, 168), (890, 234)], (120, 150, 110))
    polygon([(850, 234), (905, 182), (936, 234)], (96, 132, 96))
    # sofa hint left background
    rect(18, 330, 300, 520, (62, 104, 110))
    rect(18, 300, 92, 520, (52, 92, 98))
    rect(92, 345, 300, 430, (76, 122, 128))
    ellipse(140, 372, 52, 42, (88, 138, 144))
    ellipse(240, 372, 52, 42, (88, 138, 144))
    rect(104, 392, 190, 448, (232, 178, 92))
    rect(198, 392, 286, 448, (214, 110, 84))
    rect(92, 448, 300, 520, (70, 114, 120))
    line(196, 452, 196, 516, 6, (52, 92, 98))
    rect(40, 520, 58, 560, (70, 48, 34))
    rect(262, 520, 280, 560, (70, 48, 34))
    # plant hint right background
    polygon([(958, 470), (1006, 470), (996, 545), (968, 545)], (176, 92, 60))
    for ang, ln in ((-1.2, 120), (-0.7, 150), (-0.2, 165), (0.3, 140), (0.8, 110)):
        ex = 982 + int(ln * math.sin(ang)); ey = 470 - int(ln * math.cos(ang))
        line(982, 470, ex, ey, 13, (74, 138, 84))
        ellipse(ex, ey, 24, 13, (88, 156, 94))


def rug():
    # rug body: perspective trapezoid with rounded feel
    polygon([(150, 600), (880, 600), (985, 955), (45, 955)], (172, 62, 58))
    polygon([(178, 622), (855, 622), (945, 932), (88, 932)], (196, 84, 70))
    polygon([(215, 648), (822, 648), (895, 905), (142, 905)], (222, 170, 112))
    polygon([(248, 672), (792, 672), (850, 880), (190, 880)], (206, 96, 74))
    # diamond pattern row
    for cx in (330, 460, 590, 720):
        polygon([(cx, 700), (cx + 34, 738), (cx, 776), (cx - 34, 738)],
                (240, 205, 140), 170)
        ellipse(cx, 738, 9, 9, (140, 52, 52), 200)
    for cx in (395, 525, 655):
        polygon([(cx, 800), (cx + 28, 832), (cx, 864), (cx - 28, 832)],
                (240, 205, 140), 130)
    # fringe along front edge
    for x in range(70, 970, 26):
        line(x, 952, x - 6, 992, 7, (238, 220, 180))
    # side fringe ticks
    for i in range(9):
        t = i / 8
        lx = int(150 + (45 - 150) * t); ly = int(600 + (955 - 600) * t)
        line(lx, ly, lx - 24, ly + 8, 6, (238, 220, 180))
        rx = int(880 + (985 - 880) * t)
        line(rx, ly, rx + 24, ly + 8, 6, (238, 220, 180))
    # long dramatic shadows raking toward viewer (over rug, under duelists)
    polygon([(140, 790), (470, 790), (660, 955), (230, 955)], (60, 28, 28), 62)
    polygon([(720, 825), (905, 825), (985, 955), (790, 955)], (60, 28, 28), 62)


def vacuum():
    cx, cy = 300, 712
    # contact shadow
    ellipse(cx + 18, cy + 118, 225, 42, (50, 22, 22), 110)
    # side brush (gunslinger hand) behind body edge, right side, hovering
    hub = (492, 806)
    for ang in (-0.5, -0.15, 0.2, 0.55, 0.9):
        ex = hub[0] + int(88 * math.cos(ang)); ey = hub[1] + int(58 * math.sin(ang)) + 18
        line(hub[0], hub[1], ex, ey, 11, (244, 196, 64))
        ellipse(ex, ey, 10, 10, (244, 196, 64))
    # main disc body: dark rim, then top plate
    ellipse(cx, cy + 34, 218, 118, (38, 42, 54))
    ellipse(cx, cy + 18, 218, 118, (58, 66, 84))
    ellipse(cx, cy, 205, 108, (226, 232, 238))
    ellipse(cx, cy - 8, 188, 96, (244, 247, 250))
    # top panel sweep + button
    arc(cx, cy - 8, 150, 74, math.pi * 0.15, math.pi * 0.85, 7, (176, 190, 204))
    ellipse(cx - 118, cy - 34, 26, 15, (120, 200, 214))
    ellipse(cx - 118, cy - 38, 26, 13, (168, 226, 234))
    # lidar turret as cowboy hat: brim + crown
    ellipse(cx + 6, cy - 92, 124, 36, (94, 62, 40))
    ellipse(cx + 6, cy - 98, 124, 36, (128, 86, 52))
    polygon([(cx - 52, cy - 104), (cx - 40, cy - 176), (cx + 52, cy - 176),
             (cx + 64, cy - 104)], (146, 98, 58))
    ellipse(cx + 6, cy - 176, 46, 16, (160, 110, 66))
    rect(cx - 50, cy - 122, cx + 62, cy - 104, (84, 52, 34))
    ellipse(cx + 6, cy - 113, 14, 9, (244, 196, 64))   # hat band buckle
    # lidar eye slit on crown front
    rect(cx + 26, cy - 158, cx + 52, cy - 146, (40, 44, 56))
    ellipse(cx + 44, cy - 152, 5, 5, (255, 90, 80))
    # angry sensor eyes on front-right face, glaring at sock
    for ex, brow in ((cx + 96, -1), (cx + 158, -1)):
        ellipse(ex, cy + 42, 27, 30, (255, 255, 255))
        outline_ellipse(ex, cy + 42, 27, 30, 6, INK)
        ellipse(ex + 11, cy + 46, 11, 13, INK)          # pupils toward sock
        ellipse(ex + 15, cy + 40, 4, 4, (255, 255, 255))
    # slanted angry brows
    line(cx + 66, cy + 2, cx + 124, cy + 22, 13, INK)
    line(cx + 188, cy + 2, cx + 132, cy + 22, 13, INK)
    # grim mouth slit
    line(cx + 108, cy + 92, cx + 156, cy + 86, 9, INK)
    # bumper highlight + dust intake vents left
    arc(cx, cy + 18, 206, 106, math.pi * 0.55, math.pi * 0.95, 8, (150, 164, 182))
    for i in range(3):
        line(cx - 178 + i * 6, cy + 44 + i * 16, cx - 128 + i * 6, cy + 52 + i * 16,
             7, (150, 164, 182))
    # brush hub on top of bristles
    ellipse(hub[0], hub[1], 24, 18, (58, 66, 84))
    ellipse(hub[0], hub[1] - 4, 15, 11, (120, 200, 214))
    # little dust puffs kicked up behind
    for (dx, dy, r) in ((-215, 96, 30), (-248, 74, 22), (-196, 66, 18)):
        ellipse(cx + dx, cy + dy, r, int(r * 0.7), (238, 224, 196), 190)


def sock():
    # contact shadow
    ellipse(812, 858, 130, 30, (50, 22, 22), 110)
    # body outline (L-shaped sock standing like a boot, toe pointing left
    # toward the vacuum in defiance)
    body = [(748, 372), (862, 372), (862, 690), (862, 800), (838, 842),
            (700, 842), (648, 842), (622, 812), (640, 772), (700, 748),
            (748, 724), (748, 560)]
    # heel bulge on the right side is part of silhouette via extra ellipse
    polygon(body, (250, 246, 238))
    ellipse(856, 716, 24, 58, (250, 246, 238))          # heel
    # outline strokes
    pts = body + [body[0]]
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 9, INK)
    arc(856, 716, 24, 58, -math.pi / 2, math.pi / 2, 9, INK)
    # toe cap (red) at left foot
    polygon([(648, 842), (622, 812), (640, 772), (700, 748), (716, 842)],
            (214, 64, 64))
    line(700, 748, 716, 842, 8, INK)
    # heel patch (teal)
    ellipse(848, 726, 20, 44, (52, 150, 156))
    arc(848, 726, 20, 44, -math.pi / 2, math.pi / 2, 7, INK)
    # striped cuff at top
    rect(748, 372, 862, 470, (250, 246, 238))
    rect(748, 388, 862, 414, (214, 64, 64))
    rect(748, 426, 862, 452, (52, 150, 156))
    for x in range(762, 862, 18):                        # cuff ribbing
        line(x, 374, x, 468, 5, (206, 200, 188), 160)
    line(748, 372, 862, 372, 10, INK)
    line(748, 470, 862, 470, 8, INK)
    # soft shading on right edge + wrinkles (stubborn creases)
    polygon([(826, 470), (862, 470), (862, 800), (838, 842), (812, 842),
             (826, 700)], (226, 220, 206), 160)
    arc(790, 640, 44, 20, math.pi * 0.1, math.pi * 0.9, 6, (196, 190, 176))
    arc(800, 692, 38, 16, math.pi * 0.1, math.pi * 0.9, 6, (196, 190, 176))
    # narrowed defiant eye (fold) glaring left at vacuum
    ellipse(788, 548, 26, 20, (255, 255, 255))
    outline_ellipse(788, 548, 26, 20, 6, INK)
    ellipse(776, 550, 10, 12, INK)
    ellipse(772, 544, 4, 4, (255, 255, 255))
    line(756, 516, 820, 532, 12, INK)                    # angry brow fold
    # tight grimace
    arc(786, 606, 26, 14, math.pi * 1.08, math.pi * 1.85, 8, INK)
    # sweat drop of effort
    polygon([(716, 452), (700, 492), (732, 492)], (110, 196, 232))
    ellipse(716, 494, 17, 15, (110, 196, 232))
    ellipse(710, 488, 6, 6, (210, 240, 252))
    # motion/defiance ticks
    for (x1, y1, x2, y2) in ((706, 540, 672, 528), (706, 590, 670, 590),
                             (706, 640, 672, 652)):
        line(x1, y1, x2, y2, 9, (214, 64, 64))


def tumbleweed():
    cx, cy = 572, 788
    ellipse(cx + 10, cy + 44, 62, 14, (50, 22, 22), 90)
    # scribbled dust ball
    for i in range(26):
        a = i * 2.399963  # golden angle, deterministic
        r1 = 12 + (i * 37) % 32
        x1 = cx + int(r1 * math.cos(a)); y1 = cy + int(r1 * 0.78 * math.sin(a))
        a2 = a + 1.9
        r2 = 10 + (i * 53) % 34
        x2 = cx + int(r2 * math.cos(a2)); y2 = cy + int(r2 * 0.78 * math.sin(a2))
        line(x1, y1, x2, y2, 6, (196, 164, 116), 220)
    outline_ellipse(cx, cy, 48, 40, 6, (172, 138, 92), 200)
    # dust puffs trailing
    for (dx, dy, r) in ((-66, 34, 15), (62, 38, 13)):
        ellipse(cx + dx, cy + dy, r, int(r * 0.65), (238, 224, 196), 180)
    # standoff tension marks between the duelists
    for (x, y, r) in ((548, 556, 26), (548, 622, 18)):
        polygon([(x, y - r), (x + r // 4, y - r // 4), (x + r, y),
                 (x + r // 4, y + r // 4), (x, y + r), (x - r // 4, y + r // 4),
                 (x - r, y), (x - r // 4, y - r // 4)], (244, 166, 60))


def vignette_and_downsample():
    out = bytearray(W * H * 3)
    cx, cy = W / 2, H / 2
    maxd = math.hypot(cx, cy)
    for y in range(H):
        r0, r1 = px[2 * y], px[2 * y + 1]
        for x in range(W):
            d = math.hypot(x - cx, y - cy) / maxd
            f = 1.0 - 0.38 * max(0.0, d - 0.45) ** 2 / 0.3
            i = 6 * x
            o = (y * W + x) * 3
            for c in range(3):
                v = (r0[i + c] + r0[i + 3 + c] + r1[i + c] + r1[i + 3 + c]) / 4
                out[o + c] = max(0, min(255, int(v * f)))
    return bytes(out)


def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(rgb[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    background()
    rug()
    vacuum()
    tumbleweed()
    sock()
    rgb = vignette_and_downsample()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, rgb)
    print(f"Wrote {path} ({W}x{H}, {size} bytes): "
          "robot vacuum vs. one stubborn sock, high-noon standoff.")


if __name__ == "__main__":
    main()
