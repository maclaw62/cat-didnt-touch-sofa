#!/usr/bin/env python3
"""The Cat Who Definitely Didn't Touch the Sofa.

A single still image drawn entirely with the Python standard library:
a small supersampling rasterizer (rects, ellipses, polygons, capsules)
plus a hand-rolled PNG encoder built on zlib and struct.
Run:  python3 main.py   ->  writes entry.png next to this file.
"""

# innocence is a posture, not an alibi: prim spine, raised paw, cotton on whisker
import binascii
import math
import os
import random
import struct
import zlib

# ---------------------------------------------------------------- canvas

SS = 2                      # supersampling factor for soft edges
W, H = 1024, 768            # final image size


class Canvas:
    """An RGB pixel buffer with a handful of filled-shape primitives."""

    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.buf = bytearray(width * height * 3)

    def _blend(self, x, y, color, alpha):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if alpha >= 255:
                self.buf[i] = color[0]
                self.buf[i + 1] = color[1]
                self.buf[i + 2] = color[2]
            elif alpha > 0:
                inv = 255 - alpha
                self.buf[i] = (color[0] * alpha + self.buf[i] * inv) // 255
                self.buf[i + 1] = (color[1] * alpha + self.buf[i + 1] * inv) // 255
                self.buf[i + 2] = (color[2] * alpha + self.buf[i + 2] * inv) // 255

    def fill(self, color):
        self.buf[:] = bytes(color) * (self.w * self.h)

    def rect(self, x0, y0, x1, y1, color, alpha=255):
        xa, xb = max(0, int(x0)), min(self.w, int(x1))
        ya, yb = max(0, int(y0)), min(self.h, int(y1))
        if alpha >= 255:
            row = bytes(color) * max(0, xb - xa)
            for y in range(ya, yb):
                i = (y * self.w + xa) * 3
                self.buf[i:i + len(row)] = row
        else:
            for y in range(ya, yb):
                for x in range(xa, xb):
                    self._blend(x, y, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=255):
        if rx <= 0 or ry <= 0:
            return
        xa, xb = max(0, int(cx - rx)), min(self.w, int(cx + rx) + 1)
        ya, yb = max(0, int(cy - ry)), min(self.h, int(cy + ry) + 1)
        inv_rx2 = 1.0 / (rx * rx)
        inv_ry2 = 1.0 / (ry * ry)
        for y in range(ya, yb):
            dy = (y + 0.5 - cy)
            rem = 1.0 - dy * dy * inv_ry2
            if rem < 0:
                continue
            half = rx * math.sqrt(rem)
            sx = max(xa, int(cx - half))
            ex = min(xb, int(cx + half) + 1)
            if alpha >= 255:
                row = bytes(color) * max(0, ex - sx)
                i = (y * self.w + sx) * 3
                self.buf[i:i + len(row)] = row
            else:
                for x in range(sx, ex):
                    self._blend(x, y, color, alpha)

    def circle(self, cx, cy, r, color, alpha=255):
        self.ellipse(cx, cy, r, r, color, alpha)

    def polygon(self, points, color, alpha=255):
        """Scanline fill of a simple polygon given as [(x, y), ...]."""
        ys = [p[1] for p in points]
        ya, yb = max(0, int(min(ys))), min(self.h, int(max(ys)) + 1)
        n = len(points)
        for y in range(ya, yb):
            yc = y + 0.5
            nodes = []
            for i in range(n):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    nodes.append(x1 + (yc - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for k in range(0, len(nodes) - 1, 2):
                sx = max(0, int(nodes[k]))
                ex = min(self.w, int(nodes[k + 1]) + 1)
                if alpha >= 255:
                    row = bytes(color) * max(0, ex - sx)
                    i = (y * self.w + sx) * 3
                    self.buf[i:i + len(row)] = row
                else:
                    for x in range(sx, ex):
                        self._blend(x, y, color, alpha)

    def capsule(self, x1, y1, x2, y2, radius, color, alpha=255):
        """A thick line segment with round caps."""
        xa = max(0, int(min(x1, x2) - radius - 1))
        xb = min(self.w, int(max(x1, x2) + radius + 2))
        ya = max(0, int(min(y1, y2) - radius - 1))
        yb = min(self.h, int(max(y1, y2) + radius + 2))
        dx, dy = x2 - x1, y2 - y1
        length2 = dx * dx + dy * dy or 1.0
        r2 = radius * radius
        for y in range(ya, yb):
            for x in range(xa, xb):
                px, py = x + 0.5, y + 0.5
                t = ((px - x1) * dx + (py - y1) * dy) / length2
                t = 0.0 if t < 0 else (1.0 if t > 1 else t)
                qx, qy = x1 + t * dx - px, y1 + t * dy - py
                if qx * qx + qy * qy <= r2:
                    self._blend(x, y, color, alpha)

    def polyline(self, points, radius, color, alpha=255):
        for i in range(len(points) - 1):
            self.capsule(points[i][0], points[i][1],
                         points[i + 1][0], points[i + 1][1],
                         radius, color, alpha)

    def arc(self, cx, cy, rx, ry, start_deg, end_deg, radius, color, alpha=255):
        steps = max(8, int(abs(end_deg - start_deg) / 4))
        pts = []
        for i in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
        self.polyline(pts, radius, color, alpha)

    def downsample(self, factor):
        """Box-average downsample; returns (width, height, rgb_bytes)."""
        ow, oh = self.w // factor, self.h // factor
        out = bytearray(ow * oh * 3)
        area = factor * factor
        src, sw = self.buf, self.w
        for oy in range(oh):
            for ox in range(ow):
                r = g = b = 0
                base_y = oy * factor
                base_x = ox * factor
                for dy in range(factor):
                    i = ((base_y + dy) * sw + base_x) * 3
                    for _ in range(factor):
                        r += src[i]
                        g += src[i + 1]
                        b += src[i + 2]
                        i += 3
                j = (oy * ow + ox) * 3
                out[j] = r // area
                out[j + 1] = g // area
                out[j + 2] = b // area
        return ow, oh, bytes(out)


# ------------------------------------------------------------------- PNG

def _chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF))


