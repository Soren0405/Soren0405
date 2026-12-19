"""Original pixel-art assets for Soren's GitHub profile."""

from __future__ import annotations

import argparse
import html
import json
import os
import random
import re
import urllib.request
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SCALE = 7
INK = "#10182c"
PANEL = "#17243b"
EDGE = "#455b7a"
FAINT = "#28405a"
TEAL = "#74d7b5"
GOLD = "#f7d38a"
LILAC = "#b9a0ef"
PAPER = "#e5e9ee"
MUTED = "#a2b4ca"

# A small, original 5×7 bitmap alphabet. All labels are drawn with rectangles,
# so their appearance is independent of installed fonts or GitHub's image proxy.
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01111 10000 10000 10000 10000 10000 01111",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01111 10000 10000 10111 10001 10001 01110",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "J": "00111 00010 00010 00010 10010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001",
    "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111",
    "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 10000 11110 00001 00001 11110",
    "6": "01110 10000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00001 01110",
    "|": "00100 00100 00100 00100 00100 00100 00100",
    "-": "00000 00000 00000 11111 00000 00000 00000",
    ".": "00000 00000 00000 00000 00000 00000 00100",
    "/": "00001 00010 00010 00100 01000 01000 10000",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


class Canvas:
    def __init__(self, width, height, title, preview=False):
        self.width = width
        self.height = height
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width * SCALE}" '
            f'height="{height * SCALE}" viewBox="0 0 {width} {height}" '
            'shape-rendering="crispEdges" role="img">',
            f"<title>{html.escape(title)}</title>",
        ]
        self.image = None
        if preview:
            from PIL import Image, ImageDraw

            self.image = Image.new("RGB", (width * SCALE, height * SCALE), INK)
            self.draw = ImageDraw.Draw(self.image)

    def rect(self, x, y, width, height, color):
        self.parts.append(
            f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" fill="{color}"/>'
        )
        if self.image is not None:
            left, top = round(x * SCALE), round(y * SCALE)
            right, bottom = round((x + width) * SCALE) - 1, round((y + height) * SCALE) - 1
            self.draw.rectangle((left, top, right, bottom), fill=color)

    def text(self, x, y, value, color=PAPER, size=1, align="left"):
        value = value.upper()
        width = (len(value) * 6 - 1) * size
        if align == "center":
            x -= width / 2
        elif align == "right":
            x -= width
        for character in value:
            for row, pattern in enumerate(FONT[character].split()):
                for column, pixel in enumerate(pattern):
                    if pixel == "1":
                        self.rect(x + column * size, y + row * size, size, size, color)
            x += 6 * size

    def sprite(self, x, y, rows, palette, size=1):
        for row, pattern in enumerate(rows):
            for column, pixel in enumerate(pattern):
                if pixel in palette:
                    self.rect(x + column * size, y + row * size, size, size, palette[pixel])

    def pulse_start(self, duration, begin="0s", values="1;.42;1"):
        self.parts.append(
            f'<g><animate attributeName="opacity" values="{values}" dur="{duration}s" '
            f'begin="{begin}" repeatCount="indefinite"/>'
        )

    def end_group(self):
        self.parts.append("</g>")

    def border(self):
        self.rect(0, 0, self.width, 1, EDGE)
        self.rect(0, self.height - 1, self.width, 1, EDGE)
        self.rect(0, 0, 1, self.height, EDGE)
        self.rect(self.width - 1, 0, 1, self.height, EDGE)
        for x in (2, self.width - 4):
            for y in (2, self.height - 3):
                self.rect(x, y, 2, 1, GOLD)

    def save(self, name):
        (ASSETS / f"{name}.svg").write_text("\n".join(self.parts + ["</svg>"]) + "\n", encoding="utf-8")
        if self.image is not None:
            preview_dir = ROOT.parent / "pixel-preview"
            preview_dir.mkdir(exist_ok=True)
            self.image.save(preview_dir / f"{name}.png")


