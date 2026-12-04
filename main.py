#!/usr/bin/env python3
"""news-image-20261204: draw one front page summing up Friday 4 Dec 2026.

Standard library only. No network, no clock, no randomness: the program
draws the same 1024x1024 PNG every run and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default: out/entry.png).

Stories (all first reported on 4 December 2026, from the day's press):
  1. Kim Jong Un ends his first state visit to China in 44 years.
  2. Nvidia's Jensen Huang is grilled in the US Senate and admits top
     chips were smuggled to China.
  3. Russian strikes hit a Kyiv shopping mall, killing four people.
  4. India's Parliament passes the women's reservation and
     delimitation bills, 177 votes to 65.
  5. Gadi Eisenkot nears a new Israeli government as Naftali Bennett's
     veto attempt backfires.
  6. Oxford names "Slopaganda" its Word of the Year 2026.
Footer items: Maria Ressa testifies at the Duterte trial in The Hague;
Prince Harry loses his state-funded security fight; the UN says the
strongest El Nino on record is set to peak in December-January.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (26, 26, 26)
NAVY = (20, 38, 74)
RED = (179, 39, 30)
TEAL = (15, 107, 92)
GOLD = (200, 155, 42)
BLUE = (38, 90, 168)
GREY = (110, 108, 100)
BODY = (60, 58, 52)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, one row per string, '#' = ink.
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "\u2022": ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
}


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px per glyph cell)."""
    return len(text) * 6 * scale


