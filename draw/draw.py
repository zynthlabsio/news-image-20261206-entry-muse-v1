#!/usr/bin/env python3
"""news-image-20261206 draw script — written fresh in this session.

One-page 1024x1024 newspaper poster: Sunday 6 December 2026.
12 dated stories (6 pictured cards + 6 briefs), 7 regions, 7 fields.
Coverage window: first reported Sun 6 Dec 2026, 00:00-01:30 UTC
(morning edition; the day is in progress, window partial by design).
Every body story was first reported on 6 Dec 2026; older stories live
only in the DATE CHECK strip, with their dates named.
Deterministic: no randomness, no timestamps in the image.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/home/hatch/workspace/makefun/news-image-20261206-entry/entry.png"

CREAM = (247, 241, 227)
PAPER2 = (238, 231, 214)
INK = (26, 46, 46)
TEAL = (15, 76, 76)
TEALD = (10, 54, 54)
RED = (179, 39, 30)
GOLD = (200, 155, 60)
MUTED = (107, 98, 87)
WHITE = (255, 255, 255)
SKY = (191, 227, 240)
SKY2 = (253, 233, 200)
CARDBG = (255, 252, 244)

FD = "/usr/share/fonts/truetype/dejavu/"
FL = "/usr/share/fonts/truetype/liberation/"

def _f(p, s):
    return ImageFont.truetype(p, s)

def serif_b(s):
    return _f(FD + "DejaVuSerif-Bold.ttf", s)

def serif(s):
    return _f(FD + "DejaVuSerif.ttf", s)

def sans_b(s):
    return _f(FD + "DejaVuSans-Bold.ttf", s)

def sans(s):
    return _f(FD + "DejaVuSans.ttf", s)

def sans_i(s):
    return _f(FL + "LiberationSans-Italic.ttf", s)

warns = []

def flow(d, text, font, maxw, maxlines):
    """Greedy wrap; truncates with ellipsis and logs a warning."""
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    if len(lines) > maxlines:
        warns.append("TRUNCATED %d->%d: %r" % (len(lines), maxlines, text[:50]))
        lines = lines[:maxlines]
        while lines and d.textlength(lines[-1] + "...", font=font) > maxw:
            lines[-1] = lines[-1][:-1]
        lines[-1] += "..."
    return lines

def put_lines(d, lines, x, y, font, fill, lh):
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=font, fill=fill)
    return y + len(lines) * lh

# ---------------------------------------------------------------- data
# card: (n, headline, body, why, stat, date, source, status, region, field, scene)
CARDS = [
 (1, "UKRAINE'S LIGHTS GO OUT ALL DAY",
  "Grid operator Ukrenergo orders round-the-clock cuts in most regions today; power is out for hours after a night of strikes on the Kaniv hydro plant.",
  "Millions sit in the dark as winter bites; Kyiv was hit again overnight.",
  "24H", "Sun 6 Dec", "Ukrenergo · Ukrinform", "CONFIRMED", "Eastern Europe", "Energy", "ukraine"),
 (2, "ALBANESE: I'LL CONTEST 2028 AS LABOR LEADER",
  "PM tells ABC Insiders he will lead Labor into the next election, expected May 2028; no cabinet reshuffle.",
  "Ends weeks of leadership talk.",
  "2028", "Sun 6 Dec", "ABC · The Age", "CONFIRMED", "Oceania", "Politics", "albanese"),
 (3, "GAMBIA COUNTS ON: RESULTS DUE TONIGHT",
  "Marbles counted at 1,773 stations after Saturday's vote; Barrow seeks a third term against six rivals.",
  "First vote since term limits fell.",
  "1.14M", "Sun 6 Dec", "Reuters · Al Jazeera", "CONFIRMED", "Sub-Saharan Africa", "Politics", "gambia"),
 (4, "40°C+ HEAT TO SPREAD ACROSS AUSTRALIA",
  "Bureau warns of extreme heat in every mainland state this week, above 45°C in parts; Sydney's west to bear the brunt.",
  "Total fire bans in force across NSW.",
  "45°C", "Sun 6 Dec", "BoM · SMH", "CONFIRMED", "Oceania", "Climate", "heatwave"),
 (5, "EISENKOT'S SUNDAY DEADLINE",
  "Ex-army chief's window to present a coalition closes today; 48 seats signed, short of a majority.",
  "No deal by tonight ends the bid.",
  "48", "Sun 6 Dec", "AP · Argus", "REPORTED", "Middle East", "Politics", "eisenkot"),
 (6, "BITCOIN STEADIES NEAR $43K AFTER $41K LOW",
  "Token trades about $43,168 in early Sunday trading after Saturday's slide to $40,907, its lowest since January 2024.",
  "Halved in a month on AI fears.",
  "$43K", "Sun 6 Dec", "Finnhub · CNBC", "CONFIRMED", "Global", "Markets", "bitcoin"),
]

# brief: (n, headline, source, status, region, field)
BRIEFS = [
 (7, "Doha Forum opens day two in Qatar", "Al Jazeera", "CONFIRMED", "Middle East", "Diplomacy"),
 (8, "Abu Dhabi GP runs today; Hadjar on first pole", "FIA · The Race", "CONFIRMED", "Middle East", "Sport"),
 (9, "NBA Cup QFs tonight: Boston at Detroit, Memphis at Portland", "NBA", "CONFIRMED", "North America", "Sport"),
 (10, "SEC title game tonight: Georgia v Texas", "ESPN", "CONFIRMED", "North America", "Sport"),
 (11, "Modi ends police chiefs' meet; Madurai temple visit due", "PIB · The Hindu", "CONFIRMED", "South Asia", "Security"),
 (12, "Beach Soccer AFCON final: Senegal v Morocco", "CAF", "CONFIRMED", "Sub-Saharan Africa", "Sport"),
]

# stat: (number, label, card number for the superscript link)
KPI = [
 ("24H", "blackout hours today", 1),
 ("2028", "Albanese to contest", 2),
 ("1.14M", "Gambia voters", 3),
 ("45°C", "heat peak, Australia", 4),
 ("48", "Eisenkot coalition seats", 5),
 ("$43K", "Bitcoin early today", 6),
]

TIMELINE = [
 ("00:10", "Bitcoin trades $43,168 in early Sunday trading"),
 ("ALL DAY", "Ukrenergo blackouts in force across most regions"),
 ("21:00", "Gambia results due from the IEC"),
]

PLACES = [
 (1, "Kyiv, Ukraine", 30.5, 50.5),
 (2, "Canberra, Australia", 149.1, -35.3),
 (3, "Banjul, Gambia", -16.6, 13.5),
 (4, "Sydney, Australia", 151.2, -33.9),
 (5, "Jerusalem, Israel", 35.2, 31.8),
 (6, "New York, USA", -74.0, 40.7),
]

DATECHECK_EARLIER = "Fort Hood firing squad (5 Dec) · Fujian tunnel fire, 26 dead (4 Dec) · Reko Diq mine attack, 8 hostages killed (5 Dec) · F-16 down, pilot rescued (4 Dec) · Saudi-Houthi strikes on Riyadh + Farasan (5 Dec) · MI6: 600,000+ Russians killed (5 Dec) · Bitcoin under $41K (5 Dec) · Sarov blast (4 Dec) · RBI +50bp (4 Dec) · Rajya Sabha 177-65 (3 Dec) · Lagarde takes Davos (4 Dec) · Papua riots, 62 dead (4 Dec) · Greece tax portal cyber-attack (5 Dec) · OpenAI + Anthropic crypto flaws (5 Dec) · KNF ambush, 4 killed (3 Dec) · Democrats seek Iran-war leverage (5 Dec)"
DATECHECK_NOTYET = "Gukesh-Sindarov game 10 (today, later) · G20 Miami (14-15 Dec) · US funding deadline (11 Dec) · Russia rate decision (18 Dec) · Serbia election (27 Dec) · Davos summit (Jan 2027)"

RSHORT = {
 "North America": "N AMERICA", "South America": "S AMERICA",
 "Western Europe": "W EUROPE", "Eastern Europe": "E EUROPE",
 "Middle East": "MIDEAST", "North Africa": "N AFRICA",
 "Sub-Saharan Africa": "S-S AFRICA", "South Asia": "S ASIA",
 "East Asia": "E ASIA", "Southeast Asia": "SE ASIA",
 "Central Asia": "C ASIA", "Oceania": "OCEANIA", "Global": "GLOBAL",
}

# ---------------------------------------------------------------- scenes
def _sky(d, x0, y0, w, h, sky, ground, gy=30):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=sky)
    d.rectangle([x0, y0 + h * gy / 42, x0 + w, y0 + h], fill=ground)

def _disc(d, x0, y0, w, h, u, v, r, col):
    cx, cy = x0 + w * u / 100, y0 + h * v / 42
    rr = w * r / 100
    d.ellipse([cx - rr, cy - rr * 0.6, cx + rr, cy + rr * 0.6], fill=col)

def _rect_u(d, x0, y0, w, h, u, v, bw, bh, col):
    """Rectangle by (u,v) top-left in grid units, bw/bh in grid units."""
    x, y = x0 + w * u / 100, y0 + h * v / 42
    bw, bh = w * bw / 100, h * bh / 42
    d.rectangle([x, y, x + bw, y + bh], fill=col)
    return x, y, bw, bh

def _flag_au(d, x0, y0, w, h, u=8, v=6):
    x, y = x0 + w * u / 100, y0 + h * v / 42
    fw, fh = w * 0.16, h * 0.24
    d.line([x, y, x, y + fh * 2.2], fill=(90, 60, 40), width=2)
    d.rectangle([x, y, x + fw, y + fh], fill=(20, 40, 120))
    d.rectangle([x, y, x + fw * 0.5, y + fh * 0.5], fill=(200, 40, 40))
    d.line([x, y + fh * 0.25, x + fw * 0.5, y + fh * 0.25], fill=WHITE, width=1)
    d.line([x + fw * 0.25, y, x + fw * 0.25, y + fh * 0.5], fill=WHITE, width=1)
    for sx, sy in [(0.72, 0.25), (0.85, 0.6), (0.62, 0.72), (0.78, 0.85)]:
        d.ellipse([x + fw * sx - 1.5, y + fh * sy - 1.5, x + fw * sx + 1.5, y + fh * sy + 1.5], fill=WHITE)

def scene(d, key, x0, y0, w, h):
    if key == "ukraine":
        # blackout night city: dark sky, black towers, a few lit windows,
        # one bright street lamp as the focus object.
        _sky(d, x0, y0, w, h, (28, 38, 58), (18, 24, 34), gy=34)
        _disc(d, x0, y0, w, h, 82, 8, 5, (220, 220, 200))
        for bx, bw_, bh_ in [(6, 14, 22), (24, 12, 30), (40, 16, 18), (60, 12, 26), (76, 14, 20)]:
            _rect_u(d, x0, y0, w, h, bx, 34 - bh_, bw_, bh_, (8, 12, 20))
        # lit windows: a small bright cluster
        for wx, wy in [(10, 22), (27, 14), (29, 20), (45, 24), (63, 16), (80, 22)]:
            _rect_u(d, x0, y0, w, h, wx, wy, 2.2, 2.6, (255, 214, 90))
        # power pylon, drooping line
        d.line([x0 + w * 0.52, y0 + h * 0.72, x0 + w * 0.52, y0 + h * 0.30], fill=(60, 60, 70), width=3)
        d.line([x0 + w * 0.44, y0 + h * 0.32, x0 + w * 0.60, y0 + h * 0.32], fill=(60, 60, 70), width=2)
        d.line([x0 + w * 0.44, y0 + h * 0.32, x0 + w * 0.30, y0 + h * 0.44], fill=(60, 60, 70), width=1)
        d.line([x0 + w * 0.60, y0 + h * 0.32, x0 + w * 0.74, y0 + h * 0.44], fill=(60, 60, 70), width=1)
        # bright lamp glow bottom right
        _disc(d, x0, y0, w, h, 88, 26, 6, (255, 214, 90))
        _disc(d, x0, y0, w, h, 88, 26, 3, (255, 240, 170))
        d.line([x0 + w * 0.88, y0 + h * 0.28, x0 + w * 0.88, y0 + h * 0.72], fill=(40, 40, 45), width=2)
    elif key == "albanese":
        _sky(d, x0, y0, w, h, SKY, (190, 185, 150))
        _disc(d, x0, y0, w, h, 86, 7, 6, (253, 214, 90))
        # Parliament House: low white building + flag mast
        _rect_u(d, x0, y0, w, h, 22, 18, 56, 14, (240, 238, 230))
        d.polygon([(x0 + w * 0.22, y0 + h * 0.43), (x0 + w * 0.50, y0 + h * 0.20),
                   (x0 + w * 0.78, y0 + h * 0.43)], fill=(215, 210, 195))
        for i in range(7):
            _rect_u(d, x0, y0, w, h, 26 + i * 7, 22, 3, 10, (170, 165, 150))
        d.line([x0 + w * 0.50, y0 + h * 0.20, x0 + w * 0.50, y0 + h * 0.05], fill=(90, 60, 40), width=2)
        _flag_au(d, x0, y0, w, h, 52, 2)
        # gum tree left
        d.ellipse([x0 + w * 0.05, y0 + h * 0.30, x0 + w * 0.17, y0 + h * 0.48], fill=(70, 130, 80))
        d.rectangle([x0 + w * 0.10, y0 + h * 0.48, x0 + w * 0.12, y0 + h * 0.72], fill=(90, 70, 50))
        # crowd dots: voters
        for i in range(7):
            d.ellipse([x0 + w * (0.84 + i * 0.02), y0 + h * 0.62, x0 + w * (0.87 + i * 0.02),
                       y0 + h * 0.68], fill=(50, 70, 100))
    elif key == "gambia":
        _sky(d, x0, y0, w, h, (253, 224, 170), (200, 170, 110))
        _disc(d, x0, y0, w, h, 12, 6, 6, (253, 214, 90))
        # three ballot drums with candidate colours
        for i, col in enumerate([(200, 60, 50), (40, 110, 60), (30, 70, 160)]):
            bx = 12 + i * 28
            _rect_u(d, x0, y0, w, h, bx, 14, 20, 18, col)
            d.ellipse([x0 + w * (bx - 1) / 100, y0 + h * 0.32, x0 + w * (bx + 21) / 100,
                       y0 + h * 0.38], fill=(230, 230, 225))
            d.ellipse([x0 + w * (bx + 8) / 100, y0 + h * 0.28, x0 + w * (bx + 12) / 100,
                       y0 + h * 0.34], fill=(245, 245, 240))
        # marbles dropping into the middle drum
        for j, (mx, my) in enumerate([(46, 6), (48, 10), (50, 14)]):
            _disc(d, x0, y0, w, h, mx, my, 1.8, (255, 255, 255))
        # ballot box + hand
        _rect_u(d, x0, y0, w, h, 78, 20, 16, 12, (240, 235, 220))
        d.rectangle([x0 + w * 0.80, y0 + h * 0.44, x0 + w * 0.92, y0 + h * 0.48], fill=(60, 60, 60))
        # queue of voters
        for i in range(6):
            d.ellipse([x0 + w * (0.06 + i * 0.05), y0 + h * 0.62, x0 + w * (0.09 + i * 0.05),
                       y0 + h * 0.68], fill=(50, 70, 100))
    elif key == "heatwave":
        _sky(d, x0, y0, w, h, (255, 214, 140), (220, 190, 130))
        # huge sun, the focus object
        _disc(d, x0, y0, w, h, 78, 12, 11, (255, 120, 40))
        _disc(d, x0, y0, w, h, 78, 12, 7, (255, 190, 60))
        # skyline with heat haze
        for bx, bw_, bh_ in [(4, 12, 16), (18, 10, 22), (30, 14, 14), (46, 10, 20), (58, 12, 12)]:
            _rect_u(d, x0, y0, w, h, bx, 34 - bh_, bw_, bh_, (150, 120, 95))
        # thermometer, mercury high
        d.rectangle([x0 + w * 0.86, y0 + h * 0.28, x0 + w * 0.90, y0 + h * 0.68], fill=(240, 240, 235))
        d.rectangle([x0 + w * 0.875, y0 + h * 0.34, x0 + w * 0.885, y0 + h * 0.68], fill=(220, 50, 40))
        _disc(d, x0, y0, w, h, 88, 30, 3.5, (220, 50, 40))
        # wavy heat lines
        for i, wx in enumerate([8, 20, 34]):
            d.line([x0 + w * wx / 100, y0 + h * 0.55, x0 + w * (wx + 4) / 100, y0 + h * 0.48,
                    x0 + w * (wx + 8) / 100, y0 + h * 0.55], fill=(200, 90, 50), width=2)
    elif key == "eisenkot":
        _sky(d, x0, y0, w, h, SKY2, (190, 175, 140))
        _rect_u(d, x0, y0, w, h, 28, 16, 44, 16, (200, 185, 150))
        for i in range(6):
            _rect_u(d, x0, y0, w, h, 30 + i * 6.5, 20, 2.5, 12, (160, 140, 105))
        _rect_u(d, x0, y0, w, h, 44, 8, 12, 8, (170, 150, 115))
        _disc(d, x0, y0, w, h, 82, 22, 5, (60, 120, 70))
        d.rectangle([x0 + w * 0.81, y0 + h * 0.52, x0 + w * 0.83, y0 + h * 0.72], fill=(90, 70, 50))
        # Israeli flag: white field, two blue stripes, Star of David
        fx, fy = x0 + w * 0.06, y0 + h * 0.10
        fw, fh = w * 0.14, h * 0.22
        d.rectangle([fx, fy, fx + fw, fy + fh], fill=WHITE)
        d.rectangle([fx, fy + fh * 0.12, fx + fw, fy + fh * 0.28], fill=(0, 50, 150))
        d.rectangle([fx, fy + fh * 0.72, fx + fw, fy + fh * 0.88], fill=(0, 50, 150))
        d.text((fx + fw * 0.36, fy + fh * 0.30), "*", font=sans_b(12), fill=(0, 50, 150))
        # ballot slips / papers
        for i in range(3):
            d.rectangle([x0 + w * (0.60 + i * 0.06), y0 + h * (0.58 + i * 0.02),
                         x0 + w * (0.66 + i * 0.06), y0 + h * (0.66 + i * 0.02)],
                        fill=(250, 250, 245))
    elif key == "bitcoin":
        _sky(d, x0, y0, w, h, (225, 232, 238), (205, 212, 218))
        d.rectangle([x0 + w * 0.06, y0 + h * 0.16, x0 + w * 0.94, y0 + h * 0.72], fill=(250, 250, 248))
        d.rectangle([x0 + w * 0.06, y0 + h * 0.16, x0 + w * 0.94, y0 + h * 0.72], outline=(120, 130, 140))
        d.line([x0 + w * 0.10, y0 + h * 0.28, x0 + w * 0.28, y0 + h * 0.36,
                x0 + w * 0.46, y0 + h * 0.32, x0 + w * 0.64, y0 + h * 0.50,
                x0 + w * 0.88, y0 + h * 0.60], fill=(200, 50, 40), width=3)
        d.polygon([(x0 + w * 0.88, y0 + h * 0.60), (x0 + w * 0.82, y0 + h * 0.60),
                   (x0 + w * 0.88, y0 + h * 0.68)], fill=(200, 50, 40))
        _disc(d, x0, y0, w, h, 12, 8, 6, (247, 147, 26))
        d.text((x0 + w * 0.095, y0 + h * 0.10), "B", font=sans_b(11), fill=WHITE)
        for i, hh in enumerate([0.28, 0.40, 0.24, 0.48, 0.34]):
            x = x0 + w * (0.14 + i * 0.16)
            yb = y0 + h * 0.72
            d.rectangle([x, yb - h * hh, x + w * 0.10, yb],
                        fill=(90, 140, 120) if i % 2 == 0 else (200, 80, 60))
    else:
        _sky(d, x0, y0, w, h, SKY, (200, 190, 170))

# ---------------------------------------------------------------- world map
LAND = [(-100, 50, 35, 17), (-95, 65, 30, 10), (-85, 30, 12, 10), (-60, -12, 14, 22),
        (-75, 8, 7, 8), (15, 52, 20, 9), (30, 60, 18, 9), (20, 5, 17, 24),
        (90, 52, 42, 16), (105, 12, 12, 10), (78, 20, 8, 11), (100, 45, 20, 12),
        (45, 42, 10, 8), (134, -25, 14, 8), (140, 62, 12, 8), (-42, 74, 12, 7)]

def _on_land(lon, lat):
    for cl, ca, rx, ry in LAND:
        if ((lon - cl) / rx) ** 2 + ((lat - ca) / ry) ** 2 <= 1:
            return True
    return False

PIN_OFF = {2: (-16, -12), 4: (14, 10), 5: (0, 12)}

def draw_map(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(214, 230, 235))
    cols, rows = 62, 17
    for i in range(cols + 1):
        for j in range(rows + 1):
            lon = -180 + 360 * i / cols
            lat = 75 - 130 * j / rows
            if _on_land(lon, lat):
                cx = x0 + w * i / cols
                cy = y0 + h * j / rows
                d.ellipse([cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6], fill=TEAL)
    for (n, name, lon, lat) in PLACES:
        cx = x0 + w * (lon + 180) / 360
        cy = y0 + h * (75 - lat) / 130
        dx, dy = PIN_OFF.get(n, (0, 0))
        px, py = cx + dx, cy + dy
        if (dx, dy) != (0, 0):
            d.line([cx, cy, px, py], fill=RED, width=1)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], outline=WHITE, width=1)
        d.text((px - 2.5, py - 5), str(n), font=sans_b(8), fill=WHITE)

# ---------------------------------------------------------------- cards
CHIP_FILL = {"CONFIRMED": TEAL, "REPORTED": GOLD, "CLAIM": RED, "OFFICIAL": TEALD}

def _chip(d, x, y, text, fill, fg):
    f = sans_b(8)
    tw = d.textlength(text, font=f)
    d.rectangle([x, y, x + tw + 8, y + 12], fill=fill)
    d.text((x + 4, y + 1.5), text, font=f, fill=fg)
    return tw + 8

def draw_card(d, c, x, y, w=193, h=150, hero=False):
    (n, head, body, why, stat, date, src, status, region, field, skey) = c
    d.rectangle([x, y, x + w, y + h], fill=CARDBG, outline=TEAL, width=1)
    if hero:
        scene(d, skey, x, y, 280, h)
        d.rectangle([x, y, x + 280, y + h], outline=TEAL, width=1)
        d.ellipse([x + 4, y + 4, x + 24, y + 24], fill=TEAL)
        d.text((x + 8, y + 7), str(n), font=sans_b(11), fill=WHITE)
        f = sans_b(13)
        sw = d.textlength(stat, font=f)
        d.rectangle([x + 280 - sw - 14, y + 4, x + 274, y + 24], fill=RED)
        d.text((x + 280 - sw - 7, y + 7), stat, font=f, fill=WHITE)
        tx, tw = x + 292, 696
        d.text((tx, y + 8), head, font=serif_b(19), fill=INK)
        bl = flow(d, body, sans(11), tw, 2)
        put_lines(d, bl, tx, y + 36, sans(11), INK, 14)
        wl = flow(d, "WHY IT MATTERS: " + why, sans_i(10), tw, 1)
        put_lines(d, wl, tx, y + 66, sans_i(10), MUTED, 12)
        cx = tx
        cx += _chip(d, cx, y + 86, status, CHIP_FILL[status], WHITE) + 6
        d.text((cx, y + 87), "%s  ·  %s  ·  %s" % (RSHORT[region], date, src),
               font=sans(9), fill=MUTED)
    else:
        scene(d, skey, x, y, w, 48)
        d.ellipse([x + 3, y + 3, x + 21, y + 21], fill=TEAL)
        d.text((x + 7, y + 6), str(n), font=sans_b(10), fill=WHITE)
        f = sans_b(9)
        sw = d.textlength(stat, font=f)
        d.rectangle([x + w - sw - 10, y + 3, x + w - 4, y + 17], fill=RED)
        d.text((x + w - sw - 7, y + 5), stat, font=f, fill=WHITE)
        hl = flow(d, head, sans_b(11), w - 8, 2)
        put_lines(d, hl, x + 4, y + 52, sans_b(11), INK, 11)
        bl = flow(d, body, sans(9), w - 8, 3)
        put_lines(d, bl, x + 4, y + 76, sans(9), INK, 9)
        wl = flow(d, "WHY: " + why, sans_i(9), w - 8, 1)
        put_lines(d, wl, x + 4, y + 105, sans_i(9), MUTED, 9)
        cx = x + 4
        cx += _chip(d, cx, y + 122, status, CHIP_FILL[status], WHITE) + 5
        d.text((cx, y + 123), "%s · %s" % (RSHORT[region], date), font=sans(8), fill=MUTED)
        sl = flow(d, src, sans(8), w - 8, 1)
        put_lines(d, sl, x + 4, y + 137, sans(8), MUTED, 9)

# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # ---- masthead
    d.text((12, 6), "THE WORLD IN ONE PICTURE", font=serif_b(30), fill=INK)
    dt = "SUNDAY 6 DECEMBER 2026"
    d.text((W - 12 - d.textlength(dt, font=sans_b(15)), 14), dt, font=sans_b(15), fill=TEAL)
    d.line([12, 44, W - 12, 44], fill=TEAL, width=2)
    d.text((12, 48), "UKRAINE'S LIGHTS GO OUT ALL DAY", font=serif_b(34), fill=INK)
    d.text((12, 86), "Round-the-clock blackouts across most regions as the grid reels — plus Albanese's 2028 vow, the Gambia count and a 45°C Australian heatwave.",
           font=sans_i(13), fill=MUTED)
    # ---- red strap
    d.rectangle([0, 104, W, 124], fill=RED)
    strap = "ALSO:  Albanese to contest 2028  ·  Gambia counts on  ·  45°C heatwave  ·  Eisenkot deadline  ·  Bitcoin $43K"
    d.text(((W - d.textlength(strap, font=sans_b(12))) / 2, 108), strap, font=sans_b(12), fill=WHITE)
    # ---- region pills (computed from the data, not hard-coded)
    all_stories = [(c[8], c[9]) for c in CARDS] + [(b[4], b[5]) for b in BRIEFS]
    from collections import Counter
    rc = Counter(r for r, _ in all_stories)
    fc = Counter(f for _, f in all_stories)
    assert len(all_stories) == 12, len(all_stories)
    assert len(rc) == 7, sorted(rc)
    assert len(fc) == 7, sorted(fc)
    assert max(rc.values()) <= 3, rc.most_common(3)
    pills = sorted(rc.items(), key=lambda kv: (-kv[1], kv[0]))
    f = sans_b(9)
    widths = [d.textlength("%s %d" % (RSHORT[r], n), font=f) + 14 for r, n in pills]
    total = sum(widths) + 6 * (len(pills) - 1)
    x = (W - total) / 2
    y = 128
    for (r, n), pw in zip(pills, widths):
        d.rounded_rectangle([x, y, x + pw, y + 18], radius=9, outline=TEAL, width=1, fill=PAPER2)
        d.text((x + 7, y + 4), "%s %d" % (RSHORT[r], n), font=f, fill=TEAL)
        x += pw + 6
    # ---- KPI strip with superscript card numbers
    y = 152
    bw = (1000 - 5 * 4) / 6
    for i, (num, lab, cardno) in enumerate(KPI):
        bx = 12 + i * (bw + 4)
        d.rectangle([bx, y, bx + bw, y + 38], fill=PAPER2, outline=TEAL, width=1)
        nf = serif_b(19)
        nw = d.textlength(num, font=nf)
        nx = bx + (bw - nw) / 2
        d.text((nx, y + 2), num, font=nf, fill=RED)
        sf = sans_b(10)
        d.text((nx + nw + 1, y + 1), str(cardno), font=sf, fill=TEAL)
        lf = sans(8)
        ll = flow(d, lab, lf, bw - 8, 2)
        ly = y + 24
        for ln in ll:
            d.text((bx + (bw - d.textlength(ln, font=lf)) / 2, ly), ln, font=lf, fill=MUTED)
            ly += 9
    # ---- hero card + one row of five cards
    draw_card(d, CARDS[0], 12, 194, w=1000, h=108, hero=True)
    for i, c in enumerate(CARDS[1:]):
        draw_card(d, c, 12 + i * (193 + 8), 306, w=193, h=150)
    # ---- map band
    d.text((12, 470), "WHERE IT HAPPENED — 6 PLACES", font=sans_b(12), fill=TEAL)
    d.line([12, 486, W - 12, 486], fill=TEAL, width=1)
    draw_map(d, 12, 490, 560, 180)
    for i, (n, name, lon, lat) in enumerate(PLACES):
        col, row = divmod(i, 3)
        lx = 588 + col * 210
        ly = 492 + row * 56
        d.ellipse([lx, ly + 1, lx + 12, ly + 13], fill=RED)
        d.text((lx + 3.5, ly + 2.5), str(n), font=sans_b(8), fill=WHITE)
        d.text((lx + 16, ly + 2), name, font=sans(10), fill=INK)
        hl2 = flow(d, CARDS[n - 1][1], sans(8), 190, 2)
        put_lines(d, hl2, lx + 16, ly + 16, sans(8), MUTED, 9)
    # ---- briefs
    d.text((12, 684), "ALSO ON SUNDAY 6 DECEMBER · 6 MORE DATED STORIES", font=sans_b(12), fill=TEAL)
    d.line([12, 700, W - 12, 700], fill=TEAL, width=1)
    bf = sans(10)
    for i, (n, head, src, status, region, field) in enumerate(BRIEFS):
        col, row = divmod(i, 3)
        bx = 12 + col * 508
        by = 706 + row * 16
        d.text((bx, by), "%d. %s" % (n, head), font=bf, fill=INK)
        tail = "— %s [%s]" % (src, status)
        d.text((bx + 496 - d.textlength(tail, font=bf), by), tail, font=bf, fill=MUTED)
        tw = d.textlength("%d. %s" % (n, head), font=bf) + d.textlength(tail, font=bf) + 8
        if tw > 496:
            warns.append("BRIEF OVERFLOW #%d: %r" % (n, head))
    # ---- timeline
    d.text((12, 766), "THE DAY SO FAR — UTC", font=sans_b(12), fill=TEAL)
    d.line([12, 782, W - 12, 782], fill=TEAL, width=1)
    tw_ = (1000 - 2 * 6) / 3
    for i, (t, ev) in enumerate(TIMELINE):
        tx = 12 + i * (tw_ + 6)
        d.text((tx, 786), t, font=sans_b(10), fill=RED)
        el = flow(d, ev, sans(9), tw_, 2)
        put_lines(d, el, tx, 800, sans(9), INK, 10)
    # ---- date check
    d.text((12, 834), "DATE CHECK — WHAT WE LEFT OUT ON PURPOSE", font=sans_b(11), fill=TEAL)
    d.line([12, 850, W - 12, 850], fill=TEAL, width=1)
    d.text((12, 854), "EARLIER, LEFT OFF:", font=sans_b(9), fill=RED)
    el = flow(d, DATECHECK_EARLIER, sans(9), 868, 3)
    put_lines(d, el, 144, 854, sans(9), INK, 10)
    d.text((12, 894), "NOT YET:", font=sans_b(9), fill=RED)
    nl = flow(d, DATECHECK_NOTYET, sans(9), 868, 1)
    put_lines(d, nl, 144, 894, sans(9), INK, 10)
    # ---- editor's note + footer
    note = "EDITOR'S NOTE — By region: Eastern Europe 1 · Oceania 2 · Sub-Saharan Africa 2 · Middle East 3 · Global 1 · North America 2 · South Asia 1 = 12 stories, all first reported Sunday 6 December 2026."
    nl2 = flow(d, note, sans_i(9), 1000, 1)
    put_lines(d, nl2, 12, 912, sans_i(9), MUTED, 10)
    foot = "12 dated stories · 7 regions · 7 fields · COVERAGE: SUN 6 DEC 2026, 00:00-01:30 UTC · MORNING EDITION — DAY IN PROGRESS · HOW SURE: CONFIRMED = two outlets agree · REPORTED = one outlet, detail unconfirmed · OFFICIAL = agency statement"
    fl = flow(d, foot, sans(8), 1000, 2)
    put_lines(d, fl, 12, 930, sans(8), MUTED, 9)
    img.save(OUT, format="PNG")
    import hashlib
    raw = open(OUT, "rb").read()
    print("saved %s %d bytes sha256 %s" % (OUT, len(raw), hashlib.sha256(raw).hexdigest()))
    print("stories=%d regions=%d fields=%d max_region=%d (%s)" %
          (len(all_stories), len(rc), len(fc), max(rc.values()), rc.most_common(1)[0][0]))
    print("region counts:", dict(sorted(rc.items(), key=lambda kv: -kv[1])))
    print("fields:", sorted(fc))
    print("LAYOUT WARNINGS: %d" % len(warns))
    for w_ in warns:
        print("  WARN:", w_)

if __name__ == "__main__":
    main()