def diamond(canvas, x, y, color=GOLD):
    canvas.rect(x, y - 1, 1, 3, color)
    canvas.rect(x - 1, y, 3, 1, color)


def detailed_tree(canvas, x, y, size=1, dark="#245c60", light="#347a72"):
    canvas.rect(x - .4 * size, y + 9 * size, .8 * size, 3 * size, "#594e5b")
    for row, spread in enumerate((.5, 1, 1.5, 2, 1.5, 2.5, 3, 2.5, 3.5, 4, 3.5, 4.5)):
        canvas.rect(x - spread * size, y + row * .75 * size, (2 * spread + .5) * size, .8 * size, dark)
        if row % 3 == 1:
            canvas.rect(x - spread * size, y + row * .75 * size, spread * .9 * size, .5 * size, light)
    for dx, dy in ((-1.5, 3.2), (-2.8, 6.3), (1.5, 4.5), (2.9, 7.8)):
        canvas.rect(x + dx * size, y + dy * size, .55 * size, .55 * size, light)


def adventurer(canvas, x, y):
    unit = .64
    # A two-frame breeze moves the cape behind the stationary armour.
    canvas.parts.append('<g><animateTransform attributeName="transform" type="translate" values="0 0;-.45 .2;0 0" dur="1.8s" repeatCount="indefinite"/>')
    canvas.sprite(x - 1.5, y + 7, [
        ".......oo....", "......ottto..", ".....ottTTto.", "....otTTTtto.",
        "...otTTttto..", "..otTTttto...", ".otTTttto....", "otTTttto.....",
        "otTttto......", ".ottoo.......", "..oo.........",
    ], {"o": "#142a3b", "t": "#2e7775", "T": "#56b39d"}, unit)
    canvas.end_group()
    rows = [
        ".......ooooooo.......", ".....ooHHHHHHHoo.....", "....oHHhhhhhhhHHo....",
        "...oHHhhhLLLhhhHHo...", "...oHhhLLhhhLhhHHo...", "..oHHhHHHHHHHhhHHo..",
        "..oHhHFFFFFFFHhHHo..", "..oHhHFfFFFfFHhHHo..", "..oHhHFaFFFaFHhHHo..",
        "..oHhHFFfFfFFHhHHo..", "..oHhhHFFmFFHhhHHo..", "...oHHHfffffHHHHo...",
        "....ooottTTttoo.....", ".....otTTTTTto......", "....ottTTTTTtto.....",
        "...ottTtgggTtTtto...", "..ottTtggGggTtTtto..", "..ottTttgggtTtctto..",
        "..occtTTTtTTTtccco..", "..ofcoTTttTTTocfco..", "...ooTttTTttTToo...",
        "....ottttTTtttto...", "....obbbbgGbbbbo...", "....obbbbgGbbbbo...",
        "....otTTtttTTtto...", "....otTtttttTtto...", ".....opppopppo.....",
        ".....opppoPppo.....", ".....obbbobBbo.....", "....obbBooobbBo....",
        "....ooooo.ooooo....",
    ]
    palette = {
        "o": "#121c30", "H": "#594d82", "h": "#8974b7", "L": "#b5a0e9",
        "F": "#f3c99c", "f": "#c28e76", "a": "#20223c", "m": "#aa766f",
        "t": "#2d7675", "T": "#78c9a8", "g": "#c4a36e", "G": GOLD,
        "c": "#50718a", "b": "#4d475f", "B": "#9b7d72", "p": "#2f465d", "P": "#60768c",
    }
    canvas.sprite(x, y, rows, palette, unit)
    # Close and reopen the eyes during the idle loop, without changing the pose.
    canvas.parts.append('<g opacity="0"><animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;.84;.88;.92;1" dur="4.6s" repeatCount="indefinite"/>')
    for index, pixel in enumerate(rows[8]):
        if pixel == "a":
            canvas.parts.append(f'<rect x="{x + index * unit:g}" y="{y + 8 * unit:g}" width="{unit:g}" height="{unit:g}" fill="{palette["F"]}"/>')
    canvas.end_group()
    # Small, independently illuminated shield.
    shield_x, shield_y = x + 10.5, y + 10.1
    canvas.sprite(shield_x, shield_y, [
        ".ooooooo.", "ogggggggo", "ogTTTTTgo", "ogTTtTTgo", "ogTtGtTgo",
        "ogTTtTTgo", "ogTTTTTgo", ".ogTTTgo.", "..ogTgo..", "...ogo...", "....o....",
    ], {"o": "#27334a", "g": "#d3b47e", "G": GOLD, "t": "#b7ebe0", "T": "#3d9b96"}, unit)
    canvas.pulse_start(2.1, values=".25;1;.25")
    canvas.rect(shield_x + 3.35 * unit, shield_y + 3.55 * unit, 1.3 * unit, .8 * unit, PAPER)
    canvas.rect(shield_x + 3.6 * unit, shield_y + 3.1 * unit, .65 * unit, 1.75 * unit, PAPER)
    canvas.end_group()


