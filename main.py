#!/usr/bin/env python3
"""news-image-20261205 — sum up Saturday 5 December 2026's world news in one image.

Pure Python 3.13 standard library. Draws a 1024x1024 newspaper front page
with a hand-built 5x7 bitmap font and a hand-written PNG encoder (zlib +
struct). No network, no clock, no randomness: the output is a pure function
of the constants in this file, so two runs write byte-identical files.

Layout (1024x1024, newspaper front page):
  masthead  -> THE WORLD IN ONE PICTURE / SATURDAY, 5 DECEMBER 2026
  lead      -> Fort Hood firing-squad execution (first U.S. military
               execution since 1961), with a drawn scales-of-justice panel
  6 cards   -> Reko Diq hostages / Bitcoin under $50,000 / Papua toll 62 /
               King Charles AI charter / U.S. troops Japan curfew /
               World Chess Championship Game 9 draw
  in brief  -> Bolton, Madagascar warrant, Tunisia boat, Vance/Iran, RBI rate
  footer    -> wire sources

Writes /output/entry.png when /output exists, else output/entry.png.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)   # newsprint off-white
CARD_BG = (255, 253, 248)
INK = (28, 26, 23)
RED = (166, 30, 30)
NAVY = (31, 58, 95)
NAVY_DK = (22, 42, 70)
GOLD = (201, 162, 39)
GOLD_LT = (226, 190, 92)
WHITE = (255, 255, 255)
GREY = (90, 86, 78)
RULE = (207, 200, 184)
# card icon backgrounds
C_TEAL = (47, 107, 94)
C_GOLD = (176, 124, 22)
C_RUST = (178, 74, 43)
C_PLUM = (96, 74, 128)
C_STEEL = (58, 92, 128)
C_OLIVE = (104, 116, 52)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 columns, '#' = ink, '.' = empty.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".####", "....#", ".####", "#...#", ".####"),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": (".....", "..#..", ".....", ".##..", "..#..", "..#..", ".###."),
    "j": (".....", "...#.", ".....", "..##.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".####"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", "#...#", "#...#", "#...#", ".####", "....#", "..##."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ";": (".....", ".....", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "..##.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#.##", "#..##"),
    "&": (".###.", "#...#", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "•": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
}

BLANK = (".....", ".....", ".....", ".....", ".....", ".....", ".....")


def text_w(s, scale):
    """Pixel width of s at the given scale (no trailing advance)."""
    if not s:
        return 0
    return len(s) * 6 * scale - scale


def wrap(s, max_w, scale):
    """Greedy word wrap; returns a list of lines, each <= max_w pixels."""
    lines = []
    for para in s.split("\n"):
        words = para.split(" ")
        cur = ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur or not lines:
            lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        r, g, b = bg
        for i in range(0, len(self.buf), 3):
            self.buf[i] = r
            self.buf[i + 1] = g
            self.buf[i + 2] = b
        self.rects = []  # (x, y, w, h, text) for every text draw

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                self.buf[base] = c[0]
                self.buf[base + 1] = c[1]
                self.buf[base + 2] = c[2]
                base += 3

    def border(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x0, x1, y, c, t=1):
        self.rect(x0, y, x1 - x0, t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.rect(x, y0, t, y1 - y0, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c, t=2):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            for xx in (cx - dx, cx + dx):
                self.rect(xx - t // 2, cy + dy, t, 1, c)
        for dx in range(-r, r + 1):
            dy = int((r * r - dx * dx) ** 0.5)
            for yy in (cy - dy, cy + dy):
                self.rect(cx + dx, yy - t // 2, 1, t, c)

    def poly(self, pts, c):
        """Scanline fill of a (possibly concave) polygon."""
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), y, max(1, int(xs[k + 1]) - int(xs[k])), 1, c)

    def diamond(self, cx, cy, r, c):
        self.poly([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch, BLANK)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        self.rects.append((x, y, text_w(s, scale), 7 * scale, s))

    def text_c(self, cx, y, s, scale, c):
        self.text(cx - text_w(s, scale) // 2, y, s, scale, c)

    def para(self, x, y, s, scale, c, max_w, lh=None):
        """Wrapped paragraph; returns y just past the last line."""
        if lh is None:
            lh = 7 * scale + 3
        yy = y
        for ln in wrap(s, max_w, scale):
            self.text(x, yy, ln, scale, c)
            yy += lh
        return yy

# ---------------------------------------------------------------- icons
# Each icon is drawn inside a square (x, y, s) on a coloured tile.

def icon_scales(cv, x, y, s):
    """Scales of justice, gold on navy."""
    cx, cy = x + s // 2, y + s // 2
    cv.disc(cx, cy - s // 4, 4, GOLD)
    cv.vline(cx, cy - s // 4, cy + s // 4, GOLD, 3)
    cv.hline(cx - s // 4, cx + s // 4, cy - s // 6, GOLD, 3)
    cv.rect(cx - s // 5, cy + s // 4, 2 * s // 5, 4, GOLD)
    for sgn in (-1, 1):
        px = cx + sgn * s // 4
        cv.line(px, cy - s // 6, px - s // 8, cy + s // 12, GOLD, 2)
        cv.line(px, cy - s // 6, px + s // 8, cy + s // 12, GOLD, 2)
        cv.poly([(px - s // 8, cy + s // 12), (px + s // 8, cy + s // 12),
                 (px, cy + s // 5)], GOLD)


def icon_mine(cv, x, y, s):
    """Mountain + crossed pickaxes."""
    cv.poly([(x + s // 8, y + 7 * s // 8), (x + s // 2, y + s // 6),
             (x + 5 * s // 8, y + s // 2), (x + 7 * s // 8, y + 7 * s // 8)],
            (226, 220, 205))
    cv.poly([(x + s // 2, y + s // 6), (x + 5 * s // 8, y + s // 2),
             (x + 7 * s // 12, y + s // 2)], WHITE)
    cv.line(x + s // 4, y + 3 * s // 4, x + 3 * s // 4, y + s // 4, GOLD_LT, 4)
    cv.line(x + 3 * s // 4, y + 3 * s // 4, x + s // 4, y + s // 4, GOLD_LT, 4)


def icon_bitcoin(cv, x, y, s):
    """Gold coin with a B."""
    cx, cy = x + s // 2, y + s // 2
    cv.disc(cx, cy, s // 3, GOLD)
    cv.ring(cx, cy, s // 3, GOLD_LT, 3)
    cv.text_c(cx, cy - 7 * 3 // 2, "B", 3, WHITE)
    cv.vline(cx - 7, cy - 14, cy + 14, WHITE, 2)
    cv.vline(cx + 7, cy - 14, cy + 14, WHITE, 2)


def icon_warning(cv, x, y, s):
    """Yellow warning triangle with !"""
    cx, cy = x + s // 2, y + s // 2
    cv.poly([(cx, y + s // 6), (x + 5 * s // 6, y + 5 * s // 6),
             (x + s // 6, y + 5 * s // 6)], GOLD)
    cv.text_c(cx, cy - 2, "!", 3, INK)


def icon_crown(cv, x, y, s):
    """Crown."""
    cx = x + s // 2
    cv.poly([(x + s // 5, y + 3 * s // 5), (x + s // 5, y + s // 4),
             (x + 2 * s // 5, y + 2 * s // 5), (cx, y + s // 6),
             (x + 3 * s // 5, y + 2 * s // 5), (x + 4 * s // 5, y + s // 4),
             (x + 4 * s // 5, y + 3 * s // 5)], GOLD)
    cv.rect(x + s // 5, y + 3 * s // 5, 3 * s // 5, s // 8, GOLD)
    for dx in (-1, 0, 1):
        cv.disc(cx + dx * s // 5, y + s // 4 - (s // 10 if dx else s // 6), 3, GOLD_LT)


def icon_torii(cv, x, y, s):
    """Red torii gate."""
    cx = x + s // 2
    cv.rect(cx - s // 3, y + s // 4, s // 12, 3 * s // 5, RED)
    cv.rect(cx + s // 4, y + s // 4, s // 12, 3 * s // 5, RED)
    cv.rect(x + s // 8, y + s // 5, 3 * s // 4, s // 10, RED)
    cv.rect(x + s // 6, y + 2 * s // 5, 2 * s // 3, s // 12, RED)
    cv.rect(x + s // 8, y + 4 * s // 5, 3 * s // 4, s // 14, (120, 120, 115))


def icon_chess(cv, x, y, s):
    """Mini chessboard with two pieces."""
    n = 4
    cell = s // (n + 1)
    ox, oy = x + cell // 2, y + cell // 2
    for r in range(n):
        for c in range(n):
            col = WHITE if (r + c) % 2 == 0 else INK
            cv.rect(ox + c * cell, oy + r * cell, cell, cell, col)
    cv.border(ox, oy, n * cell, n * cell, INK, 2)
    cv.disc(ox + cell, oy + cell, cell // 2 - 1, INK)
    cv.ring(ox + cell, oy + cell, cell // 2 - 1, WHITE, 1)
    cv.disc(ox + 3 * cell, oy + 3 * cell, cell // 2 - 1, WHITE)
    cv.ring(ox + 3 * cell, oy + 3 * cell, cell // 2 - 1, INK, 1)


ICONS = {
    "mine": (icon_mine, C_TEAL),
    "bitcoin": (icon_bitcoin, C_GOLD),
    "warning": (icon_warning, C_RUST),
    "crown": (icon_crown, C_PLUM),
    "torii": (icon_torii, C_STEEL),
    "chess": (icon_chess, C_OLIVE),
}

CARDS = [
    ("PAKISTAN", "HOSTAGES SEIZED", "AT BARRICK MINE",
     "Militants storm the Reko Diq camp. Foreigners are among the hostages.",
     "mine"),
    ("MARKETS", "BITCOIN SINKS", "BELOW $50,000",
     "Lowest since 2024 as AI fears rout crypto; the fear index hits a record.",
     "bitcoin"),
    ("INDONESIA", "PAPUA UNREST", "TOLL REACHES 62",
     "Police count 62 dead and 69 hurt, with 11,000 displaced, after anniversary unrest.",
     "warning"),
    ("BRITAIN", "KING CHARLES SETS", "OUT AI CHARTER",
     "The Dumfries House principles: AI must stay safe, honest and human-controlled.",
     "crown"),
    ("JAPAN", "U.S. TROOPS FACE", "BAR CURFEW",
     "New rules after the Okinawa murder case: no bars from midnight to 5 a.m.",
     "torii"),
    ("SPORT", "SINDAROV STILL", "LEADS GUKESH",
     "Game 9 in Geneva ends in a 41-move draw. Sindarov leads the match 5.5-3.5.",
     "chess"),
]

BRIEF = [
    "Bolton sentenced to six months for mishandling classified information.",
    "Madagascar court issues an arrest warrant for ex-president Rajoelina.",
    "At least 23 migrants die as a boat sinks off the coast of Tunisia.",
    "Vance coordinates Iran outreach with Qatar and the UAE, Axios reports.",
    "India's central bank lifts its repo rate to 6% to tame inflation.",
]

LEAD_DEK = (
    "Nidal Hasan, who killed 13 people at the Texas base in 2009, is to die "
    "by firing squad at 1 p.m. today after the Supreme Court refused to halt "
    "it. First U.S. military execution since 1961."
)


# ---------------------------------------------------------------- layout
def render():
    cv = Canvas(W, H, PAPER)
    cv.border(8, 8, W - 16, H - 16, INK, 2)

    # --- masthead
    cv.text_c(W // 2, 30, "THE WORLD IN ONE PICTURE", 4, INK)
    cv.text_c(W // 2, 68, "SATURDAY, 5 DECEMBER 2026", 3, RED)
    cv.hline(28, 996, 100, INK, 2)
    cv.hline(28, 996, 104, INK, 1)

    # --- lead story
    lx, lw = 28, 632
    cv.text(lx, 124, "LEAD  |  UNITED STATES", 2, RED)
    ly = 152
    for ln in ("FIRING SQUAD AT", "FORT HOOD: FIRST",
               "U.S. MILITARY", "EXECUTION SINCE 1961"):
        cv.text(lx, ly, ln, 5, INK)
        ly += 40
    cv.para(lx, ly + 4, LEAD_DEK, 2, INK, lw, lh=16)

    # lead visual panel: scales of justice, 1 P.M., stripes
    px, py, pw, ph = 688, 118, 308, 278
    cv.rect(px, py, pw, ph, NAVY)
    cv.border(px, py, pw, ph, GOLD, 2)
    icon_scales(cv, px + pw // 2 - 52, py + 18, 104)
    cv.text_c(px + pw // 2, py + 132, "1 P.M.", 5, GOLD)
    cv.text_c(px + pw // 2, py + 182, "FORT HOOD, TEXAS", 2, WHITE)
    for i, col in enumerate((RED, WHITE, RED)):
        cv.rect(px + 14, py + 216 + i * 12, pw - 28, 10, col)
    cv.text_c(px + pw // 2, py + 254, "13 KILLED IN 2009", 1, GOLD_LT)

    cv.hline(28, 996, 410, INK, 2)

    # --- six cards: 3 rows x 2 cols
    cw, ch, gap = 476, 134, 16
    for i, (kick, h1, h2, dek, icon) in enumerate(CARDS):
        cx = 28 + (i % 2) * (cw + gap)
        cy = 422 + (i // 2) * (ch + 8)
        cv.rect(cx, cy, cw, ch, CARD_BG)
        cv.border(cx, cy, cw, ch, RULE, 1)
        fn, bg = ICONS[icon]
        cv.rect(cx + 12, cy + 12, 110, 110, bg)
        fn(cv, cx + 12, cy + 12, 110)
        tx = cx + 134
        cv.text(tx, cy + 12, kick, 1, RED)
        cv.text(tx, cy + 28, h1, 2, INK)
        cv.text(tx, cy + 46, h2, 2, INK)
        cv.para(tx, cy + 68, dek, 2, GREY, cw - 146, lh=16)

    # --- in brief
    by = 854
    cv.text(28, by, "IN BRIEF", 2, RED)
    cv.hline(28, 996, by + 20, INK, 1)
    yy = by + 28
    for item in BRIEF:
        cv.rect(28, yy + 3, 8, 8, RED)
        cv.text(44, yy, item, 2, INK)
        yy += 16

    # --- footer
    cv.hline(28, 996, 962, INK, 1)
    cv.text(28, 972, "Sources: Reuters | AP | The Wall Street Journal | AFP | FIDE | Chess.com", 1, GREY)
    cv.text(28, 986, "All facts checked against wire reports on 5 December 2026.", 1, GREY)
    return cv


# ---------------------------------------------------------------- PNG out
def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    cv = render()
    data = png_bytes(cv)
    if os.path.isdir("/output"):
        path = "/output/entry.png"
    else:
        os.makedirs("output", exist_ok=True)
        path = "output/entry.png"
    with open(path, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
