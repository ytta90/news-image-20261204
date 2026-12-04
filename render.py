#!/usr/bin/env python3
"""Render the front page of THE WORLD TODAY for Friday 4 December 2026.

Draws one 1024x1024 newspaper page with Pillow: masthead, a lead story on
the Strait of Hormuz standoff, and five more of the day's world stories,
each with a small flat illustration drawn from shapes. No network, no
external assets, fully deterministic: the same run always writes the
same bytes.
"""
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (246, 241, 229)
INK = (17, 17, 17)
RED = (163, 18, 27)
NAVY = (26, 58, 92)
TEAL = (46, 111, 126)
SEA = (58, 128, 142)
SKY = (214, 228, 232)
GREY = (90, 90, 88)
LIGHT_GREY = (200, 196, 184)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)  # noqa: E731
SERIF = lambda s: font("DejaVuSerif.ttf", s)  # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)  # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)  # noqa: E731


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width."""
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def para(draw, x, y, text, fnt, width, fill=INK, leading=None):
    lines = wrap(draw, text, fnt, width)
    step = leading or int(fnt.size * 1.32)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += step
    return y


def rule(draw, x0, y, x1, width=2, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def headline(draw, x, y, text, fnt, width, fill=INK, leading=None):
    return para(draw, x, y, text, fnt, width, fill=fill, leading=leading)


# ---------------------------------------------------------------- lead art
def draw_strait(draw, x, y, w, h):
    """The Strait of Hormuz: sun, sea lanes, a tanker, mines, a warship."""
    import math
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    # sun
    draw.ellipse([x + w - 120, y + 10, x + w - 58, y + 72], fill=(232, 176, 74))
    # distant shore
    draw.polygon([(x, y + 58), (x + 150, y + 40), (x + 330, y + 58),
                  (x + 520, y + 38), (x + w, y + 58), (x + w, y + 68),
                  (x, y + 68)], fill=(150, 168, 158))
    # sea
    draw.rectangle([x, y + 68, x + w, y + h], fill=SEA)
    for yy in range(y + 78, y + h - 6, 22):
        draw.line([(x + 12, yy), (x + w - 12, yy)], fill=(120, 178, 190), width=3)
    # tanker: hull + containers + funnel, all inside the box
    tx, ty = x + 60, y + h - 40
    draw.polygon([(tx, ty), (tx + 300, ty), (tx + 282, ty + 32),
                  (tx + 18, ty + 32)], fill=(38, 44, 52))
    for i, c in enumerate([(178, 52, 44), (44, 110, 130), (196, 150, 52)]):
        draw.rectangle([tx + 26 + i * 62, ty - 26, tx + 80 + i * 62, ty - 2],
                       fill=c, outline=INK, width=2)
    draw.rectangle([tx + 232, ty - 40, tx + 256, ty - 2], fill=(120, 30, 34))
    # sea mines: spiked circles
    for mx, my, r in [(x + w - 200, y + h - 36, 14), (x + w - 120, y + h - 50, 11)]:
        for k in range(8):
            a = math.pi * k / 4
            draw.line([(mx + int(0.7 * r * math.cos(a)), my + int(0.7 * r * math.sin(a))),
                       (mx + int(1.5 * r * math.cos(a)), my + int(1.5 * r * math.sin(a)))],
                      fill=INK, width=3)
        draw.ellipse([mx - r, my - r, mx + r, my + r], fill=INK)
        draw.ellipse([mx - r // 3, my - r // 3, mx, my], fill=(120, 120, 118))
    # warship silhouette, right
    wx, wy = x + w - 330, y + h - 44
    draw.polygon([(wx, wy), (wx + 190, wy), (wx + 172, wy + 26),
                  (wx + 14, wy + 26)], fill=(58, 64, 72))
    draw.rectangle([wx + 60, wy - 22, wx + 96, wy - 2], fill=(58, 64, 72))
    draw.line([(wx + 78, wy - 38), (wx + 78, wy - 22)], fill=(58, 64, 72), width=4)
    draw.polygon([(wx + 78, wy - 38), (wx + 100, wy - 32), (wx + 78, wy - 26)],
                 fill=RED)
    # caption
    draw.text((x + 8, y + h - 20), "A tanker threads the Strait as mines drift and warships watch.",
              font=SANS(15), fill=(240, 244, 244))


def draw_kyiv(draw, x, y, w, h):
    """Kyiv skyline with smoke columns from the strike."""
    draw.rectangle([x, y, x + w, y + h], fill=(226, 214, 196))
    draw.ellipse([x + w - 70, y + 8, x + w - 26, y + 52], fill=(240, 200, 110))
    fracs = [0.55, 0.80, 0.62, 0.90, 0.70, 0.58, 0.85, 0.66]
    bw = w // len(fracs)
    for i, fr in enumerate(fracs):
        hh = int(h * fr)
        bx = x + i * bw + 4
        draw.rectangle([bx, y + h - hh, bx + bw - 8, y + h], fill=(70, 74, 82))
        for wy in range(y + h - hh + 10, y + h - 8, 18):
            draw.rectangle([bx + 8, wy, bx + 16, wy + 8], fill=(240, 214, 120))
    # smoke columns
    for sx, sy, r in [(x + 110, y + 14, 16), (x + 132, y + 4, 11),
                      (x + 290, y + 18, 14), (x + 308, y + 6, 10)]:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(120, 116, 110))
    # flame at the struck building (4th)
    fx = x + 3 * bw + 12
    fy = y + h - int(h * 0.90)
    draw.polygon([(fx, fy + 22), (fx + 5, fy + 8), (fx + 11, fy - 8),
                  (fx + 17, fy + 6), (fx + 22, fy + 22), (fx + 11, fy + 14)],
                 fill=(214, 92, 30))


def draw_parliament(draw, x, y, w, h):
    """A parliament house: dome, columns, steps."""
    draw.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    cx = x + w // 2
    dh = max(14, int(h * 0.28))
    draw.polygon([(cx - 52, y + dh), (cx + 52, y + dh), (cx, y + 2)], fill=NAVY)
    draw.rectangle([cx - 58, y + dh, cx + 58, y + dh + 8], fill=NAVY)
    top = y + dh + 8
    for i in range(5):
        colx = x + 24 + i * ((w - 48) // 5)
        draw.rectangle([colx, top, colx + 16, y + h - 14], fill=(250, 248, 242),
                       outline=INK, width=2)
    draw.rectangle([x + 12, y + h - 14, x + w - 12, y + h - 8], fill=INK)
    draw.rectangle([x + 4, y + h - 7, x + w - 4, y + h - 2], fill=INK)


def draw_chip(draw, x, y, w, h):
    """A computer chip, for the Senate hearing on chip exports."""
    draw.rectangle([x, y, x + w, y + h], fill=(222, 230, 236))
    cx, cy = x + w // 2, y + h // 2
    for i in range(6):
        px = x + 18 + i * ((w - 36) // 6)
        draw.line([(px, y + 4), (px, y + 26)], fill=INK, width=3)
        draw.line([(px, y + h - 26), (px, y + h - 4)], fill=INK, width=3)
        py = y + 18 + i * ((h - 36) // 6)
        draw.line([(x + 4, py), (x + 26, py)], fill=INK, width=3)
        draw.line([(x + w - 26, py), (x + w - 4, py)], fill=INK, width=3)
    draw.rectangle([cx - 52, cy - 52, cx + 52, cy + 52], fill=NAVY,
                   outline=INK, width=3)
    draw.rectangle([cx - 26, cy - 26, cx + 26, cy + 26], fill=(240, 200, 110),
                   outline=INK, width=2)
    draw.text((cx - 14, cy - 12), "AI", font=SANS_B(24), fill=INK)


def draw_scales(draw, x, y, w, h):
    """Scales of justice, for the Hague trial."""
    draw.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    cx = x + w // 2
    draw.line([(cx, y + 16), (cx, y + h - 18)], fill=INK, width=4)
    draw.line([(cx - 52, y + 26), (cx + 52, y + 26)], fill=INK, width=4)
    for sx in (cx - 52, cx + 52):
        draw.line([(sx, y + 26), (sx - 22, y + 66)], fill=INK, width=3)
        draw.line([(sx, y + 26), (sx + 22, y + 66)], fill=INK, width=3)
        draw.polygon([(sx - 26, y + 66), (sx + 26, y + 66), (sx, y + 84)],
                     outline=INK, width=3)
    draw.ellipse([cx - 8, y + 8, cx + 8, y + 24], fill=RED)
    draw.rectangle([cx - 34, y + h - 18, cx + 34, y + h - 10], fill=INK)


def draw_sun_wave(draw, x, y, w, h):
    """Blazing sun over waves, for the record El Nino."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 228, 232))
    cx, cy = x + w // 2, y + h // 2 - 14
    for k in range(12):
        import math
        a = math.pi * k / 6
        draw.line([(cx + int(44 * math.cos(a)), cy + int(44 * math.sin(a))),
                   (cx + int(60 * math.cos(a)), cy + int(60 * math.sin(a)))],
                  fill=(214, 130, 40), width=4)
    draw.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=(232, 176, 74))
    for i, yy in enumerate((y + h - 40, y + h - 24, y + h - 8)):
        draw.arc([x + 8, yy - 10, x + w - 8, yy + 22], 180, 360,
                 fill=TEAL, width=4)


