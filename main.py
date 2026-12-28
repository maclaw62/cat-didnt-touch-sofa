"""Draw one programmatic image of an innocent-looking cat beside a ruined sofa."""

import math
import os
import random

from PIL import Image, ImageDraw


W, H = 1200, 900


def dashed_line(draw, start, end, fill, width=3, dash=14, gap=10):
    x1, y1 = start
    x2, y2 = end
    length = math.hypot(x2 - x1, y2 - y1)
    if length == 0:
        return
    ux, uy = (x2 - x1) / length, (y2 - y1) / length
    pos = 0
    while pos < length:
        stop = min(pos + dash, length)
        draw.line(
            [(x1 + ux * pos, y1 + uy * pos), (x1 + ux * stop, y1 + uy * stop)],
            fill=fill,
            width=width,
        )
        pos += dash + gap


def puff(draw, cx, cy, radius, rng, outline=(205, 190, 165)):
    """Draw one fluffy clump made from overlapping soft circles."""
    for _ in range(9):
        angle = rng.uniform(0, math.tau)
        dist = rng.uniform(0, radius * 0.48)
        r = rng.uniform(radius * 0.42, radius * 0.72)
        x = cx + math.cos(angle) * dist
        y = cy + math.sin(angle) * dist * 0.72
        shade = rng.choice([(255, 252, 240), (250, 242, 222), (244, 231, 205)])
        draw.ellipse([x - r, y - r * 0.78, x + r, y + r * 0.78], fill=shade, outline=outline, width=2)
    draw.arc([cx - radius * 0.55, cy - radius * 0.35, cx + radius * 0.55, cy + radius * 0.45],
             start=15, end=165, fill=(220, 205, 180), width=3)


def draw_background(draw):
    # Warm wall, skirting board and wooden floor.
    draw.rectangle([0, 0, W, 610], fill=(246, 226, 190))
    draw.rectangle([0, 585, W, 625], fill=(255, 248, 231))
    draw.rectangle([0, 625, W, H], fill=(176, 116, 72))
    for y in range(650, H, 48):
        draw.line([(0, y), (W, y)], fill=(145, 88, 52), width=3)
    for x in range(-80, W, 190):
        draw.line([(x, 625), (x + 90, H)], fill=(154, 96, 58), width=2)

    # Window with blue sky, sun and curtains.
    draw.rounded_rectangle([62, 58, 330, 372], radius=18, fill=(112, 190, 224), outline=(255, 255, 255), width=14)
    draw.ellipse([238, 88, 306, 156], fill=(255, 214, 84))
    for cx, cy, r in [(120, 145, 34), (158, 132, 42), (198, 148, 32), (105, 285, 28), (145, 272, 36)]:
        draw.ellipse([cx - r, cy - r * 0.55, cx + r, cy + r * 0.55], fill=(240, 251, 255))
    draw.line([(196, 58), (196, 372)], fill=(255, 255, 255), width=10)
    draw.line([(62, 215), (330, 215)], fill=(255, 255, 255), width=10)
    draw.polygon([(48, 42), (112, 42), (88, 390), (42, 390)], fill=(205, 78, 86))
    draw.polygon([(282, 42), (346, 42), (354, 390), (306, 390)], fill=(205, 78, 86))
    for x in (66, 88, 310, 332):
        draw.line([(x, 55), (x - 8, 378)], fill=(164, 48, 62), width=4)
    draw.line([(35, 42), (360, 42)], fill=(112, 72, 48), width=9)

    # A simple framed picture and a wall lamp.
    draw.rounded_rectangle([455, 78, 690, 238], radius=8, fill=(255, 250, 235), outline=(112, 72, 48), width=10)
    draw.polygon([(480, 218), (555, 125), (615, 190), (650, 150), (675, 218)], fill=(105, 164, 112))
    draw.ellipse([492, 96, 535, 139], fill=(255, 196, 72))
    draw.line([(1040, 92), (1040, 190)], fill=(90, 70, 60), width=7)
    draw.polygon([(985, 190), (1095, 190), (1068, 118), (1012, 118)], fill=(255, 184, 82), outline=(190, 116, 48))
    draw.ellipse([1008, 182, 1072, 214], fill=(255, 226, 140))

    # Big patterned rug under the evidence.
    draw.ellipse([72, 650, 1135, 885], fill=(66, 128, 142), outline=(39, 91, 105), width=8)
    draw.ellipse([128, 678, 1079, 858], outline=(242, 205, 126), width=6)
    draw.ellipse([205, 706, 1002, 832], outline=(231, 126, 105), width=4)
    for x in range(190, 1040, 105):
        draw.polygon([(x, 752), (x + 24, 776), (x, 800), (x - 24, 776)], outline=(242, 205, 126), width=3)


