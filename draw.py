#!/usr/bin/env python3
"""draw.py — news-image-20261126, "The World in One Day", Thu 26 Nov 2026.

Draws the one-page news atlas (1024x1024) with PIL and writes entry.png
beside this file. Frozen atlas layout: masthead with the date as the
biggest type, a six-number KPI strip, a counted region bar, three large
pictured leads, twelve small pictured panels, a numbered pin map, a
22-line digest, a DATE CHECK strip and a certainty key in the footer.

Every story is dated Thursday 26 November 2026 (see SOURCES.md). The
script never truncates text silently: anything that does not fit is
collected in WARNINGS and printed at the end; a clean build prints none.
"""

import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
M = 18  # page margin
PAPER = (246, 241, 231)
INK = (26, 26, 24)
NAVY = (22, 50, 79)
RED = (176, 42, 33)
MUTED = (107, 100, 85)
LINE = (201, 192, 171)
PANEL_BG = (252, 249, 242)

FONT_DIR = "/usr/share/fonts/truetype/noto"
SERIF_BLACK = f"{FONT_DIR}/NotoSerif-Black.ttf"
SERIF_BOLD = f"{FONT_DIR}/NotoSerif-Bold.ttf"
SANS_BOLD = f"{FONT_DIR}/NotoSans-Bold.ttf"
SANS_SEMI = f"{FONT_DIR}/NotoSans-SemiBold.ttf"
SANS = f"{FONT_DIR}/NotoSans-Regular.ttf"

_cache: dict = {}


def F(path: str, size: int) -> ImageFont.FreeTypeFont:
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


WARNINGS: list[str] = []


def tw(d: ImageDraw.ImageDraw, s: str, font) -> float:
    return d.textlength(s, font=font)


def warn(msg: str) -> None:
    WARNINGS.append(msg)


def put(d, xy, s, font, fill=INK, anchor="la"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)
    return d.textlength(s, font=font)


def center(d, cx, y, s, font, fill=INK):
    d.text((cx, y), s, font=font, fill=fill, anchor="ma")
    return d.textlength(s, font=font)


def fit_or_warn(d, s, font, maxw, what):
    w = tw(d, s, font)
    if w > maxw:
        warn(f"OVERFLOW {what}: '{s[:38]}...' is {w:.0f}px > {maxw}px")
    return w


def wrap(d, s, font, maxw):
    words, lines, cur = s.split(), [], ""
    for word in words:
        trial = word if not cur else f"{cur} {word}"
        if tw(d, trial, font) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
            if tw(d, word, font) > maxw:
                warn(f"WORD TOO WIDE: '{word}' at {font.size}px")
    if cur:
        lines.append(cur)
    return lines


def block(d, x, y, s, font, maxw, lh, max_lines, fill=INK, what=""):
    lines = wrap(d, s, font, maxw)
    if len(lines) > max_lines:
        warn(f"TOO MANY LINES {what}: {len(lines)} > {max_lines} for '{s[:38]}...'")
    for i, ln in enumerate(lines[:max_lines]):
        d.text((x, y + i * lh), ln, font=font, fill=fill)
    return y + len(lines[:max_lines]) * lh


# ---------------------------------------------------------------- scenes
# Each scene draws into its own RGB image of the requested size.

def scene_canvas(w, h, top, bottom):
    img = Image.new("RGB", (w, h), top)
    d = ImageDraw.Draw(img)
    for yy in range(h):
        t = yy / max(h - 1, 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, yy), (w, yy)], fill=c)
    return img, d


def sc_odesa(w, h):
    img, d = scene_canvas(w, h, (16, 34, 58), (30, 62, 88))
    d.rectangle([0, h * 0.62, w, h], fill=(24, 52, 74))  # sea
    for i in range(5):  # wave lines
        y = h * 0.68 + i * h * 0.06
        d.line([(w * 0.04, y), (w * 0.30, y)], fill=(70, 110, 140), width=2)
        d.line([(w * 0.60, y), (w * 0.92, y)], fill=(70, 110, 140), width=2)
    def ship(cx, cy, s, hull):
        d.polygon([(cx - 60 * s, cy), (cx + 60 * s, cy), (cx + 44 * s, cy + 16 * s),
                   (cx - 44 * s, cy + 16 * s)], fill=hull)
        d.rectangle([cx - 40 * s, cy - 14 * s, cx + 30 * s, cy], fill=(196, 164, 92))
        d.rectangle([cx + 34 * s, cy - 26 * s, cx + 48 * s, cy], fill=(210, 210, 205))
        d.rectangle([cx + 40 * s, cy - 34 * s, cx + 46 * s, cy - 26 * s], fill=(150, 60, 50))
    ship(w * 0.30, h * 0.60, 1.0, (40, 44, 52))
    ship(w * 0.74, h * 0.63, 0.8, (52, 48, 44))
    # missile arc and burst
    d.arc([w * 0.52, h * 0.02, w * 1.05, h * 0.62], start=95, end=175, fill=(255, 190, 90), width=3)
    bx, by = w * 0.60, h * 0.52
    for dx, dy in [(0, -14), (10, -8), (13, 4), (6, 12), (-6, 12), (-13, 4), (-10, -8)]:
        d.line([(bx, by), (bx + dx, by + dy)], fill=(255, 160, 60), width=3)
    d.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(255, 210, 120))
    d.text((w * 0.05, h * 0.06), "ODESA · BLACK SEA", font=F(SANS_BOLD, 13), fill=(200, 220, 240))
    return img


