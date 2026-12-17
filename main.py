#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

A one-frame visual gag drawn with the standard library only:
a big orange cat sits on a keyboard, caught mid-crime, one paw
still planted on a glowing key, the other raised in denial,
huge innocent eyes staring at the viewer while the monitor
behind it glows with the gibberish it just typed.
Rendered at 2x and downscaled for clean anti-aliased edges.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024
SS = 2
CW = W * SS
CH = H * SS

buf = bytearray(CW * CH * 3)


def put_span(y, x0, x1, rgb):
    if y < 0 or y >= CH:
        return
    if x0 < 0:
        x0 = 0
    if x1 >= CW:
        x1 = CW - 1
    if x1 < x0:
        return
    i = (y * CW + x0) * 3
    n = x1 - x0 + 1
    buf[i:i + n * 3] = bytes(rgb) * n


def blend_span(y, x0, x1, rgb, alpha):
    if y < 0 or y >= CH:
        return
    if x0 < 0:
        x0 = 0
    if x1 >= CW:
        x1 = CW - 1
    r, g, b = rgb
    ia = 1.0 - alpha
    base = y * CW * 3
    for x in range(x0, x1 + 1):
        i = base + x * 3
        buf[i] = int(buf[i] * ia + r * alpha)
        buf[i + 1] = int(buf[i + 1] * ia + g * alpha)
        buf[i + 2] = int(buf[i + 2] * ia + b * alpha)


def fill_rect(x0, y0, x1, y1, rgb):
    for y in range(int(y0 * SS), int(y1 * SS)):
        put_span(y, int(x0 * SS), int(x1 * SS) - 1, rgb)


def blend_rect(x0, y0, x1, y1, rgb, alpha):
    for y in range(int(y0 * SS), int(y1 * SS)):
        blend_span(y, int(x0 * SS), int(x1 * SS) - 1, rgb, alpha)


def ellipse(cx, cy, rx, ry, rgb, alpha=1.0):
    y0 = int((cy - ry) * SS)
    y1 = int((cy + ry) * SS)
    for y in range(y0, y1 + 1):
        t = ((y / SS) - cy) / ry
        if abs(t) > 1.0:
            continue
        dx = rx * math.sqrt(1.0 - t * t)
        if alpha >= 1.0:
            put_span(y, int((cx - dx) * SS), int((cx + dx) * SS), rgb)
        else:
            blend_span(y, int((cx - dx) * SS), int((cx + dx) * SS), rgb, alpha)


def circle(cx, cy, r, rgb, alpha=1.0):
    ellipse(cx, cy, r, r, rgb, alpha)


def polygon(points, rgb, alpha=1.0):
    ys = [p[1] for p in points]
    y0 = int(min(ys) * SS)
    y1 = int(max(ys) * SS)
    n = len(points)
    for y in range(y0, y1 + 1):
        fy = y / SS
        nodes = []
        for i in range(n):
            x_a, y_a = points[i]
            x_b, y_b = points[(i + 1) % n]
            if (y_a <= fy < y_b) or (y_b <= fy < y_a):
                nodes.append(x_a + (fy - y_a) * (x_b - x_a) / (y_b - y_a))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            if alpha >= 1.0:
                put_span(y, int(nodes[i] * SS), int(nodes[i + 1] * SS), rgb)
            else:
                blend_span(y, int(nodes[i] * SS), int(nodes[i + 1] * SS), rgb, alpha)


def capsule(x0, y0, x1, y1, width, rgb, alpha=1.0):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2.0, rgb, alpha)


def ring(cx, cy, rx, ry, width, rgb, tilt=0.0, a0=0.0, a1=360.0):
    steps = 220
    ct = math.cos(math.radians(tilt))
    st = math.sin(math.radians(tilt))
    for i in range(steps + 1):
        ang = math.radians(a0 + (a1 - a0) * i / steps)
        ex = rx * math.cos(ang)
        ey = ry * math.sin(ang)
        circle(cx + ex * ct - ey * st, cy + ex * st + ey * ct, width / 2.0, rgb)


def rrect(x0, y0, x1, y1, rad, rgb):
    fill_rect(x0 + rad, y0, x1 - rad, y1, rgb)
    fill_rect(x0, y0 + rad, x1, y1 - rad, rgb)
    circle(x0 + rad, y0 + rad, rad, rgb)
    circle(x1 - rad, y0 + rad, rad, rgb)
    circle(x0 + rad, y1 - rad, rad, rgb)
    circle(x1 - rad, y1 - rad, rad, rgb)


