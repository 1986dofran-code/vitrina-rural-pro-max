from __future__ import annotations

from math import ceil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
IMG_DIR = ROOT / "img"

SERIF = "C:/Windows/Fonts/georgia.ttf"
SERIF_BOLD = "C:/Windows/Fonts/georgiab.ttf"
SANS = "C:/Windows/Fonts/arial.ttf"
SANS_BOLD = "C:/Windows/Fonts/arialbd.ttf"


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


TITLE_FONT = font(SERIF_BOLD, 56)
SUBTITLE_FONT = font(SANS, 20)
SMALL_FONT = font(SANS, 16)


def lerp(a: int, b: int, t: float) -> int:
    return int(a + (b - a) * t)


def mix(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(lerp(c1[i], c2[i], t) for i in range(3))


def rgba(color: tuple[int, int, int], alpha: int = 255) -> tuple[int, int, int, int]:
    return color[0], color[1], color[2], alpha


def gradient(size: tuple[int, int], top: tuple[int, int, int], bottom: tuple[int, int, int]) -> Image.Image:
    w, h = size
    img = Image.new("RGBA", size)
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        draw.line((0, y, w, y), fill=rgba(mix(top, bottom, t)))
    return img


def add_noise(base: Image.Image, intensity: int = 16) -> None:
    noise = Image.effect_noise(base.size, 20).convert("L")
    alpha = noise.point(lambda p: int(p * intensity / 255))
    overlay = Image.new("RGBA", base.size, (255, 255, 255, 0))
    overlay.putalpha(alpha)
    base.alpha_composite(overlay)


def add_vignette(base: Image.Image, alpha: int = 130, blur: int = 80) -> None:
    w, h = base.size
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse((-w * 0.2, -h * 0.1, w * 1.2, h * 1.1), fill=(0, 0, 0, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)


def add_glow(base: Image.Image, bbox: tuple[float, float, float, float], color: tuple[int, int, int], alpha: int = 90, blur: int = 80) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(bbox, fill=rgba(color, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)


def draw_shadow_rect(draw: ImageDraw.ImageDraw, bbox: tuple[float, float, float, float], radius: int, fill: tuple[int, int, int, int], outline: tuple[int, int, int, int] | None = None, width: int = 1) -> None:
    draw.rounded_rectangle(bbox, radius=radius, fill=fill, outline=outline, width=width)


def shadowed_round_rect(base: Image.Image, bbox: tuple[float, float, float, float], radius: int, fill: tuple[int, int, int, int], shadow_offset: tuple[int, int] = (12, 14), shadow_alpha: int = 90, blur: int = 22, outline: tuple[int, int, int, int] | None = None, width: int = 1) -> None:
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sx0, sy0, sx1, sy1 = bbox
    ox, oy = shadow_offset
    sd.rounded_rectangle((sx0 + ox, sy0 + oy, sx1 + ox, sy1 + oy), radius=radius, fill=(0, 0, 0, shadow_alpha))
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(shadow)
    d = ImageDraw.Draw(base)
    draw_shadow_rect(d, bbox, radius, fill, outline=outline, width=width)


def shadowed_ellipse(base: Image.Image, bbox: tuple[float, float, float, float], fill: tuple[int, int, int, int], shadow_offset: tuple[int, int] = (10, 12), shadow_alpha: int = 90, blur: int = 18, outline: tuple[int, int, int, int] | None = None, width: int = 1) -> None:
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sx0, sy0, sx1, sy1 = bbox
    ox, oy = shadow_offset
    sd.ellipse((sx0 + ox, sy0 + oy, sx1 + ox, sy1 + oy), fill=(0, 0, 0, shadow_alpha))
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(shadow)
    d = ImageDraw.Draw(base)
    d.ellipse(bbox, fill=fill, outline=outline, width=width)


def label_card(base: Image.Image, title: str, subtitle: str, margin: int = 48) -> None:
    w, h = base.size
    draw = ImageDraw.Draw(base)
    box_w = min(580, int(w * 0.48))
    box_h = 110
    bbox = (margin, h - margin - box_h, margin + box_w, h - margin)
    shadowed_round_rect(
        base,
        bbox,
        22,
        (18, 12, 8, 185),
        shadow_offset=(0, 10),
        shadow_alpha=70,
        blur=28,
        outline=(246, 221, 193, 50),
    )
    draw.text((bbox[0] + 22, bbox[1] + 16), title, font=TITLE_FONT, fill=(246, 221, 193, 255))
    draw.text((bbox[0] + 22, bbox[1] + 72), subtitle, font=SUBTITLE_FONT, fill=(217, 198, 184, 230))


def draw_hero() -> Image.Image:
    w, h = 1280, 800
    base = gradient((w, h), (22, 14, 10), (68, 41, 29))
    add_glow(base, (60, 70, 420, 420), (213, 154, 99), alpha=120, blur=100)
    add_glow(base, (930, 90, 1240, 420), (246, 221, 193), alpha=65, blur=90)
    add_glow(base, (770, 450, 1200, 790), (139, 90, 70), alpha=80, blur=120)

    d = ImageDraw.Draw(base)

    # Wall and window
    shadowed_round_rect(base, (80, 90, 510, 650), 28, (35, 22, 17, 235), outline=(246, 221, 193, 26), width=2)
    shadowed_round_rect(base, (118, 132, 392, 600), 22, (245, 215, 183, 28), shadow_offset=(0, 8), shadow_alpha=35, blur=18, outline=(246, 221, 193, 18), width=1)
    for y in (170, 220, 270, 320):
        d.line((140, y, 370, y), fill=(255, 248, 242, 88), width=6)

    # Counter and back bar
    shadowed_round_rect(base, (540, 220, 1160, 660), 30, (28, 17, 13, 245), outline=(246, 221, 193, 18), width=1)
    shadowed_round_rect(base, (620, 285, 1080, 390), 26, (70, 41, 30, 230), outline=(246, 221, 193, 22), width=1)
    shadowed_round_rect(base, (620, 418, 820, 600), 24, (246, 221, 193, 18), outline=(246, 221, 193, 18), width=1)
    shadowed_round_rect(base, (860, 418, 1080, 600), 24, (213, 154, 99, 28), outline=(213, 154, 99, 40), width=1)

    # Hanging lights
    for x in (700, 780, 860):
        d.line((x, 128, x, 210), fill=(217, 198, 184, 120), width=4)
        shadowed_ellipse(base, (x - 20, 210, x + 20, 250), (246, 221, 193, 240), shadow_offset=(0, 0), shadow_alpha=0, blur=0, outline=(213, 154, 99, 120), width=2)
        add_glow(base, (x - 60, 180, x + 60, 300), (246, 221, 193), alpha=34, blur=35)

    # Coffee machine and cup
    shadowed_round_rect(base, (930, 470, 1090, 610), 20, (46, 30, 23, 245), outline=(246, 221, 193, 18), width=1)
    d.rectangle((962, 390, 1060, 495), fill=(34, 20, 15, 230))
    d.rectangle((975, 412, 1047, 444), fill=(246, 221, 193, 35))
    d.rectangle((1000, 448, 1022, 485), fill=(213, 154, 99, 190))
    shadowed_ellipse(base, (620, 500, 820, 600), (18, 12, 8, 210), shadow_offset=(0, 0), shadow_alpha=0, blur=0)
    shadowed_round_rect(base, (660, 460, 785, 560), 28, (246, 221, 193, 245), outline=(217, 198, 184, 220), width=2)
    shadowed_ellipse(base, (678, 445, 770, 505), (40, 25, 18, 255), shadow_offset=(0, 0), shadow_alpha=0, blur=0, outline=(246, 221, 193, 180), width=4)
    d.arc((778, 485, 825, 545), 270, 90, fill=(246, 221, 193, 230), width=8)
    d.rectangle((690, 556, 755, 578), fill=(213, 154, 99, 200))
    d.ellipse((705, 525, 740, 565), fill=(246, 221, 193, 255))

    # Chairs and table
    shadowed_round_rect(base, (520, 620, 620, 700), 22, (46, 30, 23, 230), outline=(246, 221, 193, 18), width=1)
    shadowed_round_rect(base, (1040, 620, 1140, 700), 22, (46, 30, 23, 230), outline=(246, 221, 193, 18), width=1)
    shadowed_round_rect(base, (845, 625, 965, 700), 18, (213, 154, 99, 50), outline=(213, 154, 99, 32), width=1)

    # Floor highlight
    add_glow(base, (520, 560, 1120, 780), (213, 154, 99), alpha=30, blur=120)

    label_card(base, "CAFÉ AURORA", "Specialty coffee, brunch and pastries")
    add_noise(base, 13)
    add_vignette(base, 140, 110)
    return base


def draw_espresso() -> Image.Image:
    base = gradient((960, 600), (26, 17, 13), (74, 44, 32))
    add_glow(base, (110, 120, 370, 370), (213, 154, 99), alpha=90, blur=80)
    add_glow(base, (540, 120, 850, 430), (246, 221, 193), alpha=30, blur=70)
    d = ImageDraw.Draw(base)

    # Table
    shadowed_round_rect(base, (70, 390, 890, 540), 28, (34, 22, 17, 248), outline=(246, 221, 193, 18), width=1)

    # Saucer and cup
    shadowed_ellipse(base, (250, 250, 640, 470), (246, 221, 193, 235), shadow_offset=(12, 18), shadow_alpha=110, blur=22, outline=(217, 198, 184, 210), width=2)
    shadowed_round_rect(base, (300, 190, 590, 430), 58, (246, 221, 193, 245), shadow_offset=(14, 18), shadow_alpha=120, blur=24, outline=(217, 198, 184, 220), width=2)
    d.ellipse((355, 235, 545, 310), fill=(40, 24, 18, 255))
    d.ellipse((372, 248, 528, 300), fill=(94, 56, 40, 190))
    d.ellipse((405, 232, 495, 274), fill=(214, 170, 122, 180))
    d.ellipse((390, 220, 510, 290), outline=(246, 221, 193, 120), width=3)
    d.arc((560, 240, 630, 330), 270, 90, fill=(246, 221, 193, 255), width=10)

    # Beans
    for x, y in ((160, 145), (205, 170), (705, 150), (770, 190)):
        shadowed_ellipse(base, (x, y, x + 24, y + 32), (110, 68, 45, 255), shadow_offset=(0, 0), shadow_alpha=0, blur=0)

    # Steam
    for x in (405, 450, 495):
        d.arc((x, 120, x + 40, 240), 200, 330, fill=(246, 221, 193, 170), width=6)

    add_noise(base, 10)
    add_vignette(base, 120, 100)
    return base


def draw_cappuccino() -> Image.Image:
    base = gradient((960, 600), (44, 27, 20), (104, 63, 41))
    add_glow(base, (150, 110, 470, 430), (246, 221, 193), alpha=70, blur=90)
    add_glow(base, (550, 150, 890, 480), (213, 154, 99), alpha=45, blur=80)
    d = ImageDraw.Draw(base)

    shadowed_round_rect(base, (86, 392, 874, 544), 30, (35, 22, 17, 245), outline=(246, 221, 193, 18), width=1)
    shadowed_ellipse(base, (250, 220, 650, 510), (246, 221, 193, 235), shadow_offset=(12, 18), shadow_alpha=100, blur=22, outline=(217, 198, 184, 200), width=2)
    shadowed_round_rect(base, (300, 170, 590, 430), 56, (246, 221, 193, 245), shadow_offset=(14, 18), shadow_alpha=110, blur=24, outline=(217, 198, 184, 220), width=2)
    d.ellipse((355, 214, 545, 300), fill=(246, 221, 193, 255))
    d.ellipse((375, 230, 525, 286), fill=(102, 62, 42, 190))
    # Latte art heart
    d.pieslice((410, 236, 490, 312), 200, 340, fill=(246, 221, 193, 255))
    d.polygon([(450, 302), (405, 258), (495, 258)], fill=(246, 221, 193, 255))
    d.ellipse((415, 240, 445, 270), fill=(246, 221, 193, 255))
    d.ellipse((465, 240, 495, 270), fill=(246, 221, 193, 255))
    d.arc((560, 240, 630, 330), 270, 90, fill=(246, 221, 193, 255), width=10)
    # Foam ring and cinnamon sprinkle
    d.ellipse((388, 220, 512, 314), outline=(213, 154, 99, 180), width=4)
    for x in range(380, 520, 14):
        d.point((x, 184 + ((x // 14) % 3)), fill=(213, 154, 99, 220))

    add_noise(base, 10)
    add_vignette(base, 125, 100)
    return base


def draw_v60() -> Image.Image:
    base = gradient((960, 600), (31, 20, 15), (81, 48, 33))
    add_glow(base, (120, 100, 360, 380), (213, 154, 99), alpha=80, blur=85)
    add_glow(base, (560, 160, 900, 500), (246, 221, 193), alpha=35, blur=90)
    d = ImageDraw.Draw(base)

    shadowed_round_rect(base, (90, 396, 870, 544), 28, (34, 22, 17, 248), outline=(246, 221, 193, 18), width=1)
    # Stand and dripper
    d.line((478, 148, 478, 286), fill=(246, 221, 193, 210), width=8)
    d.line((430, 286, 526, 286), fill=(246, 221, 193, 180), width=6)
    shadowed_round_rect(base, (390, 120, 570, 250), 24, (246, 221, 193, 235), shadow_offset=(12, 14), shadow_alpha=100, blur=20, outline=(217, 198, 184, 210), width=2)
    d.polygon([(420, 150), (540, 150), (490, 230), (470, 230)], fill=(246, 221, 193, 255))
    d.polygon([(430, 162), (530, 162), (486, 218), (474, 218)], fill=(82, 50, 34, 255))
    d.polygon([(448, 172), (512, 172), (484, 206), (476, 206)], fill=(110, 68, 45, 255))
    # Coffee stream
    d.line((486, 230, 486, 344), fill=(213, 154, 99, 220), width=8)
    d.line((488, 230, 498, 344), fill=(246, 221, 193, 120), width=2)
    # Mug
    shadowed_round_rect(base, (412, 332, 560, 480), 28, (246, 221, 193, 242), shadow_offset=(12, 16), shadow_alpha=90, blur=20, outline=(217, 198, 184, 210), width=2)
    d.ellipse((560, 362, 626, 446), outline=(246, 221, 193, 220), width=10)
    d.ellipse((438, 354, 534, 440), fill=(42, 26, 18, 255))
    d.arc((558, 370, 624, 438), 270, 90, fill=(246, 221, 193, 220), width=8)
    # Table accent
    d.line((120, 520, 840, 520), fill=(213, 154, 99, 120), width=4)

    add_noise(base, 10)
    add_vignette(base, 120, 100)
    return base


def draw_coldbrew() -> Image.Image:
    base = gradient((960, 600), (30, 45, 53), (74, 98, 108))
    add_glow(base, (120, 90, 380, 360), (246, 221, 193), alpha=40, blur=80)
    add_glow(base, (520, 150, 900, 520), (213, 154, 99), alpha=40, blur=90)
    d = ImageDraw.Draw(base)

    shadowed_round_rect(base, (80, 390, 880, 544), 30, (22, 34, 40, 250), outline=(246, 221, 193, 18), width=1)
    shadowed_round_rect(base, (330, 140, 620, 500), 40, (232, 244, 247, 34), shadow_offset=(12, 16), shadow_alpha=100, blur=20, outline=(246, 221, 193, 160), width=2)
    shadowed_round_rect(base, (362, 172, 588, 460), 32, (22, 34, 40, 210), shadow_offset=(0, 0), shadow_alpha=0, blur=0, outline=(246, 221, 193, 50), width=1)
    # Liquid
    shadowed_round_rect(base, (375, 230, 575, 448), 28, (72, 48, 34, 220), shadow_offset=(0, 0), shadow_alpha=0, blur=0)
    d.rectangle((375, 230, 575, 268), fill=(246, 221, 193, 100))
    # Ice cubes
    for box in ((392, 270, 452, 330), (454, 255, 514, 315), (510, 292, 560, 342)):
        d.rounded_rectangle(box, radius=12, fill=(232, 244, 247, 140), outline=(246, 221, 193, 120), width=2)
    # Bubbles
    for x, y, r in ((420, 360, 8), (458, 340, 6), (495, 378, 9), (528, 322, 7), (548, 360, 6)):
        d.ellipse((x - r, y - r, x + r, y + r), outline=(246, 221, 193, 180), width=2)
    # Citrus slice
    d.ellipse((640, 232, 742, 334), fill=(246, 221, 193, 230), outline=(213, 154, 99, 210), width=6)
    d.ellipse((661, 253, 721, 313), fill=(255, 255, 255, 0), outline=(213, 154, 99, 160), width=4)
    d.line((691, 226, 691, 196), fill=(246, 221, 193, 200), width=5)
    d.line((676, 212, 706, 212), fill=(246, 221, 193, 200), width=5)
    d.line((680, 206, 702, 228), fill=(246, 221, 193, 200), width=5)

    add_noise(base, 10)
    add_vignette(base, 115, 100)
    return base


def croissant_shape(draw: ImageDraw.ImageDraw, center: tuple[int, int], scale: float, fill: tuple[int, int, int, int]) -> None:
    cx, cy = center
    pts = [
        (cx - int(150 * scale), cy + int(10 * scale)),
        (cx - int(100 * scale), cy - int(70 * scale)),
        (cx - int(20 * scale), cy - int(100 * scale)),
        (cx + int(70 * scale), cy - int(70 * scale)),
        (cx + int(140 * scale), cy - int(10 * scale)),
        (cx + int(120 * scale), cy + int(55 * scale)),
        (cx + int(20 * scale), cy + int(90 * scale)),
        (cx - int(80 * scale), cy + int(70 * scale)),
    ]
    draw.polygon(pts, fill=fill)
    # inner cutout
    inner = [
        (cx - int(90 * scale), cy + int(10 * scale)),
        (cx - int(55 * scale), cy - int(38 * scale)),
        (cx + int(10 * scale), cy - int(60 * scale)),
        (cx + int(78 * scale), cy - int(38 * scale)),
        (cx + int(105 * scale), cy + int(8 * scale)),
        (cx + int(88 * scale), cy + int(42 * scale)),
        (cx + int(8 * scale), cy + int(65 * scale)),
        (cx - int(52 * scale), cy + int(48 * scale)),
    ]
    draw.polygon(inner, fill=(0, 0, 0, 0))


def draw_croissant() -> Image.Image:
    base = gradient((960, 600), (68, 40, 26), (138, 84, 48))
    add_glow(base, (130, 110, 450, 390), (246, 221, 193), alpha=45, blur=90)
    add_glow(base, (520, 180, 900, 520), (213, 154, 99), alpha=55, blur=95)
    d = ImageDraw.Draw(base)

    shadowed_round_rect(base, (80, 400, 880, 544), 30, (34, 22, 17, 248), outline=(246, 221, 193, 18), width=1)
    shadowed_ellipse(base, (170, 260, 790, 520), (34, 22, 17, 90), shadow_offset=(0, 0), shadow_alpha=0, blur=0)
    shadowed_ellipse(base, (250, 200, 690, 470), (246, 221, 193, 220), shadow_offset=(0, 0), shadow_alpha=0, blur=0, outline=(246, 221, 193, 100), width=2)
    shadowed_ellipse(base, (280, 220, 660, 440), (225, 157, 89, 255), shadow_offset=(12, 16), shadow_alpha=100, blur=20, outline=(246, 221, 193, 60), width=1)
    croissant_shape(d, (470, 320), 1.08, (225, 157, 89, 255))
    croissant_shape(d, (450, 312), 0.92, (241, 191, 120, 255))
    # Layers and crumbs
    for offset in range(-40, 90, 30):
        d.arc((340 + offset, 242, 610 + offset, 410), 200, 345, fill=(138, 84, 48, 120), width=8)
    for x, y in ((250, 470), (290, 500), (330, 486), (710, 474), (760, 504)):
        d.ellipse((x, y, x + 10, y + 10), fill=(246, 221, 193, 180))

    add_noise(base, 10)
    add_vignette(base, 120, 100)
    return base


def draw_cheesecake() -> Image.Image:
    base = gradient((960, 600), (59, 34, 47), (122, 74, 44))
    add_glow(base, (120, 120, 420, 420), (213, 154, 99), alpha=45, blur=85)
    add_glow(base, (540, 170, 900, 500), (246, 221, 193), alpha=35, blur=90)
    d = ImageDraw.Draw(base)

    shadowed_round_rect(base, (80, 392, 880, 544), 30, (34, 22, 17, 248), outline=(246, 221, 193, 18), width=1)
    shadowed_ellipse(base, (220, 230, 700, 500), (246, 221, 193, 228), shadow_offset=(12, 16), shadow_alpha=95, blur=20, outline=(217, 198, 184, 200), width=2)
    # Slice
    d.polygon([(350, 210), (575, 210), (650, 402), (290, 402)], fill=(246, 221, 193, 245))
    d.polygon([(370, 230), (555, 230), (610, 382), (320, 382)], fill=(244, 212, 187, 255))
    d.polygon([(388, 250), (540, 250), (585, 360), (345, 360)], fill=(255, 248, 242, 255))
    d.polygon([(350, 210), (575, 210), (650, 402), (290, 402)], outline=(217, 198, 184, 220), width=2)
    # Berry topping
    for x, y, r in ((430, 260, 16), (470, 238, 18), (520, 276, 17), (560, 258, 15)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=(159, 47, 77, 255))
    d.arc((338, 198, 644, 390), 220, 340, fill=(159, 47, 77, 180), width=8)
    # Sauce
    for offset in (0, 18, 34, 52):
        d.line((360 + offset, 308, 610 - offset, 296), fill=(159, 47, 77, 160), width=6)
    # Plate highlights
    d.ellipse((250, 280, 690, 520), outline=(246, 221, 193, 120), width=5)
    add_noise(base, 10)
    add_vignette(base, 120, 100)
    return base


def draw_brunch() -> Image.Image:
    base = gradient((960, 600), (49, 30, 22), (94, 56, 39))
    add_glow(base, (120, 100, 390, 390), (246, 221, 193), alpha=40, blur=85)
    add_glow(base, (530, 150, 900, 520), (213, 154, 99), alpha=45, blur=90)
    d = ImageDraw.Draw(base)

    shadowed_round_rect(base, (80, 392, 880, 544), 30, (34, 22, 17, 248), outline=(246, 221, 193, 18), width=1)
    shadowed_ellipse(base, (200, 170, 760, 520), (246, 221, 193, 235), shadow_offset=(12, 16), shadow_alpha=95, blur=20, outline=(217, 198, 184, 210), width=2)
    shadowed_ellipse(base, (240, 210, 720, 500), (255, 248, 242, 255), shadow_offset=(0, 0), shadow_alpha=0, blur=0)
    # Eggs
    d.ellipse((350, 246, 430, 326), fill=(255, 248, 242, 255))
    d.ellipse((382, 272, 406, 296), fill=(213, 154, 99, 255))
    d.ellipse((448, 246, 528, 326), fill=(255, 248, 242, 255))
    d.ellipse((480, 272, 504, 296), fill=(213, 154, 99, 255))
    # Toast and avocado
    d.rounded_rectangle((282, 258, 338, 336), radius=14, fill=(183, 116, 63, 255))
    d.rounded_rectangle((540, 258, 596, 336), radius=14, fill=(183, 116, 63, 255))
    d.arc((274, 248, 346, 346), 0, 360, fill=(138, 84, 48, 140), width=3)
    d.arc((532, 248, 604, 346), 0, 360, fill=(138, 84, 48, 140), width=3)
    d.rounded_rectangle((286, 266, 332, 326), radius=16, fill=(106, 151, 84, 255))
    d.rounded_rectangle((544, 266, 590, 326), radius=16, fill=(106, 151, 84, 255))
    # Coffee cup
    shadowed_round_rect(base, (650, 210, 770, 360), 24, (246, 221, 193, 242), shadow_offset=(10, 12), shadow_alpha=80, blur=18, outline=(217, 198, 184, 210), width=2)
    d.ellipse((770, 245, 830, 320), outline=(246, 221, 193, 220), width=10)
    d.ellipse((672, 224, 748, 292), fill=(40, 24, 18, 255))
    d.arc((768, 252, 828, 316), 270, 90, fill=(246, 221, 193, 220), width=8)
    # Cutlery lines
    d.line((250, 366, 620, 366), fill=(213, 154, 99, 150), width=5)
    d.line((250, 378, 620, 378), fill=(246, 221, 193, 70), width=3)

    add_noise(base, 10)
    add_vignette(base, 120, 100)
    return base


def save(image: Image.Image, name: str) -> None:
    path = IMG_DIR / name
    image.save(path, format="PNG", optimize=True)
    print(f"saved {path}")


def main() -> None:
    IMG_DIR.mkdir(parents=True, exist_ok=True)

    assets = [
        ("hero-cafe.png", draw_hero()),
        ("item-espresso.png", draw_espresso()),
        ("item-cappuccino.png", draw_cappuccino()),
        ("item-v60.png", draw_v60()),
        ("item-coldbrew.png", draw_coldbrew()),
        ("item-croissant.png", draw_croissant()),
        ("item-cheesecake.png", draw_cheesecake()),
        ("item-brunch.png", draw_brunch()),
    ]

    for name, image in assets:
        save(image, name)


if __name__ == "__main__":
    main()