def sc_ebola(w, h):
    img, d = scene_canvas(w, h, (74, 26, 24), (110, 44, 34))
    def virus(cx, cy, r, col):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        for k in range(10):
            import math
            a = k * 36 * 3.14159 / 180
            x2, y2 = cx + (r + 9) * math.cos(a), cy + (r + 9) * math.sin(a)
            d.line([(cx, cy), (x2, y2)], fill=col, width=4)
            d.ellipse([x2 - 4, y2 - 4, x2 + 4, y2 + 4], fill=col)
        d.ellipse([cx - r * 0.4, cy - r * 0.3, cx - r * 0.1, cy], fill=(230, 190, 170))
        d.ellipse([cx + r * 0.15, cy + r * 0.2, cx + r * 0.45, cy + r * 0.5], fill=(230, 190, 170))
    virus(w * 0.30, h * 0.44, 34, (196, 84, 60))
    virus(w * 0.52, h * 0.66, 22, (214, 110, 78))
    virus(w * 0.16, h * 0.74, 15, (180, 70, 52))
    # responder figure in PPE
    fx, fy = w * 0.76, h * 0.30
    d.ellipse([fx - 13, fy, fx + 13, fy + 26], fill=(238, 240, 244))  # hood
    d.rectangle([fx - 10, fy + 10, fx + 10, fy + 17], fill=(90, 140, 190))  # visor
    d.polygon([(fx - 20, h * 0.92), (fx - 14, fy + 26), (fx + 14, fy + 26), (fx + 20, h * 0.92)],
              fill=(238, 240, 244))
    d.rectangle([fx - 4, fy + 40, fx + 4, fy + 58], fill=RED)
    d.rectangle([fx - 9, fy + 46, fx + 9, fy + 52], fill=RED)
    d.text((w * 0.62, h * 0.08), "ITURI · DR CONGO", font=F(SANS_BOLD, 13), fill=(245, 215, 195))
    return img


def sc_markets(w, h):
    img, d = scene_canvas(w, h, (18, 44, 66), (38, 74, 96))
    # skyline
    for bx, bw, bh in [(0.02, 0.10, 0.34), (0.14, 0.08, 0.46), (0.24, 0.11, 0.30),
                       (0.60, 0.09, 0.40), (0.71, 0.12, 0.28), (0.85, 0.10, 0.44)]:
        x0 = w * bx
        d.rectangle([x0, h * (0.98 - bh), x0 + w * bw, h * 0.98], fill=(14, 26, 40))
        for wy in range(3):
            for wx in range(2):
                d.rectangle([x0 + 5 + wx * 12, h * (0.98 - bh) + 6 + wy * 13,
                             x0 + 10 + wx * 12, h * (0.98 - bh) + 11 + wy * 13],
                            fill=(240, 200, 110))
    # rising chart line
    pts = [(w * 0.06, h * 0.78), (w * 0.24, h * 0.70), (w * 0.38, h * 0.74),
           (w * 0.55, h * 0.52), (w * 0.72, h * 0.56), (w * 0.94, h * 0.30)]
    d.line(pts, fill=(64, 200, 120), width=5)
    for px, py in pts:
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(64, 200, 120))
    d.polygon([(w * 0.94, h * 0.30), (w * 0.885, h * 0.315), (w * 0.925, h * 0.365)],
              fill=(64, 200, 120))
    d.text((w * 0.05, h * 0.06), "TOKYO · SEOUL · NEW YORK (CLOSED)", font=F(SANS_BOLD, 12),
           fill=(190, 225, 200))
    return img


def sc_riyadh(w, h):
    img, d = scene_canvas(w, h, (24, 30, 54), (52, 56, 84))
    for bx, bw, bh in [(0.05, 0.14, 0.42), (0.24, 0.10, 0.58), (0.40, 0.16, 0.36),
                       (0.62, 0.10, 0.50), (0.78, 0.14, 0.40)]:
        x0 = w * bx
        d.rectangle([x0, h - bh * h, x0 + w * bw, h], fill=(16, 20, 34))
        d.rectangle([x0 + 4, h - bh * h + 5, x0 + 9, h - bh * h + 10], fill=(240, 200, 110))
    import math
    for sx, ex in [(0.08, 0.55), (0.30, 0.78)]:
        pts = []
        for t in range(21):
            u = t / 20
            x = w * (sx + (ex - sx) * u)
            y = h * 0.85 - math.sin(u * 3.14159) * h * 0.55
            pts.append((x, y))
        d.line(pts, fill=(255, 170, 80), width=2)
        bx, by = pts[-1]
        for dx, dy in [(0, -9), (8, -5), (9, 3), (-8, -5), (-9, 3)]:
            d.line([(bx, by), (bx + dx, by + dy)], fill=(255, 200, 110), width=2)
    return img