# ------------------------------------------------------------------- page
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 40  # margin
    R = W - M

    # top dateline bar
    d.text((M, 10), "FRIDAY, 4 DECEMBER 2026", font=SANS_B(19), fill=INK)
    right = "ONE PAGE  ·  THE WORLD'S NEWS"
    d.text((R - d.textlength(right, font=SANS_B(19)), 10), right,
           font=SANS_B(19), fill=INK)
    rule(d, M, 38, R, 2)

    # masthead
    title = "THE WORLD TODAY"
    tf = SERIF_B(84)
    d.text(((W - d.textlength(title, font=tf)) // 2, 46), title, font=tf, fill=INK)
    rule(d, M, 146, R, 5)
    sub = "The day's world news, in one page"
    d.text(((W - d.textlength(sub, font=SERIF(26))) // 2, 156), sub,
           font=SERIF(26), fill=INK)

    # ---- lead story: Strait of Hormuz
    y = 196
    d.text((M, y), "LEAD  ·  THE STRAIT OF HORMUZ", font=SANS_B(22), fill=RED)
    y += 28
    y = headline(d, M, y, "IRAN VOWS TO BREAK BLOCKADE",
                 SERIF_B(40), R - M, leading=46)
    y += 6
    y = para(d, M, y,
             "Tankers hit mines in the Strait as Washington turns back 163 ships; "
             "oil climbs and Tehran warns of retaliation.",
             SANS(24), R - M)
    y += 8
    art_y, art_h = y, 130
    draw_strait(d, M, art_y, R - M, art_h)
    y = art_y + art_h + 10
    rule(d, M, y, R, 3)
    y += 12

    # ---- second row: Kyiv | India
    col_w = (R - M - 28) // 2
    x2 = M + col_w + 28
    row_top = y
    d.text((M, y), "KYIV, UKRAINE", font=SANS_B(20), fill=RED)
    d.text((x2, y), "NEW DELHI, INDIA", font=SANS_B(20), fill=RED)
    y += 28
    headline(d, M, y, "KYIV HIT FOR THIRD STRAIGHT DAY",
             SERIF_B(30), col_w, leading=34)
    headline(d, x2, y, "INDIA PASSES WOMEN'S RESERVATION BILL",
             SERIF_B(30), col_w, leading=34)
    deck_y = y + 68 + 6
    end_l = para(d, M, deck_y,
                 "A Russian strike on a shopping mall kills four; Estonia shuts its border.",
                 SANS(21), col_w)
    end_r = para(d, x2, deck_y,
                 "Parliament clears landmark bills for women's seats and new electoral maps.",
                 SANS(21), col_w)
    art2_y = max(end_l, end_r) + 8
    draw_kyiv(d, M, art2_y, col_w, 76)
    draw_parliament(d, x2, art2_y, col_w, 76)
    y = art2_y + 76 + 10
    rule(d, M, y, R, 3)
    y += 12

    # ---- third row: three small stories, text only with a colour bar
    cw = (R - M - 2 * 24) // 3
    xs = [M, M + cw + 24, M + 2 * (cw + 24)]
    stories = [
        ("TECH  ·  WASHINGTON", "NVIDIA CHIEF GRILLED IN SENATE",
         "Huang quizzed on China chip exports in the Senate.",
         NAVY),
        ("JUSTICE  ·  THE HAGUE", "RESSA TESTIFIES AT DUTERTE TRIAL",
         "Ressa recounts drug-war killings at the ICC trial.",
         RED),
        ("CLIMATE  ·  WORLD", "STRONGEST EL NINO ON RECORD",
         "UN: the strongest El Nino ever recorded peaks in Dec-Jan.",
         TEAL),
    ]
    top = y
    ends = []
    for (kicker, head, deck, bar), xx in zip(stories, xs):
        d.rectangle([xx, top, xx + 56, top + 5], fill=bar)
        d.text((xx, top + 12), kicker, font=SANS_B(17), fill=RED)
        headline(d, xx, top + 36, head, SERIF_B(23), cw, leading=27)
        ends.append(para(d, xx, top + 36 + 54, deck, SANS(18), cw))
    y = max(ends) + 12
    rule(d, M, y, R, 3)

    # ---- also-today strip + footer
    y += 10
    y = para(d, M, y,
             "Also: Turkey quake 5.5 in Corum  ·  UAE quits the Sudan Quad  ·  "
             "Gukesh draws Game 7  ·  Newcastle 2-1 Manchester United",
             SANS(19), R - M)
    foot = "Friday 4 December 2026  —  The World Today"
    d.text(((W - d.textlength(foot, font=SANS(16))) // 2, y + 8), foot,
           font=SANS(16), fill=GREY)
    return img


def main():
    out = Path(__file__).resolve().parent / "entry.png"
    build().save(out, format="PNG", optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
