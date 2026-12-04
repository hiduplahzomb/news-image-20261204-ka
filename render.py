#!/usr/bin/env python3
"""Render the news-image-20261204 entry: one 1024x1024 newspaper page
summing up world news of Friday 4 December 2026. Pure Pillow drawing,
no network, fully deterministic. Run: python3 render.py -> entry.png
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- fonts
def _font(names, size):
    for n in names:
        for base in ("/usr/share/fonts/truetype/dejavu/",
                     "/usr/share/fonts/truetype/liberation/"):
            p = base + n
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def FB(s):  # bold sans
    return _font(["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"], s)
def FR(s):  # regular sans
    return _font(["DejaVuSans.ttf", "LiberationSans-Regular.ttf"], s)
def FC(s):  # condensed sans (dense body text)
    return _font(["DejaVuSansCondensed.ttf", "DejaVuSans.ttf"], s)
def FCB(s):
    return _font(["DejaVuSansCondensed-Bold.ttf", "DejaVuSans-Bold.ttf"], s)
def SERIFB(s):
    return _font(["DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"], s)

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (17, 17, 17)
MUTED = (90, 86, 76)
RULE = (60, 55, 45)
RED = (178, 28, 28)
NAVY = (30, 58, 95)
GOLD = (176, 132, 30)
SKY = (220, 233, 245)
LAND = (216, 200, 163)
STATUS_COLORS = {
    "OFFICIAL": (27, 122, 61),
    "CONFIRMED": (29, 78, 216),
    "REPORTED": (180, 83, 9),
    "CLAIM": (107, 114, 128),
}

# ---------------------------------------------------------------- helpers
def wrap(d, text, font, maxw):
    """Greedy word wrap returning list of lines fitting maxw."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def fit_font(d, text, maxw, size, bold=True, minimum=8):
    """Largest font size (bold or regular) so text fits maxw on one line."""
    s = size
    while s > minimum:
        f = FB(s) if bold else FR(s)
        if d.textlength(text, font=f) <= maxw:
            return f
        s -= 1
    return FB(minimum) if bold else FR(minimum)

def one_line_fit(d, text, maxw, size, bold=False, minimum=8):
    """Fit text on one line: shrink condensed font, then truncate."""
    s = size
    while s > minimum:
        f = FCB(s) if bold else FC(s)
        if d.textlength(text, font=f) <= maxw:
            return text, f
        s -= 1
    f = FCB(minimum) if bold else FC(minimum)
    while text and d.textlength(text + "…", font=f) > maxw:
        text = text[:-1]
    return text + "…", f

def badge(d, x, y, status):
    """Status badge; returns width used."""
    f = FB(9)
    tw = d.textlength(status, font=f)
    bw, bh = int(tw) + 10, 14
    d.rounded_rectangle([x, y, x + bw, y + bh], radius=3,
                        fill=STATUS_COLORS[status])
    d.text((x + 5, y + 2), status, font=f, fill=(255, 255, 255))
    return bw

def section_head(d, x, y, w, text):
    f = FB(12)
    d.text((x, y), text, font=f, fill=RED)
    d.line([(x, y + 16), (x + w, y + 16)], fill=RULE, width=1)
    return y + 20

def source_line(d, x, y, source, status, right):
    """Source text left, status badge right-aligned to `right`."""
    f = FR(9)
    d.text((x, y), "Source: " + source, font=f, fill=MUTED)
    bw = int(d.textlength(status, font=FB(9))) + 10
    badge(d, right - bw, y - 1, status)

# ---------------------------------------------------------------- data
HEROES = [
    {
        "kicker": "HERO 1  •  INDIA — RESERVE BANK",
        "big": "6.00%",
        "title": "RBI hikes repo rate 50bp to 6.00%",
        "body": ("Governor Sanjay Malhotra announces at 10:00 IST; MPC "
                 "votes 5–1. SDF 5.75%, MSF 6.25%. Second straight hike, "
                 "first 50bp move since Sep 2022 — bigger than the 25bp "
                 "markets expected."),
        "source": "Reuters", "status": "OFFICIAL", "chart": "rbi",
    },
    {
        "kicker": "HERO 2  •  USA — JOBS REPORT",
        "big": "−6,000",
        "title": "US sheds 6,000 jobs in November",
        "body": ("Economists expected +86,000 to +90,000. Jobless rate "
                 "falls to 4.0% from 4.1%, lowest since Jan 2025. "
                 "Revisions cut 78,000 jobs; private +6,000, government "
                 "−12,000; wages +0.2% m/m, +3.0% y/y; participation 61.8%."),
        "source": "US Bureau of Labor Statistics", "status": "OFFICIAL",
        "chart": "jobs",
    },
    {
        "kicker": "HERO 3  •  N. KOREA–CHINA",
        "big": "FIRST IN 40+ YEARS",
        "title": "Kim Jong Un returns home from China",
        "body": ("Kim crosses the border at dawn on Friday 4 Dec aboard "
                 "his private train from Tianjin, KCNA says, after a state "
                 "visit taking ties to “a new higher stage”. First state "
                 "visit by a North Korean leader to China in over 40 years; "
                 "Xi–Kim summit in Beijing on 2 Dec, 21-gun salute."),
        "source": "Reuters", "status": "OFFICIAL", "chart": "train",
    },
]

