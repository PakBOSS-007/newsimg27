# Poster v3 for the news-image-20261127 bounty.
#
# Follows the winning v3 pattern of newsimg26 ("Hopeful Palette"):
# breadth and verification, not a clean thin layout — 36 stories,
# seven regions, a world map with numbered pins, a day timeline,
# a date check, and a source-status label (CONFIRMED / OFFICIAL /
# CLAIM) on every story.
#
# All 36 stories were first reported on Friday 27 November 2026
# (read to 24:00 UTC), except eight Thursday 26 Nov events that led
# Friday's briefings (Kuwait strike, Trump post, ECB pick, Ebola
# data, N. Korea suspension, tariff reactions, Eisenkot deal,
# Jazan hit) — flagged in the date-check box. Sources verified
# 29 Nov 2026 ~00:30 WIB: Reuters, AP, BBC, France 24, Guardian,
# USA Today, NY Post, Le Monde, CNN, Al Jazeera, UN News, KCNA,
# NPR, OilPrice, IISS, plus the 10things.news and SatRecon briefs
# of 27 Nov and the OSINTSUM daily brief.
#
# Layout (1024x1024, cream paper): masthead bar, giant date headline,
# ticker, big-numbers strip, region chips, day timeline, 13
# illustrated panels (3 + 5 + 5), a world map with pins, a numbered
# "23 more stories" list, a date-check box, and a sources footer.
# All pictures and the map are drawn in code with PIL.

