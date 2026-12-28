"""Generate one image: an innocent-looking cat beside an exploded sofa armrest."""

import math
import os
import random

from PIL import Image, ImageDraw

W, H = 1200, 900
random.seed(20261228)


def rounded(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def draw_room(draw):
    # Wall and floor
    draw.rectangle([0, 0, W, 610], fill=(250, 226, 190))
    draw.rectangle([0, 610, W, H], fill=(176, 116, 72))
    for x in range(-80, W, 150):
        draw.line([x, 610, x - 90, H], fill=(145, 91, 55), width=5)
    draw.rectangle([0, 596, W, 616], fill=(224, 186, 142))

    # Window with curtains and daylight
    rounded(draw, [72, 70, 338, 390], 18, (173, 222, 245), (112, 78, 52), 10)
    draw.line([205, 78, 205, 382], fill=(112, 78, 52), width=8)
    draw.line([80, 230, 330, 230], fill=(112, 78, 52), width=8)
    draw.ellipse([112, 104, 178, 170], fill=(255, 225, 105))
    for cx, cy in [(245, 128), (282, 118), (310, 140)]:
        draw.ellipse([cx - 38, cy - 20, cx + 38, cy + 22], fill=(255, 255, 255))
    draw.polygon([(62, 58), (128, 58), (104, 402), (58, 402)], fill=(196, 72, 78))
    draw.polygon([(348, 58), (282, 58), (306, 402), (352, 402)], fill=(196, 72, 78))
    for x in (82, 104, 306, 328):
        draw.line([x, 70, x - 8, 390], fill=(150, 45, 55), width=5)

    # Framed picture and wall clock
    rounded(draw, [900, 82, 1095, 245], 10, (255, 248, 225), (105, 70, 45), 8)
    draw.ellipse([958, 112, 1038, 192], fill=(245, 178, 84))
    draw.polygon([(918, 225), (985, 165), (1030, 225)], fill=(95, 150, 105))
    draw.polygon([(1000, 225), (1052, 178), (1082, 225)], fill=(70, 125, 90))
    draw.ellipse([430, 78, 540, 188], fill=(255, 252, 240), outline=(90, 65, 45), width=8)
    draw.line([485, 133, 485, 98], fill=(60, 45, 35), width=7)
    draw.line([485, 133, 518, 148], fill=(60, 45, 35), width=7)
    draw.ellipse([477, 125, 493, 141], fill=(210, 70, 70))

    # Rug
    draw.ellipse([150, 690, 1080, 880], fill=(178, 64, 76))
    draw.ellipse([205, 715, 1025, 858], fill=(222, 132, 105))
    draw.ellipse([285, 742, 945, 832], fill=(246, 205, 154))
    for x in range(330, 920, 72):
        draw.ellipse([x, 778, x + 24, 796], fill=(190, 90, 82))

    # Floor lamp
    draw.line([1112, 330, 1112, 735], fill=(80, 58, 42), width=10)
    draw.polygon([(1058, 335), (1166, 335), (1138, 225), (1086, 225)], fill=(255, 205, 105), outline=(170, 120, 55))
    draw.ellipse([1062, 728, 1162, 752], fill=(80, 58, 42))


def draw_sofa(draw):
    sofa = (62, 132, 166)
    dark = (38, 92, 122)
    light = (96, 168, 198)
    outline = (28, 70, 96)

    # Legs and shadow
    draw.ellipse([300, 720, 900, 782], fill=(120, 70, 45))
    for x in (350, 820):
        draw.polygon([(x, 690), (x + 34, 690), (x + 26, 760), (x + 6, 760)], fill=(92, 58, 38))

    # Backrest
    rounded(draw, [310, 300, 885, 570], 55, sofa, outline, 7)
    rounded(draw, [338, 328, 575, 535], 42, light, dark, 5)
    rounded(draw, [590, 328, 825, 535], 42, (82, 155, 188), dark, 5)
    for cx in (456, 707):
        for cy in (395, 470):
            draw.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=dark)
            draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(210, 235, 245))

    # Seat cushions
    rounded(draw, [345, 520, 585, 665], 38, (88, 160, 192), outline, 6)
    rounded(draw, [580, 520, 820, 665], 38, (74, 148, 184), outline, 6)
    draw.line([582, 535, 582, 650], fill=dark, width=6)
    for x in range(375, 800, 42):
        draw.line([x, 640, x + 20, 640], fill=(190, 225, 240), width=3)

    # Intact left armrest
    rounded(draw, [278, 430, 405, 700], 48, sofa, outline, 7)
    draw.ellipse([292, 415, 392, 505], fill=light, outline=outline, width=6)
    for y in range(520, 665, 34):
        draw.line([310, y, 378, y], fill=dark, width=4)

    # Base front
    rounded(draw, [330, 640, 875, 725], 28, dark, outline, 6)
    draw.line([355, 682, 850, 682], fill=(130, 195, 220), width=5)

    # Throw pillow on the intact side
    draw.polygon([(405, 455), (505, 430), (535, 540), (438, 568)], fill=(245, 190, 72), outline=(180, 125, 40))
    draw.ellipse([452, 478, 492, 518], fill=(214, 92, 82))

    # Right armrest: torn shell, exposed springs and jagged fabric
    rounded(draw, [790, 445, 925, 705], 46, sofa, outline, 7)
    draw.polygon(
        [(815, 470), (875, 430), (900, 485), (862, 520), (915, 555),
         (865, 600), (910, 650), (830, 675), (805, 590), (835, 535)],
        fill=(245, 238, 220), outline=outline,
    )
    draw.polygon([(838, 490), (888, 468), (872, 530), (918, 565), (858, 612), (895, 652), (838, 640)],
                 fill=(205, 180, 150), outline=(120, 92, 65))
    # Springs
    for base_y in (505, 560, 615):
        pts = []
        for i in range(25):
            pts.append((825 + i * 3.4, base_y + math.sin(i * 1.35) * 13))
        draw.line(pts, fill=(95, 100, 110), width=5)
    # Torn fabric flaps
    draw.polygon([(805, 455), (760, 405), (830, 420)], fill=light, outline=outline)
    draw.polygon([(905, 500), (965, 455), (930, 540)], fill=sofa, outline=outline)
    draw.polygon([(895, 635), (960, 665), (880, 690)], fill=dark, outline=outline)
    # Claw slashes
    for dx in (0, 28, 56):
        draw.line([820 + dx, 455, 790 + dx, 545], fill=(245, 250, 252), width=7)
        draw.line([822 + dx, 457, 792 + dx, 547], fill=(35, 75, 100), width=2)