def wrap(text, max_width, scale):
    """Greedy word wrap; returns a list of lines fitting max_width."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:base + (x1 - x0) * 3] = bytes(color) * (x1 - x0)

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def line(self, x0, y0, x1, y1, color):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.set(x, y, color)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def ring(self, cx, cy, r, color, thick=2):
        for k in range(thick):
            rr = r - k
            for yy in range(cy - rr, cy + rr + 1):
                dx = int((rr * rr - (yy - cy) ** 2) ** 0.5)
                self.set(cx - dx, yy, color)
                self.set(cx + dx, yy, color)
            for xx in range(cx - rr, cx + rr + 1):
                dy = int((rr * rr - (xx - cx) ** 2) ** 0.5)
                self.set(xx, cy - dy, color)
                self.set(xx, cy + dy, color)

    def triangle(self, ax, ay, bx, by, cx, cy, color):
        pts = sorted(((ax, ay), (bx, by), (cx, cy)), key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts

        def interp(xa, ya, xb, yb, y):
            return xa if yb == ya else xa + (xb - xa) * (y - ya) / (yb - ya)

        for y in range(y0, y2 + 1):
            if y < y1:
                xa = interp(x0, y0, x1, y1, y)
                xb = interp(x0, y0, x2, y2, y)
            else:
                xa = interp(x1, y1, x2, y2, y)
                xb = interp(x0, y0, x2, y2, y)
            lo, hi = sorted((int(xa), int(xb)))
            self.rect(lo, y, hi - lo + 1, 1, color)

    def text(self, x, y, s, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            glyph = GLYPHS.get(ch, GLYPHS["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, cx, y, s, scale, color):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, color)

    def para(self, x, y, text, scale, color, max_width, leading=None):
        leading = leading or (9 * scale)
        for line in wrap(text, max_width, scale):
            self.text(x, y, line, scale, color)
            y += leading
        return y


# ---------------------------------------------------------------- picture
def star(c, cx, cy, r, color):
    """Five-point star drawn as ten triangles from the centre."""
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + int(rr * math.cos(ang)),
                    cy + int(rr * math.sin(ang))))
    for i in range(10):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % 10]
        c.triangle(cx, cy, x1, y1, x2, y2, color)


def draw_globe(c, cx, cy, r):
    c.disc(cx, cy, r, (176, 216, 240))
    c.ring(cx, cy, r, NAVY, 3)
    c.disc(cx - r // 3, cy - r // 4, r // 4, (74, 160, 90))
    c.disc(cx + r // 3, cy + r // 5, r // 5, (74, 160, 90))
    c.disc(cx + r // 6, cy - r // 2, r // 6, (74, 160, 90))
    c.line(cx - r, cy, cx + r, cy, NAVY)
    for k in (-2, -1, 1, 2):
        c.line(cx + k * r // 3, cy - r + 6, cx + k * r // 3, cy + r - 6, NAVY)


def draw_chip(c, x, y, s):
    # A green AI chip with gold pins, for the Nvidia story.
    for i in range(4):
        c.rect(x - 8, y + 12 + i * 20, 8, 7, GOLD)
        c.rect(x + s, y + 12 + i * 20, 8, 7, GOLD)
        c.rect(x + 12 + i * 20, y - 8, 7, 8, GOLD)
        c.rect(x + 12 + i * 20, y + s, 7, 8, GOLD)
    c.rect(x, y, s, s, (18, 90, 60))
    c.rect(x + 7, y + 7, s - 14, s - 14, (30, 130, 80))
    c.rect(x + s // 2 - 14, y + s // 2 - 14, 28, 28, GOLD)
    c.text(x + s // 2 - 12, y + s // 2 - 7, "AI", 2, NAVY)


def draw_mall(c, x, y, w, h):
    # Kyiv skyline under an orange blast.
    for i, bh in enumerate((60, 95, 72, 110, 80)):
        bx = x + i * (w // 5)
        c.rect(bx + 3, y + h - bh, w // 5 - 6, bh, (70, 78, 96))
        for wy in range(y + h - bh + 9, y + h - 7, 16):
            c.rect(bx + 8, wy, 7, 9, GOLD)
    cx, cy = x + w - 58, y + 36
    for k in range(8):
        a = k * math.pi / 4
        c.line(cx, cy, cx + int(40 * math.cos(a)),
               cy + int(40 * math.sin(a)), (240, 120, 30))
    c.disc(cx, cy, 17, (255, 190, 60))
    c.disc(cx, cy, 8, (255, 240, 180))


def draw_parliament(c, x, y, w, h):
    # India: tricolour bands above a domed hall.
    c.rect(x, y, w, 13, (255, 153, 51))
    c.rect(x, y + 13, w, 13, (255, 255, 255))
    c.rect(x, y + 26, w, 13, (19, 136, 8))
    cx = x + w // 2
    c.disc(cx, y + 82, 30, NAVY)
    c.rect(cx - 30, y + 82, 60, 9, NAVY)
    for i in range(4):
        c.rect(x + 14 + i * 32, y + 91, 11, h - 91 - 12, NAVY)
    c.rect(x + 6, y + h - 12, w - 12, 9, NAVY)


def draw_star_of_david(c, cx, cy, r, color):
    def tri_pts(up):
        pts = []
        for i in range(3):
            a = -math.pi / 2 + i * 2 * math.pi / 3
            if not up:
                a += math.pi
            pts.append((cx + int(r * math.cos(a)),
                        cy + int(r * math.sin(a))))
        return pts

    for up in (True, False):
        (x1, y1), (x2, y2), (x3, y3) = tri_pts(up)
        for _ in range(2):  # draw twice for a bolder line
            c.line(x1, y1, x2, y2, color)
            c.line(x2, y2, x3, y3, color)
            c.line(x3, y3, x1, y1, color)


def panel(c, x, y, w, h, tag, tag_color, headline, body, art=None,
          art_w=0):
    """One story card. When art is given, the right art_w pixels are kept
    free of text and the art callback draws inside that strip."""
    c.rect(x, y, w, h, (255, 255, 255))
    c.rect(x, y, w, 4, tag_color)
    c.rect(x, y, 4, h, tag_color)
    c.rect(x + w - 4, y, 4, h, tag_color)
    c.rect(x, y + h - 4, w, 4, tag_color)
    text_w = w - 28 - (art_w + 10 if art else 0)
    c.text(x + 14, y + 14, tag, 2, tag_color)
    hy = y + 40
    for line in wrap(headline, text_w, 3):
        c.text(x + 14, hy, line, 3, INK)
        hy += 30
    c.para(x + 14, hy + 6, body, 2, BODY, text_w, leading=17)
    if art is not None:
        art(x + w - art_w - 6, y + 44)


def build():
    c = Canvas(W, H, PAPER)

    # ---- masthead
    c.rect(0, 0, W, 118, NAVY)
    c.rect(0, 118, W, 5, GOLD)
    c.text_center(W // 2, 18, "THE WORLD TODAY", 6, (255, 255, 255))
    c.text_center(W // 2, 78, "FRIDAY 4 DECEMBER 2026 - ONE DAY, ONE PAGE",
                  2, GOLD)

    # ---- lead story: Kim's China visit
    lx, ly, lw, lh = 24, 138, 976, 216
    c.rect(lx, ly, lw, lh, (255, 255, 255))
    c.rect(lx, ly, lw, 4, RED)
    c.rect(lx, ly, 4, lh, RED)
    c.rect(lx + lw - 4, ly, 4, lh, RED)
    c.rect(lx, ly + lh - 4, lw, 4, RED)
    draw_globe(c, lx + 96, ly + 108, 72)
    star(c, lx + 96, ly + 108, 16, RED)
    c.text(lx + 200, ly + 16, "LEAD - ASIA", 2, RED)
    c.text(lx + 200, ly + 46, "KIM ENDS FIRST STATE", 4, INK)
    c.text(lx + 200, ly + 82, "VISIT TO CHINA IN 44 YEARS", 4, INK)
    c.para(lx + 200, ly + 128,
           "Kim Jong Un wraps up his Beijing trip after talks with "
           "President Xi Jinping, as the two leaders pledge closer ties.",
           2, BODY, lw - 224, leading=17)

    # ---- four story panels
    gy, ph = 372, 240
    panel(c, 24, gy, 484, ph, "TECH - WASHINGTON", TEAL,
          "NVIDIA CHIEF GRILLED IN SENATE",
          "Jensen Huang admits Nvidia's top AI chips were smuggled to "
          "China as senators press him on export controls - and on his "
          "affair with a chip-smuggling suspect.",
          lambda ax, ay: draw_chip(c, ax + 8, ay + 8, 76), art_w=110)
    panel(c, 516, gy, 484, ph, "WAR - UKRAINE", RED,
          "KYIV MALL HIT AS STRIKES GO ON",
          "Russian strikes hit a Kyiv shopping mall, killing four "
          "people on the third straight day of attacks.",
          lambda ax, ay: draw_mall(c, ax, ay + 6, 150, 150), art_w=170)
    panel(c, 24, gy + ph + 16, 484, ph, "POLITICS - INDIA", GOLD,
          "INDIA PASSES WOMEN'S QUOTA BILLS",
          "Parliament clears the women's reservation and delimitation "
          "bills, 177 votes to 65 in the upper house, after a stormy "
          "special session.",
          lambda ax, ay: draw_parliament(c, ax, ay + 6, 150, 150),
          art_w=170)
    panel(c, 516, gy + ph + 16, 484, ph, "POLITICS - ISRAEL", BLUE,
          "EISENKOT NEARS A NEW GOVERNMENT",
          "Eisenkot nears a new Israeli government as six MPs defect "
          "to talks with him and Bennett's veto backfires.",
          lambda ax, ay: draw_star_of_david(c, ax + 78, ay + 78, 58, BLUE),
          art_w=170)

    # ---- bottom strip: also today
    by = gy + 2 * ph + 32
    c.rect(24, by, 976, 108, NAVY)
    c.text(44, by + 12, "ALSO TODAY", 2, GOLD)
    items = [
        "OXFORD NAMES \"SLOPAGANDA\" ITS WORD OF THE YEAR 2026",
        "RESSA TESTIFIES AT DUTERTE TRIAL IN THE HAGUE",
        "HARRY LOSES FIGHT FOR STATE-FUNDED SECURITY",
    ]
    yy = by + 36
    for it in items:
        c.text(44, yy, "- " + it, 2, (255, 255, 255))
        yy += 21
    c.text(24, H - 18, "STORIES AS REPORTED UP TO ABOUT 04:00 UTC, 4 DEC 2026",
           1, GREY)
    c.text(W - 24 - text_width("MAKE.FUN NEWS-IMAGE-20261204", 1), H - 18,
           "MAKE.FUN NEWS-IMAGE-20261204", 1, GREY)
    return c


# ---------------------------------------------------------------- png
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(c):
    raw = bytearray()
    for y in range(c.h):
        raw.append(0)  # filter: none
        raw += c.px[y * c.w * 3:(y + 1) * c.w * 3]
    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    data = encode_png(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