def sc_refinery(w, h):
    img, d = scene_canvas(w, h, (40, 44, 52), (66, 62, 58))
    for tx in (0.10, 0.26):
        d.rectangle([w * tx, h * 0.42, w * (tx + 0.13), h * 0.94], fill=(150, 152, 148))
        d.ellipse([w * tx, h * 0.36, w * (tx + 0.13), h * 0.48], fill=(168, 170, 164))
    d.rectangle([w * 0.55, h * 0.22, w * 0.62, h * 0.94], fill=(120, 122, 118))
    d.rectangle([w * 0.70, h * 0.34, w * 0.76, h * 0.94], fill=(120, 122, 118))
    # flame
    fx, fy = w * 0.585, h * 0.22
    d.polygon([(fx - 14, fy), (fx, fy - 34), (fx + 6, fy - 14), (fx + 14, fy)], fill=(240, 120, 40))
    d.polygon([(fx - 7, fy), (fx + 1, fy - 20), (fx + 8, fy)], fill=(250, 190, 80))
    for i in range(3):  # smoke
        d.ellipse([fx + 8 + i * 12, fy - 52 - i * 8, fx + 30 + i * 12, fy - 38 - i * 8],
                  fill=(90, 90, 88))
    d.rectangle([0, h * 0.94, w, h], fill=(52, 50, 46))
    return img


def sc_mine(w, h):
    img, d = scene_canvas(w, h, (30, 48, 40), (52, 74, 58))
    d.polygon([(0, h), (0, h * 0.45), (w * 0.45, h * 0.18), (w, h * 0.5), (w, h)], fill=(38, 58, 44))
    d.polygon([(w * 0.38, h * 0.98), (w * 0.46, h * 0.52), (w * 0.62, h * 0.52), (w * 0.68, h * 0.98)],
              fill=(20, 16, 12))  # mine mouth
    d.rounded_rectangle([w * 0.40, h * 0.90, w * 0.70, h * 0.99], radius=4,
                        fill=(70, 120, 170))  # floodwater pool
    d.line([(w * 0.43, h * 0.945), (w * 0.52, h * 0.945)], fill=(140, 190, 225), width=2)
    d.line([(w * 0.56, h * 0.945), (w * 0.66, h * 0.945)], fill=(140, 190, 225), width=2)
    for fx in (0.16, 0.80):  # rescuers with lamps
        x = w * fx
        d.ellipse([x - 4, h * 0.66, x + 4, h * 0.66 + 8], fill=(250, 220, 130))
        d.line([(x, h * 0.74), (x, h * 0.92)], fill=(240, 240, 235), width=3)
    return img


def sc_parade(w, h):
    img, d = scene_canvas(w, h, (52, 62, 78), (84, 96, 116))
    for bx, bw, bh in [(0.03, 0.16, 0.75), (0.24, 0.13, 0.60), (0.66, 0.14, 0.70), (0.84, 0.13, 0.55)]:
        x0 = w * bx
        d.rectangle([x0, h - bh * h, x0 + w * bw, h], fill=(30, 36, 48))
    # balloon, held low
    d.ellipse([w * 0.36, h * 0.30, w * 0.62, h * 0.62], fill=(214, 120, 60))
    d.polygon([(w * 0.47, h * 0.60), (w * 0.51, h * 0.60), (w * 0.49, h * 0.68)], fill=(160, 84, 44))
    for lx in (0.44, 0.54):
        d.line([(w * lx, h * 0.68), (w * lx, h * 0.94)], fill=(220, 220, 215), width=1)
    for i in range(9):  # rain
        x = w * (0.06 + i * 0.105)
        d.line([(x, h * 0.06), (x - 4, h * 0.20)], fill=(170, 200, 225), width=2)
    return img


def sc_chip(w, h):
    img, d = scene_canvas(w, h, (26, 34, 48), (40, 54, 72))
    cx, cy, s = w * 0.5, h * 0.52, min(w, h) * 0.30
    for k in range(-2, 3):
        d.line([(cx + k * s * 0.22, cy - s - 9), (cx + k * s * 0.22, cy - s)], fill=(190, 200, 210), width=3)
        d.line([(cx + k * s * 0.22, cy + s), (cx + k * s * 0.22, cy + s + 9)], fill=(190, 200, 210), width=3)
        d.line([(cx - s - 9, cy + k * s * 0.22), (cx - s, cy + k * s * 0.22)], fill=(190, 200, 210), width=3)
        d.line([(cx + s, cy + k * s * 0.22), (cx + s + 9, cy + k * s * 0.22)], fill=(190, 200, 210), width=3)
    d.rectangle([cx - s, cy - s, cx + s, cy + s], fill=(58, 110, 150))
    d.rectangle([cx - s * 0.55, cy - s * 0.55, cx + s * 0.55, cy + s * 0.55], fill=(34, 70, 100))
    d.text((cx, cy), "AI", font=F(SANS_BOLD, 15), fill=(220, 240, 255), anchor="mm")
    return img


