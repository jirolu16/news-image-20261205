#!/usr/bin/env python3
"""Front page of Saturday 5 December 2026 as one PNG.

Renders entry.png (1024x1024) next to this script: a broadsheet-style
summary of the day's world news — 13 numbered story panels with drawn
scenes, a world map with the story pins, 27 short briefs, a numbers rail,
a UTC timeline strip and a date-check footer. Pure Pillow, no network,
no clock, no randomness: the same bytes every run.

The story list, sources and verification notes live in stories.md.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
REG = "DejaVuSans.ttf"
BOLD = "DejaVuSans-Bold.ttf"
SERIF = "DejaVuSerif-Bold.ttf"

W = H = 1024
M = 12                      # outer margin
CW = W - 2 * M              # content width: 1000

PAPER = (251, 247, 238)
CARD = (255, 253, 248)
INK = (26, 26, 26)
NAVY = (16, 30, 62)
RED = (176, 32, 32)
DARKRED = (148, 20, 20)
GOLD = (238, 198, 78)
GREY = (112, 107, 97)
WHITE = (255, 255, 255)
SKY = (231, 238, 246)
SEA = (66, 124, 184)

CERT_COLOUR = {
    "OFFICIAL": (30, 76, 154),
    "CONFIRMED": (44, 122, 48),
    "REPORTED": (172, 120, 0),
    "CLAIM": (172, 46, 46),
}

REGION_COLOUR = {
    "West Europe": (28, 98, 172),
    "East Europe": (122, 58, 148),
    "Middle East": (188, 30, 30),
    "South Asia": (212, 100, 0),
    "East Asia": (44, 122, 48),
    "Southeast Asia": (126, 126, 16),
    "Africa": (168, 58, 120),
    "North America": (46, 60, 156),
    "South America": (82, 104, 44),
    "Oceania": (20, 120, 120),
    "Global": (68, 68, 68),
}

REGION_COUNT = [
    ("West Europe", 5), ("East Europe", 3), ("Middle East", 7),
    ("South Asia", 1), ("Southeast Asia", 2), ("East Asia", 4),
    ("Africa", 6), ("North America", 8), ("South America", 1),
    ("Oceania", 1), ("Global", 2),
]

DAY_NUMBERS = [
    ("950", "people rescued at the Reko Diq mine"),
    ("26", "killed in the Fujian tunnel fire"),
    ("62", "Papua unrest death toll"),
    ("3,302", "billionaires worldwide, a record (UBS)"),
    ("600,000+", "Russian troops killed in Ukraine, per the MI6 chief"),
    ("2bn", "stars in Gaia's new Milky Way map"),
]

DAY_TIMELINE = [
    ("19:17", "Hasan pronounced dead at Fort Hood"),
]

# n, place, region, field, certainty, stat, ribbon, headline, summary,
# why-it-matters (leads only), sources, lon, lat, scene key
PANELS = [
    (1, "Chagai, Balochistan", "South Asia", "Conflict", "CONFIRMED",
     "5 KILLED · ~950 RESCUED · ~2 DOZEN HELD", "FOREIGN WORKERS HELD",
     "Militants seize hostages at Reko Diq mine",
     "Fighters stormed Barrick's copper-gold camp after midnight; "
     "forces cleared most of it and brought ~950 people to safety.",
     "The biggest attack yet on Pakistan's flagship mining project; "
     "foreign workers at risk.",
     "BBC News · Reuters · AP", 62.0, 29.1, "rekodiq"),
    (2, "Strait of Hormuz", "Middle East", "Conflict", "REPORTED",
     "F-16 DOWN · PILOT RESCUED", "IRAN BLAMES US FIRE",
     "Iran says US F-16 was hit by friendly fire",
     "Iran says a US F-16 that went down near Hormuz on Friday was hit "
     "by mistake by US forces; Trump says the pilot was rescued.",
     "Shows how close US and Iranian forces are in the oil waterway.",
     "France 24 · BBC News", 56.3, 26.5, "f16"),
    (3, "Kyiv", "East Europe", "Conflict", "CONFIRMED",
     "AT LEAST 8 KILLED · DAM HIT", "WINTER STRIKES",
     "Russian strikes kill at least 8; dam targeted",
     "A large attack killed at least eight in Kyiv, Kaniv and "
     "Zaporizhzhia; a main target was the Kaniv dam on the Dnipro.",
     "Strikes on power and dams threaten heat and light as winter "
     "begins.",
     "Le Monde · The Guardian · The Hindu", 30.5, 50.45, "kyiv"),
    (4, "Fujairah", "Middle East", "Conflict", "REPORTED",
     "3 TANKERS HIT, IRAN CLAIMS", "GULF SHIPPING AT RISK",
     "Tankers catch fire off UAE after attacks near Hormuz",
     "Tankers were hit by projectiles off the UAE coast; an Indian "
     "tanker with 33 crew was targeted and all crew are safe.",
     None, "Middle East Eye · Yonhap · The Hindu", 56.4, 25.1,
     "tankers"),
    (5, "Fort Hood", "North America", "Justice", "CONFIRMED",
     "FIRST SINCE 1961 · DEAD 1:17 PM CT", "17 YEARS AFTER 13 KILLED",
     "Fort Hood shooter executed by firing squad",
     "Nidal Hasan, who killed 13 at Fort Hood in 2009, was executed by "
     "a 14-soldier firing squad; the Supreme Court denied his appeal.",
     None, "US Army · AP", -97.8, 31.1, "forthood"),
    (6, "Washington", "North America", "Tech", "CONFIRMED",
     "'I DON'T RECALL' 138 TIMES", "CHIP PROBE DEEPENS",
     "Nvidia chief 'didn't recall' 138 times in testimony",
     "Jensen Huang said 'I don't recall' 138 times in 12 hours of "
     "closed testimony; Trump defended him; Nvidia delayed its filing.",
     None, "BBC News · CNBC · Sky News", -77.0, 38.9, "nvidia"),
    (7, "Fujian", "East Asia", "Disaster", "CONFIRMED",
     "26 KILLED · BUS TRAPPED", "DEADLIEST IN YEARS",
     "Fujian tunnel truck fire kills 26",
     "A truck's tyres caught fire in the 2.4 km Jikeng Tunnel, trapping "
     "a bus behind it; the toll of 26 was reported Saturday.",
     None, "CCTV via Reuters · CBS News · The Guardian", 118.0, 26.0,
     "fujian"),
    (8, "Banjul", "Africa", "Politics", "CONFIRMED",
     "6 CHALLENGERS · 3RD TERM BID", "PRICES, BLACKOUTS, JOBS",
     "Gambia votes on Barrow's bid for a third term",
     "Gambians voted for president; incumbent Adama Barrow faces six "
     "challengers and is favoured to win a third term.",
     None, "Africanews · DW", -16.6, 13.5, "gambia"),
    (9, "Riyadh", "Middle East", "Conflict", "CONFIRMED",
     "MISSILE DOWN · PIER HIT", "WAR WIDENS",
     "Saudi Arabia intercepts Houthi missile aimed at Riyadh",
     "The coalition said it downed Houthi drones and a missile aimed at "
     "Riyadh; a missile hit the pier at Farasan Island.",
     None, "Fox News · The Straits Times · The Hindu", 46.7, 24.7,
     "riyadh"),
    (10, "Davos", "West Europe", "Economy", "CONFIRMED",
     "ECB CHIEF TO RUN DAVOS", "CENTRAL BANKER TAKES OVER",
     "Lagarde chosen to lead World Economic Forum",
     "The Forum named ECB president Christine Lagarde as its next chief "
     "as her ECB term wraps up; the offer was unanimous.",
     None, "Africanews · DW", 9.8, 46.8, "lagarde"),
    (11, "Gaza", "Middle East", "Disaster", "CONFIRMED",
     "22,000 TENTS FLOODED", "WINTER CLOSES IN",
     "Floods hit Gaza tent camps as meningitis cases rise",
     "Heavy rain flooded camps where ~1.4m displaced people live; WHO "
     "reported 570+ suspected meningitis cases since mid-October.",
     None, "South China Morning Post · UN News · PBS NewsHour", 34.45,
     31.5, "gaza"),
    (12, "New York", "North America", "Economy", "CONFIRMED",
     "BELOW $41K · DOWN 5% IN A DAY", "TWO-YEAR LOW",
     "Bitcoin falls below $41,000 on encryption fears",
     "Bitcoin traded below $41,000, down 5% on the day, on fears AI and "
     "quantum computing could break its encryption.",
     None, "CNBC", -74.0, 40.7, "bitcoin"),
    (13, "Near-Earth space", "East Asia", "Space", "REPORTED",
     "FIRST SAMPLES FROM 2016 HO3", "SMALLEST BODY SAMPLED",
     "China's Tianwen-2 collects first asteroid samples",
     "Tianwen-2 collected its first samples from asteroid 2016 HO3 "
     "using a sampler from about 30 metres; return due 2027.",
     None, "South China Morning Post", 116.4, 39.9, "tianwen"),
]

# number, text, source
BRIEFS = [
    (14, "Iran holds firm on Hormuz conditions at Doha Forum; "
         "Guterres says a deal is possible",
     "Middle East Eye · CBS News · The Guardian"),
    (15, "MI6 chief warns of AI risks and Russian escalation; "
         "600,000+ Russian troops killed",
     "CBS News · Al Jazeera · The Guardian"),
    (16, "Hezbollah protests turn tense in Lebanon; Qassem vows "
         "more protests", "The Straits Times · DW · Le Monde"),
    (17, "Lula warns Mercosur partners over separate trade deals "
         "at the Montevideo summit",
     "Euronews · Folha de S.Paulo · ANSA"),
    (18, "Papua unrest death toll reaches 62 in Indonesia",
     "RNZ Pacific · BBC News · The Guardian"),
    (19, "Gunmen kill at least 50 in central Nigerian villages",
     "The Hindu"),
    (20, "Russia expands bases near Finland as Estonia closes "
         "border; France to halve Russian tourist visas",
     "Japan Times · Le Monde · France 24"),
    (21, "France and Britain push tougher steps on Russia's "
         "shadow fleet; 18 vessels boarded in 18 months",
     "Le Figaro · NZZ · OilPrice"),
    (22, "Japan reports Russian helicopter near Senkakus; plans "
         "troop cut of 10,000", "Japan Times"),
    (23, "China reported to have used AI to hack US agencies, "
         "NYT reports", "The Straits Times · Japan Times"),
    (24, "Trial Ebola vaccine brings hope in DR Congo", "Euronews"),
    (25, "Generic HIV prevention drug lenacapavir reaches Zambia "
         "at ~$40 a person a year", "News Observatory"),
    (26, "Trump names Mike Waltz White House press secretary "
         "from January", "UPI · BBC News · CNBC"),
    (27, "Plane drops leaflets over Havana; Cuba condemns flight",
     "BBC News · The Guardian · Folha de S.Paulo"),
    (28, "Putin to skip Trump-hosted G20; Lavrov to lead Russian "
         "delegation", "Japan Times · UPI"),
    (29, "ICC hears testimony linking Duterte to death squads",
     "Asahi Shimbun"),
    (30, "ICE officer shoots man in Texas; witness accounts "
         "differ", "The Guardian · Al Jazeera · Japan Times"),
    (31, "Girl, 11, dies on small boat crossing the Channel",
     "The Guardian · BBC"),
    (32, "Shiveluch volcano erupts in Kamchatka; ash column "
         "10 km high", "The Guardian"),
    (33, "TSMC adds $100bn to Arizona buildout, now $265bn",
     "CNBC"),
    (34, "Gaia unveils 2-billion-star map of our galaxy",
     "Phys.org"),
    (35, "Hidden glaciers found inside Martian craters",
     "Phys.org"),
    (36, "Hadjar takes maiden F1 pole in Abu Dhabi",
     "BBC Sport · Guardian Sport"),
    (37, "Chelsea beat Liverpool 3-0 at Stamford Bridge",
     "Al Jazeera · Sky Sports"),
    (38, "Sydney Sixers win third WBBL title in a last-over "
         "finish", "ABC News · Sky Sports"),
    (39, "Pretorius, 20, becomes youngest to score centuries in "
         "all three formats", "Al Jazeera"),
    (40, "Seychelles wins UN Champion of the Earth award for "
         "marine conservation", "Africanews"),
]

DATE_CHECK = (
    "Counted only events that happened or were first reported on "
    "Sat 5 Dec 2026, in any time zone. Anchoring: P1's figures are "
    "Saturday's as reported during the day (5 killed, ~950 rescued, "
    "~2 dozen held); the rescue was still under way. P2's jet went "
    "down Friday; counted is Saturday's claim and the rescue. P7's "
    "fire began 23:50 Friday local time; counted is Saturday's toll "
    "of 26. P8 was voting day only; no winner is reported here."
)
LEFT_OUT = (
    "Left out: Friday's US jobs report (-6,000) and stock slide "
    "(S&P 500 -1.47%): Friday 4 Dec events. El Nino record, India's "
    "rate rise, the Sarov blast, Russia summoning UK/French envoys, "
    "Yoon's sentence cut, Eisenkot's claim, Gonzalez's return, "
    "France returning 'human zoo' remains: all first reported 4 Dec "
    "(or earlier). Spain's election was Sunday 29 Nov, not 5 Dec."
)
LEGEND = ("CONFIRMED = 2+ outlets · OFFICIAL = on the record · "
          "REPORTED = wires · CLAIM = one side's account.")


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def text_w(d, s, f):
    box = d.textbbox((0, 0), s, font=f)
    return box[2] - box[0]


def shrink(d, s, name, size, maxw, floor=6):
    """Font shrunk from size until s fits maxw."""
    while size > floor and text_w(d, s, font(name, size)) > maxw:
        size -= 1
    return font(name, size)


def centred(d, cx, y, s, f, fill):
    d.text((cx - text_w(d, s, f) / 2, y), s, font=f, fill=fill)


def wrap_text(d, text, f, maxw, limit=None):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if text_w(d, trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    if limit and len(lines) > limit:
        lines = lines[:limit]
        tail = lines[-1]
        while tail and text_w(d, tail + "…", f) > maxw:
            tail = tail[:-1].rstrip()
        lines[-1] = tail + "…"
    return lines


def wrap_rich(d, segs, maxw, limit):
    """Wrap styled segments [(text, font, fill), ...] into lines of
    (word, font, fill) tokens, at most limit lines."""
    toks = []
    for text, f, fill in segs:
        for word in text.split():
            toks.append((word, f, fill))
    gap = text_w(d, " ", segs[0][1])
    lines, cur, curw = [], [], 0
    for word, f, fill in toks:
        ww = text_w(d, word, f)
        add = ww if not cur else ww + gap
        if curw + add <= maxw or not cur:
            cur.append((word, f, fill))
            curw += add
        else:
            lines.append(cur)
            cur = [(word, f, fill)]
            curw = ww
    if cur:
        lines.append(cur)
    if len(lines) > limit:
        lines = lines[:limit]
        lines[-1] = lines[-1] + [("…", segs[0][1], segs[0][2])]
    return lines


def paint_rich(d, x, y, lines, step):
    widths = {}
    for i, line in enumerate(lines):
        cx = x
        for word, f, fill in line:
            d.text((cx, y + i * step), word, font=f, fill=fill)
            key = id(f)
            if key not in widths:
                widths[key] = text_w(d, " ", f)
            cx += text_w(d, word, f) + widths[key]


# ---------------------------------------------------------------- scenes
# Each scene draws inside (x, y, w, h); the caller fills the backdrop.
# All are simple vector illustrations drawn with Pillow primitives.

def scene_rekodiq(d, x, y, w, h):
    # desert mine camp at night: headframe tower, tents, searchlight
    d.polygon([(x, y + h), (x + w * 0.3, y + h - 16),
               (x + w * 0.7, y + h - 10), (x + w, y + h - 14),
               (x + w, y + h)], fill=(150, 118, 74))
    # headframe tower
    tx = x + w // 2 - 4
    d.line([(tx, y + h - 6), (tx + 4, y + 2)], fill=INK, width=2)
    d.line([(tx + 12, y + h - 6), (tx + 8, y + 2)], fill=INK, width=2)
    d.line([(tx - 2, y + 12), (tx + 14, y + 12)], fill=INK, width=2)
    d.rectangle([tx + 2, y, tx + 10, y + 6], fill=INK)
    # tents
    for hx, hs in ((x + 12, 20), (x + w - 34, 24)):
        hy = y + h - 8
        d.rectangle([hx, hy - 9, hx + hs, hy], fill=(238, 232, 212))
        d.polygon([(hx - 2, hy - 9), (hx + hs // 2, hy - 16),
                   (hx + hs + 2, hy - 9)], fill=(150, 60, 40))
    # searchlight beam from the tower
    d.polygon([(tx + 6, y + 4), (x + w - 6, y + h - 14),
               (x + w - 6, y + h - 4)], fill=(250, 240, 180))
    # smoke puffs
    for i in range(3):
        r = 3 + i * 2
        d.ellipse([x + 18 - r, y + 10 - i * 3 - r, x + 18 + r,
                   y + 10 - i * 3 + r], fill=(120, 120, 124))


def scene_f16(d, x, y, w, h):
    # jet over the sea, a small rescue boat below
    wy = y + h - 10
    d.rectangle([x, wy, x + w, y + h], fill=SEA)
    for wx in range(int(x + 6), int(x + w - 10), 20):
        d.arc([wx, wy - 2, wx + 12, wy + 4], 180, 360, fill=WHITE,
              width=1)
    # jet silhouette
    jx, jy = x + w // 2, y + 10
    d.ellipse([jx - 24, jy - 3, jx + 24, jy + 3], fill=INK)
    d.polygon([(jx + 20, jy - 2), (jx + 34, jy - 8), (jx + 34, jy + 2)],
              fill=INK)
    d.polygon([(jx - 4, jy + 2), (jx + 4, jy + 12), (jx + 10, jy + 2)],
              fill=INK)
    d.polygon([(jx - 4, jy - 2), (jx + 2, jy - 10), (jx + 8, jy - 2)],
              fill=INK)
    d.line([(jx - 28, jy), (jx - 36, jy - 4)], fill=INK, width=2)
    # parachute + rescue boat
    px = x + w - 26
    d.arc([px - 8, y + 2, px + 8, y + 12], 180, 360, fill=RED, width=2)
    d.line([(px - 8, y + 10), (px, y + 18)], fill=INK, width=1)
    d.line([(px + 8, y + 10), (px, y + 18)], fill=INK, width=1)
    bx = x + 16
    d.polygon([(bx, wy + 2), (bx + 26, wy + 2), (bx + 22, wy + 8),
               (bx + 4, wy + 8)], fill=(200, 40, 40))
    d.line([(bx + 12, wy + 2), (bx + 12, wy - 6)], fill=INK, width=2)
    d.polygon([(bx + 12, wy - 6), (bx + 22, wy - 2), (bx + 12, wy - 2)],
              fill=WHITE)


def scene_kyiv(d, x, y, w, h):
    # dam wall across the river, a pylon, a burst over the far bank
    wy = y + h - 12
    d.rectangle([x, wy, x + w, y + h], fill=SEA)
    d.rectangle([x + 8, y + 12, x + w - 8, wy + 2], fill=(116, 120, 134))
    for gx in range(int(x + 14), int(x + w - 12), 18):
        d.rectangle([gx, y + 16, gx + 8, y + 22], fill=GOLD)
    # water spilling over the dam
    for sx in range(int(x + 20), int(x + w - 20), 26):
        d.line([(sx, wy + 2), (sx - 3, y + h - 2)], fill=WHITE, width=2)
    # power pylon on the left
    px = x + 14
    d.line([(px, y + 4), (px + 8, y + 4)], fill=INK, width=2)
    d.line([(px + 4, y + 4), (px + 4, y + 12)], fill=INK, width=2)
    d.line([(px, y + 12), (px + 8, y + 12)], fill=INK, width=2)
    # explosion burst top right
    cx, cy = x + w - 22, y + 8
    for a in range(0, 360, 45):
        x1 = cx + 4 * math.cos(math.radians(a))
        y1 = cy + 4 * math.sin(math.radians(a))
        x2 = cx + 9 * math.cos(math.radians(a))
        y2 = cy + 9 * math.sin(math.radians(a))
        d.line([(x1, y1), (x2, y2)], fill=(240, 160, 40), width=2)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(220, 90, 30))


def scene_tankers(d, x, y, w, h):
    # two tankers on a dark sea, one burning, mines bobbing
    wy = y + h - 12
    d.rectangle([x, wy, x + w, y + h], fill=(40, 70, 110))
    for wx in range(int(x + 6), int(x + w - 10), 22):
        d.arc([wx, wy - 2, wx + 12, wy + 4], 180, 360, fill=WHITE,
              width=1)
    # tanker one, burning
    hx = x + 10
    d.rectangle([hx, wy - 8, hx + 58, wy + 2], fill=(52, 52, 58))
    d.rectangle([hx + 6, wy - 15, hx + 34, wy - 8], fill=(146, 58, 48))
    d.rectangle([hx + 40, wy - 19, hx + 48, wy - 8], fill=(226, 224, 216))
    d.polygon([(hx + 42, wy - 20), (hx + 47, wy - 30), (hx + 52, wy - 20)],
              fill=(220, 90, 30))
    d.ellipse([hx + 43, wy - 34, hx + 51, wy - 26], fill=(240, 160, 40))
    # tanker two, intact
    hx2 = x + w - 68
    d.rectangle([hx2, wy - 8, hx2 + 58, wy + 2], fill=(70, 70, 76))
    d.rectangle([hx2 + 8, wy - 14, hx2 + 30, wy - 8], fill=(146, 58, 48))
    # spiked mine between them
    mx, my = x + w // 2, wy + 5
    d.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=INK)
    d.line([(mx - 7, my), (mx + 7, my)], fill=INK, width=1)
    d.line([(mx, my - 7), (mx, my + 7)], fill=INK, width=1)


def scene_forthood(d, x, y, w, h):
    # courthouse columns, a US flag, a clock at 1:17
    base = y + h - 4
    for cx in range(int(x + 12), int(x + w - 40), 22):
        d.rectangle([cx, y + 12, cx + 10, base], fill=(200, 194, 176))
        d.rectangle([cx - 2, y + 8, cx + 12, y + 12], fill=(160, 152, 132))
    d.rectangle([x + 8, y + 6, x + w - 8, y + 10], fill=(160, 152, 132))
    # flag on a pole at the right
    fx = x + w - 22
    d.line([(fx, y + 4), (fx, base)], fill=INK, width=2)
    d.rectangle([fx + 1, y + 5, fx + 19, y + 10], fill=(200, 40, 40))
    d.rectangle([fx + 1, y + 10, fx + 19, y + 15], fill=WHITE)
    d.rectangle([fx + 1, y + 15, fx + 19, y + 20], fill=(200, 40, 40))
    d.rectangle([fx + 1, y + 5, fx + 8, y + 12], fill=(30, 60, 140))
    # clock face
    cx, cy = x + w // 2, y + h // 2 + 6
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=WHITE,
              outline=INK, width=2)
    d.line([(cx, cy), (cx + 1, cy - 7)], fill=INK, width=2)
    d.line([(cx, cy), (cx + 6, cy + 2)], fill=INK, width=2)


def scene_nvidia(d, x, y, w, h):
    # chip in the middle, red arrow falling across it, speech marks
    cx, cy = x + w // 2 - 12, y + h // 2
    d.rectangle([cx - 13, cy - 13, cx + 13, cy + 13], fill=(24, 60, 40),
                outline=GOLD, width=2)
    d.rectangle([cx - 5, cy - 5, cx + 5, cy + 5], fill=GOLD)
    for px in (cx - 13, cx, cx + 13):
        d.line([(px, cy - 16), (px, cy - 13)], fill=GOLD, width=2)
        d.line([(px, cy + 13), (px, cy + 16)], fill=GOLD, width=2)
    for py in (cy - 13, cy, cy + 13):
        d.line([(cx - 18, py), (cx - 13, py)], fill=GOLD, width=2)
        d.line([(cx + 13, py), (cx + 18, py)], fill=GOLD, width=2)
    d.line([(x + w - 8, y + 4), (x + w - 30, y + 12),
            (x + w - 44, y + 8), (x + w - 62, y + h - 8)],
           fill=RED, width=3)
    d.polygon([(x + w - 62, y + h - 8), (x + w - 56, y + h - 14),
               (x + w - 52, y + h - 4)], fill=RED)
    # quotation marks top left
    d.text((x + 6, y + 2), "\u201c", font=font(BOLD, 18), fill=GREY)
    d.text((x + 16, y + 2), "\u201d", font=font(BOLD, 18), fill=GREY)


def scene_fujian(d, x, y, w, h):
    # tunnel mouth: dark arch, flames inside, bus silhouette behind
    d.rectangle([x, y, x + w, y + h], fill=(90, 86, 80))
    d.pieslice([x + 8, y - 6, x + w - 8, y + h + 6], 180, 360,
               fill=(30, 28, 26))
    # flames inside the arch
    fx = x + w // 2
    d.polygon([(fx - 16, y + h - 4), (fx - 6, y + 8), (fx + 2, y + h - 4)],
              fill=(220, 90, 30))
    d.polygon([(fx - 2, y + h - 4), (fx + 6, y + 14), (fx + 14, y + h - 4)],
              fill=(240, 160, 40))
    # bus silhouette at the left
    bx, by = x + 8, y + h - 14
    d.rectangle([bx, by - 8, bx + 26, by], fill=(40, 40, 44))
    for wx in range(int(bx + 4), int(bx + 24), 8):
        d.rectangle([wx, by - 6, wx + 4, by - 3], fill=GOLD)
    # smoke drifting out of the mouth
    for i in range(3):
        r = 3 + i * 2
        d.ellipse([x + w - 24 - r, y + 6 - i * 2 - r, x + w - 24 + r,
                   y + 6 - i * 2 + r], fill=(120, 120, 124))


def scene_gambia(d, x, y, w, h):
    # ballot box under a bright sun, a queue of voters
    cx, cy = x + 20, y + 12
    d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(240, 160, 40))
    for a in range(0, 360, 45):
        x1 = cx + 11 * math.cos(math.radians(a))
        y1 = cy + 11 * math.sin(math.radians(a))
        x2 = cx + 14 * math.cos(math.radians(a))
        y2 = cy + 14 * math.sin(math.radians(a))
        d.line([(x1, y1), (x2, y2)], fill=(240, 160, 40), width=2)
    # ballot box
    bx = x + w - 52
    d.rectangle([bx, y + h - 20, bx + 40, y + h - 2], fill=(66, 70, 80))
    d.rectangle([bx + 6, y + h - 17, bx + 34, y + h - 14], fill=INK)
    d.polygon([(bx + 12, y + h - 26), (bx + 28, y + h - 26),
               (bx + 25, y + h - 17), (bx + 15, y + h - 17)], fill=WHITE,
              outline=INK)
    # voters: simple standing figures
    for vx in range(int(x + 34), int(x + w - 58), 16):
        d.ellipse([vx - 3, y + h - 22, vx + 3, y + h - 16],
                  fill=(44, 122, 48))
        d.rectangle([vx - 3, y + h - 16, vx + 3, y + h - 2],
                    fill=(44, 122, 48))
    d.polygon([(x + 8, y + h - 2), (x + w // 2, y + h - 12),
               (x + w, y + h - 6), (x + w, y + h), (x, y + h)],
              fill=(92, 136, 70))


def scene_riyadh(d, x, y, w, h):
    # towers along the bottom, an interceptor burst high above, a pier
    base = y + h - 4
    for bx, bh, bw in ((x + 6, 16, 18), (x + 28, 24, 14),
                       (x + 46, 12, 20)):
        d.rectangle([bx, base - bh, bx + bw, base], fill=(70, 74, 88))
        for wyy in range(int(base - bh + 3), int(base - 3), 6):
            d.rectangle([bx + 3, wyy, bx + 6, wyy + 3], fill=GOLD)
    # tall needle tower
    d.rectangle([x + w - 40, base - 28, x + w - 32, base],
                fill=(70, 74, 88))
    d.line([(x + w - 36, base - 28), (x + w - 36, y + 2)], fill=INK,
           width=1)
    # interception burst
    cx, cy = x + w // 2 + 6, y + 10
    for a in range(0, 360, 30):
        x1 = cx + 5 * math.cos(math.radians(a))
        y1 = cy + 5 * math.sin(math.radians(a))
        x2 = cx + 10 * math.cos(math.radians(a))
        y2 = cy + 10 * math.sin(math.radians(a))
        d.line([(x1, y1), (x2, y2)], fill=(240, 160, 40), width=2)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(220, 90, 30))
    # missile trail arcing down to the burst
    d.arc([cx - 30, cy - 18, cx + 30, cy + 18], 200, 320, fill=GREY,
          width=2)
    # pier posts in the sea at the right
    d.rectangle([x + w - 14, base - 6, x + w - 2, base], fill=(40, 70, 110))


def scene_lagarde(d, x, y, w, h):
    # Davos mountains behind, a lectern with a flag, a rising line
    d.polygon([(x, y + h - 8), (x + w * 0.25, y + 4),
               (x + w * 0.5, y + h - 8)], fill=(150, 170, 196))
    d.polygon([(x + w * 0.4, y + h - 8), (x + w * 0.65, y + 2),
               (x + w * 0.9, y + h - 8)], fill=(120, 146, 176))
    d.polygon([(x + w * 0.25 - 6, y + 10), (x + w * 0.25, y + 4),
               (x + w * 0.25 + 6, y + 10)], fill=WHITE)
    d.polygon([(x + w * 0.65 - 6, y + 8), (x + w * 0.65, y + 2),
               (x + w * 0.65 + 6, y + 8)], fill=WHITE)
    # lectern
    lx = x + w // 2 - 8
    d.polygon([(lx, y + h - 14), (lx + 16, y + h - 14),
               (lx + 12, y + h - 2), (lx + 4, y + h - 2)],
              fill=(66, 70, 80))
    d.rectangle([lx - 2, y + h - 18, lx + 18, y + h - 14], fill=NAVY)
    # small EU-style flag on the lectern
    d.rectangle([lx + 4, y + h - 28, lx + 12, y + h - 19],
                fill=(30, 60, 140))
    d.ellipse([lx + 6, y + h - 26, lx + 10, y + h - 21], fill=GOLD)


def scene_gaza(d, x, y, w, h):
    # rain slanting over tents standing in flood water
    for rx in range(int(x + 8), int(x + w - 4), 15):
        d.line([(rx, y + 3), (rx - 4, y + 11)], fill=(66, 120, 190),
               width=2)
    wy = y + h - 12
    for hx, hs in ((x + 10, 22), (x + w // 2 - 6, 26), (x + w - 34, 22)):
        d.rectangle([hx, wy - 11, hx + hs, wy + 3], fill=(238, 232, 212))
        d.polygon([(hx - 3, wy - 11), (hx + hs // 2, wy - 19),
                   (hx + hs + 3, wy - 11)], fill=(150, 60, 40))
    d.rectangle([x, wy, x + w, y + h], fill=SEA)
    for wx in range(int(x + 4), int(x + w - 12), 24):
        d.arc([wx, wy - 2, wx + 14, wy + 4], 180, 360, fill=WHITE,
              width=1)


def scene_bitcoin(d, x, y, w, h):
    # big coin with a B, red arrow falling beside it
    cx, cy = x + w // 2 - 14, y + h // 2
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=(240, 160, 40),
              outline=(170, 100, 20), width=2)
    d.text((cx - 6, cy - 10), "B", font=font(BOLD, 20), fill=WHITE)
    d.line([(x + w - 10, y + 4), (x + w - 26, y + 12),
            (x + w - 38, y + 8), (x + w - 52, y + h - 8)],
           fill=RED, width=3)
    d.polygon([(x + w - 52, y + h - 8), (x + w - 46, y + h - 14),
               (x + w - 42, y + h - 4)], fill=RED)


def scene_tianwen(d, x, y, w, h):
    # starfield, a grey asteroid, a small probe with a sampler arm
    for sx, sy in ((x + 10, y + 6), (x + 34, y + 14), (x + w - 16, y + 8),
                   (x + w - 40, y + 4), (x + 60, y + 4), (x + w - 8, y + 20)):
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=GOLD)
    # asteroid
    ax, ay = x + w // 2 - 6, y + h // 2 + 4
    d.polygon([(ax - 16, ay - 4), (ax - 8, ay - 12), (ax + 6, ay - 12),
               (ax + 16, ay - 2), (ax + 10, ay + 10), (ax - 6, ay + 12),
               (ax - 14, ay + 6)], fill=(150, 146, 138),
              outline=(110, 106, 98))
    d.ellipse([ax - 4, ay - 4, ax + 2, ay + 2], fill=(110, 106, 98))
    d.ellipse([ax + 6, ay + 2, ax + 10, ay + 6], fill=(110, 106, 98))
    # probe body and panels
    px, py = x + w - 30, y + 8
    d.rectangle([px - 8, py - 4, px + 8, py + 4], fill=(30, 60, 140),
                outline=GOLD)
    d.rectangle([px - 20, py - 2, px - 8, py + 2], fill=(30, 60, 140))
    d.rectangle([px + 8, py - 2, px + 20, py + 2], fill=(30, 60, 140))
    # sampler arm reaching down to the rock
    d.line([(px - 4, py + 4), (ax + 8, ay - 10)], fill=GOLD, width=2)
    d.ellipse([ax + 4, ay - 14, ax + 12, ay - 6], fill=GOLD,
              outline=INK)


SCENES = {
    "rekodiq": scene_rekodiq, "f16": scene_f16, "kyiv": scene_kyiv,
    "tankers": scene_tankers, "forthood": scene_forthood,
    "nvidia": scene_nvidia, "fujian": scene_fujian,
    "gambia": scene_gambia, "riyadh": scene_riyadh,
    "lagarde": scene_lagarde, "gaza": scene_gaza,
    "bitcoin": scene_bitcoin, "tianwen": scene_tianwen,
}


# ---------------------------------------------------------------- header

def draw_header(d):
    # navy strip with the counts
    d.rectangle([M, 10, M + CW, 34], fill=NAVY)
    centred(d, W // 2, 16,
            "40 DATED STORIES · 11 REGIONS · 13 FIELDS · "
            "ALL FROM SAT 5 DEC 2026", font(BOLD, 14), WHITE)
    # masthead
    centred(d, W // 2, 38, "Saturday 5 December 2026", font(SERIF, 55),
            NAVY)
    # red sub-headline
    sub = ("Reko Diq hostages seized · Fort Hood execution · "
           "Fujian tunnel fire kills 26 · Bitcoin below $41,000")
    centred(d, W // 2, 104, sub, shrink(d, sub, BOLD, 16, CW), RED)
    # region tally bar
    ty, th = 122, 26
    seg = CW / len(REGION_COUNT)
    for i, (name, count) in enumerate(REGION_COUNT):
        sx = M + i * seg
        col = REGION_COLOUR[name]
        d.rectangle([sx, ty, sx + seg - 1, ty + th], fill=col)
        f1 = shrink(d, name.upper(), BOLD, 9, seg - 4, floor=6)
        centred(d, sx + seg / 2, ty + 2, name.upper(), f1, WHITE)
        centred(d, sx + seg / 2, ty + 13, str(count), font(BOLD, 11),
                WHITE)
    # UTC timeline strip
    ly = 152
    d.rectangle([M, ly, M + CW, ly + 15], fill=INK)
    d.rectangle([M, ly, M + 62, ly + 15], fill=RED)
    centred(d, M + 31, ly + 2, "SAT UTC", font(BOLD, 10), WHITE)
    fb = font(BOLD, 11)
    tx = M + 70
    for tme, lab in DAY_TIMELINE:
        d.text((tx, ly + 2), tme, font=fb, fill=GOLD)
        tx += text_w(d, tme + " ", fb)
        d.text((tx, ly + 2), lab, font=fb, fill=WHITE)
        tx += text_w(d, lab, fb)
    d.text((tx + 6, ly + 2), "·  Gambia votes · Reko Diq rescue under way",
           font=fb, fill=(198, 206, 224))


# ---------------------------------------------------------------- panels

def draw_panel(d, px, py, pw, ph, p, lead=False):
    (n, place, region, field, cert, stat, ribbon, headline, summary,
     why, sources, lon, lat, scene) = p
    accent = REGION_COLOUR[region]
    d.rectangle([px, py, px + pw, py + ph], fill=CARD, outline=accent,
                width=2)
    d.rectangle([px, py, px + pw, py + 3], fill=accent)
    # number badge
    bcx, bcy = px + 13, py + 14
    d.ellipse([bcx - 9, bcy - 9, bcx + 9, bcy + 9], fill=accent)
    centred(d, bcx, bcy - 6, str(n), font(BOLD, 11), WHITE)
    # certainty badge at the right of the header row
    cf = font(BOLD, 8)
    cbw = text_w(d, cert, cf) + 10
    d.rounded_rectangle([px + pw - cbw - 5, py + 7, px + pw - 5, py + 20],
                        3, fill=CERT_COLOUR[cert])
    centred(d, px + pw - 5 - cbw / 2, py + 9, cert, cf, WHITE)
    # tag line (shrink, then truncate with an ellipsis if still wide)
    tag = (place + " · " + field).upper()
    avail = pw - 32 - cbw - 4
    tf = shrink(d, tag, BOLD, 10, avail, floor=6)
    if text_w(d, tag, tf) > avail:
        while tag and text_w(d, tag + "…", tf) > avail:
            tag = tag[:-1].rstrip()
        tag += "…"
    d.text((px + 26, py + 8), tag, font=tf, fill=accent)
    # scene
    sx, sy, sw = px + 6, py + 24, pw - 12
    sh = 34
    d.rectangle([sx, sy, sx + sw, sy + sh], fill=SKY)
    SCENES[scene](d, sx, sy, sw, sh)
    if ribbon:
        rf = font(BOLD, 8)
        rw = text_w(d, ribbon, rf) + 8
        d.rectangle([sx + sw - rw, sy, sx + sw, sy + 12], fill=DARKRED)
        d.text((sx + sw - rw + 4, sy + 2), ribbon, font=rf, fill=WHITE)
    # stat strip
    sty = sy + sh + 2
    d.rectangle([px + 6, sty, px + pw - 6, sty + 14], fill=INK)
    centred(d, px + pw / 2, sty + 2, stat,
            shrink(d, stat, BOLD, 11, pw - 18, floor=7), WHITE)
    # headline
    hy = sty + 18
    hf = font(BOLD, 12 if lead else 10)
    for ln in wrap_text(d, headline, hf, pw - 12, 2):
        d.text((px + 6, hy), ln, font=hf, fill=INK)
        hy += 13
    # summary
    sf = font(REG, 9)
    for ln in wrap_text(d, summary, sf, pw - 12, 2):
        d.text((px + 6, hy + 1), ln, font=sf, fill=INK)
        hy += 11
    # why-it-matters on leads
    if why:
        wf = font(REG, 8)
        segs = [("WHY IT MATTERS ", font(BOLD, 8), RED), (why, wf, INK)]
        lines = wrap_rich(d, segs, pw - 12, 2)
        paint_rich(d, px + 6, hy + 2, lines, 10)
    # source credit
    srcf = shrink(d, sources, REG, 8, pw - 12, floor=6)
    d.text((px + 6, py + ph - 11), sources, font=srcf, fill=GREY)


def draw_numbers_rail(d, rx, ry, rw, rh):
    d.rectangle([rx, ry, rx + rw, ry + rh], fill=NAVY)
    centred(d, rx + rw / 2, ry + 7, "THE DAY IN NUMBERS", font(BOLD, 14),
            GOLD)
    y = ry + 32
    for fig, cap in DAY_NUMBERS:
        ff = shrink(d, fig, BOLD, 21, 74, floor=12)
        d.text((rx + 12, y), fig, font=ff, fill=WHITE)
        cf = font(REG, 9)
        lines = wrap_text(d, cap, cf, rw - 100, 2)
        for i, ln in enumerate(lines):
            d.text((rx + 92, y + 1 + i * 11), ln, font=cf,
                   fill=(198, 206, 224))
        y += 21


# ---------------------------------------------------------------- bottom

# Simplified continent outlines, hand-drawn for this front page.
CONTINENTS = [
    # North America
    [(-168, 66), (-150, 70), (-130, 71), (-110, 68), (-95, 80),
     (-85, 70), (-75, 62), (-65, 60), (-55, 52), (-60, 46), (-70, 42),
     (-75, 35), (-80, 30), (-82, 26), (-88, 21), (-95, 17), (-105, 20),
     (-112, 24), (-118, 32), (-124, 42), (-126, 49), (-135, 58),
     (-155, 60), (-165, 60)],
    # Greenland
    [(-45, 60), (-32, 68), (-22, 70), (-22, 76), (-35, 81), (-55, 76),
     (-58, 68)],
    # South America
    [(-79, 9), (-70, 12), (-60, 9), (-52, 5), (-50, 0), (-43, -3),
     (-35, -8), (-39, -15), (-41, -22), (-48, -27), (-55, -35),
     (-62, -41), (-66, -47), (-69, -53), (-73, -50), (-73, -38),
     (-71, -28), (-70, -18), (-77, -12), (-80, -4), (-81, 1)],
    # Africa
    [(-17, 15), (-10, 30), (-5, 35), (5, 37), (11, 34), (20, 32),
     (30, 31), (35, 28), (40, 20), (45, 11), (51, 12), (44, 2),
     (40, -10), (36, -20), (32, -29), (25, -34), (18, -34), (15, -27),
     (12, -17), (13, -6), (9, 4), (-8, 5), (-14, 9)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (2, 52), (8, 55),
     (10, 57), (18, 56), (22, 60), (28, 70), (45, 68), (65, 72),
     (85, 75), (105, 74), (125, 72), (145, 71), (160, 69), (178, 65),
     (170, 60), (158, 52), (142, 50), (140, 40), (134, 34), (127, 33),
     (122, 31), (118, 24), (110, 20), (107, 12), (104, 6), (100, 8),
     (98, 15), (94, 17), (91, 22), (88, 22), (82, 16), (77, 8),
     (73, 20), (68, 23), (61, 25), (57, 26), (52, 26), (50, 29),
     (48, 30), (44, 29), (42, 31), (39, 36), (36, 36), (33, 36),
     (30, 36), (27, 37), (23, 36), (19, 40), (15, 38), (12, 44),
     (10, 44), (7, 44), (3, 42), (0, 38), (-2, 37)],
    # Indonesia and New Guinea
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -9),
     (126, -9), (131, -3), (136, -2), (141, -3), (147, -6), (147, -9),
     (141, -8), (136, -4), (131, -1), (126, -1), (120, -1), (115, -3),
     (110, -3), (105, -6), (100, -2), (97, 3)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (140, 42), (139, 38), (136, 34), (132, 33)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 55), (-3, 57), (-5, 58), (-7, 55),
     (-8, 52), (-6, 50)],
    # Australia
    [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (147, -38), (150, -37), (153, -30), (153, -25),
     (151, -24), (146, -19), (142, -15), (142, -11), (137, -12),
     (136, -15), (135, -12), (132, -11), (130, -12), (126, -14),
     (122, -17), (118, -20)],
    # New Zealand
    [(167, -45), (170, -43), (172, -41), (174, -39), (176, -38),
     (174, -37), (172, -40), (169, -46)],
    # Madagascar
    [(43, -16), (47, -15), (50, -16), (48, -20), (47, -24), (45, -25),
     (44, -20), (43, -18)],
]


def draw_map(d, bx, by, bw, bh):
    d.rectangle([bx, by, bx + bw, by + bh], fill=CARD, outline=INK,
                width=1)
    d.text((bx + 8, by + 6), "WHERE IT HAPPENED · PINS 1-13",
           font=font(BOLD, 11), fill=INK)
    mx, my, mw, mh = bx + 8, by + 24, bw - 16, 138

    def proj(lon, lat):
        return (mx + (lon + 180) / 360 * mw,
                my + (85 - lat) / 145 * mh)

    d.rectangle([mx, my, mx + mw, my + mh], fill=(196, 218, 236))
    for glon in range(-150, 180, 30):
        gx, _ = proj(glon, 85)
        d.line([(gx, my), (gx, my + mh)], fill=(168, 198, 224), width=1)
    for glat in range(-60, 90, 30):
        _, gy = proj(0, glat)
        d.line([(mx, gy), (mx + mw, gy)], fill=(168, 198, 224), width=1)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(236, 228, 196), outline=(148, 138, 106))
    # pins (tuple fields 11 and 12 are lon and lat)
    pf = font(BOLD, 8)
    for p in PANELS:
        cx, cy = proj(p[11], p[12])
        col = REGION_COLOUR[p[2]]
        d.ellipse([cx - 6.5, cy - 6.5, cx + 6.5, cy + 6.5], fill=col,
                  outline=WHITE, width=1)
        centred(d, cx, cy - 5, str(p[0]), pf, WHITE)
    # legend, two columns of five/six
    ly = my + mh + 8
    names = [name for name, _ in REGION_COUNT]
    counts = dict(REGION_COUNT)
    lf = font(REG, 9)
    for i, name in enumerate(names):
        colx = bx + 8 + (i // 6) * (bw // 2)
        rowy = ly + (i % 6) * 15
        d.rectangle([colx, rowy + 2, colx + 9, rowy + 11],
                    fill=REGION_COLOUR[name])
        d.text((colx + 13, rowy + 1), name + " " + str(counts[name]),
               font=lf, fill=INK)
    d.text((bx + 8, by + bh - 13),
           "Pins 1-13 locate the numbered panels above. "
           "P13's pin is Beijing, where the news was announced.",
           font=font(REG, 8), fill=GREY)


def draw_briefs(d, bx, by, bw, bh):
    d.text((bx, by), "ALSO ON SATURDAY", font=font(BOLD, 14), fill=RED)
    sub = " · 27 more dated briefs"
    d.text((bx + text_w(d, "ALSO ON SATURDAY", font(BOLD, 14)), by + 2),
           sub, font=font(REG, 10), fill=GREY)
    cols = [BRIEFS[:14], BRIEFS[14:]]
    colw = (bw - 14) // 2
    nf, tf, sf = font(BOLD, 8), font(REG, 8), font(REG, 8)
    for ci, col in enumerate(cols):
        cx = bx + ci * (colw + 14)
        cy = by + 20
        for n, text, source in col:
            segs = [(str(n) + ". ", nf, NAVY), (text + " ", tf, INK),
                    ("(" + source + ")", sf, GREY)]
            lines = wrap_rich(d, segs, colw, 2)
            paint_rich(d, cx, cy, lines, 10)
            cy += 20


def draw_date_check(d, by):
    d.rectangle([M, by, M + CW, H - M], fill=(243, 237, 225),
                outline=INK, width=1)
    d.rectangle([M, by, M + 62, H - M], fill=RED)
    centred(d, M + 31, by + 24, "DATE", font(BOLD, 13), WHITE)
    centred(d, M + 31, by + 40, "CHECK", font(BOLD, 13), WHITE)
    tx = M + 72
    tf = font(REG, 9)
    y = by + 6
    for ln in wrap_text(d, DATE_CHECK, tf, M + CW - tx - 6, 3):
        d.text((tx, y), ln, font=tf, fill=INK)
        y += 11
    y += 2
    for ln in wrap_text(d, LEFT_OUT, font(REG, 8), M + CW - tx - 6, 2):
        d.text((tx, y), ln, font=font(REG, 8), fill=GREY)
        y += 11
    y += 2
    d.text((tx, y), LEGEND + "  ·  " + "Pictures are drawn illustrations, "
           "not photographs.", font=font(BOLD, 9), fill=NAVY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_header(d)
    # row 1: three leads + numbers rail
    for i in range(3):
        draw_panel(d, M + i * 248, 172, 240, 162, PANELS[i], lead=True)
    draw_numbers_rail(d, 756, 172, 256, 162)
    # rows 2 and 3: five panels each
    for r, y in enumerate((338, 482)):
        for c in range(5):
            draw_panel(d, M + c * 201, y, 196, 140,
                       PANELS[3 + r * 5 + c])
    # bottom section
    draw_map(d, M, 626, 300, 300)
    draw_briefs(d, 320, 626, 692, 300)
    draw_date_check(d, 930)
    out = os.path.join(HERE, "entry.png")
    img.save(out)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