PANELS = [
    {"n": 1, "title": "Duterte testifies 11 hours",
     "body": ("VP Sara Duterte grilled on day 49 of her impeachment trial "
              "over ₱817.87m unexplained wealth. Closing args 16 Dec, vote "
              "17 Dec, 14 of 20 senators needed."),
     "source": "Inquirer / ABS-CBN", "status": "CONFIRMED", "scene": "courtroom"},
    {"n": 2, "title": "Trump at TSMC groundbreaking",
     "body": ("President attends phase-5 fab groundbreaking in Phoenix; "
              "TSMC pledged $265bn in US; ~3,500 jobs, 10,000+ projected."),
     "source": "AP", "status": "CONFIRMED", "scene": "construction"},
    {"n": 3, "title": "Bolton sentenced to 6 months",
     "body": ("Ex-NSA chief sentenced to 6 months in Greenbelt over "
              "classified info; prosecutors sought 5 years + $2.25m fine. "
              "Guilty plea in June, one count."),
     "source": "AP / CNN", "status": "CONFIRMED", "scene": "courthouse"},
    {"n": 4, "title": "Yoon sentence cut to 23 years",
     "body": ("Appeals court cuts ex-president Yoon Suk Yeol’s term to 23 "
              "years in the drone-to-North-Korea case tied to the failed "
              "Dec 2024 martial law."),
     "source": "Reuters / Yonhap", "status": "OFFICIAL", "scene": "courtroom"},
    {"n": 5, "title": "Lagarde to lead WEF",
     "body": ("Christine Lagarde elected next World Economic Forum chair, "
              "succeeding founder Klaus Schwab; announced 17:39 UTC."),
     "source": "Reuters", "status": "OFFICIAL", "scene": "davos"},
    {"n": 6, "title": "Ships collide off Romania",
     "body": ("Cargo ship Kirilovici (3,020t corn, Cameroon flag) hits tanker "
              "Stellar (4,976t sunflower oil, Panama flag) 45nm off Romania, "
              "07:30 GMT; cargo hull breached."),
     "source": "Romanian Naval Authority via Reuters", "status": "CONFIRMED",
     "scene": "ships"},
    {"n": 7, "title": "15 dead in India hooch tragedy",
     "body": ("At least 15 dead (local media say 24) after drinking spurious "
              "liquor in Odisha state."),
     "source": "Reuters", "status": "REPORTED", "scene": "clinic"},
    {"n": 8, "title": "Monash IVF data breach",
     "body": ("Australian fertility firm Monash IVF reports a data breach: "
              "sensitive patient health and treatment data, possibly bank "
              "details, exposed. Announced 01:50 UTC."),
     "source": "Reuters", "status": "CONFIRMED", "scene": "datacenter"},
    {"n": 9, "title": "Bitcoin sinks to $51,835",
     "body": ("Bitcoin plunges 9% overnight to $51,835, a two-year low; "
              "SoftBank swings."),
     "source": "Reuters Markets", "status": "OFFICIAL", "scene": "trading"},
    {"n": 10, "title": "India top court backs Adani Dharavi plan",
     "body": ("Supreme Court of India rejects a challenge to Adani’s Dharavi "
              "redevelopment, one of Asia’s largest slums in Mumbai."),
     "source": "Reuters", "status": "OFFICIAL", "scene": "supremecourt"},
    {"n": 11, "title": "EU hits China tyres, paper",
     "body": ("EU imposes anti-subsidy duties on Chinese tyres "
              "(23.89–24.01%) and thermal paper (28.8–70.5%)."),
     "source": "European Commission", "status": "OFFICIAL", "scene": "port"},
    {"n": 12, "title": "Woolworths misled shoppers",
     "body": ("Australian court finds Woolworths misled customers with "
              "fake discounts."),
     "source": "BBC", "status": "OFFICIAL", "scene": "supermarket"},
    {"n": 13, "title": "King warns Big Tech on AI",
     "body": ("King Charles warns Big Tech there is little time to protect "
              "humanity from AI threats; tech giants agree 10 AI development "
              "rules after meeting the King."),
     "source": "BBC", "status": "CONFIRMED", "scene": "king"},
    {"n": 14, "title": "FTSE 100 hits record high",
     "body": ("London’s FTSE 100 index closes at an all-time record high."),
     "source": "BBC", "status": "OFFICIAL", "scene": "exchange"},
]

