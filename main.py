#!/usr/bin/env python3
"""Friday 4 December 2026 world broadsheet, rendered deterministically with PIL."""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
EDITION = "Friday 4 December 2026"
PAPER = (247, 242, 231)
INK = (20, 24, 29)
MUTED = (92, 96, 102)
DARK = (16, 24, 32)
CREAM = (250, 244, 226)
GOLD = (201, 154, 62)
RED = (179, 35, 42)
TEAL = (18, 105, 110)
GREEN = (28, 122, 74)
AMBER = (168, 106, 12)
PURPLE = (104, 58, 140)
NAVY = (32, 64, 120)
LINE = (196, 188, 170)
CARD = (255, 252, 245)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def tw(d, text, font):
    return d.textlength(text, font=font)


def fit_font(d, text, path, size, max_w, min_size=8):
    while size > min_size and tw(d, text, F(path, size)) > max_w:
        size -= 1
    return F(path, size)


def wrap(d, text, font, max_w, max_lines=3):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if tw(d, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
            if len(lines) == max_lines:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    return lines[:max_lines]


def text_block(d, x, y, text, font, fill, max_w, leading, max_lines=3):
    for line in wrap(d, text, font, max_w, max_lines):
        d.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- scenes
def sky(d, box, top, bottom):
    x0, y0, x1, y1 = box
    steps = 24
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        yy0 = y0 + (y1 - y0) * i // steps
        yy1 = y0 + (y1 - y0) * (i + 1) // steps + 1
        d.rectangle([x0, yy0, x1, yy1], fill=c)


def sun(d, cx, cy, r, color=(246, 196, 84)):
    for ang in range(0, 360, 30):
        import math
        x2 = cx + (r + 7) * math.cos(math.radians(ang))
        y2 = cy + (r + 7) * math.sin(math.radians(ang))
        d.line([cx, cy, x2, y2], fill=color, width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline=(214, 150, 40), width=2)


def person(d, cx, base, h, color):
    r = max(3, h // 6)
    d.ellipse([cx - r, base - h, cx + r, base - h + 2 * r], fill=color)
    d.line([cx, base - h + 2 * r, cx, base - h // 3], fill=color, width=max(3, h // 9))
    d.line([cx, base - h // 3, cx - h // 4, base], fill=color, width=max(3, h // 10))
    d.line([cx, base - h // 3, cx + h // 4, base], fill=color, width=max(3, h // 10))


def building(d, x, base, w, h, color, win=(250, 226, 150)):
    d.rectangle([x, base - h, x + w, base], fill=color)
    for r in range(3):
        for c in range(max(1, w // 14)):
            wx, wy = x + 5 + c * 14, base - h + 6 + r * max(10, h // 4)
            if wy + 6 < base - 3:
                d.rectangle([wx, wy, wx + 6, wy + 7], fill=win)


def waves(d, box, y, color=(240, 248, 250)):
    x0, _, x1, _ = box
    for row in range(3):
        yy = y + row * 8
        pts = []
        for x in range(x0 + 4, x1 - 2, 6):
            import math
            pts.append((x, yy + 3 * math.sin((x + row * 13) / 9.0)))
        d.line(pts, fill=color, width=2)


def jet(d, cx, cy, s, color=(235, 238, 240), accent=RED):
    d.polygon([(cx - s, cy + s // 4), (cx + s, cy - s // 5), (cx + s // 2, cy + s // 3),
               (cx - s // 3, cy + s // 3)], fill=color, outline=(60, 70, 80))
    d.polygon([(cx - s // 6, cy), (cx + s // 5, cy - s // 2), (cx + s // 3, cy + s // 6)],
              fill=accent)
    d.polygon([(cx - s, cy + s // 4), (cx - s - s // 4, cy - s // 3), (cx - s // 2, cy + s // 5)],
              fill=accent)
    d.ellipse([cx + s // 3, cy - s // 4, cx + s * 3 // 4, cy], fill=(70, 120, 160))


def boat(d, cx, cy, s, hull=(24, 44, 66), cabin=(245, 245, 240)):
    d.polygon([(cx - s, cy), (cx + s, cy), (cx + s * 2 // 3, cy + s // 2),
               (cx - s * 2 // 3, cy + s // 2)], fill=hull)
    d.rectangle([cx - s // 3, cy - s // 2, cx + s // 3, cy], fill=cabin)
    d.rectangle([cx - s // 5, cy - s * 2 // 5, cx + s // 5, cy - s // 6], fill=(70, 120, 160))
    d.line([cx, cy - s // 2, cx, cy - s], fill=hull, width=3)
    d.ellipse([cx - 4, cy - s - 8, cx + 4, cy - s], fill=RED)


def scene(d, idx, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, base = (x0 + x1) // 2, y1 - 6
    d.rounded_rectangle(box, radius=5, fill=(220, 230, 238))
    if idx == 1:  # jet down, drone boat rescue
        sky(d, box, (250, 190, 130), (120, 170, 205))
        d.rectangle([x0, y1 - 22, x1, y1], fill=(26, 92, 128))
        jet(d, cx - 18, y0 + 24, 42)
        d.line([cx + 26, y0 + 16, cx + 52, y0 + 6], fill=(90, 90, 90), width=3)
        d.line([cx + 30, y0 + 22, cx + 58, y0 + 14], fill=(120, 120, 120), width=2)
        boat(d, cx + 34, y1 - 24, 30)
        waves(d, box, y1 - 14)
        d.text((x0 + 7, y0 + 5), "HORMUZ", font=F(MONO_B, 10), fill=(90, 40, 30))
    elif idx == 2:  # flags half-mast
        sky(d, box, (168, 182, 200), (226, 228, 224))
        building(d, x0 + 8, base, 44, 42, (96, 104, 116))
        building(d, x1 - 52, base, 44, 52, (80, 90, 104))
        d.rectangle([x0, base - 4, x1, y1], fill=(70, 76, 84))
        for fx in (cx - 34, cx, cx + 34):
            d.line([fx, y0 + 8, fx, base - 2], fill=(50, 54, 60), width=3)
            d.rectangle([fx + 2, y0 + 26, fx + 26, y0 + 36], fill=(52, 116, 196))
            d.rectangle([fx + 2, y0 + 36, fx + 26, y0 + 46], fill=(244, 205, 66))
        for px in (cx - 52, cx - 18, cx + 18, cx + 52):
            person(d, px, base - 1, 20, (36, 40, 48))
    elif idx == 3:  # Papua highlands crowd
        sky(d, box, (196, 220, 196), (240, 238, 205))
        d.polygon([(x0, base), (x0 + 52, y0 + 14), (x0 + 104, base)], fill=(62, 116, 76))
        d.polygon([(x0 + 70, base), (cx + 34, y0 + 8), (x1, base)], fill=(44, 94, 64))
        d.rectangle([x0, base - 10, x1, y1], fill=(112, 84, 52))
        for i, px in enumerate(range(x0 + 22, x1 - 14, 22)):
            person(d, px, base + 3, 24, (40, 34, 30) if i % 2 else (140, 44, 40))
        d.rectangle([cx - 26, y0 + 6, cx + 26, y0 + 20], fill=(20, 24, 29))
        d.text((cx, y0 + 8), "62 DEAD", font=F(SANS_B, 10), fill=CREAM, anchor="ma")
    elif idx == 4:  # market rout chart
        d.rectangle(box, fill=(18, 26, 38))
        for gy in range(y0 + 12, y1 - 6, 14):
            d.line([x0 + 8, gy, x1 - 8, gy], fill=(52, 68, 88), width=1)
        pts = [(x0 + 12, y0 + 24), (x0 + 48, y0 + 28), (x0 + 78, y0 + 20),
               (x0 + 108, y0 + 34), (x0 + 138, y0 + 30), (x1 - 14, y1 - 14)]
        d.line(pts, fill=(244, 96, 88), width=4, joint="curve")
        for p in pts:
            d.ellipse([p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4], fill=(244, 96, 88))
        d.polygon([(x1 - 14, y1 - 8), (x1 - 26, y1 - 18), (x1 - 6, y1 - 22)], fill=(244, 96, 88))
        d.text((x0 + 9, y0 + 5), "KOSPI −5.0%", font=F(MONO_B, 12), fill=(250, 210, 120))
        d.text((x0 + 9, y1 - 18), "NASDAQ −2.4%", font=F(MONO_B, 11), fill=(180, 210, 235))
    elif idx == 5:  # jobs
        sky(d, box, (214, 226, 238), (244, 240, 228))
        building(d, x0 + 10, base, 40, 38, (110, 124, 140))
        building(d, x1 - 50, base, 40, 46, (88, 104, 124))
        d.rectangle([x0, base - 4, x1, y1], fill=(96, 100, 104))
        d.rounded_rectangle([cx - 34, y0 + 30, cx + 34, y0 + 62], radius=6,
                            fill=(122, 78, 44), outline=(80, 50, 26), width=3)
        d.arc([cx - 16, y0 + 14, cx + 16, y0 + 40], 180, 360, fill=(80, 50, 26), width=5)
        d.rectangle([cx - 8, y0 + 42, cx + 8, y0 + 52], fill=GOLD)
        d.line([cx + 44, y0 + 12, cx + 62, y0 + 34], fill=RED, width=5)
        d.polygon([(cx + 62, y0 + 42), (cx + 50, y0 + 30), (cx + 70, y0 + 28)], fill=RED)
        d.rounded_rectangle([cx - 34, y0 + 2, cx + 34, y0 + 22], radius=4, fill=(255, 252, 245))
        d.text((cx, y0 + 4), "−6,000", font=F(MONO_B, 15), fill=RED, anchor="ma")
    elif idx == 6:  # RBI bank
        sky(d, box, (250, 226, 178), (246, 240, 222))
        d.polygon([(cx - 62, y0 + 26), (cx, y0 + 8), (cx + 62, y0 + 26)], fill=(150, 84, 44))
        d.rectangle([cx - 62, y0 + 26, cx + 62, y0 + 32], fill=(120, 64, 34))
        for i in range(5):
            px = cx - 50 + i * 25
            d.rectangle([px, y0 + 34, px + 10, base - 8], fill=(238, 228, 208),
                        outline=(170, 140, 110))
        d.rectangle([cx - 66, base - 8, cx + 66, base - 2], fill=(120, 64, 34))
        d.rounded_rectangle([cx - 30, y0 + 34, cx + 30, y0 + 52], radius=6, fill=(20, 70, 60))
        d.text((cx, y0 + 37), "6.00%", font=F(MONO_B, 13), fill=CREAM, anchor="ma")
        d.text((x0 + 8, y0 + 5), "RBI", font=F(SANS_B, 12), fill=(120, 64, 34))
    elif idx == 7:  # nuclear institute
        sky(d, box, (176, 190, 206), (232, 234, 228))
        for tx in (cx - 52, cx + 18):
            d.polygon([(tx, base), (tx + 12, y0 + 22), (tx + 34, y0 + 22), (tx + 46, base)],
                      fill=(196, 202, 208), outline=(110, 118, 128))
            d.ellipse([tx + 10, y0 + 16, tx + 36, y0 + 28], fill=(220, 224, 228),
                      outline=(110, 118, 128))
        d.ellipse([cx - 30, y0 + 2, cx + 6, y0 + 20], fill=(240, 242, 244))
        d.ellipse([cx + 22, y0 + 0, cx + 58, y0 + 16], fill=(240, 242, 244))
        d.rectangle([x0, base - 4, x1, y1], fill=(86, 96, 88))
        d.polygon([(cx - 8, y0 + 34), (cx + 8, y0 + 34), (cx, y0 + 58)], fill=(240, 196, 60),
                  outline=INK)
        d.text((cx, y0 + 40), "!", font=F(SANS_B, 14), fill=INK, anchor="ma")
    elif idx == 8:  # volcano
        sky(d, box, (188, 208, 226), (238, 232, 214))
        d.polygon([(x0 + 6, base), (cx, y0 + 26), (x1 - 6, base)], fill=(96, 84, 78))
        d.polygon([(cx - 26, y0 + 44), (cx, y0 + 26), (cx + 26, y0 + 44),
                   (cx + 12, y0 + 52), (cx - 12, y0 + 52)], fill=(246, 248, 250))
        for i, (ox, oy, r) in enumerate([(-6, 18, 13), (8, 10, 16), (24, 4, 12), (-22, 8, 10)]):
            d.ellipse([cx + ox - r, y0 + oy - r // 2, cx + ox + r, y0 + oy + r // 2],
                      fill=(120, 122, 128) if i % 2 else (150, 150, 154))
        d.line([cx, y0 + 30, cx - 8, base - 12], fill=(226, 92, 40), width=5)
        d.text((x1 - 8, y0 + 6), "10 km", font=F(MONO_B, 12), fill=INK, anchor="ra")
        d.rectangle([x0, base - 3, x1, y1], fill=(70, 92, 70))
    elif idx == 9:  # sentence cut
        d.rectangle(box, fill=(232, 228, 218))
        d.rectangle([x0 + 10, y0 + 8, x0 + 78, y1 - 10], fill=(250, 248, 240),
                    outline=(160, 150, 130), width=2)
        d.text((x0 + 44, y0 + 6), "30", font=F(SERIF_B, 22), fill=MUTED, anchor="ma")
        d.line([x0 + 18, y0 + 44, x0 + 70, y0 + 20], fill=RED, width=4)
        d.text((x0 + 44, y1 - 16), "YEARS", font=F(SANS_B, 10), fill=MUTED, anchor="ma")
        d.line([x0 + 86, y0 + 38, x0 + 108, y0 + 38], fill=INK, width=4)
        d.polygon([(x0 + 116, y0 + 38), (x0 + 104, y0 + 30), (x0 + 104, y0 + 46)], fill=INK)
        d.rectangle([x0 + 120, y0 + 8, x1 - 10, y1 - 10], fill=(24, 44, 72))
        d.text(((x0 + 120 + x1 - 10) // 2, y0 + 6), "23", font=F(SERIF_B, 24),
               fill=CREAM, anchor="ma")
        d.text(((x0 + 120 + x1 - 10) // 2, y1 - 16), "YEARS", font=F(SANS_B, 10),
               fill=GOLD, anchor="ma")
    elif idx == 10:  # prison
        d.rectangle(box, fill=(44, 50, 60))
        d.rectangle([cx - 58, y0 + 10, cx + 58, y1 - 8], fill=(120, 128, 138))
        for i in range(7):
            bx = cx - 48 + i * 16
            d.rectangle([bx, y0 + 14, bx + 6, y1 - 12], fill=(28, 32, 40))
        d.rectangle([cx - 58, y0 + 10, cx + 58, y0 + 18], fill=(28, 32, 40))
        d.rectangle([cx - 58, y1 - 16, cx + 58, y1 - 8], fill=(28, 32, 40))
        person(d, cx, y1 - 14, 34, (20, 22, 28))
        d.rounded_rectangle([x0 + 8, y0 + 6, x0 + 86, y0 + 24], radius=4, fill=RED)
        d.text((x0 + 47, y0 + 9), "6 MONTHS", font=F(SANS_B, 11), fill=(255, 255, 255),
               anchor="ma")
    elif idx == 11:  # boat sinks
        sky(d, box, (240, 196, 150), (150, 190, 210))
        sun(d, x1 - 28, y0 + 22, 12)
        d.rectangle([x0, y1 - 30, x1, y1], fill=(22, 84, 122))
        d.polygon([(cx - 58, y1 - 26), (cx + 42, y1 - 40), (cx + 58, y1 - 18),
                   (cx - 34, y1 - 12)], fill=(96, 58, 38))
        d.line([cx - 6, y1 - 34, cx + 8, y0 + 22], fill=(70, 44, 28), width=4)
        d.polygon([(cx + 8, y0 + 22), (cx + 34, y1 - 36), (cx + 2, y1 - 32)],
                  fill=(244, 238, 224))
        boat(d, x0 + 38, y1 - 34, 20, hull=(240, 240, 236), cabin=(200, 60, 50))
        waves(d, box, y1 - 16)
    elif idx == 12:  # leaflets over Havana
        sky(d, box, (150, 200, 232), (232, 242, 240))
        jet(d, cx - 30, y0 + 24, 40, color=(250, 250, 248), accent=TEAL)
        for i, (ox, oy) in enumerate([(30, 6), (48, 18), (24, 28), (58, 34), (40, 44), (70, 12)]):
            px, py = cx + ox, y0 + oy
            d.rectangle([px, py, px + 12, py + 16], fill=(255, 255, 252), outline=(150, 160, 170))
            d.line([px + 3, py + 5, px + 9, py + 5], fill=(150, 160, 170), width=1)
            d.line([px + 3, py + 9, px + 9, py + 9], fill=(150, 160, 170), width=1)
        building(d, x0 + 12, base, 34, 34, (214, 170, 120))
        building(d, cx - 18, base, 36, 44, (196, 140, 110))
        building(d, x1 - 48, base, 36, 30, (222, 186, 140))
        d.rectangle([x0, base - 3, x1, y1], fill=(104, 116, 104))
    elif idx == 13:  # conscription
        sky(d, box, (206, 220, 232), (242, 240, 230))
        d.rectangle([x0, base - 12, x1, y1], fill=(92, 108, 82))
        for i, px in enumerate(range(x0 + 34, x1 - 20, 34)):
            person(d, px, base + 4, 42, (58, 74, 52))
            d.arc([px - 9, base - 46, px + 9, base - 28], 180, 360, fill=(44, 58, 40), width=6)
            d.line([px + 12, base - 34, px + 12, base + 2], fill=(40, 40, 40), width=3)
        d.rounded_rectangle([cx - 52, y0 + 5, cx + 52, y0 + 25], radius=4, fill=(24, 44, 72))
        d.text((cx, y0 + 8), "6 → 9 MONTHS", font=F(SANS_B, 12), fill=CREAM, anchor="ma")
    elif idx == 14:  # party leader podium
        d.rectangle(box, fill=(232, 238, 244))
        d.rectangle([x0, y0, x1, y0 + 7], fill=(52, 116, 196))
        d.rectangle([x0, y0 + 7, x1, y0 + 11], fill=(244, 255, 255))
        d.rectangle([x0, y0 + 11, x1, y0 + 16], fill=(44, 160, 96))
        d.ellipse([cx - 8, y0 + 19, cx + 8, y0 + 35], fill=(70, 44, 96))
        d.polygon([(cx - 18, y0 + 44), (cx + 18, y0 + 44), (cx + 9, y0 + 33), (cx - 9, y0 + 33)],
                  fill=(70, 44, 96))
        d.polygon([(cx - 32, y1 - 2), (cx + 32, y1 - 2), (cx + 23, y0 + 42), (cx - 23, y0 + 42)],
                  fill=(104, 58, 140))
        d.ellipse([cx - 7, y1 - 14, cx + 7, y1 - 3], fill=GOLD)
        for px in range(x0 + 24, x1 - 12, 26):
            if abs(px - cx) > 46:
                person(d, px, base + 4, 20, (70, 78, 92))
    elif idx == 15:  # Sydney heat
        sky(d, box, (250, 214, 150), (252, 240, 205))
        sun(d, x0 + 36, y0 + 28, 16, color=(248, 170, 60))
        # harbour bridge arc + opera sails
        d.arc([cx - 20, y0 + 18, x1 - 8, base + 26], 180, 360, fill=(70, 78, 88), width=5)
        d.line([cx - 20, base - 6, x1 - 8, base - 6], fill=(70, 78, 88), width=4)
        for i, sx in enumerate((x0 + 58, x0 + 82, x0 + 104)):
            d.polygon([(sx, base - 4), (sx + 12, y0 + 30 + i * 6), (sx + 24, base - 4)],
                      fill=(252, 250, 244), outline=(180, 176, 164))
        d.rectangle([x0, base - 4, x1, y1], fill=(40, 110, 150))
        waves(d, box, base + 1)
        d.rounded_rectangle([x1 - 86, y0 + 5, x1 - 8, y0 + 29], radius=4, fill=RED)
        d.text((x1 - 47, y0 + 8), "41.7°C", font=F(MONO_B, 15), fill=(255, 255, 255), anchor="ma")
    d.rounded_rectangle(box, radius=5, outline=(170, 162, 146), width=1)


# ---------------------------------------------------------------- data
# n, region, status, headline, dek, source
LEAD = [
    (1, "IRAN · HORMUZ", "REPORTED", "F-16 DOWN IN HORMUZ",
     "Drone boat rescues pilot. Trump: may have been hit; cause unconfirmed.",
     "CBS / AP / Reuters"),
    (2, "UKRAINE", "OFFICIAL", "KYIV MOURNS 13 KILLED",
     "Flags half-mast, events cancelled Friday after 2–3 Dec strikes.",
     "Kyiv city admin. / Reuters"),
    (3, "INDONESIA", "OFFICIAL", "PAPUA RIOT TOLL RISES TO 62",
     "69 hurt in Jayapura and Paniai.",
     "Indonesian police / Al Jazeera"),
    (4, "MARKETS", "CONFIRMED", "AI-STOCK ROUT: SEOUL TO NEW YORK",
     "KOSPI −5.0%, Nasdaq −2.4% after OpenAI sales-lag report.",
     "KRX / WSJ"),
    (5, "USA", "OFFICIAL", "US PAYROLLS SHRINK 6,000",
     "November report out Friday: expected +90,000; jobless 4.0%.",
     "BLS"),
    (6, "INDIA", "OFFICIAL", "RBI LIFTS REPO RATE TO 6.00%",
     "Central bank raises rate from 5.50%.",
     "RBI / Reuters"),
    (7, "RUSSIA", "REPORTED", "SAROV NUCLEAR ACCIDENT: 5 DEAD",
     "Officials say no radiation leak at the institute.",
     "NBC / Reuters"),
    (8, "RUSSIA", "CONFIRMED", "SHIVELUCH ASH COLUMN 10 KM",
     "Kamchatka volcano erupts, ash high over the peninsula.",
     "KVERT"),
    (9, "SOUTH KOREA", "OFFICIAL", "YOON SENTENCE CUT: 30 → 23 YEARS",
     "Court reduces the former president's term.",
     "AFP / Yonhap"),
    (10, "USA", "CONFIRMED", "BOLTON GETS 6 MONTHS' PRISON",
     "Sentence over classified information.",
     "AFP / Politico"),
    (11, "TUNISIA", "CONFIRMED", "MIGRANT BOAT SINKS: 23+ DEAD",
     "At least 23 dead incl. four children; at least 14 rescued.",
     "AFP / LBC"),
    (12, "CUBA", "CONFIRMED", "LEAFLETS DROPPED OVER HAVANA",
     "Cuba calls it an airspace violation, scrambles jets.",
     "AP"),
    (13, "AUSTRIA", "OFFICIAL", "CONSCRIPTION: SIX → NINE MONTHS",
     "Longer service from January 2027.",
     "Reuters"),
    (14, "UZBEKISTAN", "OFFICIAL", "SAIDA MIRZIYOYEVA LEADS PARTY",
     "President's daughter elected; party renamed New Uzbekistan Party.",
     "AFP / RFI"),
    (15, "AUSTRALIA", "CONFIRMED", "SYDNEY 41.7°C, FIRE BANS ON",
     "First big summer heatwave; total fire bans in force.",
     "BoM / Reuters"),
]

# Stories 16-40 are shown without outlet attribution; only CLAIM/REPORTED tags appear.
ALSO = [
    (16, "Ukraine: Kyiv says it struck Russian explosives plant", "CLAIM", "Reuters"),
    (17, "Paris: European leaders meet on Russia shadow fleet", "", "AFP"),
    (18, "Lebanon: protesters clash over Hezbollah disarming", "", "AP"),
    (19, "Gaza hospitals run out of oxygen fuel", "REPORTED", "Reuters"),
    (20, "Myanmar monks march against ICJ Rohingya ruling", "", "AFP"),
    (21, "Hong Kong: life terms for 3 over Abby Choi murder", "", "AP"),
    (22, "Japan: Kobe court recognises same-sex marriage", "", "Kyodo"),
    (23, "Japan: US forces curfew after Okinawa murder case", "", "AP"),
    (24, "USA: report — China-linked hackers used AI on CIA/FBI", "REPORTED", "Reuters"),
    (25, "USA: judge rules against detaining legal-status refugees", "", "AP"),
    (26, "USA: Supreme Court rejects Maine father's religious appeal", "", "AP"),
    (27, "USA: Energy sec. says Nvidia's Huang lost clearance", "", "Politico"),
    (28, "USA: Trump signs permitting law; Keystone XL revival plan", "", "Reuters"),
    (29, "Texas: Houston gunman hurts 4 deputies; child dies", "", "AP"),
    (30, "Madagascar: arrest order for Rajoelina over Iran planes", "", "AFP"),
    (31, "Senegal town waits for survivors after deadly shipwreck", "", "AFP"),
    (32, "DR Congo: fighting a year after US-declared peace", "", "Reuters"),
    (33, "Italy: 24-hour general strike halts trains and flights", "", "ANSA"),
    (34, "Uruguay: Milei takes Mercosur chair in Montevideo", "", "AFP"),
    (35, "Philippines: Sara Duterte testifies at impeachment trial", "", "Reuters"),
    (36, "France: police arrest Swedish writer Andreas Malm", "", "AFP"),
    (37, "Spain: capsized diesel tanker towed to remove fuel", "", "EFE"),
    (38, "Cricket: Proteas, 20, youngest with 100s in all formats", "", "ICC"),
    (39, "Chess: world title Game 9 drawn; Sindarov leads 5.5–3.5", "", "FIDE"),
    (40, "Faith: first Hanukkah candle lit at sundown", "", "AP"),
]

NUMBERS = [
    ("62", "Papua dead"), ("13", "mourned in Kyiv"), ("−5.0%", "KOSPI"),
    ("−6,000", "US jobs (Nov.)"), ("6.00%", "India repo rate"),
    ("30→23", "Yoon years"), ("10 km", "Shiveluch ash"),
]

STATUS_COLOR = {"OFFICIAL": NAVY, "CONFIRMED": GREEN, "REPORTED": AMBER, "CLAIM": PURPLE}

# lon/lat for map pins 1-15
PINS = {
    1: (56, 27), 2: (31, 50), 3: (140, -3), 4: (127, 37), 5: (-98, 39),
    6: (78, 21), 7: (43, 55), 8: (161, 56), 9: (127, 36), 10: (-77, 39),
    11: (11, 34), 12: (-82, 23), 13: (14, 47), 14: (64, 41), 15: (151, -34),
}
# pixel nudges to separate clustered pins
NUDGE = {2: (-9, 4), 7: (8, -8), 13: (-15, 0), 11: (-4, 15), 4: (9, -7), 9: (-9, 8),
         5: (-10, -4), 10: (10, 7), 1: (-8, 8), 14: (0, -11), 6: (2, 10)}


def draw_map(d, box):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=6, fill=(214, 230, 238), outline=LINE, width=1)
    # graticule
    for i in range(1, 6):
        gx = x0 + (x1 - x0) * i // 6
        d.line([gx, y0 + 4, gx, y1 - 4], fill=(196, 216, 228), width=1)
    for i in range(1, 4):
        gy = y0 + (y1 - y0) * i // 4
        d.line([x0 + 4, gy, x1 - 4, gy], fill=(196, 216, 228), width=1)

    def proj(lon, lat):
        px = x0 + (lon + 180) / 360.0 * (x1 - x0)
        py = y0 + (84 - lat) / 144.0 * (y1 - y0)
        return px, py

    land = (238, 230, 204)
    edge = (168, 156, 124)
    continents = [
        # North America
        [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
         (-80, 62), (-78, 58), (-65, 50), (-70, 44), (-74, 39), (-76, 35),
         (-81, 31), (-81, 25), (-84, 30), (-89, 30), (-94, 29), (-97, 26),
         (-97, 22), (-94, 18), (-90, 21), (-87, 21), (-88, 16), (-83, 9),
         (-79, 9), (-83, 15), (-92, 15), (-97, 16), (-102, 18), (-105, 20),
         (-110, 24), (-114, 29), (-117, 33), (-122, 37), (-124, 46), (-130, 54),
         (-150, 60), (-162, 58), (-168, 66)],
        # South America
        [(-79, 9), (-72, 12), (-64, 10), (-52, 5), (-44, -3), (-35, -8),
         (-39, -13), (-40, -21), (-48, -26), (-52, -33), (-58, -39), (-62, -41),
         (-65, -45), (-67, -50), (-68, -55), (-71, -54), (-74, -50), (-73, -44),
         (-72, -37), (-71, -30), (-70, -20), (-70, -18), (-75, -15), (-79, -8),
         (-81, -4), (-80, 1), (-77, 4), (-79, 9)],
        # Africa
        [(-6, 35), (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 28),
         (35, 24), (38, 20), (40, 15), (43, 12), (48, 11), (51, 12), (48, 5),
         (42, -2), (40, -10), (39, -18), (36, -22), (33, -26), (28, -33),
         (20, -35), (17, -32), (14, -22), (12, -15), (13, -10), (9, -1),
         (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 15), (-16, 20),
         (-15, 25), (-10, 31), (-6, 35)],
        # Eurasia
        [(-9, 43), (-2, 44), (0, 46), (-5, 48), (0, 50), (5, 53), (8, 55),
         (8, 57), (12, 56), (18, 56), (21, 60), (25, 60), (30, 60), (28, 66),
         (32, 70), (45, 68), (60, 69), (75, 72), (90, 75), (105, 77), (120, 73),
         (135, 72), (150, 70), (165, 69), (178, 66), (170, 60), (162, 58),
         (156, 51), (150, 45), (142, 42), (140, 38), (129, 38), (126, 40),
         (122, 38), (120, 34), (122, 30), (118, 25), (110, 20), (108, 12),
         (105, 9), (103, 2), (100, 6), (98, 10), (94, 17), (91, 22), (88, 22),
         (85, 19), (80, 15), (77, 8), (73, 16), (72, 20), (68, 23), (61, 25),
         (57, 26), (52, 26), (50, 29), (48, 30), (52, 24), (56, 24), (59, 22),
         (55, 17), (52, 15), (45, 12), (43, 12), (40, 15), (38, 20), (35, 24),
         (34, 28), (36, 36), (30, 36), (27, 37), (23, 36), (22, 38), (19, 40),
         (15, 38), (16, 40), (12, 44), (8, 44), (7, 44), (3, 43), (3, 42),
         (0, 39), (-2, 37), (-6, 36), (-9, 37), (-9, 43)],
        # SE Asia islands / Indonesia
        [(95, 5), (104, -3), (110, -7), (119, -9), (131, -4), (141, -3),
         (147, -6), (150, -9), (142, -8), (132, -8), (120, -10), (106, -6),
         (98, 2), (95, 5)],
        # Australia
        [(114, -22), (113, -26), (115, -34), (118, -35), (124, -33), (130, -32),
         (134, -33), (136, -35), (140, -38), (145, -38), (150, -37), (153, -30),
         (153, -25), (151, -20), (149, -20), (146, -19), (143, -15), (142, -11),
         (142, -14), (141, -17), (136, -15), (136, -12), (132, -11), (130, -13),
         (126, -14), (122, -17), (118, -20), (114, -22)],
        # Japan
        [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
         (140, 45), (139, 40), (136, 35), (132, 33), (130, 31)],
        # UK
        [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 54), (1, 51), (-5, 50)],
        # New Zealand
        [(167, -46), (172, -41), (174, -39), (178, -37), (176, -38), (174, -41),
         (169, -46), (167, -46)],
    ]
    for poly in continents:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=land, outline=edge)
    # pins
    for n, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        dx, dy = NUDGE.get(n, (0, 0))
        px, py = px + dx, py + dy
        r = 9
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED, outline=(255, 255, 255), width=2)
        d.text((px, py - 6), str(n), font=F(SANS_B, 10 if n < 10 else 9),
               fill=(255, 255, 255), anchor="ma")
    d.text((x0 + 10, y1 - 20), "PINS 1–15 = PICTURED STORIES", font=F(SANS_B, 10),
           fill=(52, 84, 104))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 16
    # ---- masthead
    d.rectangle([M, 12, W - M, 90], fill=DARK)
    d.rectangle([M, 90, W - M, 94], fill=RED)
    d.text((M + 16, 20), "THE FRIDAY WORLD", font=F(SERIF_B, 44), fill=CREAM)
    d.text((M + 18, 68), "40 STORIES  ·  6 CONTINENTS  ·  ONE DAY, VERIFIED IN ORDER",
           font=F(SANS_B, 12), fill=GOLD)
    d.text((W - M - 16, 22), "FRIDAY", font=F(SANS_B, 15), fill=GOLD, anchor="ra")
    d.text((W - M - 16, 40), "4 DECEMBER 2026", font=F(SERIF_B, 27), fill=CREAM, anchor="ra")
    d.text((W - M - 16, 70), "All stories dated / first reported / updated Friday",
           font=F(SANS_I, 11), fill=(196, 204, 214), anchor="ra")

    # ---- numbers strip
    y = 96
    d.rectangle([M, y, W - M, y + 32], fill=(255, 252, 245), outline=LINE, width=1)
    d.rectangle([M, y, M + 150, y + 32], fill=RED)
    d.text((M + 75, y + 5), "FRIDAY", font=F(SANS_B, 13), fill=(255, 255, 255), anchor="ma")
    d.text((M + 75, y + 19), "IN NUMBERS", font=F(SANS_B, 13), fill=(255, 255, 255), anchor="ma")
    slot = (W - 2 * M - 150) / len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        cx = M + 150 + slot * i + slot / 2
        if i:
            d.line([M + 150 + slot * i, y + 5, M + 150 + slot * i, y + 29], fill=LINE, width=1)
        nf = fit_font(d, num, MONO_B, 17, slot - 8)
        d.text((cx, y + 3), num, font=nf, fill=INK, anchor="ma")
        lf = fit_font(d, label.upper(), SANS_B, 9, slot - 6)
        d.text((cx, y + 22), label.upper(), font=lf, fill=MUTED, anchor="ma")

    # ---- lead cards 5 x 3
    top = 132
    d.text((M, top), "LEAD STORIES 1–15 — PICTURED", font=F(SANS_B, 13), fill=INK)
    d.text((W - M, top + 1), "status = how firmly it is known", font=F(SANS_I, 11),
           fill=MUTED, anchor="ra")
    gy = top + 18
    cols, gap = 5, 6
    cw = (W - 2 * M - gap * (cols - 1)) / cols
    ch = 150
    for i, (n, region, status, head, dek, src) in enumerate(LEAD):
        col, row = i % cols, i // cols
        x0 = M + col * (cw + gap)
        y0 = gy + row * (ch + gap)
        x1, y1 = x0 + cw, y0 + ch
        d.rounded_rectangle([x0, y0, x1, y1], radius=6, fill=CARD, outline=LINE, width=1)
        # header row
        d.ellipse([x0 + 6, y0 + 5, x0 + 26, y0 + 25], fill=RED)
        d.text((x0 + 16, y0 + 8), str(n), font=F(SANS_B, 12 if n < 10 else 10),
               fill=(255, 255, 255), anchor="ma")
        rf = fit_font(d, region, SANS_B, 10, cw - 96)
        d.text((x0 + 30, y0 + 9), region, font=rf, fill=INK)
        sc = STATUS_COLOR[status]
        swd = tw(d, status, F(SANS_B, 8)) + 10
        d.rounded_rectangle([x1 - 6 - swd, y0 + 7, x1 - 6, y0 + 21], radius=7, fill=sc)
        d.text((x1 - 6 - swd / 2, y0 + 9), status, font=F(SANS_B, 8),
               fill=(255, 255, 255), anchor="ma")
        scene(d, n, (int(x0 + 6), int(y0 + 29), int(x1 - 6), int(y0 + 29 + 54)))
        hy = y0 + 86
        hf = F(SANS_B, 13)
        lines = wrap(d, head, hf, cw - 12, 2)
        for line in lines:
            d.text((x0 + 6, hy), line, font=hf, fill=INK)
            hy += 14
        dy = y0 + 115
        text_block(d, x0 + 6, dy, dek, F(SANS, 10), (52, 56, 62), cw - 12, 11, 2)
        sf = fit_font(d, src, SANS_I, 9, cw - 12)
        d.text((x0 + 6, y1 - 14), src, font=sf, fill=MUTED)

    # ---- bottom zone
    by = gy + 3 * ch + 2 * gap + 8
    left_w = 492
    # map panel
    d.text((M, by), "WHERE THE 15 HAPPENED", font=F(SANS_B, 13), fill=INK)
    map_box = (M, by + 20, M + left_w, by + 20 + 210)
    draw_map(d, map_box)
    # legend under map
    ly = map_box[3] + 10
    d.text((M, ly), "HOW TO READ THE LABELS", font=F(SANS_B, 11), fill=INK)
    legend = [("OFFICIAL", "authority's own statement"),
              ("CONFIRMED", "verified by named sources"),
              ("REPORTED", "reported, not fully confirmed"),
              ("CLAIM", "one side's claim only")]
    for i, (name, desc) in enumerate(legend):
        lx = M + (i % 2) * 248
        yy = ly + 18 + (i // 2) * 17
        d.ellipse([lx, yy + 2, lx + 10, yy + 12], fill=STATUS_COLOR[name])
        d.text((lx + 15, yy), name, font=F(SANS_B, 10), fill=INK)
        d.text((lx + 15 + tw(d, name, F(SANS_B, 10)) + 6, yy), "— " + desc,
               font=F(SANS, 10), fill=MUTED)
    # date check
    dy = ly + 18 + 2 * 17 + 8
    d.rounded_rectangle([M, dy, M + left_w, dy + 52], radius=6,
                        fill=(250, 240, 214), outline=(214, 186, 120), width=1)
    d.text((M + 10, dy + 6), "DATE CHECK — LEFT OUT (NOT FRIDAY 4 DEC)",
           font=F(SANS_B, 11), fill=(122, 84, 20))
    dc = ("Jensen Huang Senate hearing (3 Dec) · Kim Jong Un train home from China "
          "(3 Dec UTC) · Gonzalez lands Caracas (3 Dec) · Kyiv strikes themselves "
          "(2–3 Dec) — only Friday mourning shown, story 2.")
    text_block(d, M + 10, dy + 22, dc, F(SANS, 10), (84, 66, 34), left_w - 20, 12, 3)

    # also list
    ax = M + left_w + 16
    aw = W - M - ax
    d.text((ax, by), "ALSO ON FRIDAY — 16–40", font=F(SANS_B, 13), fill=INK)
    ly2 = by + 20
    row_h = 13.4
    for i, (n, txt, tag, *_unused) in enumerate(ALSO):
        yy = ly2 + i * row_h
        if i % 2 == 0:
            d.rectangle([ax, yy - 1, W - M, yy + row_h - 2], fill=(255, 252, 245))
        d.text((ax + 2, yy + 1), str(n), font=F(SANS_B, 10), fill=RED)
        label = txt + (f"  [{tag}]" if tag else "")
        tf = fit_font(d, label, SANS, 11, aw - 30)
        d.text((ax + 26, yy), label, font=tf, fill=INK)
    d.line([ax, ly2 + 25 * row_h + 2, W - M, ly2 + 25 * row_h + 2], fill=LINE, width=1)

    # footer
    fy = H - 22
    d.line([M, fy - 6, W - M, fy - 6], fill=INK, width=2)
    d.text((M, fy), "THE FRIDAY WORLD · FRIDAY 4 DECEMBER 2026 · 40 STORIES · 6 CONTINENTS",
           font=F(SANS_B, 10), fill=INK)
    d.text((W - M, fy), "Claims labelled CLAIM / REPORTED are not stated as fact.",
           font=F(SANS_I, 10), fill=MUTED, anchor="ra")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    img.save(out_path, "PNG", optimize=True)
    # also keep a copy beside the script for inspection
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    if os.path.abspath(here) != os.path.abspath(out_path):
        img.save(here, "PNG", optimize=True)
    print(out_path, img.size, os.path.getsize(out_path))


if __name__ == "__main__":
    main()