def sc_kremlin(w, h):
    img, d = scene_canvas(w, h, (30, 44, 60), (48, 66, 84))
    d.ellipse([w * 0.55, h * 0.08, w * 1.05, h * 0.55], fill=(52, 84, 110))  # sea
    d.ellipse([w * 0.02, h * 0.55, w * 0.45, h * 1.0], fill=(52, 84, 110))
    # tower
    d.rectangle([w * 0.16, h * 0.30, w * 0.30, h * 0.62], fill=(150, 60, 50))
    d.polygon([(w * 0.14, h * 0.30), (w * 0.23, h * 0.14), (w * 0.32, h * 0.30)], fill=(120, 46, 40))
    d.ellipse([w * 0.205, h * 0.36, w * 0.255, h * 0.44], fill=(240, 230, 200))
    for (x0, y0, x1, y1) in [(0.66, 0.30, 0.48, 0.44), (0.24, 0.72, 0.38, 0.58)]:
        d.line([(w * x0, h * y0), (w * x1, h * y1)], fill=(255, 170, 80), width=3)
        d.polygon([(w * x1, h * y1), (w * x1 + 8, h * y1 - 2), (w * x1 + 2, h * y1 + 8)],
                  fill=(255, 170, 80))
    return img


def sc_gavel(w, h):
    img, d = scene_canvas(w, h, (52, 44, 34), (74, 62, 46))
    for i, cxx in enumerate((0.16, 0.38, 0.62, 0.84)):
        d.rectangle([w * cxx - 5, h * 0.30, w * cxx + 5, h * 0.86], fill=(214, 200, 170))
    d.rectangle([w * 0.06, h * 0.22, w * 0.94, h * 0.30], fill=(214, 200, 170))
    d.rectangle([w * 0.06, h * 0.86, w * 0.94, h * 0.94], fill=(214, 200, 170))
    d.line([(w * 0.30, h * 0.62), (w * 0.62, h * 0.34)], fill=(120, 84, 48), width=6)
    d.rectangle([w * 0.58, h * 0.24, w * 0.72, h * 0.36], fill=(120, 84, 48))
    return img


def sc_flags(w, h):
    img, d = scene_canvas(w, h, (34, 56, 74), (56, 84, 104))
    cols = [(36, 110, 66), (200, 200, 200), (178, 44, 40)]
    for i, col in enumerate(cols):
        x = w * (0.24 + i * 0.26)
        d.line([(x, h * 0.16), (x, h * 0.94)], fill=(225, 225, 220), width=3)
        d.rectangle([x, h * 0.16, x + w * 0.20, h * 0.38], fill=col)
    d.ellipse([w * 0.475, h * 0.205, w * 0.515, h * 0.335], fill=(178, 44, 40))
    d.rectangle([0, h * 0.94, w, h], fill=(28, 44, 56))
    return img


def sc_factory(w, h):
    img, d = scene_canvas(w, h, (48, 52, 58), (70, 72, 76))
    d.rectangle([w * 0.10, h * 0.52, w * 0.78, h * 0.94], fill=(104, 106, 104))
    d.rectangle([w * 0.62, h * 0.24, w * 0.70, h * 0.52], fill=(88, 90, 88))
    for i in range(3):
        d.ellipse([w * 0.60 + i * 8, h * 0.10 + i * 2, w * 0.72 + i * 8, h * 0.22 + i * 2],
                  fill=(150, 150, 146))
    for k in range(4):
        d.rectangle([w * (0.16 + k * 0.14), h * 0.62, w * (0.24 + k * 0.14), h * 0.76],
                    fill=(240, 210, 130))
    # closure sign
    d.ellipse([w * 0.79, h * 0.50, w * 0.93, h * 0.50 + (w * 0.14) * h / w], outline=RED, width=3)
    d.line([(w * 0.815, h * 0.71), (w * 0.905, h * 0.53)], fill=RED, width=3)
    return img


def sc_bank(w, h):
    img, d = scene_canvas(w, h, (30, 44, 62), (48, 66, 86))
    d.polygon([(w * 0.5, h * 0.10), (w * 0.12, h * 0.30), (w * 0.88, h * 0.30)], fill=(200, 204, 208))
    for cxx in (0.22, 0.40, 0.58, 0.76):
        d.rectangle([w * cxx - 4, h * 0.34, w * cxx + 4, h * 0.80], fill=(200, 204, 208))
    d.rectangle([w * 0.10, h * 0.82, w * 0.90, h * 0.90], fill=(200, 204, 208))
    d.text((w * 0.5, h * 0.60), "%", font=F(SERIF_BLACK, 26), fill=(120, 220, 150), anchor="mm")
    d.polygon([(w * 0.80, h * 0.52), (w * 0.86, h * 0.40), (w * 0.90, h * 0.54)], fill=(120, 220, 150))
    return img


