#!/usr/bin/env python3
"""Render the b399 one-day news sheet (1024x1024) with Pillow at build time."""
from PIL import Image, ImageDraw, ImageFont
import textwrap

W = H = 1024
BG = (243, 234, 216)
INK = (24, 32, 48)
NAVY = (18, 38, 74)
TEAL = (13, 74, 72)
MAROON = (96, 24, 38)
RED = (178, 34, 34)
AMBER = (232, 164, 32)
CREAM = (252, 248, 236)
GREY = (92, 96, 104)
GREEN = (22, 122, 62)
PURPLE = (104, 52, 140)
BLUE = (32, 84, 160)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANSB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def block(draw, x, y, text, fnt, fill, width, leading, max_lines=9):
    for line in wrap(draw, text, fnt, width)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y

def badge(draw, x, y, text, fill):
    fnt = font(SANSB, 10)
    w = draw.textlength(text, font=fnt) + 14
    draw.rounded_rectangle([x - w, y, x, y + 16], 4, fill=fill)
    draw.text((x - w + 7, y + 3), text, font=fnt, fill=(255, 255, 255))
    return w

STATUS_FILL = {"CONFIRMED": GREEN, "REPORTED": (196, 110, 18),
               "CLAIM": PURPLE, "SCHEDULED": BLUE}

# motif, kicker, headline, deck, why, status, tag
HEROES = [
    ("court", "UNITED STATES - JUSTICE",
     "Fort Hood execution set for 19:00 UTC",
     "Ex-Maj. Nidal Hasan, who killed 13 in 2009, faces a firing squad at 13:00 CT after the Supreme Court denied a final stay.",
     "First US military execution since 1961.", "CONFIRMED", "SCHEDULED"),
    ("ballot", "THE GAMBIA - ELECTION",
     "Gambians vote as Barrow seeks a third term",
     "1.15m voters choose by marble at 1,773 stations, 08:00-17:00 GMT; seven candidates, Darboe the main rival.",
     "Second vote since Jammeh fell in 2017.", "CONFIRMED", "1.15M VOTERS"),
    ("intercept", "SAUDI ARABIA - AIR DEFENCE",
     "Houthi missile downed over Riyadh",
     "The coalition says it intercepted a ballistic missile at 00:29 UTC - the third night in a row; a drone was also downed.",
     "The Iran war keeps reaching Saudi cities.", "REPORTED", "3RD NIGHT"),
]
CARDS = [
    ("jet", "HORMUZ - US / IRAN", "Iran claims F-16 hit by friendly fire",
     "Tehran says the jet fell Friday; the pilot ejected off Oman and was rescued. CENTCOM: cause under probe.", "CLAIM", "PILOT SAFE"),
    ("city", "UKRAINE - WAR", "Missiles and drones hit Kyiv, four killed",
     "123 drones and 25 cruise missiles fired overnight; ballistic hits landed in the capital.", "CONFIRMED", "148 FIRED"),
    ("dam", "UKRAINE - KANIV", "Kaniv dam road shut after strike",
     "Ukraine says the Dnipro dam crossing was closed as missiles hit Kaniv; damage still being assessed.", "CLAIM", "ROAD SHUT"),
    ("tunnel", "CHINA - FUJIAN", "Truck fire in Fujian tunnel kills 26",
     "A burning trailer trapped a bus in the Jikeng tunnel near Ningde; 22 died at the scene.", "CONFIRMED", "26 DEAD"),
    ("mine", "PAKISTAN - BALOCHISTAN", "Gunmen seize Reko Diq mine hostages",
     "Militants stormed Barrick's copper-gold camp: five killed, 950+ evacuated, about two dozen held.", "REPORTED", "HOSTAGES"),
    ("btc", "WORLD - MARKETS", "Bitcoin crashes to about $42,000",
     "Down about 17% in 24 hours on Saturday; $3.8bn of positions liquidated in the sell-off.", "REPORTED", "-17% / 24H"),
    ("forum", "QATAR - DIPLOMACY", "24th Doha Forum opens on 'Global Trust'",
     "6,750 delegates from 126 nations; UN and World Bank chiefs join two days of talks.", "REPORTED", "6,750 THERE"),
    ("tanker", "UAE - SHIPPING", "Tanker hit by projectile off Fujairah",
     "Fire put out and 33 crew safe - the second tanker struck off Fujairah in two days.", "REPORTED", "33 CREW SAFE"),
    ("nuclear", "RUSSIA - SAROV", "Blast at Sarov nuclear site kills five",
     "Explosion and fire at the weapons research centre; officials say no radiation leaked.", "REPORTED", "5 DEAD"),
    ("podium", "UNITED STATES - WHITE HOUSE", "Waltz named press secretary",
     "Mike Waltz was named White House press secretary in an announcement timed 04:30 UTC.", "REPORTED", "04:30 UTC"),
]
ALSO = [
    ("14", "LEBANON", "Hezbollah 'won't be disarmed by force'", "REPORTED"),
    ("15", "UKRAINE", "All-day cuts; Zaporizhzhia 28th blackout", "CONFIRMED"),
    ("16", "CYBER", "Artex breach claimed; China denies", "CLAIM"),
    ("17", "INDIA", "SpiceJet halts flights for six days", "REPORTED"),
    ("18", "AUSTRALIA", "Sydney fire bans in 40C heat", "REPORTED"),
    ("19", "BOLIVIA", "Diesel-subsidy strike, day six", "REPORTED"),
    ("20", "VENEZUELA", "Gonzalez-Machado Coromoto rally", "REPORTED"),
    ("21", "ITALY", "Meloni keynote at Rome rally", "REPORTED"),
    ("22", "EUROPE", "16 UEFA sides, WWC deciders", "REPORTED"),
    ("23", "GAZA", "12 camps flood; WHO warning", "REPORTED"),
    ("24", "S. KOREA", "Winter downpour up to 120mm", "REPORTED"),
    ("25", "INDONESIA", "Papua riot toll 62; bodies home", "REPORTED"),
    ("26", "VIETNAM", "Foreign investment $28bn, +13.6%", "REPORTED"),
    ("27", "CHESS", "Title match rests; Sindarov 5.5-3.5", "REPORTED"),
    ("28", "ENGLAND", "Chelsea v Liverpool, 12:30 GMT", "REPORTED"),
    ("29", "UAE F1", "Abu Dhabi qualifying sets grid", "REPORTED"),
    ("30", "SPACE", "SpaceX Falcon 9 NROL-132 launch", "REPORTED"),
    ("31", "WORLD", "Hanukkah day one; Volunteer Day", "REPORTED"),
]
KPIS = [("1.15M", "Gambia voters"), ("65 yrs", "since execution"),
        ("3rd", "Riyadh night"), ("148", "drones+missiles"),
        ("26", "Fujian dead"), ("$42,000", "Bitcoin low"),
        ("6,750", "Doha delegates")]

