#!/usr/bin/env python3
"""Melody in Frame — SYMPHONY Prelude, Melody No. 517.

Renders ONE image to /output/entry.png: the "Your Melody" section —
a clean music staff with the entrant's eight deterministic Prelude notes,
each note name labelled, and the Melody No. large and legible.

Python 3 standard library only. No network, no secrets, no third-party
packages. The PNG is encoded by hand (zlib + struct) and all text is drawn
with an embedded 5x7 bitmap font, so the program runs anywhere Python 3
runs, including the make.fun sandbox.

Notes (deterministic, from the SYMPHONY Prelude recipe):
    A5 (1 beat), C4 (0.5), D4 (1), D4 (0.5), G4 (0.5), C4 (1), G5 (1), A5 (1)
Total: 6.5 beats. C-major pentatonic, tempo 1 beat = 0.45 s.
Melody No. = Prelude Pass tokenId 517 (juni50.ai).
"""

import os
import struct
import zlib

# ---------------------------------------------------------------- palette
CREAM = (253, 248, 238)   # page background
CARD = (255, 255, 255)    # staff card
NAVY = (27, 42, 77)       # primary ink
NAVY_SOFT = (58, 74, 110)
GOLD = (176, 132, 52)     # accent
GOLD_SOFT = (201, 162, 84)
GREY = (110, 116, 128)
LINE = (27, 42, 77)
FAINT = (226, 220, 205)   # hairlines on cream
STAFF_LINE = (70, 84, 118)

W, H = 1024, 1024

# ---------------------------------------------------------------- canvas
px = bytearray(CREAM[0] for _ in range(W * H * 3))
for i in range(W * H):
    px[i * 3:i * 3 + 3] = bytes(CREAM)


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        px[o:o + 3] = bytes(c)