def sc_pit(w, h):
    img, d = scene_canvas(w, h, (66, 50, 34), (92, 72, 46))
    for i, yy in enumerate((0.34, 0.52, 0.70)):
        d.polygon([(w * (0.06 + i * 0.05), h * yy), (w * (0.94 - i * 0.05), h * yy),
                   (w * (0.88 - i * 0.05), h * (yy + 0.14)), (w * (0.12 + i * 0.05), h * (yy + 0.14))],
                  fill=(120 - i * 12, 92 - i * 8, 54))
    # haul truck
    tx, ty = w * 0.60, h * 0.40
    d.rectangle([tx, ty, tx + w * 0.20, ty + h * 0.10], fill=(230, 170, 50))
    d.rectangle([tx + w * 0.15, ty - h * 0.07, tx + w * 0.20, ty], fill=(200, 150, 44))
    for wx in (tx + w * 0.03, tx + w * 0.15):
        d.ellipse([wx, ty + h * 0.09, wx + w * 0.045, ty + h * 0.09 + w * 0.045], fill=(30, 28, 26))
    for i, bh in enumerate((0.10, 0.18, 0.27)):
        d.rectangle([w * (0.10 + i * 0.09), h * (0.92 - bh), w * (0.16 + i * 0.09), h * 0.92],
                    fill=(64, 190, 110))
    return img


def sc_gpu(w, h):
    img, d = scene_canvas(w, h, (24, 30, 40), (38, 46, 58))
    cx, cy, s = w * 0.42, h * 0.52, min(w, h) * 0.26
    d.rectangle([cx - s, cy - s, cx + s, cy + s], fill=(40, 120, 70))
    d.rectangle([cx - s * 0.55, cy - s * 0.55, cx + s * 0.55, cy + s * 0.55], fill=(24, 80, 46))
    for k in range(-1, 2):
        d.line([(cx + s, cy + k * s * 0.4), (cx + s + 8, cy + k * s * 0.4)], fill=(190, 200, 210), width=3)
    # scales
    sx = w * 0.78
    d.line([(sx, h * 0.22), (sx, h * 0.72)], fill=(210, 200, 170), width=3)
    d.line([(sx - w * 0.13, h * 0.30), (sx + w * 0.13, h * 0.30)], fill=(210, 200, 170), width=3)
    for ex in (sx - w * 0.13, sx + w * 0.13):
        d.polygon([(ex, h * 0.30), (ex - 8, h * 0.46), (ex + 8, h * 0.46)], outline=(210, 200, 170))
    d.rectangle([sx - w * 0.10, h * 0.72, sx + w * 0.10, h * 0.76], fill=(210, 200, 170))
    return img


SCENES = {
    "odesa": sc_odesa, "ebola": sc_ebola, "markets": sc_markets, "riyadh": sc_riyadh,
    "refinery": sc_refinery, "mine": sc_mine, "parade": sc_parade, "chip": sc_chip,
    "kremlin": sc_kremlin, "gavel": sc_gavel, "flags": sc_flags, "factory": sc_factory,
    "bank": sc_bank, "pit": sc_pit, "gpu": sc_gpu,
}