# A tiny 5x7 bitmap font, just the glyphs the screen needs.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    ";": [".....", "..#..", "..#..", ".....", "..#..", "..#..", ".#..."],
    ",": [".....", ".....", ".....", ".....", "..#..", "..#..", ".#..."],
    ".": [".....", ".....", ".....", ".....", ".....", "..#..", "..#.."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


def draw_text(text, x, y, scale, rgb):
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "#":
                    fill_rect(cx + col * scale, y + row * scale,
                              cx + (col + 1) * scale, y + (row + 1) * scale, rgb)
        cx += 6 * scale
    return cx


def text_width(text, scale):
    return len(text) * 6 * scale - scale


# Palette: a dark room lit by monitor glow, one very orange cat.
INK = (38, 26, 34)
ROOM_TOP = (18, 20, 44)
ROOM_BOT = (43, 36, 74)
BEZEL = (16, 17, 30)
SCREEN_TOP = (10, 46, 54)
SCREEN_BOT = (16, 78, 72)
GIB = (140, 245, 205)
GIB_DIM = (84, 190, 160)
AMBER = (255, 196, 64)
DESK = (74, 48, 58)
DESK_EDGE = (96, 62, 72)
KB_BODY = (44, 46, 74)
KB_KEY = (86, 92, 140)
KB_KEY_TOP = (112, 118, 168)
FUR = (245, 150, 52)
FUR_DARK = (214, 110, 30)
FUR_DEEP = (188, 88, 22)
CREAM = (255, 236, 205)
PINK = (244, 130, 150)
PINK_SOFT = (252, 178, 178)
WHITE = (255, 255, 255)
EYE_GREEN = (64, 170, 96)
HALO = (255, 214, 84)
SWEAT = (120, 200, 255)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw_room():
    for y in range(H):
        t = y / H
        fill_rect(0, y, W, y + 1, lerp(ROOM_TOP, ROOM_BOT, t))
    # soft pool of screen light on the wall
    ellipse(512, 300, 520, 330, (70, 120, 140), alpha=0.20)
    ellipse(512, 300, 400, 250, (90, 150, 160), alpha=0.16)


def draw_monitor():
    # stand
    polygon([(472, 470), (552, 470), (576, 560), (448, 560)], BEZEL)
    ellipse(512, 566, 120, 16, BEZEL)
    # bezel and glowing screen
    rrect(84, 52, 940, 478, 26, BEZEL)
    for y in range(82, 448):
        t = (y - 82) / 366.0
        fill_rect(114, y, 910, y + 1, lerp(SCREEN_TOP, SCREEN_BOT, t))
    # window dots
    circle(146, 108, 9, (255, 105, 97))
    circle(178, 108, 9, (255, 196, 64))
    circle(210, 108, 9, (80, 220, 140))
    fill_rect(114, 128, 910, 132, (24, 96, 96))
    # first, suspiciously clearly, the cat's whole defence:
    msg = "IT WAS THE DOG"
    scale = 6
    x = 512 - text_width(msg, scale) // 2
    draw_text(msg, x + 3, 145, scale, (120, 70, 10))
    draw_text(msg, x, 142, scale, AMBER)
    draw_text("!", x + text_width(msg, scale) + 10, 142, scale, AMBER)
    # then the gibberish it typed, row after row
    lines = [
        ("ASDFGHJKL;ASDFGHJKL;ASDF", GIB),
        ("QWERTYUIOPQWERTYUIOPQWER", GIB_DIM),
        ("ZXCVBNM,./ZXCVBNM,./ZXCV", GIB),
    ]
    y = 200
    for text, rgb in lines:
        draw_text(text, 140, y, 4, rgb)
        y += 40
    more = [
        ("LKJHGFD;LKJHGFD;LKJHGFD;", GIB_DIM),
        ("POIUYTREWQPOIUYTREWQPOIU", GIB),
        (";;;;;;;;;;AAAAAAAAAAAAAA", GIB_DIM),
    ]
    y = 330
    for text, rgb in more:
        draw_text(text, 140, y, 4, rgb)
        y += 40
    # blinking cursor block after the last row
    fill_rect(140 + text_width(more[-1][0], 4) + 12, 404, 140 + text_width(more[-1][0], 4) + 36, 432, GIB)
    # glass sheen
    polygon([(150, 448), (430, 82), (560, 82), (280, 448)], WHITE, alpha=0.05)


def draw_desk_and_keyboard():
    fill_rect(0, 812, W, H, DESK)
    fill_rect(0, 812, W, 826, DESK_EDGE)
    # keyboard body, seen from slightly above
    polygon([(118, 782), (906, 782), (1006, 1024), (18, 1024)], KB_BODY)
    polygon([(118, 782), (906, 782), (924, 820), (100, 820)], (58, 60, 96))
    # key rows in perspective: rows get wider and taller toward us
    rows = [
        (796, 832, 14, 140, 884),
        (840, 884, 14, 124, 900),
        (892, 944, 13, 108, 916),
    ]
    for (y0, y1, count, x_start, x_end) in rows:
        gap = 7
        kw = (x_end - x_start - gap * (count - 1)) / count
        for i in range(count):
            kx = x_start + i * (kw + gap)
            rrect(kx, y0, kx + kw, y1, 6, KB_KEY)
            rrect(kx + 3, y0 + 3, kx + kw - 3, y0 + 12, 4, KB_KEY_TOP)
            # a hint of a letter on each cap
            fill_rect(kx + kw / 2 - 4, (y0 + y1) / 2 - 2, kx + kw / 2 + 4,
                      (y0 + y1) / 2 + 2, (200, 206, 235))
    # bottom row: a few wide keys and the spacebar
    rrect(120, 954, 210, 1006, 8, KB_KEY)
    rrect(222, 954, 300, 1006, 8, KB_KEY)
    rrect(312, 954, 712, 1006, 8, KB_KEY)
    rrect(724, 954, 802, 1006, 8, KB_KEY)
    rrect(814, 954, 904, 1006, 8, KB_KEY)
    for (x0, x1) in [(120, 210), (222, 300), (312, 712), (724, 802), (814, 904)]:
        rrect(x0 + 4, 958, x1 - 4, 970, 5, KB_KEY_TOP)



def draw_tail():
    # tail curls out to the right, tip flicking up in alarm
    path = [(700, 850), (800, 845), (872, 790), (898, 700), (892, 612)]
    for i in range(len(path) - 1):
        capsule(path[i][0], path[i][1], path[i + 1][0], path[i + 1][1], 66, FUR)
    circle(892, 600, 36, FUR)
    # tabby bands and a cream tip
    capsule(838, 822, 862, 768, 20, FUR_DARK)
    capsule(884, 736, 896, 684, 20, FUR_DARK)
    circle(892, 592, 30, CREAM)


def draw_paw_pads(cx, cy, scale):
    ellipse(cx, cy + 16 * scale, 27 * scale, 21 * scale, PINK)
    for dx, dy in [(-38, -14), (-14, -26), (12, -26), (36, -14)]:
        ellipse(cx + dx * scale, cy + dy * scale, 11 * scale, 14 * scale, PINK)


def draw_cat():
    # contact shadow where the cat sits on the keys
    ellipse(512, 918, 300, 62, (20, 16, 30), alpha=0.45)
    draw_tail()
    # body and cream belly
    ellipse(512, 725, 238, 222, FUR)
    ellipse(512, 782, 142, 152, CREAM)
    # hind feet splayed on the keyboard
    for fx in (306, 646):
        ellipse(fx, 940, 98, 50, FUR)
        for dx in (-46, 0, 46):
            ellipse(fx + dx, 960, 24, 17, CREAM)
    # the key under the planted paw glows, pressed right down
    ellipse(812, 900, 104, 52, AMBER, alpha=0.35)
    rrect(754, 880, 872, 934, 8, AMBER)
    rrect(760, 885, 866, 898, 5, (255, 224, 130))
    # right foreleg: paw still planted on the keys, caught red-pawed
    capsule(672, 672, 796, 838, 98, FUR)
    capsule(716, 738, 752, 796, 22, FUR_DARK)
    ellipse(812, 876, 82, 54, FUR)
    for dx in (-48, 0, 48):
        ellipse(812 + dx, 904, 25, 18, CREAM)
    # little shock sparks around the pressed key
    for (x0, y0, x1, y1) in [(700, 852, 672, 824), (918, 848, 946, 820),
                             (812, 802, 812, 768)]:
        capsule(x0, y0, x1, y1, 9, AMBER)
    # left foreleg raised, palm out: "stop, not me"
    capsule(344, 668, 252, 552, 94, FUR)
    capsule(306, 622, 282, 580, 20, FUR_DARK)
    circle(234, 516, 64, FUR)
    draw_paw_pads(234, 516, 1.0)
    # denial wave arcs beside the raised paw
    ring(234, 516, 92, 92, 8, WHITE, a0=150, a1=215)
    ring(234, 516, 116, 116, 8, WHITE, a0=155, a1=210)
    # ears, slightly flattened back
    polygon([(348, 356), (362, 168), (492, 282)], FUR)
    polygon([(676, 356), (662, 168), (532, 282)], FUR)
    polygon([(376, 326), (388, 216), (458, 282)], PINK_SOFT)
    polygon([(648, 326), (636, 216), (566, 282)], PINK_SOFT)
    # screen-glow halo of light behind the head, then the head itself
    ellipse(512, 420, 248, 240, (150, 240, 210), alpha=0.18)
    circle(512, 442, 212, FUR)
    # forehead tabby stripes
    for dx, tilt in [(-64, -14), (0, 0), (64, 14)]:
        capsule(512 + dx, 252, 512 + dx + tilt, 322, 20, FUR_DARK)
    # cheek stripes
    capsule(322, 470, 386, 486, 16, FUR_DARK)
    capsule(330, 522, 390, 528, 16, FUR_DARK)
    capsule(702, 470, 638, 486, 16, FUR_DARK)
    capsule(694, 522, 634, 528, 16, FUR_DARK)
    # blush of the falsely accused
    ellipse(368, 548, 44, 26, PINK, alpha=0.45)
    ellipse(656, 548, 44, 26, PINK, alpha=0.45)
    # huge innocent eyes, staring straight at the viewer
    for ex in (426, 598):
        ellipse(ex, 448, 58, 72, WHITE)
        circle(ex, 456, 36, EYE_GREEN)
        circle(ex, 458, 21, INK)
        circle(ex - 13, 438, 11, WHITE)
        circle(ex + 14, 472, 6, WHITE)
    # brows raised as high as they go
    ring(426, 392, 52, 30, 11, FUR_DEEP, a0=195, a1=345)
    ring(598, 392, 52, 30, 11, FUR_DEEP, a0=195, a1=345)
    # cream muzzle, pink nose, flat denying mouth
    ellipse(512, 556, 108, 74, CREAM)
    polygon([(488, 528), (536, 528), (512, 556)], PINK)
    capsule(512, 556, 512, 574, 7, INK)
    capsule(474, 592, 550, 592, 8, INK)
    capsule(474, 592, 466, 582, 8, INK)
    capsule(550, 592, 558, 582, 8, INK)
    # whiskers
    for (x0, y0, x1, y1) in [(420, 548, 306, 528), (420, 572, 312, 580),
                             (604, 548, 718, 528), (604, 572, 712, 580)]:
        capsule(x0, y0, x1, y1, 6, (255, 250, 240))
    # a tilted halo: innocence, slightly crooked
    ring(512, 212, 104, 27, 22, (196, 148, 40), tilt=-9)
    ring(512, 212, 104, 27, 13, HALO, tilt=-9)
    # one guilty sweat drop
    polygon([(762, 286), (736, 344), (788, 344)], SWEAT)
    circle(762, 344, 27, SWEAT)
    circle(752, 336, 8, WHITE)
    # speech bubble: the whole defence
    polygon([(252, 356), (330, 396), (238, 404)], WHITE)
    rrect(84, 292, 272, 392, 30, WHITE)
    msg = "ME?!"
    draw_text(msg, 178 - text_width(msg, 7) // 2, 316, 7, INK)



def downscale():
    out = bytearray(W * H * 3)
    row = CW * 3
    for y in range(H):
        top = (2 * y) * row
        bot = top + row
        dst = y * W * 3
        for x in range(W):
            i = top + x * 6
            j = bot + x * 6
            o = dst + x * 3
            out[o] = (buf[i] + buf[i + 3] + buf[j] + buf[j + 3]) >> 2
            out[o + 1] = (buf[i + 1] + buf[i + 4] + buf[j + 1] + buf[j + 4]) >> 2
            out[o + 2] = (buf[i + 2] + buf[i + 5] + buf[j + 2] + buf[j + 5]) >> 2
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    draw_room()
    draw_monitor()
    draw_desk_and_keyboard()
    draw_cat()
    pixels = downscale()
    out_dir = "/output"
    if not os.path.isdir(out_dir):
        out_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, pixels)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