def hero(preview=False):
    c = Canvas(140, 44, "Soren | AI Security — a pixel adventurer in a digital frontier", preview)
    c.rect(0, 0, 140, 44, INK)
    for y, color in ((1, "#141b32"), (5, "#18223a"), (10, "#202c45"), (15, "#26334c"), (21, "#2d4055"), (28, "#375162")):
        c.rect(74, y, 65, 8, color)
    # Soft rows of clouds behind the ridge. The short stepped ends keep the
    # artwork entirely in the pixel vocabulary, including its fine details.
    for x, y, width in ((78, 9, 17), (99, 8, 14), (121, 13, 16)):
        c.rect(x + 2, y - .5, width - 5, .5, "#3a4663")
        c.rect(x, y, width, .5, "#34415c")
        c.rect(x + 3, y + .5, width - 7, 1, "#303b55")
    # distant mountains under a pixel moon
    for center, peak, foot, color in [(90, 18, 32, "#304058"), (112, 12, 33, "#34455e"), (132, 17, 34, "#394b65")]:
        for y in range(peak, foot):
            spread = (y - peak) * 2 + 1
            left, right = max(74, center - spread // 2), min(139, center + spread // 2 + 1)
            c.rect(left, y, right - left, 1, color)
            if y < peak + 5:
                ridge = min(right - left, max(1, spread // 2))
                c.rect(left, y, ridge, .5, "#56617c")
    c.sprite(117, 3, [
        "....mmmm....", "..mmMMMMmm..", ".mMMMMMMMMm.", "mMMMMMmmMMMm",
        "mMMMMmmMMMMm", "mMMMMMMMMMMm", "mMMmmMMMMMMm", "mMMmmMMMMmmm",
        ".mMMMMMMmmm.", "..mmMmmmm...", "....mmmm....",
    ], {"m": "#c4a778", "M": "#efd499"}, .75)
    c.rect(119.25, 4.5, .75, .75, "#ffe8b2")
    rng = random.Random(17)
    for x, y in [(79, 5), (92, 7), (104, 4), (133, 8), (129, 15)]:
        c.pulse_start(rng.choice([3.6, 4.8, 6]), f"-{rng.randint(0, 2)}s")
        diamond(c, x, y, "#b6c5e3")
        c.end_group()
    for x, y in [(81, 14), (99, 3), (115, 16), (136, 4), (87, 11)]:
        c.rect(x, y, 1, 1, "#8499b6")
    # verdant foreground and cliff tiles
    c.rect(74, 34, 65, 9, "#243449")
    for x in range(75, 139, 4):
        c.rect(x, 34 + (x % 3 == 0) * .5, 4, 1.5, "#3c8579")
        c.rect(x, 34, 3, .5, "#62a48c")
        c.rect(x + .5, 36, 3, .5, "#315b62")
        c.rect(x + 1, 37.5, 2.5, 1.5, "#344b57")
        c.rect(x + 2, 40, 2, .5, "#405b63")
    for x, y, size in ((77, 25, .8), (82, 20, 1.12), (88, 24, .85), (131, 20, 1.16), (136, 23, .95)):
        detailed_tree(c, x, y, size)
    # Flecks of moss and tiny flowers on the foreground ledge.
    for x, y in ((76.5, 33), (85.5, 33.5), (89, 33), (105.5, 33), (128, 33.5), (135, 33)):
        c.rect(x, y, .5, 1.5, "#75b69b")
        c.rect(x - .5, y + .5, 1.5, .5, "#75b69b")
        c.rect(x, y - .5, .5, .5, GOLD)
    # A ruined stone arch, with a shield seal hovering in its doorway.
    c.rect(109, 22, 17, 12, "#363f60")
    c.rect(108.5, 22, 18, .5, "#91a1b5")
    c.rect(111, 20, 13, 2, "#687191")
    c.rect(113, 18, 9, 2, "#7f86a5")
    c.rect(113.5, 17.5, 8, .5, "#aab3c6")
    c.rect(111, 23, 13, 11, "#4c5976")
    c.rect(114, 26, 7, 8, "#142139")
    c.rect(115, 24, 5, 2, "#142139")
    c.rect(116, 23.5, 3, .5, "#2b415b")
    for x, y in ((109, 24), (109, 28), (109, 32), (124, 24), (124, 28), (124, 32)):
        c.rect(x, y, 2, 1, "#8491a7")
        c.rect(x + .5, y + 1.5, 1.5, .5, "#202f4a")
    for x, y in ((112, 25), (112, 30), (122, 25), (122, 30)):
        c.rect(x, y, .5, 3, "#37435d")
        c.rect(x, y, .5, .5, GOLD)
    c.rect(108.5, 33.5, 18, .5, "#7d8a9d")
    c.pulse_start(3.2, values="1;.55;1")
    c.sprite(114, 26, [".ggggg.", "gtttttg", "gtttttg", "gtttttg", ".gtttg.", "..gtg..", "...g..."], {"g": GOLD, "t": TEAL})
    c.end_group()
    # cobbled way and a living avatar
    for y in range(35, 43):
        offset = (y - 35) // 2
        c.rect(114 - offset, y, 6 + 2 * offset, 1, "#747485")
        c.rect(114 - offset + (y % 3), y + .5, 1.7, .5, "#576477")
    c.rect(91, 34, 13, .7, "#152234")
    c.parts.append('<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -.5;0 0" dur="2.4s" repeatCount="indefinite"/>')
    adventurer(c, 90, 14.3)
    c.end_group()
    for x, y in ((104, 30), (107, 23), (127, 30)):
        c.pulse_start(2.8, f"-{(x % 3)}s")
        diamond(c, x, y, TEAL)
        c.end_group()
    # A wandering wisp traces the gateway while dust motes shimmer in place.
    c.parts.append('<g><animateMotion path="M105.5 22 Q110 17 114 21 Q110 24 105.5 22" dur="6s" repeatCount="indefinite"/><rect x="-.4" y="-.4" width=".8" height=".8" fill="#f7d38a"/><rect x="-.2" y="-.2" width=".4" height=".4" fill="#fff0c5"/></g>')
    for x, y in ((78, 28.4), (87, 20.5), (103, 12.5), (126, 18), (134, 31)):
        c.pulse_start(3.4, f"-{x % 3}s", values=".18;1;.18")
        c.rect(x, y, .5, .5, GOLD)
        c.end_group()
    # The title remains high-contrast and independent of the animated scene.
    c.rect(73, 2, 1, 40, "#52647c")
    c.rect(7, 7, 10, 1, GOLD)
    c.rect(19, 7, 3, 1, TEAL)
    c.text(7, 10, "SOREN", PAPER, size=2)
    c.text(7, 27, "AI SECURITY", TEAL, size=1)
    c.text(7, 36, "RESEARCH AND EXPLORATION", MUTED, size=.43)
    c.border()
    c.save("hero")


def map_art(preview=False):
    c = Canvas(140, 29, "World map — research, code and contribution trail", preview)
    c.rect(0, 0, 140, 29, PANEL)
    rng = random.Random(25)
    for _ in range(150):
        x, y = rng.randrange(2, 138), rng.randrange(3, 21)
        c.rect(x, y, rng.choice((.5, 1, 2)), .5, rng.choice((FAINT, "#304c61", "#294858")))
    # Little pools and wooded islands give the map a readable terrain layer.
    for ox, oy in ((5, 5), (44, 8), (91, 4), (130, 8)):
        c.sprite(ox, oy, [
            "..wwww...", ".wvvvvww.", "wvvvuvvvw", "wuvvvuvvw", ".wvvvvww.", "..wwww...",
        ], {"w": "#254e66", "v": "#2c6177", "u": "#51919e"}, .65)
    for x, y, size in ((10, 13, .5), (40, 3, .5), (49, 13, .55), (83, 4, .58), (101, 4, .6), (132, 12, .55)):
        detailed_tree(c, x, y, size, "#28615e", "#3a8677")
    # route connecting the three destinations
    for x in range(20, 120):
        y = 15 + (2 if (x // 14) % 2 else 0)
        c.rect(x, y, 1, 2, "#4e6875")
        if x % 4 == 0:
            c.rect(x, y + .5, .5, .5, "#87a59d")
    for x in (18, 65, 112):
        c.rect(x, 17, 14, 2, "#3e887e")
    # research tower
    c.rect(20, 7, 10, 10, "#636c91")
    c.rect(20, 7, 1, 10, "#8293ab")
    c.rect(29, 7, 1, 10, "#394960")
    c.rect(21, 6, 8, 1, "#8877bb")
    c.rect(22, 4.5, 6, 1.5, LILAC)
    c.rect(23, 3.5, 4, 1.5, GOLD)
    c.rect(24.5, 2.5, 1, 1, "#ffe7a7")
    c.rect(23, 10, 4, 6, INK)
    for x, y in ((21, 8.5), (27, 9), (21, 13.5), (28, 14)):
        c.rect(x, y, 1.5, .5, "#9ba8b7")
    c.rect(24.5, 10, .5, 6, "#546780")
    c.pulse_start(2.8)
    diamond(c, 25, 11, TEAL)
    c.end_group()
    # repository vault
    c.rect(67, 10, 10, 7, "#9f765c")
    c.rect(67, 10, 10, .5, "#d9aa76")
    c.rect(68, 8, 8, 2, GOLD)
    c.rect(69, 7.5, 6, .5, "#fee3a0")
    c.rect(66, 11, 12, 1, "#e4ad72")
    c.rect(68, 12, 1, 4, "#d1a476")
    c.rect(75, 12, 1, 4, "#6e5556")
    c.rect(71, 12, 2, 3, "#37445c")
    c.rect(71, 12, 2, 1, PAPER)
    c.rect(71.5, 13.5, 1, .5, GOLD)
    # contribution portal
    c.rect(115, 7, 8, 2, "#8978c6")
    c.rect(116, 6.5, 6, .5, LILAC)
    c.rect(113, 9, 2, 8, "#8978c6")
    c.rect(123, 9, 2, 8, "#8978c6")
    c.rect(113, 9, .5, 8, LILAC)
    c.rect(124.5, 9, .5, 8, LILAC)
    c.rect(115, 16, 8, 1, GOLD)
    c.rect(115, 9, 8, 7, "#263d59")
    c.rect(116, 10, 6, 5, "#314e75")
    c.rect(117, 11, 4, 3, "#3c6887")
    for x, y in ((114, 10), (124, 11), (114, 14), (124, 15)):
        c.rect(x, y, .5, .5, GOLD)
    c.pulse_start(3.4, values=".45;1;.45")
    diamond(c, 119, 12, TEAL)
    c.end_group()
    # gold route markers, each with its own pulse
    for i, x in enumerate((39, 51, 88, 100)):
        y = 15 + (2 if (x // 14) % 2 else 0)
        c.pulse_start(2.7, f"-{i * .5}s")
        diamond(c, x, y, GOLD)
        c.end_group()
    c.parts.append('<g><animateMotion path="M34 15 L46 15 L46 17 L60 17 L80 15 L95 15 L95 17 L108 17" dur="9s" repeatCount="indefinite"/><rect x="-.55" y="-.55" width="1.1" height="1.1" fill="#f7d38a"/><rect x="-.2" y="-.2" width=".4" height=".4" fill="#e5e9ee"/></g>')
    for x, label in ((25, "RESEARCH"), (72, "REPOS"), (119, "TRAIL")):
        c.text(x, 22, label, PAPER, .7, "center")
    c.border()
    c.save("world-map")


class Contributions(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        fields = dict(attrs)
        if tag == "td" and "data-date" in fields and "data-level" in fields:
            self.days[fields["data-date"]] = int(fields["data-level"])


def request(url, token=None):
    headers = {"User-Agent": "Soren0405-profile", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return response.read().decode("utf-8")


def get_contributions(username):
    page = request(f"https://github.com/users/{username}/contributions")
    parser = Contributions()
    parser.feed(page)
    match = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
    if len(parser.days) < 300 or not match:
        raise ValueError("GitHub's public contribution calendar was unavailable")
    return parser.days, int(match.group(1).replace(",", ""))


def get_stats(username):
    token = os.environ.get("GITHUB_TOKEN")
    user = json.loads(request(f"https://api.github.com/users/{username}", token))
    starred = 0
    page = 1
    while True:
        batch = json.loads(request(f"https://api.github.com/users/{username}/starred?per_page=100&page={page}", token))
        starred += len(batch)
        if len(batch) < 100:
            break
        page += 1
    return user["public_repos"], starred, user["following"]


def stats_card(stats, preview=False):
    c = Canvas(140, 26, "Public GitHub stats: repositories, starred repositories, following", preview)
    c.rect(0, 0, 140, 26, INK)
    c.text(70, 3, "ADVENTURE RECORD", GOLD, .78, "center")
    for x, value, label, color in zip((25, 70, 115), stats, ("REPOS", "STARRED", "FOLLOWING"), (TEAL, GOLD, LILAC)):
        c.rect(x - 20, 10, 40, 14, PANEL)
        c.rect(x - 20, 10, 40, 1, color)
        c.text(x, 12, str(value), color, 1.1, "center")
        c.text(x, 20, label, MUTED, .52, "center")
    icons = [
        [".ppppp.", "ppppppp", "pddpddp", "pddpddp", "pddpddp", "ppppppp"],
        ["...p...", "..ppp..", "ppppppp", ".ppppp.", "..ppp..", ".pp.pp."],
        [".pp.pp.", ".pp.pp.", ".......", "ppppppp", "pdpdpdp", "pdpdpdp"],
    ]
    for x, shape, color in zip((10, 55, 100), icons, (TEAL, GOLD, LILAC)):
        c.sprite(x, 13.5, shape, {"p": color, "d": FAINT}, .48)
    c.border()
    c.save("stats")


def remove_snake_progress(svg):
    # Platane labels the consumed-cell progress bar with the `u` class.
    # Remove only those rectangles, leaving the snake and calendar animations intact.
    return re.sub(r'<rect\b(?=[^>]*\bclass="u(?:\s[^"]*)?")[^>]*/>', "", svg)


def activity_card(total, snake_svg, snake_frame=None, preview=False):
    c = Canvas(140, 38, f"Snake contribution trail — {total} contributions in the last year", preview)
    c.rect(0, 0, 140, 38, INK)
    c.text(6, 3, "CONTRIBUTION TRAIL", PAPER, .68)
    c.text(134, 3, f"{total} / 12 MONTHS", GOLD, .68, "right")
    # Keep the upstream snake's CSS keyframes and copyright attribution intact.
    # The game is nested in the same hand-drawn frame as the other RPG assets.
    raw = Path(snake_svg).read_text(encoding="utf-8")
    root = re.search(r"<svg\b[^>]*>", raw)
    view_box = re.search(r'viewBox="([^"]+)"', root.group(0)) if root else None
    if not view_box or "Generated with https://github.com/Platane/snk" not in raw:
        raise ValueError("Expected a contribution animation generated by Platane/snk")
    c.parts.append(f'<svg x="5" y="8" width="130" height="28.5" viewBox="{view_box.group(1)}">')
    c.parts.append(remove_snake_progress(raw[root.end():raw.rfind("</svg>")]))
    c.parts.append("</svg>")
    palette = ("#253950", "#397d76", "#54a895", "#75d2ac", LILAC)
    if preview and snake_frame:
        frame = json.loads(Path(snake_frame).read_text(encoding="utf-8"))
        left, top, width, height = map(float, view_box.group(1).split())
        scale = min(130 / width, 28.5 / height)
        x0 = 5 + (130 - width * scale) / 2 - left * scale
        y0 = 8 + (28.5 - height * scale) / 2 - top * scale
        for cell in frame["cells"]:
            x, y = x0 + (cell["x"] * 16 + 2) * scale, y0 + (cell["y"] * 16 + 2) * scale
            c.draw.rounded_rectangle(
                (round(x * SCALE), round(y * SCALE), round((x + 12 * scale) * SCALE) - 1, round((y + 12 * scale) * SCALE) - 1),
                radius=max(1, round(2 * scale * SCALE)), fill=palette[cell["level"]],
            )
        for index, segment in reversed(list(enumerate(frame["snake"]))):
            size = 9.6 + (14.4 - 9.6) * (1 - min(index, 4) / 4) ** 2
            offset = (16 - size) / 2
            x, y = x0 + (segment["x"] * 16 + offset) * scale, y0 + (segment["y"] * 16 + offset) * scale
            c.draw.rounded_rectangle(
                (round(x * SCALE), round(y * SCALE), round((x + size * scale) * SCALE) - 1, round((y + size * scale) * SCALE) - 1),
                radius=max(1, round(4 * scale * SCALE)), fill=GOLD,
            )
    c.text(6, 35.3, "LESS", MUTED, .25)
    for n, color in enumerate(palette):
        c.rect(14 + n * 1.6, 35.3, 1.2, 1.2, color)
    c.text(23, 35.3, "MORE", MUTED, .25)
    c.border()
    c.save("contribution-snake")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--username", default="Soren0405")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--stats", nargs=3, type=int, metavar=("REPOS", "STARRED", "FOLLOWING"))
    parser.add_argument("--dynamic-only", action="store_true")
    parser.add_argument("--snake-svg", required=True)
    parser.add_argument("--snake-frame")
    args = parser.parse_args()
    ASSETS.mkdir(exist_ok=True)
    if not args.dynamic_only:
        hero(args.preview)
        map_art(args.preview)
    stats = args.stats if args.stats else get_stats(args.username)
    days, total = get_contributions(args.username)
    stats_card(stats, args.preview)
    activity_card(total, args.snake_svg, args.snake_frame, args.preview)
    print(f"Generated public stats {stats} and {len(days)} calendar days ({total} contributions).")


if __name__ == "__main__":
    main()
