"""Dog Pretending It Never Touched the Sofa Cushion.

Wordless picture: a golden retriever sits proudly in a snowdrift of
exploded cushion fluff, one white feather stuck on its nose, the
gutted sofa behind it. Pure-Python rasterizer, standard library
only, entry.png 1024x1024.
"""
import os, struct, zlib, math, random

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            put(x, y, c)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(int(cy - ry), int(cy + ry + 1)):
        for x in range(int(cx - rx), int(cx + rx + 1)):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                if a >= 1:
                    put(x, y, c)
                else:
                    blend(x, y, c, a)


def tri(p1, p2, p3, c):
    minx = int(min(p1[0], p2[0], p3[0])); maxx = int(max(p1[0], p2[0], p3[0]))
    miny = int(min(p1[1], p2[1], p3[1])); maxy = int(max(p1[1], p2[1], p3[1]))

    def sign(a, b, p):
        return (p[0] - b[0]) * (a[1] - b[1]) - (a[0] - b[0]) * (p[1] - b[1])

    for y in range(miny, maxy + 1):
        for x in range(minx, maxx + 1):
            d1 = sign(p1, p2, (x, y)); d2 = sign(p2, p3, (x, y)); d3 = sign(p3, p1, (x, y))
            if not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0)):
                put(x, y, c)


def line(x0, y0, x1, y1, thick, c):
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for s in range(steps + 1):
        t = s / steps
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick, thick, c)


def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(
            ">I", zlib.crc32(body) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


GOLD = (232, 178, 96); GOLD_D = (202, 142, 66); CREAM = (252, 240, 216)
SOFA = (96, 138, 168); SOFA_D = (72, 110, 138); FLUFF = (250, 248, 242)


def puff(cx, cy, r, c=FLUFF):
    ellipse(cx, cy, r, r * 0.72, c)
    ellipse(cx - r * 0.55, cy + r * 0.18, r * 0.62, r * 0.45, c)
    ellipse(cx + r * 0.55, cy + r * 0.18, r * 0.62, r * 0.45, c)
    ellipse(cx, cy - r * 0.34, r * 0.58, r * 0.44, c)


def feather(cx, cy, ang, size):
    for i in range(16):
        t = i / 15
        x = cx + math.cos(ang) * size * t
        y = cy + math.sin(ang) * size * t
        ellipse(x, y, size * 0.20 * math.sin(math.pi * (0.15 + 0.8 * t)),
                size * 0.13 * math.sin(math.pi * (0.15 + 0.8 * t)), FLUFF)
    line(cx, cy, cx + math.cos(ang) * size, cy + math.sin(ang) * size,
         3, (214, 208, 196))


def draw():
    rng = random.Random(25)
    # pale blue-grey wall, floor
    for y in range(H):
        t = y / H
        rect(0, y, W, y + 1, (int(226 - 16 * t), int(236 - 18 * t), int(242 - 18 * t)))
    rect(0, 760, W, H, (188, 152, 116))
    for x in range(0, W, 256):
        rect(x, 760, x + 5, H, (166, 130, 96))
    # the gutted sofa across the back
    rect(110, 330, 914, 700, SOFA)
    rect(110, 330, 914, 392, SOFA_D)
    rect(70, 470, 196, 740, SOFA_D)     # arms
    rect(828, 470, 954, 740, SOFA_D)
    ellipse(133, 470, 63, 34, SOFA)
    ellipse(891, 470, 63, 34, SOFA)
    rect(196, 560, 828, 700, SOFA_D)    # seat base
    # one surviving cushion, left; right cushion is a torn empty shell
    rect(216, 430, 496, 580, (116, 158, 186))
    rect(216, 430, 496, 458, (134, 174, 200))
    rect(528, 430, 808, 580, (116, 158, 186))
    tri((600, 470), (740, 470), (668, 566), (60, 84, 104))  # the rip
    tri((628, 486), (712, 486), (668, 548), (44, 64, 82))
    for i in range(9):  # fluff bursting from the rip
        puff(668 + rng.randint(-70, 70), 500 + rng.randint(-36, 40), rng.randint(22, 40))
    # picture frame, knocked crooked
    tri((700, 120), (900, 160), (884, 300), (150, 112, 72))
    tri((700, 120), (716, 262), (884, 300), (150, 112, 72))
    tri((724, 146), (876, 178), (864, 276), (248, 238, 214))
    tri((724, 146), (738, 240), (864, 276), (248, 238, 214))
    ellipse(800, 200, 30, 30, (244, 196, 96))
    # fluff snowdrift across the floor
    for i in range(46):
        x = rng.randint(40, 984)
        y = rng.randint(800, 990)
        puff(x, y, rng.randint(34, 78))
    for i in range(26):  # airborne feathers
        feather(rng.randint(90, 940), rng.randint(180, 720),
                rng.uniform(0, 6.28), rng.randint(38, 72))
    # golden retriever, sitting tall and proud in the middle of it
    ellipse(512, 928, 220, 44, (150, 116, 84), 0.5)
    for i in range(24):  # tail sweeping the fluff
        ang = math.radians(190 - i * 4.6)
        ellipse(512 + 238 * math.cos(ang), 900 + 58 * math.sin(ang), 34, 25, GOLD)
    ellipse(512, 730, 186, 208, GOLD)
    ellipse(512, 792, 122, 148, CREAM)
    rect(438, 776, 492, 916, GOLD)
    rect(532, 776, 586, 916, GOLD)
    ellipse(465, 924, 48, 25, CREAM)
    ellipse(559, 924, 48, 25, CREAM)
    # floppy ears
    ellipse(356, 520, 62, 138, GOLD_D)
    ellipse(668, 520, 62, 138, GOLD_D)
    ellipse(362, 548, 40, 104, (184, 124, 54))
    ellipse(662, 548, 40, 104, (184, 124, 54))
    ellipse(512, 496, 172, 150, GOLD)
    ellipse(512, 580, 104, 76, CREAM)   # muzzle
    # eyes looking innocently up and to the side
    for cx in (440, 584):
        ellipse(cx, 478, 34, 38, (255, 255, 255))
        ellipse(cx + 12, 464, 19, 23, (74, 48, 30))
        ellipse(cx + 18, 456, 7, 9, (255, 255, 255))
    line(398, 420, 474, 406, 10, GOLD_D)
    line(626, 420, 550, 406, 10, GOLD_D)
    ellipse(512, 552, 40, 30, (52, 40, 36))   # nose
    ellipse(498, 542, 13, 9, (140, 124, 116))
    line(512, 582, 512, 606, 6, (150, 110, 80))
    for i in range(21):  # small pleased smile
        t = i / 20
        ellipse(512 - 44 + 88 * t, 606 + 20 * math.sin(math.pi * t), 7, 7, (150, 110, 80))
    ellipse(392, 566, 36, 20, (248, 190, 170), 0.7)
    ellipse(632, 566, 36, 20, (248, 190, 170), 0.7)
    # the giveaway: one white feather stuck on the nose,
    # and a little fluff hat it has not noticed
    # (revised after viewing the render: feather lowered onto the
    # nose itself so it does not read as a stick across the eye)
    feather(530, 548, -0.45, 84)
    puff(512, 352, 56)
    puff(452, 372, 38)
    puff(574, 370, 40)
    # front paws resting on two neat fluff piles, like trophies
    puff(420, 946, 62)
    puff(604, 946, 62)


def main():
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    save_png(os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