ALSO_ON = [
    "Canada +23,900 jobs Nov; jobless 6.4% — StatsCan [OFFICIAL]",
    "Michigan sentiment 55.7, up from 51.5 — Univ. Michigan [OFFICIAL]",
    "US jobless claims 181,000, lowest since May 1969 — [OFFICIAL]",
    "Canada Ivey PMI 55.8 Nov, down from 58.3 — [OFFICIAL]",
    "OpenAI trails internal Q4 revenue target — WSJ via Reuters [REPORTED]",
    "Asia shares up, Nikkei +0.7%, Kospi +2.7%; Brent $93.13 — [OFFICIAL]",
    "InCred IPO band ₹123–130; ₹14.94bn offer — Reuters [CONFIRMED]",
    "John O’Sullivan named Brisbane 2032 CEO — Reuters [CONFIRMED]",
    "Warren: Nvidia CEO Huang lied to Congress — TechCrunch [REPORTED]",
    "China proposes rules on falling in love with robots — BBC [REPORTED]",
    "Carney: Canada will miss climate target — BBC [CONFIRMED]",
    "Ex-NASA contractor stole moon rover wheel — BBC [CONFIRMED]",
    "Russell Brand appeals rape conviction — BBC [CONFIRMED]",
    "Prince Harry’s bid for UK police protection refused — BBC [OFFICIAL]",
    "80 UK MPs sign motion urging Gaza aid now — Al Jazeera [CONFIRMED]",
    "King Charles & Idris Elba in Netflix charity film — BBC [CONFIRMED]",
    "Taylor Swift on why no wedding dress photos yet — BBC [CONFIRMED]",
    "Radio 1 Song of the Year: Fender & Dean — BBC [CONFIRMED]",
    "Vatican panel slams Church abuse handling — Reuters [CONFIRMED]",
    "US meets AI deal signatories — Reuters [CONFIRMED]",
    "Dexter-obsessed student Day jailed 25 years — BBC [OFFICIAL]",
    "Celine Dion announces first UK shows in 8 years — BBC [CONFIRMED]",
    "Edinburgh tourist tax raises £14.3m in 3 months — BBC [OFFICIAL]",
    "OECD lifts UK growth forecast; inflation risks — BBC [CONFIRMED]",
    "Lutnick staff feared Nvidia probe stalled, tipped FBI — [REPORTED]",
    "Trump defends Jensen Huang day after Senate hearing — [REPORTED]",
    "Channel 4 pulls Huw Edwards film before air — BBC [CONFIRMED]",
    "Real dragon dinosaur rewrites T. rex history — BBC [REPORTED]",
    "Challenge to UK asylum camp rejected by court — BBC [OFFICIAL]",
    "French riot police push journalists off beach — [REPORTED]",
]

DATE_CHECK = [
    ("Warren Buffett dies aged 96", "1 Dec"),
    ("Michael Caine dies aged 93", "1 Dec"),
    ("Mauritania boat sinks; 224 dead", "1 Dec"),
    ("Trump signs 63 pardons & commutations", "3 Dec"),
    ("Çorum quake M5.5, 15:01 local", "3 Dec"),
    ("UN Horn of Africa appeal $2.8bn", "3 Dec"),
    ("South Korea EV plan: 2m units/yr by 2030", "2 Dec"),
    ("ADB $350m for Bangladesh education", "2 Dec"),
]

UTC_STRIP = ("01:50 UTC  Monash IVF breach   •   04:30 UTC  RBI decision   •   "
             "07:30 GMT  Romania ships collide   •   13:30 UTC  US & Canada jobs   •   "
             "17:39 UTC  Lagarde elected WEF chair   •   19:05 UTC  TSMC groundbreaking")

MAP_PINS = [  # (number, name, lon, lat, dx, dy)
    (1, "Mumbai", 72.8, 19.1, 0, 0),
    (2, "Washington", -77.0, 38.9, 0, 0),
    (3, "Beijing", 116.4, 39.9, -12, -8),
    (4, "Pyongyang", 125.8, 39.0, 10, -2),
    (5, "Manila", 121.0, 14.6, 0, 0),
    (6, "Seoul", 127.0, 37.5, 8, 10),
    (7, "Davos", 9.8, 46.8, 16, 4),
    (8, "Black Sea", 34.0, 43.5, 0, 0),
    (9, "Odisha", 85.0, 20.0, 10, 4),
    (10, "Melbourne", 145.0, -37.8, 0, 0),
    (11, "London", -0.1, 51.5, -12, 2),
    (12, "Brussels", 4.35, 50.85, 14, -8),
    (13, "Ottawa", -75.7, 45.4, 0, -8),
    (14, "Paris", 2.35, 48.85, -10, 12),
    (15, "Vatican", 12.45, 41.9, 12, 12),
    (16, "Edinburgh", -3.2, 55.95, -14, -12),
]

# ---------------------------------------------------------------- scenes
def _person(d, cx, y, s, shirt, skin=(232, 196, 160)):
    d.ellipse([cx - 4 * s, y, cx + 4 * s, y + 8 * s], fill=skin)
    d.polygon([(cx - 8 * s, y + 20 * s), (cx + 8 * s, y + 20 * s),
               (cx + 5 * s, y + 8 * s), (cx - 5 * s, y + 8 * s)], fill=shirt)