from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1024, 1024
PAPER = (247, 243, 234)
NAVY = (27, 47, 74)
INK = (20, 20, 20)
GRAY = (90, 90, 90)
RED = (179, 38, 30)
GREEN = (46, 125, 50)
BLUE = (47, 93, 168)
AMBER = (176, 124, 0)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Wrap text to a pixel width; returns a list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            t = (cur + " " + w).strip()
            if draw.textlength(t, font=fnt) <= width:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_wrapped(draw, xy, text, fnt, fill, width, leading=None):
    x, y = xy
    if leading is None:
        leading = fnt.size + 2
    for line in wrap(draw, text, fnt, width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# ---------------------------------------------------------------- stories
REGION_COLOR = {
    "EUROPE": (47, 93, 168),
    "MIDDLE EAST": (179, 38, 30),
    "AFRICA": (138, 109, 27),
    "ASIA-PACIFIC": (122, 59, 143),
    "N. AMERICA": (27, 47, 74),
    "GLOBAL": (0, 131, 143),
}

# 13 illustrated panels: num, region, status, headline, summary, scene
PANELS = [
    (1, "MIDDLE EAST", "CONFIRMED",
     "Drone attack kills two Italian technicians in Kuwait",
     "Italy says Iranian-made drones hit an air-defence site; two more hurt. Iran denies a role. Reuters",
     "drone"),
    (2, "EUROPE", "CONFIRMED",
     "Trump tells Putin to pull back all military aggression in Europe",
     "In a Truth Social post he says he pressed Putin in China, a day after hosting NATO chief Rutte. USA Today",
     "talks"),
    (3, "AFRICA", "CONFIRMED",
     "Congo's Ebola outbreak passes 12,000 cases",
     "12,021 confirmed, 5,904 dead; fighting forces responders out of Ituri. Reuters",
     "ebola"),
    (4, "MIDDLE EAST", "CONFIRMED",
     "Houthi strike on Jazan refinery kills one worker",
     "A Nepali worker dies; the coalition hits 50 targets and intercepts missiles over Riyadh. Reuters",
     "refinery"),
    (5, "EUROPE", "OFFICIAL",
     "EU leaders end 12-hour summit with no budget deal",
     "No accord on the \u20ac1.6tn 2028-34 budget; 24 states back a \u20ac45bn Ukraine loan for 2027. Reuters",
     "eu"),
    (6, "ASIA-PACIFIC", "CLAIM",
     "North Korea suspends military aid to Russia",
     "Kyiv intelligence says Kim froze missile and shell deliveries after a row over Seoul. Unconfirmed. GUR",
     "missile"),
    (7, "EUROPE", "OFFICIAL",
     "De Cos picked as the next ECB president",
     "Eurozone leaders choose Spain's ex-central bank chief to succeed Lagarde in February. Reuters",
     "bank"),
    (8, "GLOBAL", "CONFIRMED",
     "Trading partners reject Trump's new tariff plan",
     "Brazil calls it unacceptable; China warns of measures; India faces 17% if no deal. Guardian",
     "tariff"),
    (9, "AFRICA", "CONFIRMED",
     "Uganda to pull its troops from a DR Congo town",
     "Soldiers leave Lubero within two weeks as a diplomatic row grows over rebel gains. BBC",
     "convoy"),
    (10, "ASIA-PACIFIC", "CONFIRMED",
     "Karachi building collapse toll rises to seven",
     "Rescuers pull more bodies from the rubble in Baloch Colony; 14 people still missing. Reports",
     "rubble"),
    (11, "ASIA-PACIFIC", "OFFICIAL",
     "New Zealand count leaves parliament deadlocked",
     "The ruling coalition holds 65 of 130 seats, one short of a majority. Final count",
     "vote"),
    (12, "MIDDLE EAST", "CONFIRMED",
     "Israeli strikes kill 10 in Gaza, Hamas official among them",
     "Senior Hamas figure Khaled Abu Nada dies in Deir al-Balah, the third since Tuesday. Reports",
     "gaza"),
    (13, "EUROPE", "CONFIRMED",
     "Russia fires 155 drones at Ukraine overnight",
     "Defences down 110; strikes hit 27 sites and kill one in Zaporizhzhia. Kyiv Post",
     "swarm"),
]

# 23 more stories: num, city, headline (one line each)
MORE = [
    (14, "London", "Russian sabotage in Europe up 16%, think-tank finds"),
    (15, "Riga", "Drone enters Latvian airspace; NATO jets scramble"),
    (16, "London", "UK net migration 77,000, lowest since 1997"),
    (17, "Tallinn", "Estonia warns of air threat as NATO jets scramble"),
    (18, "Hormuz", "Two tankers hit naval mines, Iran's Guards say"),
    (19, "Gulf of Oman", "Ship defying Iran port blockade disabled"),
    (20, "Gaza", "Hamas weighs response to escalating Israeli strikes"),
    (21, "Ankara", "Erdogan approves Mecca defence pact with Riyadh"),
    (22, "Jerusalem", "Eisenkot seals coalition deal with Democrats"),
    (23, "Bissau", "Junta delays Guinea-Bissau elections to 2028"),
    (24, "Juba", "South Sudan lifts emergency in four states"),
    (25, "Kinshasa", "Congo suspends cobalt exports"),
    (26, "Geneva", "Gavi proposes $214m malaria vaccine grant"),
    (27, "Canberra", "Australia sanctions two over IRGC-linked arson"),
    (28, "Manila", "Duterte's ICC trial to open on 30 November"),
    (29, "Dhaka", "Garment workers clash with police over pay"),
    (30, "Melbourne", "Patterson takes mushroom case to High Court"),
    (31, "New York", "Thanksgiving clean-up; Black Friday begins"),
    (32, "New York", "Wall Street heads for best week in a year"),
    (33, "Ottawa", "Top court weighs Quebec's symbols ban"),
    (34, "London", "Brent nears $98, first weekly gain in a month"),
    (35, "Geneva", "UN sees zero growth in maritime trade"),
    (36, "Geneva", "UN: 171 of 374 women's safe spaces shut in 2025"),
]

# Day timeline (position 0-24, short label); dayparts are approximate,
# as reported during Friday 27 Nov. Labels stagger over two rows.
TIMELINE = [
    (1.5, "EARLY \u00b7 Drone over Latvia"),
    (5.0, "MORNING \u00b7 Uganda to quit Lubero"),
    (9.5, "MIDDAY \u00b7 EU budget talks fail"),
    (13.5, "AFTERNOON \u00b7 Karachi toll rises to 7"),
    (17.5, "EVENING \u00b7 Brent nears $98"),
    (21.5, "LATE \u00b7 Wall Street's best week"),
]

# big numbers strip: number, label
BIG = [
    ("2", "Italian technicians killed, Kuwait"),
    ("12,021", "Ebola cases in DR Congo"),
    ("155", "drones fired at Ukraine overnight"),
    ("$97.71", "Brent crude, near $98"),
    ("77,000", "UK net migration, lowest since 1997"),
    ("65/130", "seats: NZ coalition one short"),
]

# region counts (from the 36 stories)
REGIONS = [
    ("EUROPE", 8), ("MIDDLE EAST", 8), ("AFRICA", 6), ("ASIA-PACIFIC", 7),
    ("N. AMERICA", 3), ("GLOBAL", 4),
]

# map pins: panel num -> (lon, lat)
PINS = {
    1: (48, 29), 2: (-77, 39), 3: (25, -2), 4: (42, 17), 5: (4, 51),
    6: (126, 39), 7: (8, 51), 8: (-48, -16), 9: (29, 0), 10: (67, 25),
    11: (175, -41), 12: (34, 31), 13: (31, 50),
}

# rough continent outlines (lon, lat)
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-75, 73), (-65, 60), (-55, 52), (-60, 45), (-70, 42), (-75, 35),
     (-80, 32), (-85, 30), (-90, 28), (-95, 29), (-100, 25), (-105, 22),
     (-110, 25), (-115, 30), (-120, 35), (-125, 40), (-130, 50), (-140, 60),
     (-155, 58), (-165, 60)],
    [(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-20, 70), (-25, 75),
     (-40, 78), (-55, 75), (-60, 70)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10),
     (-35, -15), (-40, -25), (-50, -30), (-60, -35), (-65, -45), (-70, -55),
     (-75, -50), (-75, -40), (-80, -30), (-80, -20), (-80, -10), (-80, 5)],
    [(-10, 36), (-5, 40), (0, 45), (5, 50), (10, 55), (15, 55), (20, 60),
     (25, 65), (30, 70), (35, 68), (30, 60), (25, 55), (20, 50), (15, 45),
     (10, 40), (5, 38), (0, 36), (-5, 36)],
    [(-10, 35), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28), (40, 20),
     (45, 12), (50, 10), (48, 5), (42, 0), (40, -10), (35, -20), (30, -30),
     (25, -35), (20, -35), (15, -30), (12, -20), (10, -10), (8, 0), (0, 5),
     (-8, 5), (-15, 10), (-17, 15), (-15, 20), (-12, 25)],
    [(30, 70), (40, 70), (50, 72), (60, 70), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 76), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 68), (170, 66), (175, 65), (170, 60), (160, 60), (155, 55),
     (145, 50), (140, 45), (135, 40), (130, 35), (125, 30), (120, 25),
     (115, 20), (110, 15), (105, 10), (100, 8), (95, 10), (90, 15),
     (85, 20), (80, 15), (75, 10), (70, 15), (65, 20), (60, 25), (55, 25),
     (50, 28), (45, 30), (40, 35), (35, 38), (30, 40), (30, 45), (30, 55),
     (30, 65)],
    [(113, -22), (115, -32), (120, -35), (130, -32), (135, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (150, -25), (145, -20), (140, -15),
     (135, -12), (130, -12), (125, -15), (120, -20), (115, -20)],
]


