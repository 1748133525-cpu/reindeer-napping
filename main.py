"""Draw an original illustration of Santa's reindeer caught napping on the job.

Everything is drawn programmatically with Pillow at 2x scale and downsampled
to a 1024x1024 PNG written to /output/entry.png.
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersampling factor
W = H = 1024


def p(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def font(size, bold=True):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size * S)
    return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient_background(img):
    """Deep night sky easing into a teal horizon."""
    d = ImageDraw.Draw(img)
    top, mid, low = (13, 22, 54), (35, 58, 105), (74, 116, 143)
    for y in range(H * S):
        t = y / (H * S)
        color = lerp(top, mid, t / 0.55) if t < 0.55 else lerp(mid, low, (t - 0.55) / 0.45)
        d.line([(0, y), (W * S, y)], fill=color)


def stars_and_snow(d, rng):
    for _ in range(170):
        x, y = rng.uniform(0, W), rng.uniform(0, 620)
        r = rng.choice([1.2, 1.6, 2.2, 3.0])
        alpha = rng.randint(90, 230)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 246, 214, alpha))
        if r > 2.6:  # a few four-point sparkles
            d.line([p(x - 9, y), p(x + 9, y)], fill=(255, 246, 214, 110), width=2 * S)
            d.line([p(x, y - 9), p(x, y + 9)], fill=(255, 246, 214, 110), width=2 * S)
    for _ in range(90):  # gentle falling snow
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(2, 5)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 255, 255, rng.randint(60, 150)))


def moon(img):
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(52, 42, 262, 252), fill=(255, 238, 180, 70))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(28 * S)))
    d = ImageDraw.Draw(img)
    d.ellipse(box(92, 66, 224, 198), fill=(250, 232, 178, 255))
    d.ellipse(box(140, 52, 252, 176), fill=(24, 38, 78, 255))  # crescent bite
    for x, y, r in [(118, 150, 9), (132, 108, 6), (106, 126, 5)]:
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(232, 210, 150, 255))


def pine(d, x, base, height, color):
    w = height * 0.34
    d.rectangle(box(x - 6, base - 18, x + 6, base), fill=(74, 48, 32, 255))
    for i in range(3):
        tier_base = base - 12 - i * height * 0.26
        tier_w = w * (1 - i * 0.24)
        tier_top = tier_base - height * 0.42
        d.polygon([p(x - tier_w / 2, tier_base), p(x + tier_w / 2, tier_base),
                   p(x, tier_top)], fill=color)
        # snow dusting on each tier
        d.polygon([p(x - tier_w * 0.22, tier_base - height * 0.16),
                   p(x + tier_w * 0.22, tier_base - height * 0.16),
                   p(x, tier_top + height * 0.05)], fill=(226, 238, 250, 160))


def landscape(img, rng):
    d = ImageDraw.Draw(img)
    # distant hills
    d.ellipse(box(-260, 520, 560, 860), fill=(52, 84, 122, 255))
    d.ellipse(box(430, 500, 1280, 880), fill=(60, 94, 130, 255))
    for x, base, h in [(52, 700, 300), (120, 690, 220), (948, 700, 320),
                       (1006, 690, 230), (880, 680, 190)]:
        pine(d, x, base, h, (24, 62, 66, 255))
    # snowy foreground
    d.ellipse(box(-180, 668, 1204, 1150), fill=(238, 244, 252, 255))
    d.ellipse(box(-180, 668, 1204, 1150), outline=(198, 216, 238, 255), width=3 * S)
    # soft drifts
    for x0, y0, x1, y1 in [(40, 880, 420, 990), (600, 920, 1040, 1030),
                           (250, 790, 620, 880)]:
        d.ellipse(box(x0, y0, x1, y1), fill=(226, 236, 249, 255))
    # sleigh tracks curving in from the left
    for offset in (0, 26):
        pts = []
        for i in range(41):
            t = i / 40
            x = -20 + t * 430
            y = 852 + offset + math.sin(t * 2.4) * 22 - t * 46
            pts.append(p(x, y))
        d.line(pts, fill=(196, 214, 236, 255), width=5 * S)
    # little hoofprints that stop where the nap began
    for i in range(7):
        x, y = 300 + i * 34, 818 - i * 7 + (10 if i % 2 else -8)
        d.ellipse(box(x, y, x + 15, y + 9), fill=(198, 216, 238, 255))


def gift(d, x, y, w, h, body, ribbon):
    d.rounded_rectangle(box(x, y, x + w, y + h), radius=8 * S, fill=body)
    d.rectangle(box(x + w / 2 - 7, y, x + w / 2 + 7, y + h), fill=ribbon)
    d.rectangle(box(x, y + h / 2 - 6, x + w, y + h / 2 + 6), fill=ribbon)
    d.ellipse(box(x + w / 2 - 20, y - 16, x + w / 2 - 2, y + 2), outline=ribbon, width=6 * S)
    d.ellipse(box(x + w / 2 + 2, y - 16, x + w / 2 + 20, y + 2), outline=ribbon, width=6 * S)


def sleigh(d):
    """Santa's parked sleigh, waiting (and waiting) on the left."""
    # runners
    for y in (742, 762):
        d.line([p(52, y), p(318, y)], fill=(146, 96, 44, 255), width=8 * S)
        d.arc(box(286, y - 34, 356, y + 8), start=300, end=95,
              fill=(146, 96, 44, 255), width=8 * S)
    for x in (96, 180, 262):
        d.line([p(x, 700), p(x - 8, 748)], fill=(120, 76, 36, 255), width=8 * S)
    # body with a curled prow
    d.polygon([p(66, 612), p(300, 612), p(336, 566), p(356, 600),
               p(316, 700), p(96, 712), p(58, 664)], fill=(178, 34, 44, 255))
    d.polygon([p(66, 612), p(300, 612), p(316, 700), p(96, 712), p(58, 664)],
              outline=(128, 22, 34, 255), width=4 * S)
    d.line([p(66, 630), p(312, 630)], fill=(240, 190, 84, 255), width=7 * S)
    for x in range(96, 300, 42):  # gold studs
        d.ellipse(box(x, 656, x + 13, 669), fill=(240, 190, 84, 255))
    # toy sack and presents piled in the back
    d.ellipse(box(84, 492, 218, 626), fill=(96, 128, 74, 255))
    d.polygon([p(128, 512), p(176, 512), p(188, 470), p(150, 486), p(118, 466)],
              fill=(82, 112, 62, 255))
    gift(d, 196, 532, 86, 76, (44, 110, 140, 255), (240, 190, 84, 255))
    gift(d, 238, 470, 70, 62, (122, 74, 150, 255), (250, 232, 178, 255))
    gift(d, 150, 442, 62, 56, (198, 92, 52, 255), (255, 246, 214, 255))


