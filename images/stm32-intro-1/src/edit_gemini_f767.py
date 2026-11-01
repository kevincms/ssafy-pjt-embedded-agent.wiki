#!/usr/bin/env python3
"""Correct the Gemini-generated NUCLEO-F767ZI image against UM1974 (MB1137) facts.

Fixes: fake silkscreen text, single-row Zio headers -> 2-row (CN7 2x10, CN8 2x8,
CN9 2x15, CN10 2x17), LED order (left->right LD3 red, LD2 blue, LD1 green),
HC-49 crystal -> small X2 (32.768 kHz) below-left of the MCU, button labels.
Usage: python -I edit_gemini_f767.py <gemini.png> <out.png> [--debug]
Coordinates are pixels of the 1696x2528 Gemini image.
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

INK = (40, 90, 125)
FONT = '/mnt/c/Windows/Fonts/ARIALN.TTF'
FONTB = '/mnt/c/Windows/Fonts/ARIALNB.TTF'

# regions to repaint with board colour (x0, y0, x1, y1)
ERASE = [
    (328, 820, 380, 900),      # OVE / BG
    (346, 935, 490, 1458),     # left upper: old header + labels
    (328, 1462, 492, 2140),    # left lower: old header + labels + GN/BS
    (1210, 790, 1374, 1458),   # right upper
    (1216, 1458, 1374, 2142),  # right lower
    (700, 802, 1000, 846),     # LED labels GEN / LIV / RED
    # fake pin numbers around the MCU (5th value = small feather, keeps clear of the pins)
    (632, 960, 672, 995, 3), (893, 958, 942, 995, 3), (1028, 958, 1100, 995, 3),
    (538, 1056, 572, 1114, 3), (1128, 1056, 1162, 1114, 3),
    (538, 1450, 572, 1508, 3), (1128, 1438, 1164, 1496, 3),
    (1028, 1563, 1068, 1602, 3), (630, 1563, 674, 1597, 3),
    # HC-49 crystal, pads, cap below; label C24
    (708, 1622, 1004, 1760), (903, 1598, 960, 1630),
    # RJ45 labels, button labels
    (893, 1858, 997, 1898), (1037, 1858, 1131, 1898),
    (378, 2130, 434, 2172), (1282, 2130, 1332, 2172),
]

PITCH = 39
HEADERS = {           # name: (x_center, y_top, rows)
    'CN7': (1312, 778, 10),
    'CN10': (1312, 1190, 17),
    'CN8': (392, 915, 8),
    'CN9': (392, 1268, 15),
}

LEDS = [(745, 'red'), (850, None), (955, 'green')]  # recolour left/right LEDs
LED_Y = (722, 800)


def header_box(xc, y0, rows):
    w = 2 * PITCH + 22
    return (xc - w / 2, y0 - 8, xc + w / 2, y0 + rows * PITCH + 8)


def draw_header(d, xc, y0, rows):
    x0, ya, x1, yb = header_box(xc, y0, rows)
    d.rounded_rectangle([x0 + 3, ya + 4, x1 + 3, yb + 4], radius=6, fill=(205, 207, 212))  # soft shadow
    d.rounded_rectangle([x0, ya, x1, yb], radius=6, fill=(26, 26, 28), outline=(10, 10, 10), width=2)
    d.line([(x0 + 4, ya + 4), (x1 - 4, ya + 4)], fill=(70, 70, 74), width=2)
    for r in range(rows):
        for c in (-1, 1):
            cx, cy = xc + c * PITCH / 2, y0 + PITCH / 2 + r * PITCH
            s = 10
            d.rectangle([cx - s - 2, cy - s - 2, cx + s + 2, cy + s + 2], fill=(44, 44, 48))
            d.rectangle([cx - s, cy - s, cx + s, cy + s], fill=(6, 6, 8))


def board_fill(arr, box, rng, e=10, feather=10):
    """Paint box with board colour (from pixels just above/below), fading into the
    surroundings over `feather` px so cut traces do not end abruptly."""
    x0, y0, x1, y1 = box
    h, w, _ = arr.shape

    def board(strip):
        px = strip.reshape(-1, 3).astype(float)
        lum = px.sum(1)
        lo, hi = np.percentile(lum, 30), np.percentile(lum, 92)
        return np.median(px[(lum >= lo) & (lum <= hi)], 0)

    top = board(arr[max(0, y0 - e):y0, max(0, x0 - e):min(w, x1 + e)])
    bot = board(arr[y1:min(h, y1 + e), max(0, x0 - e):min(w, x1 + e)])
    X0, Y0 = max(0, x0 - feather), max(0, y0 - feather)
    X1, Y1 = min(w, x1 + feather), min(h, y1 + feather)
    yy, xx = np.mgrid[Y0:Y1, X0:X1]
    t = np.clip((yy - y0) / max(1, y1 - y0), 0, 1)[..., None]
    colour = top * (1 - t) + bot * t + rng.normal(0, 1.2, (Y1 - Y0, X1 - X0, 1))
    dx = np.maximum(np.maximum(x0 - xx, xx - (x1 - 1)), 0)
    dy = np.maximum(np.maximum(y0 - yy, yy - (y1 - 1)), 0)
    alpha = np.clip(1 - np.maximum(dx, dy) / feather, 0, 1)[..., None]
    region = arr[Y0:Y1, X0:X1].astype(float)
    arr[Y0:Y1, X0:X1] = np.clip(region * (1 - alpha) + colour * alpha, 0, 255).astype(np.uint8)


def recolour_leds(im):
    hsv = np.asarray(im.convert('HSV')).copy()
    for xc, target in LEDS:
        if not target:
            continue
        x0, x1 = xc - 34, xc + 34
        y0, y1 = LED_Y
        reg = hsv[y0:y1, x0:x1]
        h, sat, val = reg[..., 0].astype(int), reg[..., 1], reg[..., 2]
        src_hue = ((h > 55) & (h < 115)) if target == 'red' else ((h < 22) | (h > 232))
        m = src_hue & (sat > 60) & (val > 60)
        reg[..., 0][m] = 0 if target == 'red' else 85
        reg[..., 1][m] = np.maximum(sat[m], 170)
        hsv[y0:y1, x0:x1] = reg
    return Image.fromarray(hsv, 'HSV').convert('RGB')


def main(src, out, debug=False):
    im = Image.open(src).convert('RGB')
    if debug:
        d = ImageDraw.Draw(im)
        for b in ERASE:
            d.rectangle(b[:4], outline=(255, 0, 0), width=3)
        for xc, y0, rows in HEADERS.values():
            d.rectangle(header_box(xc, y0, rows), outline=(0, 200, 0), width=3)
        im.save(out)
        return
    arr = np.asarray(im).copy()
    rng = np.random.default_rng(7)
    for b in ERASE:
        board_fill(arr, b[:4], rng, feather=b[4] if len(b) > 4 else 10)
    im = recolour_leds(Image.fromarray(arr))
    d = ImageDraw.Draw(im)
    for xc, y0, rows in HEADERS.values():
        draw_header(d, xc, y0, rows)
    fl, fb = ImageFont.truetype(FONT, 30), ImageFont.truetype(FONTB, 30)
    for (xc, _), name in zip(LEDS, ('LD3', 'LD2', 'LD1')):
        d.text((xc, 826), name, font=fl, fill=INK, anchor='mm')
    # X2: small 32.768 kHz SMD crystal below-left of the MCU
    d.rectangle([628, 1598, 704, 1630], fill=(205, 205, 200), outline=(120, 120, 118), width=2)
    d.rectangle([618, 1600, 630, 1628], fill=(180, 172, 150))
    d.rectangle([702, 1600, 714, 1628], fill=(180, 172, 150))
    d.text((604, 1614), 'X2', font=fl, fill=INK, anchor='rm')
    d.text((405, 2151), 'USER', font=fb, fill=INK, anchor='mm')
    d.text((1307, 2151), 'RESET', font=fb, fill=INK, anchor='mm')
    im.save(out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], '--debug' in sys.argv)