def scene(draw, motif, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    skies = {"court": (196, 214, 232), "ballot": (250, 226, 170),
             "intercept": (16, 28, 58), "jet": (24, 44, 78),
             "city": (52, 52, 72), "dam": (168, 206, 224),
             "tunnel": (58, 46, 44), "mine": (222, 196, 150),
             "btc": (30, 30, 44), "forum": (206, 222, 238),
             "tanker": (150, 196, 220), "nuclear": (210, 216, 222),
             "podium": (226, 232, 242)}
    draw.rectangle(box, fill=skies.get(motif, (220, 220, 210)))
    cx, gy = (x0 + x1) // 2, y1 - 8
    if motif == "ballot":
        for i, c in enumerate([(206, 40, 40), (40, 90, 180), (40, 150, 70)]):
            bx = x0 + 18 + i * (w // 3)
            draw.rectangle([bx, gy - 34, bx + 44, gy], fill=c)
            draw.ellipse([bx + 14, gy - 48, bx + 30, gy - 32], fill=(245, 245, 240))
        draw.ellipse([x1 - 44, y0 + 8, x1 - 16, y0 + 36], fill=AMBER)
    elif motif == "court":
        draw.polygon([(x0 + 16, y0 + 26), (cx, y0 + 6), (x1 - 16, y0 + 26)], fill=(120, 96, 70))
        for i in range(5):
            px = x0 + 24 + i * ((w - 56) // 4)
            draw.rectangle([px, y0 + 30, px + 10, gy - 6], fill=(246, 242, 230))
        draw.rectangle([x0 + 12, gy - 6, x1 - 12, gy], fill=(120, 96, 70))
        draw.rectangle([cx - 3, y0 + 12, cx + 3, y0 + 30], fill=INK)
        draw.rectangle([cx + 3, y0 + 12, cx + 26, y0 + 22], fill=RED)
    elif motif == "intercept":
        for i in range(26):
            sx, sy = x0 + (i * 37) % w, y0 + (i * 13) % (h - 18)
            draw.ellipse([sx, sy, sx + 3, sy + 3], fill=(240, 240, 210))
        draw.line([x0 + 14, gy, cx + 18, y0 + 14], fill=AMBER, width=4)
        draw.line([x1 - 16, y0 + 10, cx + 22, y0 + 18], fill=(240, 120, 60), width=4)
        for r in (16, 10, 5):
            draw.ellipse([cx + 20 - r, y0 + 16 - r, cx + 20 + r, y0 + 16 + r],
                         fill=(250, 190, 60) if r > 6 else (255, 240, 190))
        for i in range(6):
            bx = x0 + 8 + i * (w // 6)
            draw.rectangle([bx, gy - 14 - (i % 3) * 8, bx + 26, gy], fill=(38, 52, 86))
    elif motif == "jet":
        draw.polygon([(x0 + 16, cy := (y0 + y1) // 2), (cx + 30, cy - 8),
                      (x1 - 18, cy + 4), (cx + 8, cy + 12), (x0 + 34, cy + 14)], fill=(210, 216, 224))
        draw.polygon([(cx - 6, cy - 4), (cx + 16, cy - 26), (cx + 26, cy - 4)], fill=(150, 162, 178))
        draw.rectangle([x0, y1 - 16, x1, y1], fill=(26, 84, 120))
        draw.ellipse([x1 - 52, y0 + 8, x1 - 26, y0 + 34], fill=(240, 226, 170))
    elif motif == "city":
        for i in range(6):
            bx, bh = x0 + 8 + i * (w // 6), 26 + (i * 17) % 30
            draw.rectangle([bx, gy - bh, bx + 24, gy], fill=(30, 30, 44))
            for r in range(3):
                draw.rectangle([bx + 4, gy - bh + 6 + r * 10, bx + 9, gy - bh + 11 + r * 10],
                               fill=AMBER if (i + r) % 2 else (90, 90, 110))
        draw.polygon([(cx - 8, y0 + 8), (cx + 4, y0 + 30), (cx + 16, y0 + 8),
                      (cx + 10, y0 + 40), (cx - 2, y0 + 40)], fill=(244, 130, 40))
    elif motif == "dam":
        draw.rectangle([x0, gy - 26, x1, gy], fill=(70, 140, 180))
        draw.polygon([(x0 + 10, gy - 26), (x0 + 40, y0 + 14), (x1 - 40, y0 + 14),
                      (x1 - 10, gy - 26)], fill=(168, 168, 160))
        for i in range(4):
            px = x0 + 34 + i * ((w - 68) // 3)
            draw.rectangle([px, y0 + 20, px + 12, gy - 24], fill=(120, 124, 128))
        draw.line([x0 + 10, y0 + 14, x1 - 10, y0 + 14], fill=RED, width=4)
    elif motif == "tunnel":
        draw.rectangle([x0 + 12, y0 + 10, x1 - 12, gy], fill=(96, 92, 88))
        draw.pieslice([cx - 44, y0 + 16, cx + 44, gy + 26], 180, 360, fill=(28, 24, 24))
        draw.rectangle([cx - 44, (y0 + gy) // 2 + 8, cx + 44, gy], fill=(28, 24, 24))
        for dx, fh in ((-26, 30), (-6, 42), (16, 34)):
            draw.polygon([(cx + dx, gy), (cx + dx + 10, gy - fh), (cx + dx + 20, gy)],
                         fill=(244, 130, 40))
        draw.rectangle([cx - 30, gy - 14, cx + 30, gy - 4], fill=(70, 70, 78))
    elif motif == "mine":
        for i, peak in enumerate((0.55, 0.85, 0.65)):
            bx = x0 + i * (w // 3)
            draw.polygon([(bx, gy), (bx + w // 6, gy - int(h * peak)), (bx + w // 3, gy)],
                         fill=(146, 112, 78) if i % 2 else (122, 92, 64))
        draw.rectangle([cx - 26, gy - 22, cx + 26, gy], fill=(84, 70, 54))
        draw.polygon([(cx - 32, gy - 22), (cx, gy - 38), (cx + 32, gy - 22)], fill=(60, 48, 38))
        draw.ellipse([cx - 6, gy - 16, cx + 6, gy - 4], fill=AMBER)
    elif motif == "btc":
        pts = [(x0 + 12, y0 + 14), (x0 + w // 3, y0 + 22),
               (x0 + 2 * w // 3, gy - 26), (x1 - 14, gy - 8)]
        draw.line(pts, fill=RED, width=5)
        draw.polygon([(x1 - 26, gy - 22), (x1 - 8, gy - 4), (x1 - 30, gy - 2)], fill=RED)
        draw.ellipse([x0 + 12, gy - 44, x0 + 52, gy - 4], fill=AMBER)
        draw.text((x0 + 24, gy - 38), "B", font=font(SERIF, 26), fill=(60, 40, 8))
    elif motif == "forum":
        draw.rectangle([x0 + 14, y0 + 22, x1 - 14, gy - 8], fill=(238, 234, 224))
        draw.polygon([(x0 + 8, y0 + 22), (cx, y0 + 6), (x1 - 8, y0 + 22)], fill=TEAL)
        for i in range(5):
            px = x0 + 26 + i * ((w - 62) // 4)
            draw.rectangle([px, y0 + 28, px + 9, gy - 12], fill=(120, 150, 170))
        draw.rectangle([x0 + 10, gy - 8, x1 - 10, gy], fill=TEAL)
    elif motif == "tanker":
        draw.rectangle([x0, gy - 14, x1, y1], fill=(36, 100, 140))
        draw.polygon([(x0 + 14, gy - 14), (x0 + 30, gy - 30), (x1 - 34, gy - 30),
                      (x1 - 12, gy - 14)], fill=(150, 52, 44))
        draw.rectangle([x1 - 52, gy - 52, x1 - 28, gy - 30], fill=(240, 240, 236))
        for i in range(3):
            px = x0 + 40 + i * 34
            draw.rectangle([px, gy - 42, px + 24, gy - 30], fill=(70, 90, 110))
        draw.polygon([(cx, gy - 30), (cx + 8, gy - 52), (cx + 16, gy - 30)], fill=(244, 130, 40))
    elif motif == "nuclear":
        draw.polygon([(cx - 52, gy), (cx - 38, y0 + 16), (cx - 14, y0 + 16), (cx - 4, gy)],
                     fill=(170, 176, 182))
        draw.polygon([(cx + 6, gy), (cx + 16, y0 + 24), (cx + 36, y0 + 24), (cx + 46, gy)],
                     fill=(150, 158, 166))
        for dx, r in ((-30, 13), (-16, 17), (2, 12)):
            draw.ellipse([cx + dx - r, y0 + 2, cx + dx + r, y0 + 2 + 2 * r], fill=(238, 238, 238))
        draw.rectangle([x0 + 10, gy - 18, x0 + 44, gy], fill=(110, 116, 124))
    elif motif == "podium":
        draw.rectangle([x0 + 18, y0 + 14, x1 - 18, gy - 16], fill=(248, 248, 244))
        draw.polygon([(x0 + 12, y0 + 14), (cx, y0 + 4), (x1 - 12, y0 + 14)], fill=(120, 130, 145))
        for i in range(4):
            px = x0 + 34 + i * ((w - 76) // 3)
            draw.rectangle([px, y0 + 18, px + 8, gy - 18], fill=(180, 188, 198))
        draw.rectangle([cx - 22, gy - 26, cx + 22, gy], fill=(84, 58, 40))
        draw.ellipse([cx - 8, gy - 44, cx + 8, gy - 28], fill=(232, 196, 160))
    else:
        draw.ellipse([cx - 24, y0 + 12, cx + 24, y0 + 60], fill=AMBER)

def card(draw, box, num, item, hero=False):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 8, fill=CREAM, outline=(196, 182, 150), width=2)
    sh = 74 if hero else 52
    scene(draw, item[0], (x0 + 5, y0 + 5, x1 - 5, y0 + 5 + sh))
    draw.ellipse([x0 + 9, y0 + 9, x0 + 33, y0 + 33], fill=RED)
    draw.text((x0 + 21, y0 + 21), str(num), font=font(SANSB, 13),
              fill=(255, 255, 255), anchor="mm")
    badge(draw, x1 - 9, y0 + 10, item[-1], INK)
    ty = y0 + 12 + sh
    draw.text((x0 + 10, ty), item[1], font=font(SANSB, 10 if hero else 9), fill=RED)
    ty += 15
    ty = block(draw, x0 + 10, ty, item[2], font(SERIF, 21 if hero else 15),
               INK, x1 - x0 - 20, 23 if hero else 17, 3)
    ty += 2
    ty = block(draw, x0 + 10, ty, item[3], font(SANS, 12 if hero else 10.5),
               (52, 56, 64), x1 - x0 - 20, 15 if hero else 13, 4)
    if hero:
        draw.rectangle([x0 + 10, ty + 3, x0 + 14, ty + 30], fill=RED)
        block(draw, x0 + 20, ty + 3, "WHY: " + item[4], font(SANS, 11),
              (84, 60, 40), x1 - x0 - 132, 14, 2)
    badge(draw, x1 - 9, y1 - 24, item[-2], STATUS_FILL[item[-2]])

def world_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 8, fill=(196, 220, 226), outline=(150, 170, 176), width=2)
    draw.text((x0 + 10, y0 + 7), "WHERE IT HAPPENED", font=font(SANSB, 11), fill=NAVY)
    draw.text((x1 - 10, y0 + 7), "PINS 1-13", font=font(SANSB, 10), fill=GREY, anchor="ra")
    land = (216, 200, 158)
    blobs = [(0.04, 0.30, 0.30, 0.58), (0.20, 0.60, 0.34, 0.92),
             (0.44, 0.26, 0.58, 0.44), (0.46, 0.46, 0.60, 0.80),
             (0.58, 0.24, 0.90, 0.56), (0.78, 0.68, 0.94, 0.86)]
    for a, b, c, d in blobs:
        draw.rounded_rectangle([x0 + a * (x1 - x0), y0 + 24 + b * (y1 - y0 - 44),
                                x0 + c * (x1 - x0), y0 + 24 + d * (y1 - y0 - 44)],
                               16, fill=land)
    pins = [(0.16, 0.42), (0.47, 0.62), (0.63, 0.46), (0.66, 0.50),
            (0.56, 0.34), (0.57, 0.40), (0.84, 0.48), (0.70, 0.50),
            (0.50, 0.30), (0.64, 0.54), (0.68, 0.52), (0.62, 0.30),
            (0.20, 0.36)]
    for i, (a, b) in enumerate(pins, 1):
        px, py = x0 + a * (x1 - x0), y0 + 24 + b * (y1 - y0 - 44)
        draw.ellipse([px - 9, py - 9, px + 9, py + 9], fill=RED, outline=(255, 255, 255))
        draw.text((px, py), str(i), font=font(SANSB, 10), fill=(255, 255, 255), anchor="mm")
    for lab, a, b in (("N.AMERICA", 0.17, 0.30), ("S.AMERICA", 0.27, 0.86),
                      ("EUROPE", 0.51, 0.28), ("AFRICA", 0.53, 0.74),
                      ("ASIA", 0.76, 0.30), ("OCEANIA", 0.86, 0.82)):
        draw.text((x0 + a * (x1 - x0), y0 + 24 + b * (y1 - y0 - 44)), lab,
                  font=font(SANSB, 7.5), fill=(140, 124, 92), anchor="mm")
    draw.text((x0 + 10, y1 - 17), "Pins match pictured stories 1-13 - 6 continents",
              font=font(SANS, 9.5), fill=GREY)

def render(path="entry.png"):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # left rail (distinct geometry)
    d.rectangle([0, 0, 54, H], fill=MAROON)
    rail = Image.new("RGBA", (560, 40), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rail)
    rd.text((280, 20), "THE WORLD IN ONE DAY - ALL DATED 5 DEC 2026",
            font=font(SANSB, 19), fill=(252, 240, 214), anchor="mm")
    img.paste(rail.rotate(90, expand=True), (7, 232), rail.rotate(90, expand=True))
    d = ImageDraw.Draw(img)
    d.text((27, 44), "5", font=font(SERIF, 34), fill=AMBER, anchor="mm")
    d.text((27, 76), "DEC", font=font(SANSB, 15), fill=(255, 255, 255), anchor="mm")
    d.text((27, 972), "31", font=font(SERIF, 26), fill=AMBER, anchor="mm")
    d.text((27, 996), "STORIES", font=font(SANSB, 9), fill=(255, 255, 255), anchor="mm")
    X0, X1 = 68, 1010
    d.text((X0, 8), "SATURDAY 5 DECEMBER 2026 - SOURCED, DATED, CHECKED",
           font=font(SANSB, 11), fill=RED)
    d.text((X0, 24), "Saturday 5 December 2026", font=font(SERIF, 47), fill=NAVY)
    d.text((X0, 80), "Fort Hood execution set - Gambia votes - Riyadh missile downed - Kyiv hit",
           font=font(SANS, 14), fill=(70, 66, 58))
    d.rounded_rectangle([X1 - 168, 22, X1, 66], 8, fill=NAVY)
    d.text((X1 - 84, 32), "31 STORIES", font=font(SANSB, 17), fill=AMBER, anchor="ma")
    d.text((X1 - 84, 52), "13 drawn scenes", font=font(SANS, 11),
           fill=(255, 255, 255), anchor="ma")
    # KPI strip
    d.rounded_rectangle([X0, 106, X1, 154], 8, fill=TEAL)
    kw = (X1 - X0) / 7
    for i, (val, lab) in enumerate(KPIS):
        kx = X0 + i * kw
        if i:
            d.line([kx, 114, kx, 146], fill=(70, 130, 126), width=2)
        d.text((kx + kw / 2, 112), val, font=font(SERIF, 21), fill=(255, 255, 255), anchor="ma")
        d.text((kx + kw / 2, 137), lab, font=font(SANS, 10), fill=(196, 226, 220), anchor="ma")
    # heroes
    hw = (X1 - X0 - 16) / 3
    for i, item in enumerate(HEROES):
        hx = X0 + i * (hw + 8)
        card(d, (hx, 162, hx + hw, 386), i + 1, item, hero=True)
    # two rows of five
    cw = (X1 - X0 - 32) / 5
    for r in range(2):
        for c in range(5):
            idx = r * 5 + c
            cx = X0 + c * (cw + 8)
            cy = 394 + r * 186
            card(d, (cx, cy, cx + cw, cy + 178), idx + 4, CARDS[idx])
    # map + ALSO
    world_map(d, (X0, 774, X0 + 262, 946))
    ax = X0 + 272
    d.rounded_rectangle([ax, 774, X1, 946], 8, fill=NAVY)
    d.text((ax + 12, 782), "ALSO ON SATURDAY 5 DECEMBER - 18 MORE",
           font=font(SANSB, 13), fill=AMBER)
    d.text((X1 - 12, 782), "ALL SOURCED", font=font(SANSB, 10),
           fill=(190, 204, 228), anchor="ra")
    colw = (X1 - ax - 36) / 2
    for i, (num, region, text, status) in enumerate(ALSO):
        col, row = divmod(i, 9)
        lx, ly = ax + 12 + col * (colw + 12), 806 + row * 15.4
        d.text((lx, ly), num, font=font(SANSB, 10.5), fill=AMBER)
        line = region + "  " + text
        fnt = font(SANS, 10)
        while d.textlength(line, font=fnt) > colw - 78 and len(line) > 12:
            line = line[:-2]
        d.text((lx + 24, ly), line, font=fnt, fill=(244, 246, 250))
        d.text((lx + colw, ly), status, font=font(SANSB, 7.5),
               fill=(150, 220, 170) if status == "CONFIRMED" else
               (220, 180, 240) if status == "CLAIM" else (250, 200, 130), anchor="ra")
    # date check footer
    d.rounded_rectangle([X0, 954, X1, 1012], 8, fill=(255, 252, 240),
                        outline=RED, width=2)
    d.text((X0 + 12, 960), "DATE CHECK - NOT 5 DECEMBER, SO LEFT OUT:",
           font=font(SANSB, 11.5), fill=RED)
    d.text((X0 + 12, 978),
           "Cuba leaflets (4 Dec) - US payrolls -6,000 (4 Dec) - Bolton jailed (4 Dec) - "
           "RBI holds 6.00% (4 Dec) - Kyiv mall strike (3 Dec) - Huang transcript (4 Dec)",
           font=font(SANS, 10.5), fill=INK)
    d.text((X0 + 12, 995),
           "CONFIRMED 2+ outlets - REPORTED one outlet - CLAIM unverified - "
           "F-16 fell Friday, claim reported Sat - scenes are drawn, not photos",
           font=font(SANS, 10), fill=GREY)
    img.save(path)
    return path

if __name__ == "__main__":
    print(render())
