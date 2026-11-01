#!/usr/bin/env python3
"""STM32 입문 1편 2장 그림: 구조도 + 실제 보드 사진.

Layout A (한 장 + 화살표) only — B (번호) was dropped 2026-11-01.
Usage: python -I make_stm32_figures.py f103|f767 <board image> <out_dir>
f767 board image = output of edit_gemini_f767.py (AI-generated, corrected).
Photo = Wikimedia Commons "Embedded World 2016, Stm32 Nucleo.jpg" (CC0, Ordercrazy),
1920 px wide thumbnail. Part boxes below are in that image's pixel coordinates.
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SS = 2  # supersampling factor; final image = design size
FR = '/mnt/c/Windows/Fonts/NotoSansKR-Regular.ttf'
FB = '/mnt/c/Windows/Fonts/NotoSansKR-Bold.ttf'
_fonts = {}


def F(size, bold=False):
    key = (size, bold)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(FB if bold else FR, int(round(size * SS)))
    return _fonts[key]


def P(v):
    return int(round(v * SS))


# ---- palette -------------------------------------------------------------
INK = '#222222'
MUTED = '#666666'
CORE_FILL, CORE_LINE, CORE_INK = '#EAF2FB', '#3B6EA8', '#2A4F7A'
AHB_FILL, APB2_FILL, APB1_FILL = '#1F3A60', '#35618F', '#5B84B1'
WIRE = '#555555'
C = {1: '#D62828', 2: '#7B2CBF', 3: '#00897B', 4: '#1565C0', 5: '#E07B00'}
RCC_FILL, RCC_INK = '#FFF3E0', '#8A4B00'


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.im = Image.new('RGB', (P(w), P(h)), 'white')
        self.d = ImageDraw.Draw(self.im)

    def rect(self, box, fill=None, outline=None, width=2, r=12):
        x0, y0, x1, y1 = box
        self.d.rounded_rectangle([P(x0), P(y0), P(x1), P(y1)], radius=P(r), fill=fill,
                                 outline=outline, width=P(width) if outline else 0)

    def line(self, pts, fill, width=3):
        self.d.line([(P(x), P(y)) for x, y in pts], fill=fill, width=P(width), joint='curve')

    def text(self, xy, s, size=26, bold=False, fill=INK, anchor='la'):
        self.d.text((P(xy[0]), P(xy[1])), s, font=F(size, bold), fill=fill, anchor=anchor)

    def tsize(self, s, size, bold=False):
        b = self.d.textbbox((0, 0), s, font=F(size, bold), anchor='la')
        return (b[2] - b[0]) / SS, (b[3] - b[1]) / SS

    def ctext(self, box, lines, fill=INK):
        """lines = [(text, size, bold), ...] centred in box."""
        x0, y0, x1, y1 = box
        hs = [size * 1.38 for _, size, _ in lines]
        y = (y0 + y1) / 2 - sum(hs) / 2
        for (s, size, bold), h in zip(lines, hs):
            self.text(((x0 + x1) / 2, y + h / 2), s, size, bold, fill, anchor='mm')
            y += h

    def dotted(self, p0, p1, fill, width=3, dash=9, gap=7):
        (x0, y0), (x1, y1) = p0, p1
        length = math.hypot(x1 - x0, y1 - y0)
        t = 0.0
        while t < length:
            t1 = min(t + dash, length)
            a = (x0 + (x1 - x0) * t / length, y0 + (y1 - y0) * t / length)
            b = (x0 + (x1 - x0) * t1 / length, y0 + (y1 - y0) * t1 / length)
            self.line([a, b], fill, width)
            t = t1 + gap

    def _head(self, p_from, p_to, color, size):
        (x0, y0), (x1, y1) = p_from, p_to
        ang = math.atan2(y1 - y0, x1 - x0)
        back = (x1 - size * math.cos(ang), y1 - size * math.sin(ang))
        nx, ny = -math.sin(ang), math.cos(ang)
        hw = size * 0.55
        pts = [(x1, y1), (back[0] + nx * hw, back[1] + ny * hw), (back[0] - nx * hw, back[1] - ny * hw)]
        self.d.polygon([(P(x), P(y)) for x, y in pts], fill=color)

    def arrow(self, pts, color, width=5, head=22, halo=4, heads=None):
        """Orthogonal polyline with white halo. heads = list of (from, to) for extra tips."""
        tips = [(pts[-2], pts[-1])] + (heads or [])
        self.line(pts, 'white', width + 2 * halo)
        for a, b in tips:
            self._head(a, b, 'white', head + 2.4 * halo)
        self.line(pts, color, width)
        for a, b in tips:
            self._head(a, b, color, head)

    def badge(self, cx, cy, n, color, r=21):
        self.d.ellipse([P(cx - r - 4), P(cy - r - 4), P(cx + r + 4), P(cy + r + 4)], fill='white')
        self.d.ellipse([P(cx - r), P(cy - r), P(cx + r), P(cy + r)], fill=color)
        self.text((cx, cy + 1), str(n), int(r * 1.3), True, 'white', anchor='mm')

    def pill(self, x, y, s, color, size=23, align='l'):
        """Label with white background; (x, y) = left-middle (align l) or right-middle (r).
        s may contain '\\n' for several lines."""
        lines = s.split('\n')
        w = max(self.tsize(t, size, True)[0] for t in lines)
        lh = size * 1.3
        px, py = 11, 7
        bw, bh = w + 2 * px, lh * len(lines) + 2 * py
        x0 = x if align == 'l' else (x - bw if align == 'r' else x - bw / 2)
        box = (x0, y - bh / 2, x0 + bw, y + bh / 2)
        self.rect(box, fill='white', outline=color, width=3, r=10)
        for i, t in enumerate(lines):
            ty = y - lh * (len(lines) - 1) / 2 + i * lh
            self.text(((box[0] + box[2]) / 2, ty), t, size, True, color, anchor='mm')
        return box

    def outline(self, box, color, width=5, r=10):
        self.rect(box, outline='white', width=width + 6, r=r)
        self.rect(box, outline=color, width=width, r=r)

    def save(self, path):
        self.im.resize((P(self.w) // SS, P(self.h) // SS), Image.LANCZOS).save(path, optimize=True)


# ---- photo -----------------------------------------------------------------
CROP = (40, 40, 1800, 2150)          # board incl. USB and header pins
PHOTO_XY, PHOTO_W = (990, 150), 770  # design coords
PARTS = {                            # original-photo pixel boxes (x0, y0, x1, y1)
    'chip': (700, 1352, 1004, 1684),
    'stlink': (92, 132, 1780, 706),
    'b1': (606, 762, 796, 930),
    'hdrD': (1474, 884, 1578, 2108),  # right Arduino header (D0~D15)
    'ld2': (1110, 1140, 1192, 1182),
    'hdrA': (248, 1606, 392, 2050),
    'x2': (466, 1792, 694, 1908),
}


def photo_scale():
    return PHOTO_W / (CROP[2] - CROP[0])


def ph(ox, oy):
    s = photo_scale()
    return PHOTO_XY[0] + (ox - CROP[0]) * s, PHOTO_XY[1] + (oy - CROP[1]) * s


def pbox(name, pad=0):
    x0, y0, x1, y1 = PARTS[name]
    a, b = ph(x0, y0)
    c, d = ph(x1, y1)
    return (a - pad, b - pad, c + pad, d + pad)


def paste_photo(cv, src):
    im = Image.open(src).convert('RGB').crop(CROP)
    s = photo_scale()
    w, h = PHOTO_W, (CROP[3] - CROP[1]) * s
    im = im.resize((P(w), P(h)), Image.LANCZOS)
    cv.im.paste(im, (P(PHOTO_XY[0]), P(PHOTO_XY[1])))
    return h


# ---- diagram (F103RB) ------------------------------------------------------
def draw_diagram(cv):
    B = {}
    B['mcu'] = (40, 150, 820, 1075)
    cv.rect(B['mcu'], fill='#F7F8FA', outline=C[1], width=4, r=18)
    cv.text((64, 162), 'STM32F103RB 칩 (MCU) · ST가 설계', 29, True, C[1])

    B['core'] = (95, 212, 795, 398)
    cv.rect(B['core'], fill=CORE_FILL, outline=CORE_LINE, width=3, r=14)
    cv.text((115, 220), 'Cortex-M3 코어 · ARM이 설계', 26, True, CORE_INK)
    B['cpu'] = (115, 264, 320, 382)
    B['nvic'] = (340, 264, 545, 382)
    B['dbg'] = (565, 264, 775, 382)
    cv.line([(320, 323), (340, 323)], CORE_LINE, 3)
    cv.rect(B['cpu'], fill='white', outline=CORE_LINE, width=2, r=10)
    cv.ctext(B['cpu'], [('CPU', 28, True), ('명령 실행·계산', 22, False)])
    cv.rect(B['nvic'], fill='white', outline=CORE_LINE, width=2, r=10)
    cv.ctext(B['nvic'], [('NVIC', 28, True), ('인터럽트 관리', 22, False)])
    cv.rect(B['dbg'], fill='white', outline=C[2], width=4, r=10)
    cv.ctext(B['dbg'], [('디버그 회로', 26, True), ('SWD · JTAG', 22, False)])

    B['ahb'] = (95, 432, 795, 480)
    B['mem'] = (95, 516, 420, 646)
    B['bridge'] = (450, 516, 795, 646)
    B['apb1'] = (95, 686, 420, 732)
    B['apb2'] = (450, 686, 795, 732)
    B['rcc'] = (95, 1000, 795, 1056)

    # clock rail (dotted) behind the bars
    rail = C[5]
    cv.dotted((95, 1028), (66, 1028), rail, 3)
    cv.dotted((66, 1028), (66, 456), rail, 3)
    cv.dotted((66, 456), (95, 456), rail, 3)
    cv.dotted((66, 709), (452, 709), rail, 3)

    # wires
    cv.line([(217, 382), (217, 432)], WIRE, 4)
    cv.line([(257, 480), (257, 516)], WIRE, 4)
    cv.line([(622, 480), (622, 516)], WIRE, 4)
    cv.line([(622, 646), (622, 686)], WIRE, 4)
    cv.line([(520, 646), (520, 664), (257, 664), (257, 686)], WIRE, 4)

    cv.rect(B['ahb'], fill=AHB_FILL, r=8)
    cv.ctext(B['ahb'], [('AHB 버스 · 최대 72 MHz', 24, True)], fill='white')
    cv.rect(B['mem'], fill='white', outline=WIRE, width=2, r=10)
    cv.ctext(B['mem'], [('메모리', 26, True), ('Flash 128 KB = 펌웨어', 21, False),
                        ('SRAM 20 KB = 변수', 21, False)])
    cv.rect(B['bridge'], fill='white', outline=WIRE, width=2, r=10)
    cv.ctext(B['bridge'], [('AHB/APB 브리지', 26, True), ('버스 갈림길', 21, False)])
    cv.rect(B['apb1'], fill=APB1_FILL, r=8)
    cv.ctext(B['apb1'], [('APB1 · 최대 36 MHz', 23, True)], fill='white')
    cv.rect(B['apb2'], fill=APB2_FILL, r=8)
    cv.ctext(B['apb2'], [('APB2 · 최대 72 MHz', 23, True)], fill='white')

    # peripherals hanging off APB1 (left) and APB2 (right)
    rows = [(756, 816), (828, 888), (900, 960)]
    left = ['TIM2 · TIM3 · TIM4', 'USART2 · USART3', 'I2C1·2 · SPI2 · CAN · USB']
    right = [[('GPIO A~D · 핀 51개', 21, True), ('디지털 입출력', 19, False)],
             [('ADC1·2 · 아날로그 입력', 21, True)],
             [('TIM1 · USART1 · SPI1', 21, False)]]
    cv.line([(110, 732), (110, 930)], APB1_FILL, 3)
    cv.line([(465, 732), (465, 930)], APB2_FILL, 3)
    for i, (y0, y1) in enumerate(rows):
        ym = (y0 + y1) / 2
        cv.line([(110, ym), (128, ym)], APB1_FILL, 3)
        cv.line([(465, ym), (483, ym)], APB2_FILL, 3)
        bl, br = (128, y0, 420, y1), (483, y0, 795, y1)
        cv.rect(bl, fill='white', outline=APB1_FILL, width=2, r=9)
        cv.ctext(bl, [(left[i], 21, False)])
        hl = {0: C[3], 1: C[4]}.get(i)
        cv.rect(br, fill='white', outline=hl or APB2_FILL, width=4 if hl else 2, r=9)
        cv.ctext(br, right[i])
        B[f'p1_{i}'], B[f'p2_{i}'] = bl, br
    B['gpio'], B['adc'] = B['p2_0'], B['p2_1']

    cv.rect(B['rcc'], fill=RCC_FILL, outline=C[5], width=4, r=10)
    cv.ctext(B['rcc'], [('RCC · 클록 생성·분배와 리셋', 23, True)], fill=RCC_INK)
    return B


CREDIT = ('사진: NUCLEO-F411RE (NUCLEO-F103RB와 같은 보드 MB1136 rev C, 가운데 칩만 STM32F411) · '
          'Ordercrazy · CC0 · Wikimedia Commons')


def title(cv, s):
    cv.text((40, 62), s, 34, True, INK, anchor='lm')


def part_outlines(cv):
    cv.outline(pbox('chip', 4), C[1])
    cv.outline(pbox('stlink', 2), C[2], width=4, r=14)
    cv.outline(pbox('b1', 3), C[3])
    cv.outline(pbox('ld2', 6), C[3])
    cv.outline(pbox('hdrD', 3), C[3])
    cv.outline(pbox('hdrA', 3), C[4])
    cv.outline(pbox('x2', 3), C[5])


def layout_a(src, out):
    cv = Canvas(1960, 1285)
    title(cv, 'NUCLEO-F103RB: 구조도의 블록이 실제 보드의 어디에 있나')
    B = draw_diagram(cv)
    paste_photo(cv, src)
    part_outlines(cv)

    chip, st, b1, ld2, hd, hdr, x2 = (pbox(k) for k in
                                      ('chip', 'stlink', 'b1', 'ld2', 'hdrD', 'hdrA', 'x2'))
    # 1: MCU box border -> chip (row gap between GPIO and ADC keeps the gutter clear)
    y1 = (B['gpio'][3] + B['adc'][1]) / 2
    cv.arrow([(B['mcu'][2], y1), (chip[0] - 7, y1)], C[1])
    # 2: debug -> ST-LINK
    y2 = (B['dbg'][1] + B['dbg'][3]) / 2
    cv.arrow([(B['dbg'][2], y2), (st[0] - 2, y2)], C[2])
    # 3: GPIO -> D header (via the perforation strip), B1, LD2
    yg = (B['gpio'][1] + B['gpio'][3]) / 2
    yb1, yld = (b1[1] + b1[3]) / 2, (ld2[1] + ld2[3]) / 2
    lane3, ystrip = 868, (st[3] + b1[1]) / 2
    xd = (hd[0] + hd[2]) / 2
    cv.arrow([(B['gpio'][2], yg), (lane3, yg), (lane3, ystrip), (xd, ystrip), (xd, hd[1] - 4)], C[3],
             heads=[((lane3, yb1), (b1[0] - 3, yb1)), ((lane3, yld), (ld2[0] - 6, yld))])
    for yy, xe in ((yb1, b1[0] - 3), (yld, ld2[0] - 6)):
        cv.line([(lane3, yy), (xe - 12, yy)], 'white', 13)
        cv.line([(lane3, yy), (xe - 12, yy)], C[3], 5)
    # 4: ADC -> A0~A5 header
    ya = (B['adc'][1] + B['adc'][3]) / 2
    yh = (hdr[1] + hdr[3]) / 2
    lane4 = 900
    cv.arrow([(B['adc'][2], ya), (lane4, ya), (lane4, yh), (hdr[0] - 3, yh)], C[4])
    # 5: RCC -> X2 (around the photo bottom)
    yr = (B['rcc'][1] + B['rcc'][3]) / 2
    lane5, ybot = 944, 1108
    xx = (x2[0] + x2[2]) / 2
    cv.arrow([(B['rcc'][2], yr), (lane5, yr), (lane5, ybot), (xx, ybot), (xx, x2[3] + 3)], C[5])

    # labels
    cv.pill(chip[2] + 14, (chip[1] + chip[3]) / 2, 'STM32 칩(U5) = 왼쪽 그림 전체', C[1])
    cv.pill(st[0], PHOTO_XY[1] - 26, 'ST-LINK · USB(CN1) 하나로 PC 연결', C[2])
    cv.pill(b1[0] - 10, b1[3] - 4, 'B1 버튼 · PC13', C[3], align='r')
    cv.pill(ld2[0] - 14, yld - 32, 'LD2 LED · PA5', C[3], align='r')
    cv.pill(1772, hd[1] + 46, 'D0~D15\n디지털 핀\n= GPIO로\n쓰는 핀', C[3], size=22)
    cv.pill(hdr[0] - 8, yh + 36, 'A0~A5 = ADC 입력', C[4], align='r')
    cv.pill(x2[2] + 12, (x2[1] + x2[3]) / 2, 'X2 · 32.768 kHz 수정', C[5])

    cv.text((40, 1160), '화살표 = 그 블록이 보드에서 이어지는 곳 · 주황 점선 = 클록(박자)',
            22, False, MUTED, anchor='lm')
    cv.text((40, 1197), '헤더 핀 하나는 설정에 따라 GPIO(디지털)·주변장치(PWM·UART 등)·아날로그(ADC) 중 하나로 쓴다. '
            '바깥 두 줄 헤더(모르포)에는 칩 핀이 거의 다 나와 있다.', 22, False, MUTED, anchor='lm')
    cv.text((40, 1250), CREDIT, 19, False, MUTED, anchor='lm')
    cv.save(out)


# ---- F767 (NUCLEO-F767ZI, AI-generated board image corrected by edit_gemini_f767.py) ----
class Photo:
    def __init__(self, crop, xy, width, parts):
        self.crop, self.xy, self.w, self.parts = crop, xy, width, parts
        self.s = width / (crop[2] - crop[0])
        self.h = (crop[3] - crop[1]) * self.s

    def pt(self, ox, oy):
        return self.xy[0] + (ox - self.crop[0]) * self.s, self.xy[1] + (oy - self.crop[1]) * self.s

    def box(self, name, pad=0):
        x0, y0, x1, y1 = self.parts[name]
        a, b = self.pt(x0, y0)
        c, d = self.pt(x1, y1)
        return (a - pad, b - pad, c + pad, d + pad)

    def paste(self, cv, src):
        im = Image.open(src).convert('RGB').crop(self.crop)
        im = im.resize((P(self.w), P(self.h)), Image.LANCZOS)
        cv.im.paste(im, (P(self.xy[0]), P(self.xy[1])))


F767_PHOTO = Photo((170, 130, 1540, 2425), (1000, 140), 600, {
    'chip': (576, 1000, 1127, 1560),
    'stlink': (195, 188, 1512, 650),
    'leds': (705, 722, 995, 800),
    'hdrD': (1262, 770, 1362, 1861),   # CN7 + CN10 (D0~D15 side)
    'hdrA': (342, 1260, 442, 1510),    # CN9 rows 1-6 (A0~A5)
    'x2': (618, 1598, 714, 1630),
    'b1': (318, 2170, 493, 2290),
})


def draw_diagram_f767(cv):
    B = {}
    B['mcu'] = (40, 150, 820, 1015)
    cv.rect(B['mcu'], fill='#F7F8FA', outline=C[1], width=4, r=18)
    cv.text((64, 162), 'STM32F767 칩 (MCU) · ST가 설계', 29, True, C[1])

    B['core'] = (95, 205, 795, 385)
    cv.rect(B['core'], fill=CORE_FILL, outline=CORE_LINE, width=3, r=14)
    cv.text((115, 213), 'Cortex-M7 코어 · ARM이 설계', 26, True, CORE_INK)
    B['cpu'], B['nvic'], B['dbg'] = (115, 252, 320, 368), (340, 252, 545, 368), (565, 252, 775, 368)
    cv.line([(320, 310), (340, 310)], CORE_LINE, 3)
    cv.rect(B['cpu'], fill='white', outline=CORE_LINE, width=2, r=10)
    cv.ctext(B['cpu'], [('CPU', 28, True), ('명령 실행·계산', 22, False)])
    cv.rect(B['nvic'], fill='white', outline=CORE_LINE, width=2, r=10)
    cv.ctext(B['nvic'], [('NVIC', 28, True), ('인터럽트 관리', 22, False)])
    cv.rect(B['dbg'], fill='white', outline=C[2], width=4, r=10)
    cv.ctext(B['dbg'], [('디버그 회로', 26, True), ('SWD · JTAG', 22, False)])

    B['ahb'] = (95, 415, 795, 461)
    B['mem'], B['bridge'], B['gpio'] = (95, 495, 330, 605), (350, 495, 560, 605), (580, 495, 795, 605)
    B['apb1'], B['apb2'] = (95, 645, 420, 689), (450, 645, 795, 689)
    B['rcc'] = (95, 945, 795, 1000)

    rail = C[5]
    cv.dotted((95, 972), (66, 972), rail, 3)
    cv.dotted((66, 972), (66, 438), rail, 3)
    cv.dotted((66, 438), (95, 438), rail, 3)
    cv.dotted((66, 667), (452, 667), rail, 3)

    cv.line([(217, 368), (217, 415)], WIRE, 4)
    for x in (212, 455, 687):
        cv.line([(x, 461), (x, 495)], WIRE, 4)
    cv.line([(385, 605), (385, 645)], WIRE, 4)
    cv.line([(525, 605), (525, 645)], WIRE, 4)

    cv.rect(B['ahb'], fill=AHB_FILL, r=8)
    cv.ctext(B['ahb'], [('AHB1 버스 · 최대 216 MHz', 24, True)], fill='white')
    cv.rect(B['mem'], fill='white', outline=WIRE, width=2, r=10)
    cv.ctext(B['mem'], [('메모리', 25, True), ('Flash 2 MB = 펌웨어', 19, False),
                        ('SRAM 512 KB = 변수', 19, False)])
    cv.rect(B['bridge'], fill='white', outline=WIRE, width=2, r=10)
    cv.ctext(B['bridge'], [('AHB/APB 브리지', 22, True), ('버스 갈림길', 20, False)])
    cv.rect(B['gpio'], fill='white', outline=C[3], width=4, r=10)
    cv.ctext(B['gpio'], [('GPIO A~H', 22, True), ('핀 114개', 20, True), ('디지털 입출력', 19, False)])
    cv.rect(B['apb1'], fill=APB1_FILL, r=8)
    cv.ctext(B['apb1'], [('APB1 · 최대 54 MHz', 23, True)], fill='white')
    cv.rect(B['apb2'], fill=APB2_FILL, r=8)
    cv.ctext(B['apb2'], [('APB2 · 최대 108 MHz', 23, True)], fill='white')

    rows = [(705, 765), (777, 837), (849, 909)]
    left = ['TIM2~7 · TIM12~14', 'USART2·3 · UART4·5·7·8', 'I2C1~4 · SPI2·3 · CAN1~3']
    right = [[('ADC1~3 · 아날로그 입력', 21, True)], [('TIM1 · TIM8 · 고급 타이머', 21, False)],
             [('USART1·6 · SPI1·4·5·6', 21, False)]]
    cv.line([(110, 689), (110, 879)], APB1_FILL, 3)
    cv.line([(465, 689), (465, 879)], APB2_FILL, 3)
    for i, (y0, y1) in enumerate(rows):
        ym = (y0 + y1) / 2
        cv.line([(110, ym), (128, ym)], APB1_FILL, 3)
        cv.line([(465, ym), (483, ym)], APB2_FILL, 3)
        bl, br = (128, y0, 420, y1), (483, y0, 795, y1)
        cv.rect(bl, fill='white', outline=APB1_FILL, width=2, r=9)
        cv.ctext(bl, [(left[i], 20, False)])
        cv.rect(br, fill='white', outline=C[4] if i == 0 else APB2_FILL, width=4 if i == 0 else 2, r=9)
        cv.ctext(br, right[i])
    B['adc'] = (483, rows[0][0], 795, rows[0][1])

    cv.rect(B['rcc'], fill=RCC_FILL, outline=C[5], width=4, r=10)
    cv.ctext(B['rcc'], [('RCC · 클록 생성·분배와 리셋', 23, True)], fill=RCC_INK)
    return B


def layout_f767(src, out):
    ph7 = F767_PHOTO
    cv = Canvas(1820, 1300)
    title(cv, 'NUCLEO-F767ZI (강의 칩 F767): 구조도의 블록이 보드의 어디에 있나')
    B = draw_diagram_f767(cv)
    ph7.paste(cv, src)

    chip, st, leds, hd, hdr, x2, b1 = (ph7.box(k) for k in
                                       ('chip', 'stlink', 'leds', 'hdrD', 'hdrA', 'x2', 'b1'))
    cv.outline(ph7.box('chip', 4), C[1])
    cv.outline(ph7.box('stlink', 2), C[2], width=4, r=14)
    cv.outline(ph7.box('leds', 3), C[3])
    cv.outline(ph7.box('hdrD', 3), C[3])
    cv.outline(ph7.box('b1', 3), C[3])
    cv.outline(ph7.box('hdrA', 3), C[4])
    cv.outline(ph7.box('x2', 4), C[5])

    # 1: MCU border -> chip
    cv.arrow([(B['mcu'][2], 600), (chip[0] - 7, 600)], C[1])
    # 2: debug -> ST-LINK
    y2 = (B['dbg'][1] + B['dbg'][3]) / 2
    cv.arrow([(B['dbg'][2], y2), (st[0] - 2, y2)], C[2])
    # 3: GPIO -> LEDs and D-side Zio headers
    yg = (B['gpio'][1] + B['gpio'][3]) / 2
    yl = (leds[1] + leds[3]) / 2
    lane3, yh = 850, 470
    cv.arrow([(B['gpio'][2], yg), (lane3, yg), (lane3, yl), (leds[0] - 5, yl)], C[3],
             heads=[((lane3, yh), (hd[0] - 5, yh))])
    cv.line([(lane3, yh), (hd[0] - 5 - 12, yh)], 'white', 13)
    cv.line([(lane3, yh), (hd[0] - 5 - 12, yh)], C[3], 5)
    # 4: ADC -> A0~A5 (straight)
    ya = (B['adc'][1] + B['adc'][3]) / 2
    cv.arrow([(B['adc'][2], ya), (hdr[0] - 5, ya)], C[4])
    # 5: RCC -> X2
    yr = (B['rcc'][1] + B['rcc'][3]) / 2
    yx = (x2[1] + x2[3]) / 2
    cv.arrow([(B['rcc'][2], yr), (900, yr), (900, yx), (x2[0] - 6, yx)], C[5])

    cv.pill(st[0], ph7.xy[1] - 26, 'ST-LINK · USB(CN1) 하나로 PC 연결', C[2])
    cv.pill(leds[0] - 8, yl - 30, 'LD1~3 LED · PB0·PB7·PB14', C[3], align='r')
    cv.pill(ph7.xy[0] + ph7.w + 12, hd[1] + 120, 'D0~D15\n디지털 핀\n= GPIO로\n쓰는 핀', C[3], size=22)
    cv.pill((chip[0] + chip[2]) / 2, chip[3] - 30, '칩(U8) = 왼쪽 그림 전체', C[1], align='c')
    cv.pill(hdr[0] - 8, ya - 36, 'A0~A5 = ADC 입력', C[4], align='r')
    cv.pill(x2[2] + 10, yx, 'X2 · 32.768 kHz', C[5])
    cv.pill(b1[0] - 8, (b1[1] + b1[3]) / 2, 'B1 버튼 · PC13 (GPIO 입력)', C[3], align='r')

    cv.text((40, 1178), '화살표 = 그 블록이 보드에서 이어지는 곳 · 주황 점선 = 클록(박자) · '
            '아래 큰 커넥터는 이더넷(RJ45)으로 이 그림에서는 다루지 않는다', 22, False, MUTED, anchor='lm')
    cv.text((40, 1215), 'F767은 GPIO가 AHB1(216 MHz)에 바로 붙는다(F103은 APB2). '
            '헤더 핀 하나는 설정에 따라 GPIO·주변장치·아날로그 중 하나로 쓴다.', 22, False, MUTED, anchor='lm')
    cv.text((40, 1262), '보드 그림: Google Gemini로 생성한 뒤 ST UM1974 기준으로 헤더·LED·수정·글자를 고친 그림 · '
            '실물 사진 아님 · 작은 부품과 일부 글자는 실제와 다름', 19, False, MUTED, anchor='lm')
    cv.save(out)


if __name__ == '__main__':
    which, src, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    if which == 'f103':
        layout_a(src, os.path.join(outdir, 'f103rb-board-map.png'))
    elif which == 'f767':
        layout_f767(src, os.path.join(outdir, 'f767zi-board-map.png'))
    else:
        sys.exit('usage: make_stm32_figures.py f103|f767 <board image> <out_dir>')
    print('ok')