# ------------------------------------------------------------------- map
LAND = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66), (-80, 62),
     (-76, 58), (-70, 55), (-65, 50), (-70, 44), (-74, 40), (-76, 35), (-80, 31),
     (-81, 26), (-84, 22), (-90, 21), (-97, 22), (-105, 23), (-110, 24), (-114, 29),
     (-120, 34), (-124, 40), (-124, 46), (-130, 54), (-150, 60), (-165, 60)],
    # Greenland
    [(-45, 60), (-30, 68), (-22, 70), (-20, 76), (-30, 80), (-50, 78), (-58, 70), (-55, 64)],
    # South America
    [(-79, 9), (-72, 12), (-64, 10), (-55, 6), (-50, 0), (-44, -3), (-35, -8), (-39, -13),
     (-41, -22), (-48, -27), (-52, -33), (-58, -38), (-62, -41), (-65, -45), (-67, -50),
     (-68, -54), (-71, -54), (-73, -50), (-73, -44), (-73, -37), (-71, -30), (-70, -20),
     (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4)],
    # Africa
    [(-17, 15), (-10, 29), (-6, 34), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31),
     (32, 31), (35, 28), (38, 22), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5),
     (42, -2), (40, -8), (39, -15), (37, -20), (35, -24), (32, -29), (26, -33),
     (20, -35), (17, -32), (15, -27), (13, -18), (12, -12), (13, -5), (9, -1),
     (9, 4), (-8, 4), (-13, 8), (-17, 12)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 44), (0, 46), (-4, 48), (-1, 49), (2, 51), (5, 53),
     (8, 55), (8, 57), (12, 58), (18, 56), (21, 55), (24, 58), (28, 59), (30, 62),
     (30, 66), (38, 64), (45, 66), (48, 62), (44, 58), (40, 56), (36, 52), (33, 50),
     (30, 50), (28, 46), (26, 42), (28, 41), (26, 39), (23, 40), (23, 36), (27, 37),
     (30, 36), (26, 36), (22, 37), (19, 40), (15, 40), (12, 42), (10, 44), (7, 44),
     (3, 43), (3, 39), (0, 38), (-2, 37)],
    # Asia (incl. Arabia and India)
    [(48, 62), (55, 64), (60, 69), (70, 72), (80, 73), (90, 75), (100, 77), (110, 74),
     (120, 73), (130, 71), (140, 72), (150, 70), (160, 69), (170, 66), (178, 65),
     (178, 62), (162, 60), (158, 55), (150, 59), (142, 54), (140, 50), (135, 45),
     (130, 42), (127, 40), (122, 38), (120, 34), (122, 30), (120, 25), (115, 22),
     (108, 18), (108, 12), (105, 8), (103, 5), (100, 8), (98, 12), (95, 16),
     (92, 16), (89, 22), (86, 20), (80, 15), (77, 8), (72, 20), (66, 25), (61, 25),
     (57, 26), (52, 26), (50, 29), (52, 24), (56, 24), (59, 22), (55, 17), (52, 15),
     (45, 12), (43, 12), (40, 15), (38, 21), (35, 28), (34, 28), (36, 36), (30, 36),
     (33, 42), (40, 44), (44, 46), (48, 50), (50, 54), (48, 58)],
    # UK
    [(-5, 50), (-2, 52), (-3, 54), (-5, 56), (-8, 55), (-7, 52)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 45),
     (138, 40), (135, 34), (131, 32)],
    # Australia
    [(114, -22), (114, -28), (115, -33), (118, -35), (124, -33), (129, -32), (132, -32),
     (135, -35), (138, -36), (140, -38), (145, -38), (147, -38), (150, -37), (153, -32),
     (153, -27), (151, -24), (149, -20), (146, -19), (142, -15), (142, -11), (137, -12),
     (136, -15), (135, -12), (132, -11), (130, -13), (126, -14), (122, -17), (118, -20)],
]

PINS = [  # (number, lon, lat)
    (1, 31.5, 46.5), (2, 29.5, 1.5), (3, 139.7, 35.7), (4, 46.7, 24.6),
    (5, 100.5, 13.8), (6, 107.0, -6.9), (7, -74.0, 40.7), (8, 116.4, 39.9),
    (9, 37.6, 55.8), (10, 26.1, 44.4), (11, 73.1, 33.7), (12, 12.5, 41.9),
    (13, 127.0, 37.6), (14, 151.2, -33.9), (15, -122.0, 37.4),
]


def draw_map(img, x0, y0, w, h):
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(185, 201, 210))
    ix, iy, iw, ih = x0 + 6, y0 + 18, w - 12, h - 24

    def proj(lon, lat):
        return (ix + (lon + 180) / 360 * iw, iy + (80 - lat) / 150 * ih)

    for poly in LAND:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=(216, 207, 180),
                  outline=(168, 154, 118))
    for lon, lat in [(107, -6), (113, -7), (119, -3), (125, -1), (131, -3), (138, -4),
                     (172, -41), (167, -46)]:
        px, py = proj(lon, lat)
        d.ellipse([px - 3, py - 2, px + 3, py + 2], fill=(216, 207, 180),
                  outline=(168, 154, 118))
    nf = F(SANS_BOLD, 8)
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=(255, 255, 255))
        d.text((px, py), str(num), font=nf, fill=(255, 255, 255), anchor="mm")
    d.text((x0 + 6, y0 + 3), "WHERE — THE 15 PICTURED STORIES", font=F(SANS_BOLD, 10),
           fill=NAVY)


# ---------------------------------------------------------------- content
LEADS = [
    ("odesa", "RUSSIA HITS TWO GRAIN SHIPS NEAR ODESA",
     "Kyiv: 100,000+ tonnes of grain aboard two foreign cargo ships hit overnight."),
    ("ebola", "CONGO EBOLA CASES PASS 12,000",
     "5,904 dead; the Bundibugyo strain has no approved vaccine or cure."),
    ("markets", "ASIA BOUNCES AS WALL STREET SITS OUT",
     "Nikkei +0.9% to 57,499, Kospi +0.3% as AI dip-buyers return; US shut for Thanksgiving."),
]