def fill_rect(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        px[o:(o + (x1 - x0) * 3)] = bytes(c) * (x1 - x0)


def hline(x, y, w, c, t=1):
    fill_rect(x, y - t // 2, w, t, c)


def vline(x, y, h, c, t=1):
    fill_rect(x - t // 2, y, t, h, c)


def line(x0, y0, x1, y1, c, t=1):
    """Bresenham line with square-ish thickness."""
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        fill_rect(x - t // 2, y - t // 2, t, t, c)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy


def disc(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_px(xx, yy, c)


def ellipse(cx, cy, rx, ry, c):
    for yy in range(cy - ry, cy + ry + 1):
        for xx in range(cx - rx, cx + rx + 1):
            if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0:
                set_px(xx, yy, c)


def ring(cx, cy, r, t, c):
    for yy in range(cy - r - t, cy + r + t + 1):
        for xx in range(cx - r - t, cx + r + t + 1):
            d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
            if r - t / 2 <= d <= r + t / 2:
                set_px(xx, yy, c)


# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, written as strings.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    """Draw text at top-left (x, y); scale = pixel size of one font cell."""
    cx = x
    for ch in s.upper():
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == '1':
                    fill_rect(cx + col * scale, y + r * scale,
                              scale, scale, c)
        cx += 6 * scale
    return cx


def draw_text_center(cx, y, s, scale, c):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, c)


# ---------------------------------------------------------------- PNG writer
def write_png(path, w, h, buf):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    raw = b"".join(b"\x00" + bytes(buf[y * w * 3:(y + 1) * w * 3])
                   for y in range(h))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- melody data
# (name, beats) — deterministic Prelude melody for pass No. 517.
NOTES = [("A5", 1.0), ("C4", 0.5), ("D4", 1.0), ("D4", 0.5),
         ("G4", 0.5), ("C4", 1.0), ("G5", 1.0), ("A5", 1.0)]

# Treble staff: 5 lines, 24 px apart. Pitch -> y (one diatonic step = 12 px).
# F5 top line y=458; E4 bottom line y=554; C4 ledger below; A5 ledger above.
STAFF_TOP = 458
STEP = 12
PITCH_Y = {
    "C4": 578, "D4": 566, "E4": 554, "F4": 542, "G4": 530,
    "A4": 518, "B4": 506, "C5": 494, "D5": 482, "E5": 470,
    "F5": 458, "G5": 446, "A5": 434,
}
LEDGER = {"C4": [578], "A5": [434]}   # ledger lines to draw per pitch


def main():
    # ---- frame ------------------------------------------------------------
    fill_rect(0, 0, W, 28, NAVY)                       # top band
    fill_rect(0, H - 28, W, 28, NAVY)                  # bottom band
    # thin gold rules inside the bands
    hline(0, 34, W, GOLD, 3)
    hline(0, H - 37, W, GOLD, 3)
    # corner ornaments: small gold diamonds
    for (cx, cy) in [(52, 14), (W - 52, 14), (52, H - 14), (W - 52, H - 14)]:
        disc(cx, cy, 5, GOLD_SOFT)

    # ---- header -----------------------------------------------------------
    draw_text_center(W // 2, 62, "S Y M P H O N Y", 4, GOLD)
    draw_text_center(W // 2, 100, "PRELUDE", 9, NAVY)
    # divider with a note head in the middle
    hline(212, 178, 250, FAINT, 2)
    hline(562, 178, 250, FAINT, 2)
    ellipse(512, 178, 9, 7, GOLD)
    line(519, 178, 519, 138, GOLD, 3)
    line(519, 138, 536, 146, GOLD, 3)

    # ---- Melody No. -------------------------------------------------------
    # The Pass number is the single most important legible element after the
    # notes themselves, so it gets the largest type on the page (scale 16)
    # in gold, with its label directly above it — nothing else competes
    # with it in that band.
    draw_text_center(W // 2, 200, "MELODY NO.", 5, NAVY_SOFT)
    draw_text_center(W // 2, 238, "517", 16, GOLD)
    # Card caption sits in the gap between the Pass number and the card,
    # so the card's top band stays clear for the note sequence numbers.
    draw_text_center(W // 2, 362, "YOUR MELODY  -  8 NOTES, 6.5 BEATS", 3, GOLD)

    # ---- staff card -------------------------------------------------------
    card_x, card_y, card_w, card_h = 56, 392, W - 112, 400
    fill_rect(card_x, card_y, card_w, card_h, CARD)
    # card border: navy outer, gold inner hairline (framed, finished look)
    for (x, y, w, h, c, t) in [
            (card_x, card_y, card_w, 3, NAVY, 3),
            (card_x, card_y + card_h - 3, card_w, 3, NAVY, 3),
            (card_x, card_y, 3, card_h, NAVY, 3),
            (card_x + card_w - 3, card_y, 3, card_h, NAVY, 3)]:
        fill_rect(x, y, w, h, c)
    # thin gold inner frame, inset 10 px
    hline(card_x + 10, card_y + 10, card_w - 20, GOLD_SOFT, 1)
    hline(card_x + 10, card_y + card_h - 11, card_w - 20, GOLD_SOFT, 1)
    vline(card_x + 10, card_y + 10, card_h - 20, GOLD_SOFT, 1)
    vline(card_x + card_w - 11, card_y + 10, card_h - 20, GOLD_SOFT, 1)

    # staff lines
    staff_x0, staff_x1 = card_x + 96, card_x + card_w - 28
    for i in range(5):
        y = STAFF_TOP + i * 24
        hline(staff_x0, y, staff_x1 - staff_x0, STAFF_LINE, 2)

    # ---- treble clef (stylised) ------------------------------------------
    cx = card_x + 58
    # vertical spine
    line(cx, 420, cx, 600, NAVY, 5)
    # top curl
    ring(cx + 2, 448, 13, 5, NAVY)
    # lower bowl
    ring(cx + 2, 566, 24, 6, NAVY)
    disc(cx + 2, 566, 12, CARD)          # hollow the bowl
    ring(cx + 2, 566, 11, 5, NAVY)
    # tail sweep
    line(cx, 588, cx - 16, 612, NAVY, 4)
    disc(cx - 17, 613, 4, NAVY)

    # ---- notes ------------------------------------------------------------
    n = len(NOTES)
    xs = [staff_x0 + 78 + i * (staff_x1 - staff_x0 - 150) // (n - 1)
          for i in range(n)]
    for i, ((name, beats), x) in enumerate(zip(NOTES, xs)):
        y = PITCH_Y[name]
        # ledger line(s) — wider and thicker so they read at a glance
        for ly in LEDGER.get(name, []):
            hline(x - 22, ly, 44, STAFF_LINE, 3)
        # note head (filled ellipse, slightly larger so it reads at a glance)
        ellipse(x, y, 15, 11, NAVY)
        # stem: down for high notes (above middle line B4=506), else up
        if y <= 506:
            vline(x + 13, y - 4, 74, NAVY, 4)          # stem down
            sx = x + 13
            if beats == 0.5:                            # flag at stem foot
                line(sx, y + 70, sx + 22, y + 52, NAVY, 4)
                line(sx + 22, y + 52, sx + 8, y + 66, NAVY, 4)
        else:
            vline(x + 13, y - 70, 74, NAVY, 4)         # stem up
            sx = x + 13
            if beats == 0.5:                            # flag at stem top
                line(sx, y - 70, sx + 22, y - 52, NAVY, 4)
                line(sx + 22, y - 52, sx + 8, y - 66, NAVY, 4)
        # (No sequence numbers: at this staff height the numbers for the
        # high notes sat on top of their noteheads. The eight note names
        # below, in left-to-right order, already show the sequence.)
        # note name below the staff, then its length in beats.
        # The beat is a short number ("1" / "0.5") — the v1 words
        # ("1 BEAT" / "1/2 BEAT") were wider than the note spacing
        # and collided with each other. The legend below explains it.
        draw_text_center(x, 622, name, 5, NAVY)
        beat = "1" if beats == 1.0 else "0.5"
        draw_text_center(x, 668, beat, 4, GOLD)
        # beat dots under the number: one filled dot per half-beat
        dots = 2 if beats == 1.0 else 1
        for d in range(dots):
            disc(x - 7 * (dots - 1) + 14 * d, 716, 5,
                 GOLD if beats == 1.0 else GOLD_SOFT)

    # ---- rhythm summary ---------------------------------------------------
    draw_text_center(W // 2, 748, "GOLD NUMBER = LENGTH IN BEATS", 2, GREY)
    draw_text_center(W // 2, 822,
                     "C-MAJOR PENTATONIC  -  TEMPO 1 BEAT = 0.45 S", 3, GREY)
    # legend: quarter note = 1 beat, eighth note = 1/2 beat
    lx = 292
    ellipse(lx, 868, 9, 7, NAVY)
    line(lx + 8, 868, lx + 8, 828, NAVY, 3)
    draw_text(lx + 20, 856, "= 1 BEAT", 3, NAVY_SOFT)
    lx2 = 560
    ellipse(lx2, 868, 9, 7, NAVY)
    line(lx2 + 8, 868, lx2 + 8, 828, NAVY, 3)
    line(lx2 + 8, 828, lx2 + 22, 840, NAVY, 3)
    draw_text(lx2 + 30, 856, "= 1/2 BEAT", 3, NAVY_SOFT)

    # ---- footer -----------------------------------------------------------
    draw_text_center(W // 2, 920, "JUNI50.AI  -  PRELUDE PASS NO. 517  -  BNB CHAIN",
                     3, NAVY_SOFT)

    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    size = write_png(out, W, H, px)
    print(f"wrote {out}: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