def slack_harness(d):
    """The reins, gone completely slack."""
    pts = []
    for i in range(61):
        t = i / 60
        x = 322 + t * (690 - 322)
        y = 618 + t * (596 - 618) + math.sin(t * math.pi) * 92
        pts.append(p(x, y))
    d.line(pts, fill=(110, 68, 34, 255), width=9 * S, joint="curve")
    for i in range(1, 6):  # harness bells drooping along the strap
        t = i / 6
        x = 322 + t * 368
        y = 618 - 22 * t + math.sin(t * math.pi) * 92
        d.ellipse(box(x - 11, y - 2, x + 11, y + 20), fill=(240, 190, 84, 255))
        d.line([p(x - 8, y + 13), p(x + 8, y + 13)], fill=(160, 116, 40, 255), width=3 * S)


def rotated_ellipse(img, cx, cy, w, h, angle, fill):
    layer = Image.new("RGBA", (int(w * S), int(h * S)), (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse([0, 0, w * S - 1, h * S - 1], fill=fill)
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(layer, (int(cx * S - layer.width / 2),
                                int(cy * S - layer.height / 2)))


def antler(d, base_x, base_y, lean, scale=1.0):
    color = (216, 190, 150, 255)
    main = [(base_x, base_y),
            (base_x + lean * 26 * scale, base_y - 74 * scale),
            (base_x + lean * 66 * scale, base_y - 138 * scale),
            (base_x + lean * 118 * scale, base_y - 178 * scale)]
    d.line([p(x, y) for x, y in main], fill=color, width=int(15 * S * scale), joint="curve")
    branches = [
        (main[1], (base_x + lean * 74 * scale, base_y - 104 * scale)),
        (main[2], (base_x + lean * 128 * scale, base_y - 152 * scale)),
        (main[2], (base_x + lean * 52 * scale, base_y - 196 * scale)),
        (main[3], (base_x + lean * 150 * scale, base_y - 222 * scale)),
    ]
    for (x0, y0), (x1, y1) in branches:
        d.line([p(x0, y0), p(x1, y1)], fill=color,
               width=int(11 * S * scale), joint="curve")
        d.ellipse(box(x1 - 6 * scale, y1 - 6 * scale, x1 + 6 * scale, y1 + 6 * scale),
                  fill=color)
    return main


def reindeer(img):
    d = ImageDraw.Draw(img)
    brown, dark, cream = (156, 99, 58, 255), (116, 70, 40, 255), (238, 214, 180, 255)

    # soft shadow in the snow
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse(box(372, 748, 946, 828), fill=(120, 150, 190, 110))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14 * S)))
    d = ImageDraw.Draw(img)

    # hay nest he has settled into
    for i in range(26):
        x = 420 + i * 19
        d.line([p(x, 786), p(x + 26, 756 + (i % 3) * 8)],
               fill=(222, 184, 96, 255), width=6 * S)

    # tail and tucked legs with dark hooves
    rotated_ellipse(img, 402, 612, 74, 44, 38, cream)
    d = ImageDraw.Draw(img)
    rotated_ellipse(img, 500, 742, 190, 62, -6, dark)
    rotated_ellipse(img, 742, 748, 200, 62, 5, dark)
    d = ImageDraw.Draw(img)
    for x, y in [(576, 752), (826, 756)]:
        d.rounded_rectangle(box(x, y, x + 52, y + 34), radius=12 * S, fill=(62, 44, 36, 255))

    # big sleepy body
    d.ellipse(box(392, 518, 818, 782), fill=brown)
    d.ellipse(box(452, 646, 780, 786), fill=(176, 120, 74, 255))  # belly light
    # spots along the flank
    for x, y, r in [(470, 596, 15), (528, 566, 11), (586, 600, 13), (452, 646, 10)]:
        d.ellipse(box(x - r, y - r * 0.7, x + r, y + r * 0.7), fill=(214, 172, 124, 160))

    # striped blanket pulled over his back
    d.pieslice(box(398, 492, 812, 800), start=178, end=338, fill=(178, 44, 52, 255))
    for i, color in enumerate([(240, 190, 84, 255), (52, 116, 92, 255),
                               (250, 240, 220, 255), (52, 116, 92, 255)]):
        inset = 26 + i * 30
        d.arc(box(398 + inset, 492 + inset, 812 - inset, 800 - inset),
              start=196, end=322, fill=color, width=13 * S)
    # blanket fringe
    for x in range(428, 780, 34):
        y = 646 - abs(x - 605) * 0.16
        d.line([p(x, y), p(x - 4, y + 26)], fill=(240, 190, 84, 255), width=6 * S)

    # pillow (a gift sack pressed into service)
    d.rounded_rectangle(box(742, 668, 962, 776), radius=44 * S, fill=(44, 110, 140, 255))
    d.rounded_rectangle(box(742, 668, 962, 776), radius=44 * S,
                        outline=(30, 82, 106, 255), width=5 * S)
    for x, y in [(786, 706), (852, 738), (916, 700), (812, 752), (928, 744)]:
        d.polygon([p(x, y - 11), p(x + 4, y - 3), p(x + 12, y - 3), p(x + 5, y + 3),
                   p(x + 7, y + 11), p(x, y + 6), p(x - 7, y + 11), p(x - 5, y + 3),
                   p(x - 12, y - 3), p(x - 4, y - 3)], fill=(250, 232, 178, 255))

    # neck and head resting sideways on the pillow
    rotated_ellipse(img, 768, 612, 210, 150, -24, brown)
    d = ImageDraw.Draw(img)
    antler(d, 796, 522, lean=-1, scale=0.82)          # far antler
    rotated_ellipse(img, 838, 598, 232, 168, -14, brown)  # head
    d = ImageDraw.Draw(img)
    # ear flopped down
    rotated_ellipse(img, 776, 556, 92, 42, 42, dark)
    rotated_ellipse(img, 782, 560, 58, 24, 42, (226, 170, 150, 255))
    d = ImageDraw.Draw(img)
    antler(d, 830, 528, lean=1, scale=1.0)            # near antler

    # Santa hat slipped over one antler
    d.polygon([p(806, 512), p(884, 478), p(940, 540), p(872, 560), p(822, 548)],
              fill=(196, 40, 50, 255))
    d.line([p(800, 520), p(884, 556)], fill=(255, 250, 240, 255), width=24 * S)
    d.ellipse(box(928, 528, 968, 568), fill=(255, 250, 240, 255))

    # muzzle, dimmed red nose, closed eye, rosy cheek
    rotated_ellipse(img, 918, 640, 128, 92, -12, cream)
    d = ImageDraw.Draw(img)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse(box(936, 600, 1006, 670), fill=(232, 60, 60, 90))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12 * S)))
    d = ImageDraw.Draw(img)
    d.ellipse(box(950, 618, 994, 658), fill=(214, 48, 52, 255))
    d.ellipse(box(960, 626, 976, 640), fill=(255, 170, 160, 255))
    d.arc(box(842, 584, 902, 630), start=18, end=162, fill=(62, 40, 28, 255), width=8 * S)
    for x in (856, 876, 894):  # sleepy lashes
        d.line([p(x, 612), p(x - 5, 626)], fill=(62, 40, 28, 255), width=5 * S)
    d.ellipse(box(852, 634, 906, 668), fill=(232, 140, 120, 130))
    d.arc(box(898, 652, 946, 690), start=20, end=130, fill=(120, 76, 48, 255), width=6 * S)

    # collar with bells, one bell resting in the snow
    d.arc(box(700, 540, 856, 716), start=300, end=118, fill=(178, 34, 44, 255), width=26 * S)
    for x, y in [(724, 668), (766, 696), (812, 700)]:
        d.ellipse(box(x - 17, y - 17, x + 17, y + 17), fill=(240, 190, 84, 255))
        d.line([p(x - 13, y + 6), p(x + 13, y + 6)], fill=(160, 116, 40, 255), width=4 * S)
        d.ellipse(box(x - 4, y + 8, x + 4, y + 16), fill=(120, 84, 28, 255))