def cotton_puff(draw, cx, cy, r):
    for dx, dy, rr in [(-0.55, 0.1, 0.62), (0, -0.28, 0.78), (0.55, 0.08, 0.64), (0, 0.32, 0.7)]:
        x, y = cx + dx * r, cy + dy * r
        draw.ellipse([x - rr * r, y - rr * r * 0.78, x + rr * r, y + rr * r * 0.78],
                     fill=(255, 253, 248), outline=(215, 205, 190), width=3)
    draw.arc([cx - r * 0.45, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35],
             200, 330, fill=(225, 216, 200), width=3)


def draw_explosion(draw):
    # Burst lines around the ruined armrest
    cx, cy = 875, 545
    for ang in range(-150, 161, 24):
        a = math.radians(ang)
        x1, y1 = cx + math.cos(a) * 105, cy + math.sin(a) * 92
        x2, y2 = cx + math.cos(a) * 165, cy + math.sin(a) * 145
        draw.line([x1, y1, x2, y2], fill=(245, 170, 60), width=7)

    # Flying and settled stuffing
    puffs = [
        (875, 430, 58), (945, 475, 46), (820, 500, 42), (970, 585, 52),
        (900, 650, 48), (790, 635, 38), (1015, 500, 34), (1025, 650, 42),
        (735, 560, 30), (760, 700, 36), (945, 720, 40), (690, 650, 28),
        (640, 600, 24), (700, 455, 26), (985, 395, 28), (610, 690, 26),
    ]
    for cx, cy, r in puffs:
        cotton_puff(draw, cx, cy, r)

    # Loose strands and cat hair
    for _ in range(42):
        x = random.randint(600, 1040)
        y = random.randint(380, 760)
        draw.arc([x, y, x + random.randint(24, 58), y + random.randint(12, 30)],
                 random.randint(0, 180), random.randint(200, 360),
                 fill=(255, 255, 255), width=3)
    for _ in range(28):
        x = random.randint(650, 1020)
        y = random.randint(430, 780)
        draw.line([x, y, x + random.randint(-24, 24), y + random.randint(-8, 8)],
                  fill=(235, 130, 55), width=3)

    # Cat-shaped dent left in the seat cushion
    draw.ellipse([650, 548, 790, 632], fill=(52, 112, 148))
    draw.ellipse([718, 520, 792, 590], fill=(52, 112, 148))
    draw.polygon([(728, 535), (718, 500), (748, 522)], fill=(52, 112, 148))
    draw.polygon([(768, 528), (782, 496), (792, 535)], fill=(52, 112, 148))