def draw_sofa(draw, rng):
    # Floor shadow and wooden legs.
    draw.ellipse([105, 690, 850, 770], fill=(116, 72, 45))
    for x in (178, 742):
        draw.polygon([(x, 665), (x + 38, 665), (x + 28, 735), (x + 8, 735)], fill=(91, 55, 34))

    teal = (35, 139, 143)
    dark_teal = (22, 102, 112)
    light_teal = (72, 174, 174)

    # Main backrest, with three plump back cushions.
    draw.rounded_rectangle([150, 285, 820, 585], radius=58, fill=dark_teal, outline=(16, 76, 88), width=7)
    for i, x in enumerate((178, 385, 592)):
        draw.rounded_rectangle([x, 312, x + 190, 548], radius=42, fill=teal, outline=dark_teal, width=5)
        draw.rounded_rectangle([x + 18, 330, x + 172, 430], radius=34, fill=light_teal)
        for bx in (x + 55, x + 95, x + 135):
            for by in (385, 465):
                draw.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=(18, 82, 94), outline=(105, 199, 194), width=2)
        dashed_line(draw, (x + 24, 522), (x + 166, 522), fill=(145, 220, 211), width=3)

    # Seat base and two seat cushions.
    draw.rounded_rectangle([135, 520, 835, 700], radius=38, fill=dark_teal, outline=(16, 76, 88), width=7)
    for x in (205, 475):
        draw.rounded_rectangle([x, 518, x + 255, 642], radius=34, fill=(48, 158, 160), outline=dark_teal, width=5)
        dashed_line(draw, (x + 25, 612), (x + 230, 612), fill=(150, 225, 216), width=3)

    # A cat-shaped dent pressed into the right seat cushion.
    dent = (31, 119, 126)
    draw.ellipse([548, 548, 665, 620], fill=dent)
    draw.ellipse([622, 522, 700, 590], fill=dent)
    draw.polygon([(638, 535), (646, 500), (668, 528)], fill=dent)
    draw.polygon([(674, 530), (696, 502), (700, 540)], fill=dent)
    draw.arc([520, 560, 635, 642], start=300, end=95, fill=dent, width=17)

    # Intact left armrest.
    draw.rounded_rectangle([105, 405, 235, 690], radius=55, fill=teal, outline=dark_teal, width=7)
    draw.ellipse([118, 392, 228, 492], fill=light_teal, outline=dark_teal, width=5)
    dashed_line(draw, (145, 500), (145, 650), fill=(145, 220, 211), width=3)
    dashed_line(draw, (198, 500), (198, 650), fill=(145, 220, 211), width=3)

    # Right armrest: torn shell, dark cavity and jagged fabric flaps.
    draw.rounded_rectangle([735, 405, 865, 690], radius=55, fill=teal, outline=dark_teal, width=7)
    draw.polygon(
        [(758, 430), (810, 398), (838, 452), (872, 478), (842, 526), (878, 575),
         (830, 610), (850, 665), (782, 650), (748, 600), (778, 548), (742, 500)],
        fill=(62, 43, 38), outline=(16, 76, 88), width=6,
    )
    flaps = [
        [(758, 430), (712, 392), (742, 478)],
        [(838, 452), (902, 420), (872, 505)],
        [(842, 526), (918, 540), (856, 590)],
        [(782, 650), (742, 716), (828, 688)],
    ]
    for flap in flaps:
        draw.polygon(flap, fill=(48, 158, 160), outline=dark_teal, width=5)
    # Claw slashes across the surviving fabric.
    for offset in range(0, 66, 22):
        draw.line([(752 + offset, 618), (790 + offset, 548)], fill=(210, 245, 238), width=6)
        draw.line([(760 + offset, 470), (724 + offset, 532)], fill=(210, 245, 238), width=5)
    # Loose threads curling from the tear.
    for sx, sy in [(770, 445), (845, 500), (800, 625), (858, 585)]:
        pts = [(sx + 18 * math.sin(t / 9), sy + t) for t in range(0, 58, 6)]
        draw.line(pts, fill=(255, 231, 170), width=4)

    # Stuffing bursting out of the armrest in every direction.
    burst = [(805, 455, 58), (858, 500, 66), (800, 545, 72), (862, 590, 58),
             (782, 622, 52), (905, 455, 38), (930, 545, 44), (895, 650, 48),
             (742, 392, 34), (690, 455, 28), (955, 625, 34), (720, 665, 42)]
    for cx, cy, r in burst:
        puff(draw, cx, cy, r, rng)
    # Flying strands and small scraps.
    for _ in range(34):
        x = rng.randint(650, 1010)
        y = rng.randint(330, 700)
        length = rng.randint(18, 58)
        angle = rng.uniform(-0.9, 0.9)
        draw.line([(x, y), (x + length * math.cos(angle), y + length * math.sin(angle))],
                  fill=(255, 248, 225), width=rng.randint(3, 6))
        draw.ellipse([x - 5, y - 4, x + 5, y + 4], fill=(250, 240, 214))
    # Fallen clumps around the sofa base.
    for cx, cy, r in [(690, 720, 42), (790, 735, 54), (880, 720, 44), (610, 742, 32), (955, 742, 30)]:
        puff(draw, cx, cy, r, rng)