PANELS = [
    ("riyadh", "TWO HOUTHI MISSILES DOWNED OVER RIYADH",
     "Coalition says two Houthi missiles were destroyed early Thu."),
    ("refinery", "BLAST AND FIRE AT BANGKOK REFINERY",
     "Nine hurt as Bangchak halts its 120,000-barrel-a-day plant."),
    ("mine", "SEARCH RESUMES FOR 13 TRAPPED IN JAVA MINE",
     "Flood in an illegal gold mine kills 13; 13 more are trapped."),
    ("parade", "STORM GROUNDS MACY'S 100TH PARADE",
     "A nor'easter empties Sixth Avenue on Thanksgiving Day itself."),
    ("chip", "US CURBS STALL CHINA'S AI LABS",
     "US chip rules delay Z.AI and Moonshot's next AI models."),
    ("kremlin", "KREMLIN: KYIV IS WIDENING THE WAR",
     "Moscow protests Kyiv strikes in the Mediterranean and Baltic."),
    ("gavel", "ROMANIA CHARGES SIMION, FAR-RIGHT CHIEF",
     "Prosecutors: he incited violence against election officials."),
    ("flags", "SAUDI–TÜRKIYE PACT TALKS IN PAKISTAN",
     "Defence-pact partners meet in Islamabad on Nov 27–28."),
    ("factory", "ITALY ASKS BERLIN TO SAVE HENKEL PLANT",
     "Rome wants Germany to halt the Ferentino closure; 102 jobs."),
    ("bank", "BANK OF KOREA HIKES A THIRD TIME",
     "The rate rise caps Kospi's rebound after Wednesday's rout."),
    ("pit", "AUSTRALIA CAPEX LEAPS 12.2%",
     "Mining-led investment beats forecasts; ASX 200 gains 0.8%."),
    ("gpu", "S&P PUTS NVIDIA ON DOWNGRADE WATCH",
     "The watch cites board oversight; shares slid 3.9% Wednesday."),
]

KPIS = [
    ("12,021", "EBOLA CASES · DR CONGO"),
    ("5,904", "EBOLA DEATHS"),
    ("100,000 t", "GRAIN ON 2 SHIPS HIT"),
    ("+0.9%", "NIKKEI 225 · 57,499"),
    ("9 HURT", "BANGKOK REFINERY FIRE"),
    ("13 DEAD", "WEST JAVA MINE FLOOD"),
]

DIGEST = [
    "Russian attacks kill 10, injure 58 across Ukraine in a day",
    "Smoke over Kyiv after an overnight ballistic strike hurts 7",
    "Grain wagons bound for Odesa quadruple to 429 in a week",
    "Trump and Rutte warn Moscow against widening the war",
    "Europe closes higher: DAX +1.9%, CAC +1.8%, FTSE +1.6%",
    "SoftBank +7.3%, Kioxia +12.6% as Tokyo buys the AI dip",
    "Taiwan's Taiex jumps 2.5% on the chip rebound",
    "Hang Seng +1.2% to 22,227; Shanghai flat at 3,477",
    "Sensex +0.3% as Mumbai holds steadier than peers",
    "Brent crude holds near $95 on Middle East tension",
    "Dollar index eases to 103.71; euro changes at $1.0973",
    "US core inflation gauge at 3.3%; 10-year yield 4.85%",
    "Ebola reaches Kenya: 9 cases, 2 deaths, WHO says",
    "WHO seeks $1.576bn for the Bundibugyo response plan",
    "Only 15% of new Ebola cases are known contacts",
    "Drone downed off Jeddah; a Houthi launchpad destroyed",
    "Bangchak halts all units at its Bangkok refinery",
    "Philadelphia cancels the oldest US Thanksgiving parade",
    "Germany debates a fire-hit former Nazi guest house",
    "Ituri bears the brunt: 7,946 cases, 3,751 deaths",
    "Mayor Mamdani to miss Saturday parade after surgery",
    "NYC under high-wind and coastal-flood warnings to Fri",
]

