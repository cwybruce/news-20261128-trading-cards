#!/usr/bin/env python3
"""Build-time draw script: renders the trading-card news image.

Uses Pillow + DejaVu fonts. Run once to produce entry.png (1024x1024).
Deterministic: fixed layout, fixed strings, no clock, no randomness.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
BOLD = FONT_DIR + "DejaVuSans-Bold.ttf"
REG = FONT_DIR + "DejaVuSans.ttf"

NAVY = (16, 28, 48)
GOLD = (212, 175, 55)
CREAM = (253, 246, 227)
INK = (18, 30, 48)
GREY = (64, 74, 90)

CARDS = [
    {
        "region": "EUROPE", "symbol": "\u2605", "color": (31, 78, 121),
        "headline": "EU budget talks fail after 12+ hours",
        "fact": "Leaders in Brussels deadlocked on the 2028-34 budget; no final decision until December.",
        "stat": "\u20ac45bn for Ukraine in 2027",
    },
    {
        "region": "MIDDLE EAST", "symbol": "\u25c6", "color": (139, 26, 26),
        "headline": "Gulf attacks kill three; oil jumps",
        "fact": "Houthi strike on Aramco's Jazan refinery kills one; drones hit a Kuwaiti air-defence site, killing two.",
        "stat": "Brent crude about $97.71",
    },
    {
        "region": "UKRAINE", "symbol": "\u25b2", "color": (44, 90, 56),
        "headline": "Russia fires 155 drones overnight",
        "fact": "110 downed; strikes hit 27 locations. One man killed in Zaporizhzhia; Estonia scrambles NATO jets.",
        "stat": "83 jet-powered Shahed drones",
    },
    {
        "region": "ASIA", "symbol": "\u25cf", "color": (107, 33, 168),
        "headline": "Kim tours nuclear plants, snubs Trump",
        "fact": "North Korea's leader urges wider deployment of tactical nuclear weapons and rejects Trump's overture.",
        "stat": "2 nuclear-material factories toured",
    },
    {
        "region": "GAZA", "symbol": "\u25a0", "color": (124, 45, 18),
        "headline": "Israeli strikes kill 10 in Gaza",
        "fact": "Senior Hamas official Khaled Abu Nada killed in Deir al-Balah \u2014 the third senior figure since Tuesday.",
        "stat": "10 killed on Thursday",
    },
    {
        "region": "PACIFIC", "symbol": "\u25cb", "color": (14, 116, 144),
        "headline": "New Zealand hung parliament",
        "fact": "Final count: ruling coalition wins 65 of 130 seats \u2014 one short of a majority.",
        "stat": "Opportunity Party holds 7 seats",
    },
]


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap by pixel width."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def main():
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    # --- Masthead ---
    title_f = font(BOLD, 46)
    sub_f = font(REG, 22)
    title = "THE WORLD IN ONE IMAGE"
    tw = d.textlength(title, font=title_f)
    d.text(((W - tw) / 2, 26), title, font=title_f, fill=(255, 255, 255))
    sub = "Friday 27 November 2026  \u2022  SIX STORIES, ONE PACK"
    sw = d.textlength(sub, font=sub_f)
    d.text(((W - sw) / 2, 84), sub, font=sub_f, fill=GOLD)
    d.line([(16, 128), (W - 16, 128)], fill=GOLD, width=3)

    # --- Card grid: 2 cols x 3 rows ---
    cw, ch, gap, mx = 480, 272, 16, 16
    top0 = 148
    head_f = font(BOLD, 27)
    fact_f = font(REG, 20)
    tag_f = font(BOLD, 19)
    stat_f = font(BOLD, 21)

    for i, card in enumerate(CARDS):
        col, row = i % 2, i // 2
        x0 = mx + col * (cw + gap)
        y0 = top0 + row * (ch + gap)
        x1, y1 = x0 + cw, y0 + ch

        # Card body
        d.rounded_rectangle([x0, y0, x1, y1], radius=14, fill=CREAM)
        # Top colour band
        d.rounded_rectangle([x0, y0, x1, y0 + 46], radius=14, fill=card["color"])
        d.rectangle([x0, y0 + 32, x1, y0 + 46], fill=card["color"])
        d.text((x0 + 16, y0 + 11), card["region"], font=tag_f, fill=(255, 255, 255))
        sym = card["symbol"]
        swd = d.textlength(sym, font=tag_f)
        d.text((x1 - 16 - swd, y0 + 11), sym, font=tag_f, fill=(255, 255, 255))

        # Headline (max 3 lines)
        lines = wrap(d, card["headline"], head_f, cw - 32)[:3]
        y = y0 + 58
        for ln in lines:
            d.text((x0 + 16, y), ln, font=head_f, fill=INK)
            y += 33
        # Fact (max 3 lines)
        y += 6
        flines = wrap(d, card["fact"], fact_f, cw - 32)[:3]
        for ln in flines:
            d.text((x0 + 16, y), ln, font=fact_f, fill=GREY)
            y += 26
        # Stat footer strip
        sy = y1 - 46
        d.line([(x0 + 16, sy), (x1 - 16, sy)], fill=(200, 190, 165), width=2)
        d.text((x0 + 16, sy + 10), card["stat"], font=stat_f, fill=card["color"])

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