def scene_courtroom(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 220, 196))
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(150, 110, 70))
    d.rectangle([x + 6, y + 8, x + w - 6, y + 22], fill=(120, 72, 40))
    d.rectangle([x + w // 2 - 14, y + 24, x + w // 2 + 14, y + 40], fill=(30, 30, 30))
    d.ellipse([x + w // 2 - 6, y + 16, x + w // 2 + 6, y + 26], fill=(232, 196, 160))
    d.rectangle([x + 4, y + 26, x + 12, y + h - 14], fill=(200, 60, 50))
    d.rectangle([x + w - 12, y + 26, x + w - 4, y + h - 14], fill=(40, 70, 140))
    _person(d, x + w // 2 - 26, y + h - 34, 0.9, (40, 60, 120))
    _person(d, x + w // 2 + 26, y + h - 34, 0.9, (90, 90, 90))

def scene_construction(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 245))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(190, 160, 110))
    bx, bw = x + w // 2 - 18, 36
    d.rectangle([bx, y + 18, bx + bw, y + h - 10], fill=(200, 190, 170))
    for r in range(3):
        for c in range(3):
            d.rectangle([bx + 4 + c * 11, y + 24 + r * 12,
                         bx + 10 + c * 11, y + 30 + r * 12], fill=(70, 110, 160))
    d.rectangle([x + 8, y + 10, x + 12, y + h - 10], fill=(240, 180, 40))
    d.rectangle([x + 8, y + 10, x + 34, y + 14], fill=(240, 180, 40))
    d.line([(x + 34, y + 14), (x + 34, y + 26)], fill=(60, 60, 60), width=1)
    d.rectangle([x + 30, y + 26, x + 38, y + 32], fill=(120, 120, 120))
    d.polygon([(x + w - 22, y + h - 10), (x + w - 4, y + h - 10),
               (x + w - 13, y + h - 26)], fill=(230, 170, 80))
    _person(d, x + 22, y + h - 30, 0.8, (240, 200, 30))

def scene_courthouse(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 245))
    d.polygon([(x + 6, y + 20), (x + w // 2, y + 6), (x + w - 6, y + 20)],
              fill=(240, 235, 220))
    for i in range(4):
        cx = x + 12 + i * (w - 24) // 3
        d.rectangle([cx - 3, y + 20, cx + 3, y + h - 16], fill=(245, 240, 225))
    d.rectangle([x + w // 2 - 7, y + h - 26, x + w // 2 + 7, y + h - 16],
                fill=(90, 60, 30))
    for i in range(3):
        d.rectangle([x + 4, y + h - 16 + i * 4, x + w - 4, y + h - 12 + i * 4],
                    fill=(200, 195, 185))
    d.rectangle([x + w - 10, y + 4, x + w - 8, y + 24], fill=(60, 60, 60))
    d.rectangle([x + w - 14, y + 4, x + w - 4, y + 10], fill=(200, 60, 50))

def scene_davos(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 222, 240))
    d.polygon([(x, y + h), (x + 16, y + 18), (x + 34, y + h)], fill=(170, 190, 210))
    d.polygon([(x + 14, y + 22), (x + 16, y + 18), (x + 18, y + 22)], fill=(255, 255, 255))
    d.polygon([(x + w - 36, y + h), (x + w - 18, y + 12), (x + w, y + h)],
              fill=(150, 175, 200))
    d.polygon([(x + w - 20, y + 16), (x + w - 18, y + 12), (x + w - 16, y + 16)],
              fill=(255, 255, 255))
    d.rectangle([x + w // 2 - 16, y + h - 22, x + w // 2 + 16, y + h], fill=(120, 72, 40))
    d.rectangle([x + w // 2 - 12, y + h - 30, x + w // 2 + 12, y + h - 22],
                fill=(30, 58, 95))
    _person(d, x + w // 2, y + h - 52, 1.0, (40, 40, 40))
    d.rectangle([x + 4, y + 4, x + w - 4, y + 14], fill=(30, 58, 95))
    d.text((x + 7, y + 5), "WEF", font=FB(7), fill=(255, 255, 255))

def scene_ships(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(170, 205, 230))
    for i, yy in enumerate(range(y + h - 22, y + h, 7)):
        d.line([(x, yy), (x + w, yy)], fill=(255, 255, 255), width=2)
    d.polygon([(x + 4, y + 26), (x + 34, y + 26), (x + 30, y + 40), (x + 8, y + 40)],
              fill=(150, 60, 50))
    d.rectangle([x + 10, y + 16, x + 26, y + 26], fill=(200, 190, 170))
    d.polygon([(x + w - 40, y + 34), (x + w - 6, y + 34), (x + w - 10, y + 46),
               (x + w - 36, y + 46)], fill=(40, 40, 40))
    d.rectangle([x + w - 34, y + 24, x + w - 16, y + 34], fill=(220, 220, 210))
    d.rectangle([x + w - 30, y + 18, x + w - 26, y + 24], fill=(220, 220, 210))
    d.ellipse([x + w // 2 - 8, y + 4, x + w // 2 + 8, y + 12], fill=(240, 240, 240))
    d.text((x + w // 2 - 4, y + 4), "!", font=FB(9), fill=(178, 28, 28))

def scene_clinic(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 225, 200))
    d.polygon([(x + 6, y + 22), (x + 22, y + 8), (x + 38, y + 22)], fill=(170, 90, 60))
    d.rectangle([x + 8, y + 22, x + 36, y + h - 8], fill=(220, 200, 160))
    d.rectangle([x + w - 34, y + 14, x + w - 6, y + h - 8], fill=(255, 255, 255),
                outline=(178, 28, 28))
    d.rectangle([x + w - 24, y + 20, x + w - 16, y + 34], fill=(178, 28, 28))
    d.rectangle([x + w - 28, y + 25, x + w - 12, y + 29], fill=(178, 28, 28))
    for i in range(3):
        bx = x + 44 + i * 9
        d.rectangle([bx, y + h - 22, bx + 6, y + h - 10], fill=(60, 110, 60))
        d.rectangle([bx + 2, y + h - 25, bx + 4, y + h - 22], fill=(40, 80, 40))
    d.rectangle([x + 4, y + h - 8, x + w - 4, y + h], fill=(150, 120, 80))

def scene_datacenter(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 40, 60))
    for i in range(3):
        rx = x + 5 + i * (w // 3)
        d.rectangle([rx, y + 6, rx + w // 3 - 6, y + h - 6], fill=(60, 75, 95))
        for r in range(4):
            d.rectangle([rx + 3, y + 10 + r * 10, rx + w // 3 - 9, y + 16 + r * 10],
                        fill=(90, 110, 140))
            d.ellipse([rx + w // 3 - 14, y + 12 + r * 10, rx + w // 3 - 11,
                       y + 15 + r * 10], fill=(80, 220, 120))
    cx, cy = x + w // 2, y + h // 2 - 2
    d.polygon([(cx, cy - 14), (cx + 13, cy + 9), (cx - 13, cy + 9)],
              fill=(240, 200, 40), outline=(150, 110, 0))
    d.text((cx - 2, cy - 7), "!", font=FB(12), fill=(30, 30, 30))

def scene_trading(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 26, 34))
    d.line([(x + 8, y + h - 12), (x + w - 6, y + h - 12)], fill=(120, 120, 120))
    d.line([(x + 8, y + 8), (x + 8, y + h - 12)], fill=(120, 120, 120))
    pts = [(x + 10, y + 14), (x + 26, y + 20), (x + 42, y + 18),
           (x + 58, y + 32), (x + 74, y + 44)]
    d.line(pts, fill=(220, 60, 60), width=2)
    d.polygon([(x + w - 14, y + h - 18), (x + w - 4, y + h - 18),
               (x + w - 9, y + h - 8)], fill=(220, 60, 60))
    d.text((x + 10, y + 4), "BTC ▼ 9%", font=FB(8), fill=(255, 120, 120))

def scene_supremecourt(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 245))
    d.pieslice([x + w // 2 - 14, y + 6, x + w // 2 + 14, y + 34], 180, 360,
               fill=(240, 235, 220))
    for i in range(3):
        cx = x + w // 2 - 16 + i * 16
        d.rectangle([cx - 2, y + 20, cx + 2, y + h - 16], fill=(245, 240, 225))
    d.rectangle([x + 4, y + h - 16, x + w - 4, y + h - 12], fill=(200, 195, 185))
    for i in range(4):
        hx = x + 4 + i * 18
        d.polygon([(hx, y + h - 12), (hx + 8, y + h - 22), (hx + 16, y + h - 12)],
                  fill=(170, 110, 70))
    d.text((x + w - 30, y + 4), "INDIA", font=FB(7), fill=(120, 90, 40))

def scene_port(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(200, 220, 235))
    cols = [(200, 80, 60), (60, 120, 180), (230, 170, 60), (90, 150, 90)]
    for i in range(4):
        d.rectangle([x + 4 + i * 17, y + h - 26, x + 18 + i * 17, y + h - 14],
                    fill=cols[i])
        d.rectangle([x + 10 + i * 17, y + h - 38, x + 24 + i * 17, y + h - 26],
                    fill=cols[(i + 2) % 4])
    d.rectangle([x + 6, y + 6, x + 10, y + h - 14], fill=(240, 180, 40))
    d.rectangle([x + 6, y + 6, x + 40, y + 10], fill=(240, 180, 40))
    for i in range(3):
        d.ellipse([x + w - 20, y + 14 + i * 9, x + w - 8, y + 22 + i * 9],
                  outline=(40, 40, 40), width=2)
    d.rectangle([x + w - 34, y + h - 12, x + w - 4, y + h], fill=(150, 160, 170))

def scene_supermarket(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(245, 240, 225))
    for r in range(3):
        yy = y + 12 + r * 14
        d.rectangle([x + 4, yy, x + w - 4, yy + 3], fill=(150, 110, 70))
        for c in range(5):
            d.rectangle([x + 7 + c * 13, yy - 8, x + 15 + c * 13, yy],
                        fill=[(200, 60, 50), (60, 120, 180), (230, 170, 60),
                              (90, 150, 90), (160, 90, 160)][c])
    d.rectangle([x + w - 26, y + 4, x + w - 4, y + 16], fill=(255, 255, 255),
                outline=(178, 28, 28))
    d.text((x + w - 24, y + 5), "-50%", font=FB(7), fill=(178, 28, 28))
    _person(d, x + 14, y + h - 30, 0.9, (40, 90, 160))

def scene_king(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(235, 225, 205))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(178, 28, 28))
    _person(d, x + w // 2 - 22, y + h - 38, 1.0, (30, 30, 60))
    d.polygon([(x + w // 2 - 26, y + h - 58), (x + w // 2 - 22, y + h - 64),
               (x + w // 2 - 18, y + h - 58), (x + w // 2 - 22, y + h - 56)],
              fill=(240, 200, 40))
    _person(d, x + w // 2 + 20, y + h - 38, 1.0, (60, 60, 60))
    d.rectangle([x + w // 2 + 10, y + h - 30, x + w // 2 + 30, y + h - 18],
                fill=(40, 70, 140))
    d.rectangle([x + 4, y + 4, x + 26, y + 12], fill=(30, 58, 95))
    d.text((x + 6, y + 5), "AI", font=FB(7), fill=(255, 255, 255))

def scene_exchange(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 40, 55))
    d.rectangle([x + 4, y + 4, x + w - 4, y + 26], fill=(15, 90, 45))
    d.text((x + 7, y + 7), "FTSE ▲", font=FB(8), fill=(120, 255, 160))
    pts = [(x + 8, y + 40), (x + 24, y + 36), (x + 40, y + 38),
           (x + 56, y + 30), (x + 72, y + 24)]
    d.line(pts, fill=(120, 255, 160), width=2)
    _person(d, x + 16, y + h - 26, 0.8, (200, 200, 200))
    _person(d, x + w - 18, y + h - 26, 0.8, (40, 70, 140))

SCENES = {
    "courtroom": scene_courtroom, "construction": scene_construction,
    "courthouse": scene_courthouse, "davos": scene_davos, "ships": scene_ships,
    "clinic": scene_clinic, "datacenter": scene_datacenter,
    "trading": scene_trading, "supremecourt": scene_supremecourt,
    "port": scene_port, "supermarket": scene_supermarket, "king": scene_king,
    "exchange": scene_exchange,
}

# ---------------------------------------------------------------- hero charts
def chart_rbi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=(200, 195, 185))
    d.text((x + 4, y + 2), "REPO RATE %", font=FB(7), fill=MUTED)
    vals = [5.50, 5.50, 5.75, 6.00]
    lo, hi = 5.40, 6.10
    px = [x + 12 + i * (w - 24) / 3 for i in range(4)]
    py = [y + h - 12 - (v - lo) / (hi - lo) * (h - 24) for v in vals]
    d.line(list(zip(px, py)), fill=RED, width=2)
    for xi, yi, v in zip(px, py, vals):
        d.ellipse([xi - 3, yi - 3, xi + 3, yi + 3], fill=RED)
        d.text((xi - 12, yi - 13), f"{v:.2f}", font=FB(8), fill=INK)
    d.text((x + w - 62, y + h - 13), "Vote 5–1", font=FB(9), fill=NAVY)

def chart_jobs(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=(200, 195, 185))
    d.text((x + 4, y + 2), "NOV PAYROLLS, 000s", font=FB(7), fill=MUTED)
    d.text((x + w - 82, y + 2), "Revisions −78k", font=FB(8), fill=RED)
    zero = y + 38
    d.line([(x + 6, zero), (x + w - 6, zero)], fill=INK, width=1)
    ex, ax = x + w // 2 - 56, x + w // 2 + 22
    bw = 36
    d.rectangle([ex, zero - 22, ex + bw, zero], fill=(27, 122, 61))
    d.text((ex - 2, y + 4), "+90k", font=FB(10), fill=(27, 122, 61))
    d.rectangle([ax, zero, ax + bw, zero + 5], fill=RED)
    d.text((ax + bw + 4, zero - 1), "−6k", font=FB(10), fill=RED)
    d.text((ex - 2, y + h - 11), "EXPECTED", font=FB(7), fill=MUTED)
    d.text((ax - 2, y + h - 11), "ACTUAL", font=FB(7), fill=MUTED)

def chart_train(d, x, y, w, h):
    for i in range(6):
        c = (250 - i * 8, 190 - i * 12, 90 + i * 10)
        d.rectangle([x, y + i * h // 6, x + w, y + (i + 1) * h // 6], fill=c)
    d.ellipse([x + w - 40, y + 6, x + w - 16, y + 30], fill=(255, 240, 180))
    d.polygon([(x, y + h), (x + 26, y + 22), (x + 52, y + h)], fill=(90, 70, 90))
    d.polygon([(x + w - 56, y + h), (x + w - 28, y + 16), (x + w, y + h)],
              fill=(70, 55, 75))
    d.rectangle([x, y + h - 16, x + w, y + h - 12], fill=(60, 50, 50))
    for i in range(4):
        cx = x + 12 + i * 26
        d.rectangle([cx, y + h - 30, cx + 22, y + h - 16], fill=(20, 40, 70))
        for k in range(3):
            d.rectangle([cx + 3 + k * 7, y + h - 27, cx + 8 + k * 7, y + h - 21],
                        fill=(255, 220, 120))
    d.rectangle([x + w // 2 - 2, y + h - 38, x + w // 2 + 2, y + h - 30],
                fill=(178, 28, 28))
    d.text((x + 4, y + 2), "DAWN, 4 DEC — CROSSING INTO N. KOREA", font=FB(7),
           fill=(255, 255, 255))

CHARTS = {"rbi": chart_rbi, "jobs": chart_jobs, "train": chart_train}

# ---------------------------------------------------------------- world map
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-105, 20), (-117, 33), (-125, 48), (-150, 60), (-168, 66)],
    [(-55, 60), (-45, 60), (-30, 68), (-40, 76), (-58, 74), (-55, 60)],
    [(-80, 10), (-60, 5), (-50, 0), (-35, -8), (-40, -20), (-50, -30),
     (-60, -38), (-70, -52), (-75, -40), (-80, -20), (-80, 10)],
    [(-10, 36), (-9, 43), (0, 46), (-2, 50), (5, 53), (8, 57), (18, 56),
     (21, 55), (28, 60), (30, 70), (40, 68), (45, 60), (40, 50), (30, 45),
     (23, 40), (12, 44), (3, 42), (-10, 36)],
    [(-17, 15), (-10, 30), (10, 37), (20, 32), (32, 31), (43, 12), (51, 10),
     (48, -5), (40, -15), (35, -28), (20, -35), (12, -18), (8, 4), (-8, 5),
     (-17, 15)],
    [(40, 68), (60, 70), (80, 73), (110, 76), (140, 72), (160, 66), (178, 65),
     (170, 60), (158, 52), (142, 50), (140, 40), (130, 35), (127, 38),
     (122, 30), (115, 22), (108, 10), (103, 8), (100, 15), (95, 16),
     (90, 22), (80, 15), (76, 8), (72, 20), (66, 25), (60, 25), (55, 28),
     (50, 30), (43, 35), (40, 45), (40, 60), (40, 68)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (150, -37),
     (153, -27), (146, -19), (142, -11), (136, -12), (130, -13), (122, -14),
     (114, -22)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-5, 50)],
]

def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY, outline=RULE)
    def px(lon):
        return x + (lon + 170) / 360.0 * w
    def py(lat):
        return y + (75 - lat) / 130.0 * h
    for poly in CONTINENTS:
        d.polygon([(px(lon), py(lat)) for lon, lat in poly], fill=LAND,
                  outline=(150, 130, 95))
    for num, name, lon, lat, dx, dy in MAP_PINS:
        cx, cy = px(lon) + dx, py(lat) + dy
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED,
                  outline=(255, 255, 255))
        f = FB(8)
        tw = d.textlength(str(num), font=f)
        d.text((cx - tw / 2, cy - 6), str(num), font=f, fill=(255, 255, 255))

# ---------------------------------------------------------------- layout
def draw_hero(d, x, y, w, h, hero):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=RULE, width=1)
    d.rectangle([x, y, x + w, y + 16], fill=NAVY)
    d.text((x + 6, y + 3), hero["kicker"], font=FB(9), fill=(255, 255, 255))
    cy = y + 20
    bs = 30
    while bs > 18:
        bf = SERIFB(bs)
        if d.textlength(hero["big"], font=bf) <= w - 12:
            break
        bs -= 2
    d.text((x + 6, cy), hero["big"], font=SERIFB(bs), fill=RED)
    cy += 36
    title_lines = wrap(d, hero["title"], FB(14), w - 12)
    for ln in title_lines:
        d.text((x + 6, cy), ln, font=FB(14), fill=INK)
        cy += 17
    cy += 2
    # Adaptive body: keep the full text above the chart. Prefer the largest
    # body size; shrink the chart (56 -> 48 -> 44) before shrinking text,
    # so no body line is ever hidden behind the chart.
    body_y = cy
    body_font, body_lead, ch, body_lines = FC(9), 11, 40, []
    for size in (11, 10.5, 10, 9.5, 9):
        for ch_try in (56, 48, 44):
            chart_y = y + h - ch_try - 20
            avail = chart_y - body_y - 2
            lines = wrap(d, hero["body"], FC(size), w - 12)
            if len(lines) * (size + 2) <= avail:
                body_font, body_lead = FC(size), size + 2
                ch, body_lines = ch_try, lines
                break
        if body_lines:
            break
    if not body_lines:  # last resort: smallest size, draw every line
        body_lines = wrap(d, hero["body"], FC(9), w - 12)
    for ln in body_lines:
        d.text((x + 6, cy), ln, font=body_font, fill=(40, 38, 34))
        cy += body_lead
    chart_y = y + h - ch - 20
    CHARTS[hero["chart"]](d, x + 6, chart_y, w - 12, ch)
    source_line(d, x + 6, y + h - 16, hero["source"], hero["status"], x + w - 6)

def draw_panel(d, x, y, w, h, p, scene_w, max_body=2):
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=(190, 185, 175))
    SCENES[p["scene"]](d, x + 2, y + 2, scene_w, h - 4)
    tx = x + scene_w + 8
    tw = x + w - tx - 6
    d.ellipse([tx, y + 4, tx + 15, y + 19], fill=NAVY)
    nf = FB(9)
    ntxt = str(p["n"])
    d.text((tx + (15 - d.textlength(ntxt, font=nf)) / 2, y + 6), ntxt,
           font=nf, fill=(255, 255, 255))
    title_lines = wrap(d, p["title"], FB(12), tw - 20)
    ty = y + 3
    for ln in title_lines:
        d.text((tx + 19, ty), ln, font=FB(12), fill=INK)
        ty += 14
    by = ty + 1
    avail = (y + h - 18) - by
    # Adaptive body: never silently drop a wrapped line. Try the largest
    # body size first; shrink until every wrapped line fits in the space
    # above the source line. Fall back to the smallest size and draw all
    # lines rather than truncating mid-sentence.
    body_font, body_lead, body_lines = FC(9), 10, wrap(d, p["body"], FC(9), tw)
    for size in (10.5, 10, 9.5, 9):
        lead = size + 1
        lines = wrap(d, p["body"], FC(size), tw)
        max_lines = max(1, min(max_body, int(avail // lead)))
        if len(lines) * lead <= avail and len(lines) <= max_lines:
            body_font, body_lead, body_lines = FC(size), lead, lines
            break
    for ln in body_lines:
        d.text((tx, by), ln, font=body_font, fill=(40, 38, 34))
        by += body_lead
    source_line(d, tx, y + h - 15, p["source"], p["status"], x + w - 6)

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 6  # margin
    # ---- masthead
    d.text((M, 2), "THE WORLD IN ONE PAGE", font=SERIFB(26), fill=INK)
    d.text((M, 32), "Friday, 4 December 2026  •  47 audited world stories",
           font=FB(15), fill=RED)
    d.text((M, 50), "RBI hikes to 6.00%  •  US jobs −6,000  •  Kim returns from China  •  "
                    "Sources and status on every story",
           font=FR(10), fill=MUTED)
    d.line([(M, 62), (W - M, 62)], fill=RULE, width=2)
    # ---- heroes
    hy, hh = 66, 206
    hw = (W - 2 * M - 12) // 3
    for i, hero in enumerate(HEROES):
        draw_hero(d, M + i * (hw + 6), hy, hw, hh, hero)
    # ---- map (right) + panels 1-4 (left)
    my = 276
    map_x, map_w, map_h = 668, W - M - 668, 186
    d.text((map_x, my), "WHERE IT HAPPENED", font=FB(12), fill=RED)
    draw_map(d, map_x, my + 18, map_w, 110)
    ly = my + 132
    d.text((map_x, ly), "1 Mumbai  2 Washington  3 Beijing  4 Pyongyang",
           font=FC(10), fill=INK)
    d.text((map_x, ly + 11), "5 Manila  6 Seoul  7 Davos  8 Black Sea",
           font=FC(10), fill=INK)
    d.text((map_x, ly + 22), "9 Odisha  10 Melbourne  11 London  12 Brussels",
           font=FC(10), fill=INK)
    d.text((map_x, ly + 33), "13 Ottawa  14 Paris  15 Vatican  16 Edinburgh",
           font=FC(10), fill=INK)
    pw = (662 - M - 6) // 2
    ph = (map_h - 6) // 2
    for i, p in enumerate(PANELS[:4]):
        draw_panel(d, M + (i % 2) * (pw + 6), my + (i // 2) * (ph + 6),
                   pw, ph, p, 78, max_body=4)
    # ---- panels 5-14 (rows 58px so a 2-line body fits at 10pt)
    py0 = 466
    pw2 = (W - 2 * M - 6) // 2
    ph2 = 58
    for i, p in enumerate(PANELS[4:]):
        draw_panel(d, M + (i % 2) * (pw2 + 6), py0 + (i // 2) * (ph2 + 4),
                   pw2, ph2, p, 66)
    # ---- also on
    ay = py0 + 5 * (ph2 + 4) + 4
    ay = section_head(d, M, ay, W - 2 * M, "ALSO ON — 30 MORE STORIES FROM 4 DECEMBER")
    col_w = (W - 2 * M - 12) // 3
    per_col = 10
    for ci in range(3):
        cx = M + ci * (col_w + 6)
        cy = ay
        for item in ALSO_ON[ci * per_col:(ci + 1) * per_col]:
            txt, f = one_line_fit(d, "• " + item, col_w, 11, bold=False)
            d.text((cx, cy), txt, font=f, fill=(30, 28, 25))
            cy += 11
    # ---- date check
    dy = ay + 10 * 11 + 6
    dy = section_head(d, M, dy, W - 2 * M,
                      "DATE CHECK — NOT 4 DECEMBER: these happened on other days")
    dcw = (W - 2 * M - 18) // 4
    for i, (txt, when) in enumerate(DATE_CHECK):
        cx = M + (i % 4) * (dcw + 6)
        cy = dy + (i // 4) * 18
        t2, f2 = one_line_fit(d, "✕ " + txt, dcw, 10, bold=True)
        d.text((cx, cy), t2, font=f2, fill=(120, 20, 20))
        d.text((cx, cy + 10), "Happened: " + when + " — not 4 Dec",
               font=FC(9), fill=MUTED)
    # ---- UTC strip
    uy = dy + 40
    d.rectangle([M, uy, W - M, uy + 26], fill=NAVY)
    f = fit_font(d, UTC_STRIP, W - 2 * M - 12, 11, bold=True, minimum=8)
    d.text((M + 6, uy + 7), UTC_STRIP, font=f, fill=(255, 255, 255))
    # ---- footer
    fy = uy + 30
    d.text((M, fy), "47 audited world stories  •  Every event happened or was first "
                    "reported on Friday 4 December 2026  •  Sources and status on "
                    "every story", font=FR(9), fill=MUTED)
    return img

def main():
    img = build()
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")

if __name__ == "__main__":
    main()