def write_png(path, width, height, rgb):
    """Encode raw RGB bytes as a PNG using only zlib/struct/binascii."""
    stride = width * 3
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # filter type: none
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n"
           + _chunk(b"IHDR", ihdr)
           + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + _chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


# ---------------------------------------------------------------- palette

WALL = (246, 233, 211)
WALL_SHADE = (238, 220, 192)
FLOOR = (176, 126, 84)
FLOOR_DARK = (150, 104, 66)
RUG = (154, 74, 74)
RUG_RING = (214, 172, 120)
SOFA = (74, 128, 140)
SOFA_DARK = (56, 102, 114)
SOFA_LIGHT = (98, 152, 162)
CUSHION = (238, 178, 84)
STUFFING = (252, 248, 238)
STUFFING_SHADE = (232, 222, 200)
CAT = (240, 150, 62)
CAT_DARK = (205, 112, 40)
CAT_CREAM = (255, 240, 218)
PINK = (244, 164, 172)
INK = (52, 42, 38)
WHITE = (255, 255, 255)


def s(v):
    """Scale a design coordinate into supersampled space."""
    return v * SS


def puff(cv, cx, cy, r, rng, shade=True):
    """One cloud-like blob of sofa stuffing."""
    if shade:
        cv.circle(s(cx), s(cy + r * 0.18), s(r * 0.92), STUFFING_SHADE)
    for _ in range(5):
        ang = rng.uniform(0, math.tau)
        dist = rng.uniform(0, r * 0.45)
        cv.circle(s(cx + math.cos(ang) * dist),
                  s(cy + math.sin(ang) * dist * 0.8),
                  s(r * rng.uniform(0.5, 0.75)), STUFFING)
    cv.circle(s(cx), s(cy), s(r * 0.62), STUFFING)


def paw_print(cv, cx, cy, size, angle_deg, color, alpha=255):
    """A pad plus four toes, rotated by angle_deg."""
    a = math.radians(angle_deg)
    ca, sa = math.cos(a), math.sin(a)

    def place(dx, dy, rx, ry):
        x = cx + dx * ca - dy * sa
        y = cy + dx * sa + dy * ca
        cv.ellipse(s(x), s(y), s(rx), s(ry), color, alpha)

    place(0, size * 0.25, size * 0.52, size * 0.42)
    for dx, dy in ((-0.62, -0.28), (-0.22, -0.52), (0.22, -0.52), (0.62, -0.28)):
        place(dx * size, dy * size, size * 0.2, size * 0.27)


