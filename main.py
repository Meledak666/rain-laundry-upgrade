import math
import os
import struct
import zlib

W = 1024
H = 1024
px = bytearray(W * H * 3)


def rect(x0, y0, x1, y1, c):
    x0 = max(0, int(x0)); x1 = min(W, int(x1))
    y0 = max(0, int(y0)); y1 = min(H, int(y1))
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        px[i:i + len(row)] = row


def disc(cx, cy, r, c):
    for y in range(int(cy - r), int(cy + r) + 1):
        if y < 0 or y >= H:
            continue
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if y < 0 or y >= H:
            continue
        t = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1.0 - t * t)))
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        if y < 0 or y >= H:
            continue
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1] + 1, y + 1, c)


def line(x0, y0, x1, y1, w, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) / 3))
    for i in range(steps + 1):
        t = i / steps
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)


def outline(points, w, c):
    n = len(points)
    for i in range(n):
        x0, y0 = points[i]
        x1, y1 = points[(i + 1) % n]
        line(x0, y0, x1, y1, w, c)


INK = (28, 32, 44)


def sky_and_storm():
    rect(0, 0, W, H, (84, 182, 255))
    poly([(565, 0), (W, 0), (W, 780), (705, 780)], (66, 82, 112))
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        line(175 + 138 * math.cos(a), 175 + 138 * math.sin(a),
             175 + 185 * math.cos(a), 175 + 185 * math.sin(a), 20, (255, 176, 32))
    disc(175, 175, 126, (255, 140, 20))
    disc(175, 175, 112, (255, 214, 64))
    rect(0, 768, W, H, (76, 184, 86))
    poly([(700, 768), (W, 768), (W, H), (760, H)], (48, 128, 72))
    ellipse(775, 158, 285, 118, (34, 40, 56))
    ellipse(610, 205, 155, 82, (34, 40, 56))
    ellipse(925, 205, 155, 88, (34, 40, 56))
    rect(520, 150, W, 252, (34, 40, 56))
    ellipse(775, 140, 240, 92, (52, 60, 80))
    for bx in (560, 680, 800, 920):
        disc(bx, 252, 58, (34, 40, 56))
    disc(640, 96, 74, (52, 60, 80))
    disc(880, 92, 82, (52, 60, 80))
    for x in range(590, 1010, 52):
        for y in (285, 420, 555):
            line(x, y, x - 34, y + 92, 11, (176, 224, 255))
    for x in range(616, 1010, 52):
        for y in (350, 485, 620):
            line(x, y, x - 34, y + 92, 9, (140, 205, 250))


def poles_and_line():
    rect(66, 292, 94, 800, (120, 76, 40))
    rect(938, 462, 966, 828, (100, 62, 34))
    line(80, 308, 952, 486, 9, INK)


def shirt(x, y, w, h, body, sleeve):
    poly([(x, y), (x - 62, y + 58), (x - 18, y + 118), (x + 8, y + 92)], sleeve)
    poly([(x + w, y), (x + w + 62, y + 58), (x + w + 18, y + 118), (x + w - 8, y + 92)], sleeve)
    rect(x - 7, y - 7, x + w + 7, y + h + 7, INK)
    rect(x, y, x + w, y + h, body)
    ellipse(x + w // 2, y + 4, 42, 20, INK)
    ellipse(x + w // 2, y + 2, 36, 16, body)


def clothes():
    shirt(205, 338, 165, 215, (255, 92, 72), (232, 70, 54))
    shirt(425, 382, 190, 235, (250, 250, 246), (238, 238, 232))
    rect(522, 382, 615, 617, (148, 172, 198))
    for cx, cy, r in [(548, 440, 26), (585, 505, 32), (545, 565, 24), (592, 420, 18)]:
        disc(cx, cy, r, (104, 132, 168))
    rect(660, 428, 792, 505, INK)
    rect(667, 435, 785, 498, (44, 84, 168))
    rect(667, 498, 718, 712, (44, 84, 168))
    rect(734, 498, 785, 712, (36, 70, 146))
    rect(660, 498, 792, 712, INK)
    rect(667, 505, 718, 705, (44, 84, 168))
    rect(734, 505, 785, 705, (36, 70, 146))
    for x, y in [(225, 322), (350, 348), (448, 366), (592, 396), (682, 414), (762, 430)]:
        rect(x, y, x + 18, y + 42, (255, 196, 40))
        rect(x, y, x + 18, y + 10, INK)


def owner_and_puddle():
    ellipse(560, 940, 330, 58, (120, 200, 245))
    ellipse(560, 940, 262, 40, (84, 168, 228))
    for x in (330, 470, 610, 720):
        line(x, 905, x - 16, 862, 8, (176, 224, 255))
        line(x + 24, 905, x + 42, 866, 8, (176, 224, 255))
    poly([(688, H), (706, 824), (896, 824), (940, H)], (0, 150, 150))
    outline([(688, H), (706, 824), (896, 824), (940, H)], 10, INK)
    line(724, 862, 612, 972, 44, (255, 205, 160))
    disc(604, 978, 30, (255, 205, 160))
    line(884, 858, 958, 646, 44, (255, 205, 160))
    poly([(904, 528), (978, 528), (978, 606), (1018, 646), (1006, 700),
          (934, 700), (904, 646)], (250, 250, 246))
    outline([(904, 528), (978, 528), (978, 606), (1018, 646), (1006, 700),
             (934, 700), (904, 646)], 8, INK)
    rect(904, 552, 978, 574, (255, 92, 72))
    disc(972, 672, 24, (148, 172, 198))
    rect(938, 512, 960, 562, (255, 196, 40))
    disc(962, 640, 31, (255, 205, 160))
    disc(800, 648, 102, (84, 52, 32))
    disc(800, 706, 92, (255, 205, 160))
    ellipse(800, 640, 96, 52, (84, 52, 32))
    disc(764, 700, 21, (255, 255, 255))
    disc(838, 700, 21, (255, 255, 255))
    disc(764, 688, 10, INK)
    disc(838, 688, 10, INK)
    line(738, 664, 788, 652, 10, INK)
    line(864, 664, 814, 652, 10, INK)
    disc(801, 764, 25, (120, 36, 36))
    disc(801, 770, 15, (70, 20, 24))
    disc(724, 742, 17, (255, 160, 140))
    disc(878, 742, 17, (255, 160, 140))


def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


def main():
    sky_and_storm()
    poles_and_line()
    clothes()
    owner_and_puddle()
    if os.path.isdir("/output"):
        save_png("/output/entry.png")
    else:
        os.makedirs("out", exist_ok=True)
        save_png(os.path.join("out", "entry.png"))


if __name__ == "__main__":
    main()