def draw_paw_trail(draw, rng):
    """Stuffing paw prints leading from the wreck straight to the suspect."""
    prints = [(842, 748, -18), (878, 782, 14), (914, 752, -14), (946, 790, 12), (978, 758, -10)]
    for cx, cy, tilt in prints:
        # Main pad.
        draw.ellipse([cx - 25, cy - 17, cx + 25, cy + 20], fill=(255, 250, 232), outline=(205, 188, 158), width=3)
        # Four toes, offset with a slight walking tilt.
        for i, dx in enumerate((-27, -10, 9, 27)):
            dy = -30 + abs(i - 1.5) * 5 + tilt * 0.12
            draw.ellipse([cx + dx - 10, cy + dy - 12, cx + dx + 10, cy + dy + 12],
                         fill=(255, 250, 232), outline=(205, 188, 158), width=3)
        puff(draw, cx + rng.randint(-8, 8), cy + 4, 15, rng)
    # A thinning scatter of fibres between the prints.
    for x in range(820, 1005, 18):
        y = 765 + int(24 * math.sin(x / 34))
        draw.line([(x, y), (x + rng.randint(10, 26), y + rng.randint(-8, 8))],
                  fill=(255, 248, 225), width=4)


def draw_cat(draw, rng):
    cx = 1042
    fur = (245, 166, 76)
    fur_light = (255, 199, 119)
    fur_dark = (196, 105, 45)
    cream = (255, 238, 205)
    outline = (139, 72, 35)

    # Soft shadow, then a tail curled neatly around the feet.
    draw.ellipse([940, 790, 1150, 858], fill=(45, 92, 103))
    tail_pts = []
    for t in range(0, 101, 4):
        a = math.radians(155 + t * 2.05)
        tail_pts.append((cx + 92 * math.cos(a), 782 + 48 * math.sin(a)))
    draw.line(tail_pts, fill=fur, width=34)
    draw.line(tail_pts, fill=fur_light, width=18)
    for t in range(8, 100, 16):
        x, y = tail_pts[t // 4]
        draw.line([(x - 10, y - 13), (x + 10, y + 13)], fill=fur_dark, width=7)

    # Prim seated body: upright chest, wide haunches, tidy front legs.
    draw.ellipse([cx - 88, 585, cx + 88, 825], fill=fur, outline=outline, width=6)
    draw.ellipse([cx - 58, 620, cx + 58, 812], fill=cream)
    draw.ellipse([cx - 112, 705, cx - 28, 828], fill=fur, outline=outline, width=5)
    draw.ellipse([cx + 28, 705, cx + 112, 828], fill=fur, outline=outline, width=5)
    # Body stripes.
    for side in (-1, 1):
        for i, y in enumerate((640, 685, 730)):
            x = cx + side * (70 - i * 5)
            draw.arc([x - 34, y - 18, x + 34, y + 30], start=300 if side < 0 else 160,
                     end=80 if side < 0 else 20, fill=fur_dark, width=8)
    # Front legs placed side by side like a model citizen.
    draw.rounded_rectangle([cx - 48, 690, cx - 8, 820], radius=19, fill=fur_light, outline=outline, width=5)
    draw.ellipse([cx - 58, 800, cx + 2, 838], fill=cream, outline=outline, width=5)
    for dx in (-38, -22):
        draw.line([(cx + dx, 812), (cx + dx, 830)], fill=outline, width=3)

    # Raised right paw, held up in a solemn oath of innocence.
    draw.line([(cx + 58, 665), (cx + 112, 575)], fill=fur, width=42)
    draw.line([(cx + 58, 665), (cx + 112, 575)], fill=fur_light, width=26)
    draw.ellipse([cx + 82, 518, cx + 146, 592], fill=cream, outline=outline, width=6)
    for dx in (98, 114, 130):
        draw.line([(cx + dx, 532), (cx + dx, 562)], fill=outline, width=4)
    draw.ellipse([cx + 104, 558, cx + 126, 580], fill=(244, 145, 160))
    for dx, dy in [(94, 548), (134, 548), (102, 578), (128, 578)]:
        draw.ellipse([cx + dx - 7, dy - 7, cx + dx + 7, dy + 7], fill=(244, 145, 160))

    # Head with tall ears and pink inners.
    draw.polygon([(cx - 78, 520), (cx - 92, 408), (cx - 22, 468)], fill=fur, outline=outline, width=6)
    draw.polygon([(cx + 78, 520), (cx + 94, 408), (cx + 22, 468)], fill=fur, outline=outline, width=6)
    draw.polygon([(cx - 68, 500), (cx - 76, 440), (cx - 36, 478)], fill=(248, 166, 178))
    draw.polygon([(cx + 68, 500), (cx + 78, 440), (cx + 36, 478)], fill=(248, 166, 178))
    draw.ellipse([cx - 92, 452, cx + 92, 642], fill=fur, outline=outline, width=6)
    draw.ellipse([cx - 62, 535, cx + 62, 638], fill=cream)
    # Forehead and cheek stripes.
    for dx in (-38, 0, 38):
        draw.line([(cx + dx, 462), (cx + dx, 502)], fill=fur_dark, width=9)
    for side in (-1, 1):
        for y in (535, 565):
            draw.line([(cx + side * 88, y), (cx + side * 58, y + 8)], fill=fur_dark, width=7)

    # Huge round eyes staring straight at the viewer.
    for side in (-1, 1):
        ex = cx + side * 40
        draw.ellipse([ex - 27, 505, ex + 27, 568], fill=(255, 255, 255), outline=outline, width=4)
        draw.ellipse([ex - 19, 512, ex + 19, 562], fill=(66, 145, 92))
        draw.ellipse([ex - 10, 518, ex + 10, 558], fill=(25, 25, 28))
        draw.ellipse([ex - 7, 520, ex + 5, 534], fill=(255, 255, 255))
        draw.ellipse([ex + 4, 542, ex + 12, 551], fill=(255, 255, 255))
        # Raised innocent eyebrows.
        draw.arc([ex - 28, 478, ex + 28, 516], start=205, end=335, fill=outline, width=5)

    # Pink nose, tiny prim mouth and a halo of blush.
    draw.polygon([(cx - 13, 570), (cx + 13, 570), (cx, 586)], fill=(238, 112, 140), outline=(176, 70, 96), width=3)
    draw.arc([cx - 24, 578, cx, 604], start=15, end=150, fill=outline, width=4)
    draw.arc([cx, 578, cx + 24, 604], start=30, end=165, fill=outline, width=4)
    draw.ellipse([cx - 82, 565, cx - 48, 590], fill=(250, 184, 166))
    draw.ellipse([cx + 48, 565, cx + 82, 590], fill=(250, 184, 166))

    # Whiskers, with one damning strand of stuffing stuck to the left set.
    whisker_ends = []
    for side in (-1, 1):
        for i, dy in enumerate((-8, 6, 20)):
            start = (cx + side * 28, 578 + dy // 2)
            end = (cx + side * 118, 562 + dy + i * 4)
            draw.line([start, end], fill=(255, 255, 255), width=4)
            draw.line([start, end], fill=(120, 92, 72), width=1)
            whisker_ends.append(end)
    # The incriminating fluffy strand, impossible to miss.
    sx, sy = cx - 104, 568
    for i in range(7):
        x = sx - i * 9
        y = sy + int(13 * math.sin(i * 1.25)) + i * 4
        puff(draw, x, y, 17 - i, rng)
    draw.line([(cx - 30, 574), (sx - 58, sy + 30)], fill=(255, 250, 232), width=7)

    # A few stray fibres on the chest and raised paw for good measure.
    for x, y in [(cx - 30, 660), (cx + 18, 700), (cx + 96, 610), (cx - 62, 760)]:
        puff(draw, x, y, 13, rng)


def draw_details(draw, rng):
    # Extra airborne fluff drifting across the room.
    for _ in range(42):
        x = rng.randint(560, 1120)
        y = rng.randint(285, 720)
        r = rng.randint(4, 11)
        draw.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7],
                     fill=(255, 250, 235), outline=(222, 205, 178), width=1)
    # A toppled cushion on the floor completes the scene of the crime.
    draw.rounded_rectangle([250, 724, 455, 802], radius=30, fill=(232, 126, 105), outline=(176, 78, 64), width=6)
    draw.rounded_rectangle([275, 742, 430, 782], radius=22, fill=(244, 154, 128))
    dashed_line(draw, (278, 788), (428, 788), fill=(255, 214, 190), width=3)
    for offset in range(0, 55, 18):
        draw.line([(330 + offset, 792), (358 + offset, 738)], fill=(255, 238, 220), width=5)


def main():
    rng = random.Random(20261228)
    image = Image.new("RGB", (W, H), (246, 226, 190))
    draw = ImageDraw.Draw(image)
    draw_background(draw)
    draw_sofa(draw, rng)
    draw_paw_trail(draw, rng)
    draw_cat(draw, rng)
    draw_details(draw, rng)

    image.save("entry.png")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        image.save(os.path.join(output_dir, "entry.png"))
    print("One immaculate cat, one exploded sofa armrest, and a trail of evidence.")  # Exhibit A is still clinging to the suspect


if __name__ == "__main__":
    main()