# ------------------------------------------------------------------ scene

def draw_scene(cv):
    rng = random.Random(20261228)

    # Room: wall, skirting, plank floor.
    cv.fill(WALL)
    cv.rect(0, 0, s(W), s(560), WALL)
    cv.rect(0, s(540), s(W), s(560), WALL_SHADE)
    cv.rect(0, s(560), s(W), s(H), FLOOR)
    for i, y in enumerate(range(592, H, 42)):
        cv.rect(0, s(y), s(W), s(y + 3), FLOOR_DARK)
        for x in range((i * 173) % 300, W, 300):
            cv.rect(s(x), s(y - 40), s(x + 3), s(y), FLOOR_DARK)

    # A picture frame knocked crooked by the blast.
    cx, cy = 300, 150
    tilt = math.radians(-7)
    corners = []
    for dx, dy in ((-120, -82), (120, -82), (120, 82), (-120, 82)):
        corners.append((s(cx + dx * math.cos(tilt) - dy * math.sin(tilt)),
                        s(cy + dx * math.sin(tilt) + dy * math.cos(tilt))))
    cv.polygon(corners, (122, 84, 52))
    inner = []
    for dx, dy in ((-102, -64), (102, -64), (102, 64), (-102, 64)):
        inner.append((s(cx + dx * math.cos(tilt) - dy * math.sin(tilt)),
                      s(cy + dx * math.sin(tilt) + dy * math.cos(tilt))))
    cv.polygon(inner, (196, 222, 230))
    cv.circle(s(cx - 52), s(cy - 28), s(24), (250, 205, 92))
    hill = [(s(cx - 100), s(cy + 62)), (s(cx - 30), s(cy - 6)),
            (s(cx + 26), s(cy + 34)), (s(cx + 70), s(cy - 18)),
            (s(cx + 100), s(cy + 62))]
    cv.polygon(hill, (128, 172, 116))

    # Rug under everything.
    cv.ellipse(s(512), s(672), s(470), s(84), RUG)
    cv.ellipse(s(512), s(672), s(430), s(70), RUG_RING)
    cv.ellipse(s(512), s(672), s(398), s(60), RUG)

    # Sofa shadow.
    cv.ellipse(s(350), s(648), s(310), s(38), (0, 0, 0), alpha=42)

    # Sofa body: back, seat cushions, legs, intact left armrest.
    cv.ellipse(s(330), s(330), s(268), s(128), SOFA_DARK)          # back top
    cv.rect(s(78), s(320), s(582), s(560), SOFA)
    cv.ellipse(s(330), s(322), s(252), s(112), SOFA)
    for x in (196, 330, 464):                                       # back seams
        cv.capsule(s(x), s(258), s(x), s(452), s(4), SOFA_DARK)
    cv.rect(s(120), s(452), s(540), s(548), SOFA_DARK)              # seat base
    for x0 in (128, 262, 396):                                      # seat cushions
        cv.ellipse(s(x0 + 62), s(486), s(66), s(40), SOFA_LIGHT)
        cv.ellipse(s(x0 + 62), s(478), s(60), s(34), SOFA)
    cv.ellipse(s(238), s(392), s(56), s(66), CUSHION)               # throw pillow
    cv.ellipse(s(238), s(392), s(42), s(52), (246, 196, 110))
    for x in (128, 512):                                            # legs
        cv.polygon([(s(x), s(548)), (s(x + 26), s(548)),
                    (s(x + 20), s(618)), (s(x + 6), s(618))], (96, 64, 40))
    cv.ellipse(s(112), s(452), s(58), s(118), SOFA_DARK)           # left armrest
    cv.ellipse(s(112), s(442), s(50), s(108), SOFA)
    cv.ellipse(s(112), s(360), s(52), s(34), SOFA_LIGHT)

    # The right armrest: torn open, jagged fabric flaps around a crater.
    crater = [(520, 356), (566, 330), (606, 352), (628, 398), (612, 452),
              (634, 500), (596, 548), (548, 560), (522, 512), (540, 462),
              (516, 414)]
    cv.polygon([(s(x), s(y)) for x, y in crater], SOFA_DARK)
    inner_crater = [(538, 380), (574, 360), (600, 386), (606, 430),
                    (592, 478), (606, 516), (570, 538), (544, 500),
                    (556, 452), (536, 420)]
    cv.polygon([(s(x), s(y)) for x, y in inner_crater], (66, 52, 44))
    for x1, y1, x2, y2 in ((540, 372, 512, 330), (604, 372, 640, 336),
                           (612, 452, 656, 452), (596, 532, 630, 566),
                           (532, 512, 500, 540)):
        cv.polygon([(s(x1), s(y1)), (s(x2), s(y2)),
                    (s((x1 + x2) / 2 + 14), s((y1 + y2) / 2 + 20))], SOFA)

    # Burst lines radiating from the crater.
    for ang in (-70, -45, -20, 5, 30, 55):
        a = math.radians(ang)
        x1, y1 = 578 + 96 * math.cos(a), 448 + 96 * math.sin(a)
        x2, y2 = 578 + 140 * math.cos(a), 448 + 140 * math.sin(a)
        cv.capsule(s(x1), s(y1), s(x2), s(y2), s(5), (214, 140, 70))

    # Springs escaping the wreckage.
    for ox, oy, phase in ((560, 400, 0.0), (596, 470, 1.6)):
        pts = []
        for i in range(41):
            t = i / 40.0
            pts.append((s(ox + 74 * t + 10 * math.sin(phase + t * 22)),
                        s(oy - 58 * t + 10 * math.cos(phase + t * 22))))
        cv.polyline(pts, s(3.5), (120, 124, 132))

    # Stuffing eruption: big puffs in and around the crater, bits in the air.
    puff(cv, 578, 448, 66, rng)
    puff(cv, 540, 402, 42, rng)
    puff(cv, 616, 414, 46, rng)
    puff(cv, 596, 502, 44, rng)
    puff(cv, 552, 500, 36, rng)
    for cx2, cy2, r in ((668, 330, 30), (712, 404, 24), (676, 492, 28),
                        (636, 286, 20), (742, 318, 16), (700, 556, 26),
                        (486, 300, 18), (452, 356, 14)):
        puff(cv, cx2, cy2, r, rng)
    for _ in range(46):                                             # flying bits
        ang = rng.uniform(-1.5, 0.9)
        dist = rng.uniform(90, 300)
        x = 578 + dist * math.cos(ang)
        y = 448 + dist * math.sin(ang) * 0.72
        if 40 < x < 980 and 120 < y < 640:
            puff(cv, x, y, rng.uniform(5, 13), rng, shade=False)

    # Stuffing piles and drifts across the rug.
    for cx2, cy2, r in ((618, 616, 52), (540, 640, 40), (688, 640, 38),
                        (452, 622, 30), (760, 616, 30), (356, 646, 24),
                        (820, 652, 22)):
        puff(cv, cx2, cy2, r, rng)
    for _ in range(60):
        x = rng.uniform(180, 900)
        y = rng.uniform(596, 712)
        puff(cv, x, y, rng.uniform(6, 16), rng)

    # The evidence: a trail of paw prints in the stuffing, straight to the cat.
    trail = [(612, 600, 18), (656, 622, 22), (700, 600, 18), (742, 626, 22),
             (786, 604, 18), (826, 628, 20)]
    for x, y, ang in trail:
        paw_print(cv, x, y, 21, ang, (196, 168, 128))
        paw_print(cv, x, y - 2, 19, ang, (226, 204, 164))

    # ------------------------------------------------------------ the cat
    # Sitting primly at the end of the trail, utterly innocent.
    cv.ellipse(s(884), s(664), s(104), s(24), (0, 0, 0), alpha=42)  # shadow
    # Tail curled neatly around the front, tip striped.
    tail = []
    for i in range(31):
        t = i / 30.0
        ang = math.radians(150 - 210 * t)
        tail.append((s(884 + 108 * math.cos(ang)), s(618 + 52 * math.sin(ang))))
    cv.polyline(tail, s(17), CAT)
    cv.polyline(tail[-7:], s(17), CAT_DARK)
    # Haunches and upright body.
    cv.ellipse(s(820), s(596), s(48), s(62), CAT)
    cv.ellipse(s(948), s(596), s(48), s(62), CAT)
    cv.ellipse(s(884), s(512), s(84), s(122), CAT)
    cv.ellipse(s(884), s(540), s(52), s(92), CAT_CREAM)             # chest
    for y in (452, 486, 520):                                       # body stripes
        cv.arc(s(884), s(y), s(78), s(30), 18, 62, s(6), CAT_DARK)
        cv.arc(s(884), s(y), s(78), s(30), 118, 162, s(6), CAT_DARK)
    # Front legs: one planted, one raised in protest.
    cv.capsule(s(856), s(556), s(850), s(644), s(19), CAT)
    cv.ellipse(s(850), s(652), s(26), s(15), CAT_CREAM)
    for dx in (-12, 0, 12):
        cv.capsule(s(850 + dx), s(642), s(850 + dx), s(656), s(2.5), CAT_DARK)
    cv.capsule(s(920), s(520), s(962), s(448), s(19), CAT)         # raised leg
    cv.ellipse(s(968), s(432), s(27), s(31), CAT_CREAM)             # raised paw
    paw_print(cv, 968, 436, 17, 180, PINK)                          # paw pads
    # Ears.
    cv.polygon([(s(820), s(322)), (s(806), s(238)), (s(876), s(282))], CAT)
    cv.polygon([(s(948), s(322)), (s(962), s(238)), (s(892), s(282))], CAT)
    cv.polygon([(s(830), s(306)), (s(824), s(262)), (s(862), s(288))], PINK)
    cv.polygon([(s(938), s(306)), (s(944), s(262)), (s(906), s(288))], PINK)
    # Head, cheeks, muzzle.
    cv.ellipse(s(884), s(356), s(92), s(82), CAT)
    cv.ellipse(s(838), s(398), s(40), s(32), CAT)
    cv.ellipse(s(930), s(398), s(40), s(32), CAT)
    for dx in (-30, 0, 30):                                         # forehead stripes
        cv.capsule(s(884 + dx), s(286), s(884 + dx), s(312), s(5), CAT_DARK)
    cv.ellipse(s(884), s(404), s(44), s(32), CAT_CREAM)
    # Wide innocent eyes, glancing away from the sofa.
    for ex in (848, 920):
        cv.ellipse(s(ex), s(356), s(21), s(25), WHITE)
        cv.ellipse(s(ex + 7), s(350), s(11), s(16), (86, 140, 92))
        cv.ellipse(s(ex + 8), s(350), s(6), s(12), INK)
        cv.circle(s(ex + 11), s(342), s(4), WHITE)
        cv.arc(s(ex), s(352), s(22), s(26), 200, 340, s(3.5), INK)   # upper lid
    cv.arc(s(848), s(322), s(20), s(10), 205, 335, s(4), CAT_DARK)  # raised brows
    cv.arc(s(920), s(322), s(20), s(10), 205, 335, s(4), CAT_DARK)
    # Nose and a tiny "who, me?" mouth.
    cv.polygon([(s(874), s(392)), (s(894), s(392)), (s(884), s(404))], (226, 120, 132))
    cv.arc(s(873), s(404), s(11), s(9), 15, 165, s(3), INK)
    cv.arc(s(895), s(404), s(11), s(9), 15, 165, s(3), INK)
    cv.circle(s(884), s(424), s(7), (150, 84, 84))                  # small o
    # Whiskers.
    for dy, tilt in ((-8, -14), (2, 0), (12, 14)):
        cv.capsule(s(848), s(398 + dy), s(766), s(398 + dy + tilt), s(2.2), (120, 104, 92))
        cv.capsule(s(920), s(398 + dy), s(1002), s(398 + dy + tilt), s(2.2), (120, 104, 92))
    # The fatal clue: one strand of stuffing stuck to the left whisker.
    strand = [(s(806), s(390)), (s(792), s(404)), (s(800), s(420)),
              (s(786), s(432))]
    cv.polyline(strand, s(4), STUFFING)
    puff(cv, 788, 438, 13, rng)
    puff(cv, 812, 384, 9, rng, shade=False)
    # A dusting of stuffing on the cat's head, for good measure.
    puff(cv, 852, 282, 12, rng, shade=False)
    puff(cv, 928, 300, 9, rng, shade=False)


def main():
    cv = Canvas(W * SS, H * SS)
    draw_scene(cv)
    width, height, rgb = cv.downsample(SS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "entry.png")
    write_png(out, width, height, rgb)
    print("Wrote %s (%dx%d)" % (out, width, height))


if __name__ == "__main__":
    main()