def paw_print(draw, cx, cy, scale=1.0, angle=0):
    # Stuffing-white paw print: one pad and four toes, rotated as a group.
    pieces = [(0, 8, 17, 13), (-24, -10, 8, 11), (-8, -18, 8, 12),
              (9, -18, 8, 12), (24, -9, 8, 11)]
    a = math.radians(angle)
    for dx, dy, rx, ry in pieces:
        x = cx + (dx * math.cos(a) - dy * math.sin(a)) * scale
        y = cy + (dx * math.sin(a) + dy * math.cos(a)) * scale
        draw.ellipse([x - rx * scale, y - ry * scale, x + rx * scale, y + ry * scale],
                     fill=(255, 253, 248), outline=(218, 207, 190), width=2)


def draw_trail(draw):
    # A clear trail of stuffing paw prints from the sofa to the cat.
    trail = [
        (845, 735, 1.05, 18), (790, 772, 1.0, -14), (725, 748, 0.98, 16),
        (665, 788, 0.95, -12), (600, 762, 0.92, 15), (540, 800, 0.9, -10),
        (478, 775, 0.88, 14), (420, 812, 0.86, -8), (372, 790, 0.84, 10),
    ]
    for cx, cy, s, ang in trail:
        paw_print(draw, cx, cy, s, ang)
    for cx, cy in [(815, 752), (695, 770), (570, 782), (450, 795)]:
        cotton_puff(draw, cx, cy, 18)