DATE_CHECK = ("Cairo's Ring Road tanker fire (31 dead) burned Wed evening · Trump's "
              "14-partner tariff plan was unveiled Wed · Earth's six days above +2°C "
              "ran 18–23 Nov, reported Wed · Macy's move to Saturday was decided Wed — "
              "today's news is the storm itself.")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    cx = W // 2

    # ---- masthead
    center(d, cx, 14, "T H E   W O R L D   I N   O N E   D A Y", F(SANS_BOLD, 14), NAVY)
    fit_or_warn(d, "THURSDAY 26 NOVEMBER 2026", F(SERIF_BLACK, 59), W - 2 * M, "date")
    center(d, cx, 36, "THURSDAY 26 NOVEMBER 2026", F(SERIF_BLACK, 59), INK)
    sub = "GRAIN SHIPS HIT AT ODESA · EBOLA PASSES 12,000 IN CONGO · ASIA BOUNCES BACK"
    fit_or_warn(d, sub, F(SANS_BOLD, 17), W - 2 * M, "sub-headline")
    center(d, cx, 108, sub, F(SANS_BOLD, 17), RED)
    d.line([(M, 140), (W - M, 140)], fill=INK, width=3)
    d.line([(M, 145), (W - M, 145)], fill=INK, width=1)

    # ---- KPI strip
    ky, kh = 152, 40
    kw = (W - 2 * M - 5 * 6) / 6
    for i, (num, label) in enumerate(KPIS):
        x = M + i * (kw + 6)
        d.rectangle([x, ky, x + kw, ky + kh], outline=LINE, fill=PANEL_BG)
        center(d, x + kw / 2, ky + 3, num, F(SANS_BOLD, 19), NAVY)
        center(d, x + kw / 2, ky + 26, label, F(SANS_BOLD, 8), MUTED)

    # ---- region bar
    regions = ("EUROPE 9 — AFRICA 5 — EAST ASIA 6 — NORTH AMERICA 7 — SE ASIA 3 — "
               "MIDDLE EAST 2 — SOUTH ASIA 2 — OCEANIA 1 — GLOBAL 2 · 37 STORIES")
    fit_or_warn(d, regions, F(SANS_SEMI, 12), W - 2 * M, "region bar")
    center(d, cx, 200, regions, F(SANS_SEMI, 12), NAVY)

    # ---- leads
    ly, lh_total = 226, 330
    lw, lgap = 322, 11
    for i, (scene, head, line) in enumerate(LEADS):
        x = M + i * (lw + lgap)
        d.rectangle([x, ly, x + lw, ly + lh_total], outline=LINE, fill=PANEL_BG)
        img.paste(SCENES[scene](lw - 8, 208), (x + 4, ly + 4))
        hy = ly + 220
        hy = block(d, x + 10, hy, head, F(SERIF_BOLD, 20), lw - 20, 26, 2, INK,
                   f"lead headline {i + 1}")
        block(d, x + 10, hy + 4, line, F(SANS, 13), lw - 20, 18, 2, MUTED,
              f"lead line {i + 1}")

    # ---- small panels
    center(d, cx, 566, "—  M O R E   O F   T H E   D A Y  —", F(SANS_BOLD, 12), NAVY)
    gy, ph, pgap = 586, 84, 4
    pw, px_gap = 240, 9
    for idx, (scene, head, line) in enumerate(PANELS):
        r, c = divmod(idx, 4)
        x = M + c * (pw + px_gap)
        y = gy + r * (ph + pgap)
        d.rectangle([x, y, x + pw, y + ph], outline=LINE, fill=PANEL_BG)
        img.paste(SCENES[scene](80, ph - 8), (x + 4, y + 4))
        tx = x + 90
        ty = block(d, tx, y + 7, head, F(SANS_BOLD, 11), pw - 96, 14, 2, INK,
                   f"panel headline {idx + 4}")
        block(d, tx, ty + 2, line, F(SANS, 10), pw - 96, 12, 3, MUTED,
              f"panel line {idx + 4}")

    # ---- bottom band: map + digest
    by = 850
    draw_map(img, M, by, 320, 118)
    d = ImageDraw.Draw(img)
    dx = M + 332
    put(d, (dx, by), "THE REST OF THE DAY — 22 ONE-LINE STORIES", F(SANS_BOLD, 11), NAVY)
    col_w = (W - M - dx - 10) // 2
    for j, item in enumerate(DIGEST):
        col, row = divmod(j, 11)
        x = dx + col * (col_w + 10)
        y = by + 18 + row * 9.6
        fit_or_warn(d, "· " + item, F(SANS, 10), col_w, f"digest {j + 1}")
        put(d, (x, y), "· " + item, F(SANS, 10), INK)

    # ---- date check + footer
    d.line([(M, 976), (W - M, 976)], fill=INK, width=1)
    put(d, (M, 982), "DATE CHECK — SET ASIDE AS OTHER DAYS' NEWS:  ", F(SANS_BOLD, 9), RED)
    off = tw(d, "DATE CHECK — SET ASIDE AS OTHER DAYS' NEWS:  ", F(SANS_BOLD, 9))
    block(d, M + off, 982, DATE_CHECK, F(SANS, 9), W - 2 * M - off, 11, 2, MUTED,
          "date check")
    key = ("Certainty: panel wording shows its basis — several reports, one wire, or an "
           "official claim — every story dated Thu 26 Nov 2026 · full sourcing in SOURCES.md")
    fit_or_warn(d, key, F(SANS, 8), W - 2 * M, "footer")
    put(d, (M, 1010), key, F(SANS, 8), MUTED)

    out = Path(__file__).with_name("entry.png")
    img.save(out, optimize=True)
    data = out.read_bytes()
    print(f"entry.png: {len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()}")
    if WARNINGS:
        print(f"{len(WARNINGS)} WARNING(S):")
        for wmsg in WARNINGS:
            print("  -", wmsg)
    else:
        print("no warnings")


if __name__ == "__main__":
    main()