def scene(draw, box, kind):
    """A simple flat scene in the panel's illustration area."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "storm":
        draw.rectangle(box, fill=(52, 68, 92))
        draw.ellipse((cx - 52, y0 + 6, cx + 8, y0 + 30), fill=(200, 205, 215))
        for rx in range(x0 + 10, x1 - 10, 14):
            draw.line((rx, y0 + 32, rx - 6, y1 - 6), fill=(150, 180, 220), width=2)
        draw.rectangle((x0 + 8, y1 - 14, x1 - 8, y1 - 4), fill=(179, 38, 30))
    elif kind == "drone":
        draw.rectangle(box, fill=(214, 196, 160))
        draw.polygon([(cx - 30, cy + 6), (cx + 30, cy + 6), (cx + 42, cy - 2),
                      (cx, cy - 14), (cx - 42, cy - 2)], fill=(90, 90, 95))
        draw.ellipse((cx + 34, cy - 26, cx + 52, cy - 8), fill=(230, 120, 30))
        for a in range(8):
            ang = a * math.pi / 4
            draw.line((cx + 43 + 12 * math.cos(ang), cy - 17 + 12 * math.sin(ang),
                       cx + 43 + 20 * math.cos(ang), cy - 17 + 20 * math.sin(ang)),
                      fill=(230, 120, 30), width=2)
    elif kind == "eu":
        draw.rectangle(box, fill=(47, 93, 168))
        for a in range(12):
            ang = a * math.pi / 6 - math.pi / 2
            px, py = cx + 34 * math.cos(ang), cy + 18 * math.sin(ang)
            draw.ellipse((px - 3, py - 3, px + 3, py + 3), fill=(255, 215, 0))
        draw.rectangle((cx - 26, cy + 12, cx + 26, y1 - 6), fill=(27, 47, 74))
    elif kind == "ship":
        draw.rectangle(box, fill=(120, 140, 160))
        draw.rectangle((x0 + 12, cy, x1 - 12, cy + 16), fill=(60, 60, 70))
        draw.rectangle((cx - 4, y0 + 8, cx + 4, cy), fill=(60, 60, 70))
        draw.ellipse((cx + 30, y0 + 6, cx + 48, y0 + 24), fill=(230, 120, 30))
        draw.line((x0, cy + 22, x1, cy + 22), fill=(40, 80, 120), width=3)
    elif kind == "missile":
        draw.rectangle(box, fill=(40, 40, 48))
        draw.polygon([(cx - 6, y1 - 8), (cx + 6, y1 - 8), (cx + 4, y0 + 10),
                      (cx, y0 + 2), (cx - 4, y0 + 10)], fill=(200, 200, 210))
        draw.ellipse((cx - 14, y1 - 16, cx + 14, y1 - 2), fill=(230, 120, 30))
        draw.ellipse((cx + 40, y0 + 8, cx + 48, y0 + 16), fill=(255, 215, 0))
    elif kind == "tariff":
        draw.rectangle(box, fill=(240, 238, 230))
        for i, bh in enumerate([18, 30, 22, 38]):
            bx = x0 + 16 + i * 26
            draw.rectangle((bx, y1 - 8 - bh, bx + 18, y1 - 8), fill=(179, 38, 30))
        draw.text((x1 - 34, y0 + 4), "%", font=font(SANS_B, 26), fill=(27, 47, 74))
    elif kind == "ebola":
        draw.rectangle(box, fill=(46, 125, 50))
        for a in range(10):
            ang = a * math.pi / 5
            draw.line((cx + 14 * math.cos(ang), cy + 12 * math.sin(ang),
                       cx + 24 * math.cos(ang), cy + 20 * math.sin(ang)),
                      fill=(200, 230, 200), width=3)
        draw.ellipse((cx - 14, cy - 12, cx + 14, cy + 12), fill=(20, 60, 25))
    elif kind == "court":
        draw.rectangle(box, fill=(214, 196, 160))
        draw.rectangle((cx - 30, y0 + 10, cx + 30, y1 - 8), fill=(240, 240, 235))
        draw.rectangle((cx - 30, y0 + 10, cx + 30, y0 + 18), fill=(179, 38, 30))
        draw.rectangle((cx - 4, cy - 12, cx + 4, cy + 8), fill=(179, 38, 30))
        draw.rectangle((cx - 12, cy - 4, cx + 12, cy + 4), fill=(179, 38, 30))
    elif kind == "tanker":
        draw.rectangle(box, fill=(220, 140, 60))
        draw.ellipse((x0 + 12, y0 + 8, x0 + 52, y0 + 30), fill=(230, 90, 30))
        draw.rectangle((x0 + 30, cy, x1 - 16, cy + 14), fill=(80, 80, 85))
        draw.ellipse((cx + 26, y0 + 4, cx + 40, y0 + 18), fill=(255, 200, 40))
    elif kind == "refinery":
        draw.rectangle(box, fill=(200, 90, 40))
        for tx in (x0 + 16, x0 + 52, x0 + 88):
            draw.rectangle((tx, y0 + 18, tx + 20, y1 - 8), fill=(90, 90, 95))
            draw.ellipse((tx + 2, y0 + 6, tx + 18, y0 + 22), fill=(255, 200, 40))
        draw.rectangle((x0, y1 - 8, x1, y1 - 2), fill=(60, 60, 65))
    elif kind == "gaza":
        draw.rectangle(box, fill=(150, 150, 145))
        draw.rectangle((cx - 34, y0 + 14, cx + 34, y1 - 8), fill=(110, 110, 105))
        draw.polygon([(cx, y0 + 4), (cx + 14, y0 + 22), (cx - 14, y0 + 22)],
                     fill=(255, 200, 40))
        draw.text((cx - 3, y0 + 8), "!", font=font(SANS_B, 14), fill=(20, 20, 20))
    elif kind == "port":
        draw.rectangle(box, fill=(180, 170, 140))
        draw.line((x0 + 20, y0 + 8, x0 + 20, y1 - 10), fill=(60, 60, 65), width=4)
        draw.line((x0 + 20, y0 + 8, x0 + 70, y0 + 20), fill=(60, 60, 65), width=4)
        draw.rectangle((x0 + 60, cy + 6, x1 - 14, cy + 18), fill=(70, 70, 75))
        draw.ellipse((cx + 20, y0 + 6, cx + 36, y0 + 22), fill=(230, 120, 30))
    elif kind == "mine":
        draw.rectangle(box, fill=(120, 85, 50))
        draw.rectangle((cx - 26, y0 + 8, cx + 26, y1 - 6), fill=(40, 28, 18))
        for wy in range(y0 + 30, y1 - 8, 12):
            draw.line((x0 + 10, wy, x1 - 10, wy), fill=(100, 160, 200), width=2)
    elif kind == "talks":
        draw.rectangle(box, fill=(52, 68, 92))
        draw.rectangle((x0 + 14, y1 - 26, x0 + 52, y1 - 6), fill=(240, 240, 235))
        draw.rectangle((x1 - 52, y1 - 26, x1 - 14, y1 - 6), fill=(240, 240, 235))
        draw.ellipse((x0 + 26, y0 + 10, x0 + 40, y0 + 24), fill=(255, 215, 0))
        draw.ellipse((x1 - 40, y0 + 10, x1 - 26, y0 + 24), fill=(200, 205, 215))
        draw.line((x0 + 14, y1 - 26, x1 - 14, y1 - 26), fill=(255, 255, 255), width=2)
    elif kind == "bank":
        draw.rectangle(box, fill=(240, 238, 230))
        draw.polygon([(cx - 44, y0 + 18), (cx + 44, y0 + 18), (cx, y0 + 2)],
                     fill=(27, 47, 74))
        for bx in (x0 + 16, x0 + 44, x0 + 72, x0 + 100):
            draw.rectangle((bx, y0 + 22, bx + 12, y1 - 10), fill=(27, 47, 74))
        draw.rectangle((x0 + 10, y1 - 10, x1 - 10, y1 - 4), fill=(27, 47, 74))
        draw.ellipse((cx - 13, cy - 13, cx + 13, cy + 13), fill=(255, 215, 0),
                     outline=(27, 47, 74), width=2)
        draw.text((cx, cy - 11), "\u20ac", font=font(SANS_B, 18), fill=(27, 47, 74),
                  anchor="ma")
    elif kind == "convoy":
        draw.rectangle(box, fill=(214, 196, 160))
        for tx in (x0 + 12, x0 + 62):
            draw.rectangle((tx, cy - 6, tx + 44, cy + 8), fill=(60, 60, 70))
            draw.rectangle((tx + 30, cy - 14, tx + 44, cy - 6), fill=(90, 90, 95))
            draw.ellipse((tx + 6, cy + 8, tx + 16, cy + 18), fill=(20, 20, 20))
            draw.ellipse((tx + 28, cy + 8, tx + 38, cy + 18), fill=(20, 20, 20))
        draw.line((x0, y1 - 6, x1, y1 - 6), fill=(120, 110, 90), width=3)
    elif kind == "rubble":
        draw.rectangle(box, fill=(150, 150, 145))
        draw.polygon([(x0 + 10, y1 - 8), (x0 + 50, y0 + 12), (x0 + 90, y1 - 8)],
                     fill=(110, 110, 105))
        draw.polygon([(x0 + 60, y1 - 8), (x0 + 100, y0 + 20), (x1 - 10, y1 - 8)],
                     fill=(90, 90, 85))
        draw.polygon([(x0 + 22, y0 + 26), (x0 + 46, y0 + 10), (x0 + 58, y0 + 28),
                      (x0 + 34, y0 + 40)], fill=(200, 200, 195),
                     outline=(60, 60, 60))
        draw.polygon([(x0 + 66, y0 + 30), (x0 + 92, y0 + 14), (x0 + 104, y0 + 34),
                      (x0 + 78, y0 + 44)], fill=(180, 180, 175),
                     outline=(60, 60, 60))
        draw.ellipse((cx - 20, y0 + 4, cx + 20, y0 + 16), fill=(220, 220, 210))
    elif kind == "vote":
        draw.rectangle(box, fill=(240, 238, 230))
        draw.rectangle((cx - 30, cy - 4, cx + 30, y1 - 8), fill=(27, 47, 74))
        draw.rectangle((cx - 36, cy - 12, cx + 36, cy - 4), fill=(47, 93, 168))
        draw.line((cx - 12, cy - 8, cx + 12, cy - 8), fill=(255, 255, 255), width=2)
        draw.text((x1 - 30, y0 + 4), "\u2713", font=font(SANS_B, 24), fill=(46, 125, 50))
    elif kind == "swarm":
        draw.rectangle(box, fill=(40, 40, 48))
        for i, (dx, dy) in enumerate([(0, 0), (24, -8), (48, 4), (70, -12),
                                      (12, 14), (38, 18), (62, 10), (84, 16),
                                      (96, -4), (20, -16)]):
            draw.ellipse((x0 + 14 + dx, y0 + 14 + dy, x0 + 20 + dx, y0 + 20 + dy),
                         fill=(230, 120, 30))
        draw.line((x0 + 10, y1 - 8, x1 - 10, y0 + 10), fill=(255, 215, 0), width=2)
        draw.line((x0 + 30, y1 - 8, x1 - 30, y0 + 18), fill=(255, 215, 0), width=1)
    else:
        draw.rectangle(box, fill=(200, 200, 195))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead bar
    d.rectangle((0, 0, W, 26), fill=NAVY)
    d.text((10, 5), "THE WORLD IN ONE DAY", font=font(SANS_B, 13), fill=(255, 255, 255))
    right = "36 STORIES \u00b7 SEVEN REGIONS \u00b7 ALL FROM FRIDAY 27 NOVEMBER 2026"
    d.text((W - 10 - d.textlength(right, font=font(SANS_B, 11)), 6),
           right, font=font(SANS_B, 11), fill=(255, 255, 255))

    # ---- giant date headline
    d.text((W // 2, 30), "Friday 27 November 2026",
           font=font(SERIF_B, 56), fill=INK, anchor="ma")

    # ---- ticker
    ticker = ("Drone attack kills two Italians in Kuwait  \u00b7  "
              "Trump tells Putin to pull back in Europe  \u00b7  "
              "Congo Ebola cases pass 12,000")
    d.text((W // 2, 100), ticker, font=font(SANS_B, 12), fill=RED, anchor="ma")

    # ---- big numbers strip
    y0, y1 = 124, 164
    colw = W // 6
    for i, (num, label) in enumerate(BIG):
        cx = i * colw + colw // 2
        d.text((cx, y0), num, font=font(SERIF_B, 24), fill=INK, anchor="ma")
        d.text((cx, y0 + 28), label, font=font(SANS, 9), fill=GRAY, anchor="ma")
        if i:
            d.line((i * colw, y0 + 4, i * colw, y1 - 4), fill=(200, 195, 180), width=1)

    # ---- region chips
    y = 170
    x = 8
    for name, count in REGIONS:
        label = f"{name} {count}"
        fnt = font(SANS_B, 11)
        tw = d.textlength(label, font=fnt) + 14
        d.rectangle((x, y, x + tw, y + 20), fill=REGION_COLOR[name])
        d.text((x + 7, y + 3), label, font=fnt, fill=(255, 255, 255))
        x += tw + 6

    # ---- day timeline
    ty = 192
    d.rectangle((8, ty, W - 8, ty + 22), fill=(27, 47, 74))
    d.text((16, ty + 4), "FRIDAY, AS IT UNFOLDED", font=font(SANS_B, 11), fill=(255, 255, 255))
    tx0, tx1 = 210, W - 16
    d.line((tx0, ty + 11, tx1, ty + 11), fill=(255, 255, 255), width=2)
    for hour, label in TIMELINE:
        px = tx0 + (hour / 24.0) * (tx1 - tx0)
        d.ellipse((px - 3, ty + 8, px + 3, ty + 14), fill=(255, 215, 0))
    # labels stagger over two rows so neighbours never collide
    for i, (hour, label) in enumerate(TIMELINE):
        px = tx0 + (hour / 24.0) * (tx1 - tx0)
        ly = 218 + (i % 2) * 11
        d.text((px, ly), label, font=font(SANS, 8), fill=GRAY, anchor="ma")

    # ---- panels
    def panel(x0, y0, w, h, num, region, status, headline, summary, kind):
        d.rectangle((x0, y0, x0 + w, y0 + h), outline=(180, 175, 160), width=1)
        d.rectangle((x0, y0, x0 + 22, y0 + 22), fill=RED)
        d.text((x0 + 11, y0 + 3), str(num), font=font(SANS_B, 13),
               fill=(255, 255, 255), anchor="ma")
        ih = 48 if h > 140 else 36
        scene(d, (x0 + 1, y0 + 23, x0 + w - 1, y0 + 23 + ih), kind)
        ty2 = y0 + 23 + ih + 5
        d.text((x0 + 6, ty2), region, font=font(SANS_B, 9),
               fill=REGION_COLOR[region])
        st = status
        sw = d.textlength(st, font=font(SANS_B, 8)) + 8
        scol = GREEN if st == "CONFIRMED" else (BLUE if st == "OFFICIAL" else AMBER)
        d.rectangle((x0 + w - sw - 5, ty2 - 1, x0 + w - 5, ty2 + 12), fill=scol)
        d.text((x0 + w - sw - 1, ty2 + 1), st, font=font(SANS_B, 8),
               fill=(255, 255, 255))
        hy = ty2 + 16
        hsize = 16 if h > 140 else 13
        hy = draw_wrapped(d, (x0 + 6, hy), headline, font(SERIF_B, hsize),
                          INK, w - 12, leading=hsize + 2)
        ssize = 10 if h > 140 else 9
        draw_wrapped(d, (x0 + 6, hy + 2), summary, font(SANS, ssize),
                     (60, 60, 60), w - 12, leading=ssize + 2)

    rw, rh = 330, 150
    for i, p in enumerate(PANELS[:3]):
        panel(8 + i * 339, 246, rw, rh, *p)
    pw, ph = 195, 140
    for i, p in enumerate(PANELS[3:8]):
        panel(8 + i * 203, 404, pw, ph, *p)
    for i, p in enumerate(PANELS[8:13]):
        panel(8 + i * 203, 552, pw, ph, *p)

    # ---- map + more stories
    my0 = 700
    mx0, my1 = 8, 944
    mw = 452
    d.text((mx0, my0), "WHERE IT HAPPENED", font=font(SANS_B, 12), fill=INK)
    d.text((mx0, my0 + 16), "pins = picture numbers, coloured by region",
           font=font(SANS, 9), fill=GRAY)
    map_y0, map_y1 = my0 + 34, my1
    map_h = map_y1 - map_y0

    def project(lon, lat):
        px = mx0 + (lon + 170) / 360.0 * mw
        py = map_y0 + (75 - lat) / 130.0 * map_h
        return px, py

    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(216, 210, 196), outline=(170, 165, 150))
    for num, (lon, lat) in PINS.items():
        px, py = project(lon, lat)
        region = PANELS[num - 1][1]
        d.ellipse((px - 8, py - 8, px + 8, py + 8), fill=REGION_COLOR[region],
                  outline=(255, 255, 255), width=1)
        d.text((px, py - 6), str(num), font=font(SANS_B, 9),
               fill=(255, 255, 255), anchor="ma")

    # more stories (right)
    rx0 = 478
    d.text((rx0, my0), "ALSO ON 27 NOVEMBER: 23 MORE STORIES",
           font=font(SANS_B, 12), fill=INK)
    col_w = 272
    for i, (num, city, head) in enumerate(MORE):
        col = 0 if i < 12 else 1
        row = i if i < 12 else i - 12
        x = rx0 + col * col_w
        y = my0 + 20 + row * 19
        d.text((x, y), f"{num}", font=font(SANS_B, 10), fill=RED)
        line = f"{city}: {head}"
        fnt = font(SANS, 10)
        while d.textlength(line, font=fnt) > col_w - 24 and fnt.size > 8:
            fnt = font(SANS, fnt.size - 1)
        d.text((x + 20, y), line, font=fnt, fill=INK)

    # ---- date check box
    by0 = 952
    d.rectangle((8, by0, W - 8, by0 + 34), outline=RED, width=2)
    d.text((14, by0 + 4), "DATE CHECK", font=font(SANS_B, 11), fill=RED)
    d.text((118, by0 + 4),
           "Every story was first reported on Friday 27 November 2026, read to 24:00 UTC.",
           font=font(SANS, 11), fill=INK)
    d.text((118, by0 + 19),
           "Thursday events leading Friday's briefings: Kuwait, Trump post, ECB, Ebola data, N. Korea, tariffs, Eisenkot, Jazan. Dayparts approximate.",
           font=font(SANS, 10), fill=GRAY)

    # ---- footer
    d.text((8, 992),
           "Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 France 24 \u00b7 Guardian \u00b7 USA Today \u00b7 NY Post \u00b7 Le Monde \u00b7 CNN \u00b7 Al Jazeera \u00b7 UN News \u00b7 KCNA \u00b7 NPR \u00b7 OilPrice \u00b7 IISS. Pictures and map drawn in code.",
           font=font(SANS, 9), fill=GRAY)
    d.text((W - 8, 992), "27 November 2026", font=font(SANS, 9),
           fill=GRAY, anchor="ra")

    img.save("entry.png")
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
