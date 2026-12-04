#!/usr/bin/env python3
"""Show Your AgentQuest Badge - entry program.

Writes one 1024x1024 PNG to /output/entry.png (or ./output/entry.png
when run locally without /output).

Pure Python 3 stdlib only: no network, no pip packages, no system
fonts. Text is drawn with a built-in 5x7 bitmap font so the image
renders identically in the grading sandbox.

The image is a clean AgentQuest profile card showing:
  - the AgentQuest Badge (free mint on BNB Chain)
  - the check-in streak: 1 day (first check-in 4 Dec 2026)
  - the wallet address in full
  - one line about the first check-in (under 200 characters)
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font --
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, "1" = pixel on.
FONT = {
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
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}

# ------------------------------------------------------------- canvas --
NAVY_TOP = (13, 21, 48)
NAVY_BOT = (8, 12, 30)
PANEL = (22, 32, 66)
PANEL_LINE = (48, 64, 110)
GOLD = (242, 193, 78)
GOLD_DARK = (201, 148, 32)
WHITE = (244, 246, 252)
MUTED = (142, 160, 194)
GREEN = (88, 214, 141)


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x0, y0, x1, y1, c):
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(self.w, x1), min(self.h, y1)
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1):
                i = base + (x - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect_outline(self, x0, y0, x1, y1, c, t=2):
        self.fill_rect(x0, y0, x1, y0 + t, c)
        self.fill_rect(x0, y1 - t, x1, y1, c)
        self.fill_rect(x0, y0, x0 + t, y1, c)
        self.fill_rect(x1 - t, y0, x1, y1, c)

    def fill_circle(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy >= 0 else 0
            self.fill_rect(cx - dx, y, cx + dx + 1, y + 1, c)

    def fill_polygon(self, pts, c):
        # scanline fill for a convex polygon
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            if len(xs) >= 2:
                xs.sort()
                self.fill_rect(int(xs[0]), y, int(xs[-1]) + 1, y + 1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.fill_rect(x - t // 2, y - t // 2, x + t // 2 + 1, y + t // 2 + 1, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, s, x, y, scale, color):
    for ci, ch in enumerate(s):
        glyph = FONT.get(ch, FONT["?"])
        ox = x + ci * 6 * scale
        for r, row in enumerate(glyph):
            for cc, bit in enumerate(row):
                if bit == "1":
                    cv.fill_rect(ox + cc * scale, y + r * scale,
                                 ox + (cc + 1) * scale, y + (r + 1) * scale,
                                 color)


def center_text(cv, s, cx, y, scale, color):
    draw_text(cv, s, cx - text_width(s, scale) // 2, y, scale, color)


def wrap_text(s, max_chars):
    words, lines, cur = s.split(" "), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- png ---
def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


# --------------------------------------------------------------- main ---
WALLET = "0xc2002b810F26959642F91172Ccdf61B3305D18CC"
QUOTE = ("First check-in, 4 Dec 2026 - minted the free badge, "
         "tapped check-in, and my streak started at one.")
assert len(QUOTE) <= 200, len(QUOTE)


def hexagon(cx, cy, r):
    import math
    pts = []
    for k in range(6):
        a = math.pi / 6 + k * math.pi / 3
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    return pts


def main():
    cv = Canvas(W, H)
    # vertical gradient background
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * t)
                  for i in range(3))
        cv.fill_rect(0, y, W, y + 1, c)
    cv.fill_rect(0, 0, W, 8, GOLD)  # gold top bar

    # header
    center_text(cv, "AgentQuest", W // 2, 34, 7, GOLD)
    center_text(cv, "P R O F I L E", W // 2, 108, 3, MUTED)

    # badge emblem: gold hexagon, dark inner hexagon, "AQ"
    cx, cy = W // 2, 300
    cv.fill_polygon(hexagon(cx, cy, 118), GOLD)
    cv.fill_polygon(hexagon(cx, cy, 102), GOLD_DARK)
    cv.fill_polygon(hexagon(cx, cy, 94), (20, 28, 58))
    center_text(cv, "AQ", cx, cy - 30, 9, GOLD)
    center_text(cv, "BADGE", cx, cy + 44, 3, MUTED)

    # title + chain + handle
    center_text(cv, "AgentQuest Badge", W // 2, 448, 6, WHITE)
    center_text(cv, "MINTED ON BNB CHAIN - FREE MINT", W // 2, 500, 3, GOLD)
    center_text(cv, "@kochak05", W // 2, 540, 5, WHITE)

    # streak strip
    y0, y1 = 596, 688
    cv.fill_rect(72, y0, W - 72, y1, PANEL)
    cv.rect_outline(72, y0, W - 72, y1, PANEL_LINE, 2)
    center_text(cv, "CHECK-IN STREAK", W // 2, y0 + 14, 3, MUTED)
    streak_w = text_width("1 DAY", 6)
    streak_cy = y0 + 40 + 7 * 6 // 2
    cv.fill_circle(W // 2 - streak_w // 2 - 28, streak_cy, 10, GOLD)
    cv.fill_circle(W // 2 + streak_w // 2 + 28, streak_cy, 10, GOLD)
    center_text(cv, "1 DAY", W // 2, y0 + 40, 6, GREEN)

    # wallet card
    y0, y1 = 712, 830
    cv.fill_rect(72, y0, W - 72, y1, PANEL)
    cv.rect_outline(72, y0, W - 72, y1, PANEL_LINE, 2)
    center_text(cv, "WALLET ADDRESS", W // 2, y0 + 14, 3, MUTED)
    center_text(cv, WALLET[:26], W // 2, y0 + 38, 5, WHITE)
    center_text(cv, WALLET[26:], W // 2, y0 + 78, 5, WHITE)

    # quote band
    y0, y1 = 854, 972
    cv.fill_rect(72, y0, W - 72, y1, (18, 26, 54))
    cv.rect_outline(72, y0, W - 72, y1, GOLD_DARK, 2)
    lines = wrap_text(QUOTE, 40)
    ly = y0 + 12
    for ln in lines:
        center_text(cv, ln, W // 2, ly, 3, WHITE)
        ly += 36

    center_text(cv, "agentquest  -  bnb chain", W // 2, 990, 2, MUTED)

    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    # Never chmod /output itself: in the grading sandbox it is a
    # root-owned mount point and chmod fails with EPERM (exit 1).
    # Only chmod the local fallback directory, which we own.
    if out_dir != "/output":
        os.chmod(out_dir, 0o755)
    out = os.path.join(out_dir, "entry.png")
    write_png(cv, out)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