def props(d):
    """Alarm clock snoozed past midnight, a lantern, and the tell-tale sign."""
    # a slack rein trailing through the snow from sleigh to collar
    pts = []
    for i in range(61):
        t = i / 60
        x = 330 + t * (724 - 330)
        y = 648 + math.sin(t * math.pi) * 118 - t * 6
        pts.append(p(x, y))
    d.line(pts, fill=(110, 68, 34, 255), width=8 * S, joint="curve")
    for i in range(1, 5):
        t = i / 5
        x = 330 + t * 394
        y = 648 + math.sin(t * math.pi) * 118 - t * 6
        d.ellipse(box(x - 10, y, x + 10, y + 20), fill=(240, 190, 84, 255))
        d.line([p(x - 7, y + 14), p(x + 7, y + 14)], fill=(160, 116, 40, 255), width=3 * S)

    # tangled garland lights still twinkling on both antlers
    bulb_colors = [(255, 96, 96, 255), (255, 206, 92, 255),
                   (110, 220, 170, 255), (120, 180, 255, 255)]
    for strand in ([(796, 522), (775, 461), (742, 408), (699, 376)],
                   [(830, 528), (856, 454), (896, 390), (948, 350)]):
        d.line([p(x, y) for x, y in strand], fill=(40, 70, 52, 200), width=3 * S)
        for i in range(13):
            t = i / 12
            seg = min(int(t * 3), 2)
            lt = t * 3 - seg
            x = strand[seg][0] + (strand[seg + 1][0] - strand[seg][0]) * lt
            y = strand[seg][1] + (strand[seg + 1][1] - strand[seg][1]) * lt
            y += math.sin(lt * math.pi) * 10
            color = bulb_colors[i % len(bulb_colors)]
            d.ellipse(box(x - 11, y - 11, x + 11, y + 11),
                      fill=color[:3] + (70,))
            d.ellipse(box(x - 6, y - 6, x + 6, y + 6), fill=color)

    # slow breath puffs in the cold air
    for x, y, r, alpha in [(958, 606, 13, 150), (928, 576, 18, 110),
                           (888, 540, 24, 75)]:
        d.ellipse(box(x - r, y - r * 0.72, x + r, y + r * 0.72),
                  fill=(235, 244, 255, alpha))

    # alarm clock in the snow, snoozed well past midnight
    d.ellipse(box(866, 792, 954, 880), fill=(250, 246, 236, 255),
              outline=(178, 34, 44, 255), width=10 * S)
    d.ellipse(box(862, 780, 894, 808), fill=(240, 190, 84, 255))
    d.ellipse(box(926, 780, 958, 808), fill=(240, 190, 84, 255))
    d.line([p(884, 874), p(872, 894)], fill=(120, 84, 28, 255), width=7 * S)
    d.line([p(936, 874), p(948, 894)], fill=(120, 84, 28, 255), width=7 * S)
    cx, cy = 910, 836
    d.line([p(cx, cy), p(cx, cy - 30)], fill=(62, 44, 36, 255), width=7 * S)
    d.line([p(cx, cy), p(cx + 24, cy + 10)], fill=(62, 44, 36, 255), width=7 * S)
    d.ellipse(box(cx - 6, cy - 6, cx + 6, cy + 6), fill=(178, 34, 44, 255))
    for ang in range(0, 360, 30):
        x = cx + 34 * math.cos(math.radians(ang))
        y = cy + 34 * math.sin(math.radians(ang))
        d.ellipse(box(x - 3, y - 3, x + 3, y + 3), fill=(120, 96, 72, 255))

    # warm lantern keeping watch, clear of the sign
    d.rounded_rectangle(box(44, 806, 112, 900), radius=14 * S, fill=(52, 58, 72, 255))
    d.rounded_rectangle(box(57, 825, 99, 884), radius=10 * S, fill=(255, 196, 92, 255))
    d.ellipse(box(68, 840, 88, 872), fill=(255, 238, 180, 255))
    d.arc(box(52, 770, 104, 816), start=180, end=360, fill=(52, 58, 72, 255), width=8 * S)
    d.rectangle(box(38, 798, 118, 812), fill=(52, 58, 72, 255))

    # wooden sign: the whole confession
    d.rectangle(box(246, 828, 262, 948), fill=(110, 74, 42, 255))
    d.rounded_rectangle(box(126, 828, 386, 902), radius=12 * S, fill=(146, 100, 58, 255))
    d.rounded_rectangle(box(126, 828, 386, 902), radius=12 * S,
                        outline=(104, 68, 38, 255), width=5 * S)
    d.text(p(256, 866), "5 MORE MIN...", font=font(32), anchor="mm",
           fill=(255, 246, 224, 255))


def zzz(d):
    for (x, y, size, alpha) in [(884, 486, 44, 190), (928, 420, 62, 220),
                                (978, 336, 84, 245)]:
        d.text(p(x, y), "Z", font=font(size), anchor="mm",
               fill=(214, 232, 255, alpha))


def main():
    rng = random.Random(20261224)
    img = Image.new("RGBA", (W * S, H * S), (13, 22, 54, 255))
    gradient_background(img)
    d = ImageDraw.Draw(img, "RGBA")
    stars_and_snow(d, rng)
    moon(img)
    landscape(img, rng)
    d = ImageDraw.Draw(img, "RGBA")
    sleigh(d)
    slack_harness(d)
    reindeer(img)
    d = ImageDraw.Draw(img, "RGBA")
    props(d)
    zzz(d)

    out = img.convert("RGB").resize((W, H), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