def draw_cat(draw):
    fur = (246, 145, 62)
    cream = (255, 236, 205)
    stripe = (196, 92, 38)
    outline = (120, 62, 30)

    # Tail curled neatly around the feet, striped tip in front
    draw.arc([92, 690, 330, 845], 300, 150, fill=fur, width=34)
    draw.arc([92, 690, 330, 845], 300, 150, fill=outline, width=3)
    for ang in (318, 345, 12, 42):
        a = math.radians(ang)
        x, y = 211 + math.cos(a) * 119, 767 + math.sin(a) * 77
        draw.line([x - 12, y - 8, x + 12, y + 8], fill=stripe, width=7)

    # Sitting body, prim and upright
    draw.ellipse([128, 585, 300, 825], fill=fur, outline=outline, width=6)
    draw.ellipse([168, 645, 262, 820], fill=cream)
    for y in (625, 665, 705):
        draw.arc([140, y, 215, y + 42], 300, 80, fill=stripe, width=7)
        draw.arc([220, y, 292, y + 42], 100, 240, fill=stripe, width=7)

    # Hind paws tucked in front
    for box in ([138, 795, 205, 838], [228, 795, 295, 838]):
        draw.ellipse(box, fill=cream, outline=outline, width=5)
        cx = (box[0] + box[2]) // 2
        draw.line([cx - 14, 812, cx - 14, 830], fill=stripe, width=4)
        draw.line([cx + 12, 812, cx + 12, 830], fill=stripe, width=4)

    # One front leg planted straight down
    rounded(draw, [160, 690, 198, 820], 18, fur, outline, 5)
    draw.ellipse([152, 805, 208, 840], fill=cream, outline=outline, width=5)

    # The other front paw raised high in innocence
    draw.line([262, 660, 330, 565], fill=fur, width=42)
    draw.line([262, 660, 330, 565], fill=outline, width=3)
    draw.ellipse([300, 512, 366, 580], fill=cream, outline=outline, width=6)
    for dx in (-18, 0, 18):
        draw.line([333 + dx, 522, 333 + dx, 548], fill=stripe, width=5)
    draw.ellipse([320, 548, 346, 570], fill=(244, 150, 165))

    # Ears with pink inners
    draw.polygon([(140, 520), (128, 420), (205, 478)], fill=fur, outline=outline)
    draw.polygon([(292, 520), (304, 420), (227, 478)], fill=fur, outline=outline)
    draw.polygon([(148, 500), (143, 448), (188, 482)], fill=(248, 168, 182))
    draw.polygon([(284, 500), (289, 448), (244, 482)], fill=(248, 168, 182))

    # Head
    draw.ellipse([118, 462, 316, 650], fill=fur, outline=outline, width=6)
    draw.ellipse([158, 548, 278, 642], fill=cream)
    for dx in (-34, 0, 34):
        draw.line([217 + dx, 472, 217 + dx, 508], fill=stripe, width=8)
    for side in (-1, 1):
        for dy in (0, 24):
            x = 217 + side * 82
            draw.line([x, 545 + dy, x + side * 28, 552 + dy], fill=stripe, width=6)

    # Huge innocent eyes looking straight at the viewer
    for cx in (172, 262):
        draw.ellipse([cx - 27, 522,  cx + 27, 582], fill=(255, 255, 255), outline=outline, width=4)
        draw.ellipse([cx - 17, 532, cx + 17, 576], fill=(62, 140, 92))
        draw.ellipse([cx - 8, 540, cx + 8, 572], fill=(25, 25, 30))
        draw.ellipse([cx - 13, 536, cx - 2, 550], fill=(255, 255, 255))
        draw.ellipse([cx + 5, 560, cx + 13, 569], fill=(255, 255, 255))
    # Raised brows of total innocence
    draw.arc([140, 500, 205, 535], 200, 335, fill=stripe, width=6)
    draw.arc([230, 500, 295, 535], 205, 340, fill=stripe, width=6)

    # Pink nose and tiny prim mouth
    draw.polygon([(202, 588), (232, 588), (217, 604)], fill=(240, 110, 140), outline=(170, 70, 95))
    draw.arc([192, 598, 218, 622], 15, 160, fill=outline, width=4)
    draw.arc([216, 598, 242, 622], 20, 165, fill=outline, width=4)

    # Whiskers
    for dy, tilt in [(-8, -14), (6, 0), (20, 14)]:
        draw.line([168, 592 + dy, 82, 592 + dy + tilt], fill=(90, 70, 60), width=4)
        draw.line([266, 592 + dy, 352, 592 + dy + tilt], fill=(90, 70, 60), width=4)

    # The giveaway: a strand of stuffing stuck to the right whiskers
    cotton_puff(draw, 318, 600, 24)
    draw.arc([292, 588, 352, 632], 160, 330, fill=(255, 255, 255), width=7)
    draw.line([330, 618, 352, 652], fill=(255, 255, 255), width=6)
    cotton_puff(draw, 356, 660, 15)


def main():
    img = Image.new("RGB", (W, H), (250, 226, 190))
    draw = ImageDraw.Draw(img)
    draw_room(draw)
    draw_sofa(draw)
    draw_explosion(draw)
    draw_trail(draw)
    draw_cat(draw)

    img.save("entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        img.save(os.path.join(out_dir, "entry.png"))
    print("An immaculate cat beside an exploded sofa armrest, paw prints and stuffing on its whisker.")  # the whisker strand tells the whole story


if __name__ == "__main__":
    main()
