"""Monta a prancha estática a partir dos SVGs e dos hotspots."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from validate import CHARCOAL, CREAM, GOLD, ROOT, load_catalog, render, svg_file

WIDTH, HEIGHT = 1494, 1330
MARGIN, STEP = 49, 140
PAPER = "#28211C"
PANEL = "#322A24"
BORDER = "#50443A"
BODY = "#EBDBB2"
MUTED = "#C9B68E"
ACCENT = "#D79921"


def board(output, font_path):
    image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(image)
    fonts = {size: ImageFont.truetype(font_path, size) for size in (13, 14, 16, 20, 43)}
    catalog = load_catalog()

    def text(x, y, content, size=14, fill=BODY):
        draw.text((x, y), content, font=fonts[size], fill=fill, anchor="lt")

    def tile(cursor, x, y):
        draw.rounded_rectangle((x, y, x + 131, y + 106), radius=9, fill=PANEL, outline=BORDER)
        original = render(svg_file(cursor), 64)
        small = render(svg_file(cursor, 24), 24)
        image.paste(original, (x + 9, y + 8), original)
        for offset, background in ((10, "#141414"), (41, "#FFFFFF")):
            draw.rounded_rectangle((x + 87, y + offset, x + 114, y + offset + 27),
                                   radius=4, fill=background)
            image.paste(small, (x + 89, y + offset + 2), small)
        text(x + 8, y + 74, cursor["name"], 13 if len(cursor["name"]) > 14 else 14)
        hx, hy = cursor["hotspot"]
        text(x + 8, y + 91, f'{cursor["id"]:02d}  ·  ({hx}, {hy})', 13, MUTED)

    def group(letter, column, y, columns):
        x = MARGIN + column * STEP
        members = [cursor for cursor in catalog["cursors"] if cursor["group"] == letter]
        text(x, y, letter, 20, ACCENT)
        text(x + 28, y, catalog["groups"][letter], 20)
        for index, cursor in enumerate(members):
            tile(cursor, x + (index % columns) * STEP, y + 35 + (index // columns) * 116)

    draw.rectangle((MARGIN, 45, MARGIN + 45, 49), fill=ACCENT)
    text(MARGIN, 65, "rats Original Cursor", 43)
    text(MARGIN, 123, "52 fontes vetoriais · Original Charcoal · 64 × 64", 16, MUTED)
    text(850, 82, "64 px  /  24 px em fundo escuro e claro", 16)
    text(850, 108, "Coordenadas do hotspot em unidades SVG", 16, MUTED)
    draw.line((MARGIN, 156, WIDTH - MARGIN, 156), fill=BORDER, width=1)
    group("A", 0, 184, 5)
    group("B", 6, 184, 2)
    group("C", 0, 348, 3)
    group("D", 6, 348, 4)
    group("E", 0, 512, 7)
    group("F", 0, 792, 5)
    group("G", 5, 792, 5)
    group("H", 0, 1072, 9)
    draw.line((MARGIN, 1240, WIDTH - MARGIN, 1240), fill=BORDER, width=1)
    for index, (color, label) in enumerate(((CHARCOAL, "Carvão"), (CREAM, "Creme"), (GOLD, "Dourado"))):
        x = MARGIN + 228 * index
        draw.rounded_rectangle((x, 1264, x + 31, 1295), radius=6, fill=color, outline=MUTED)
        text(x + 44, 1273, f"{label} {color}", 14)
    image.save(output, optimize=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", required=True, help="Arquivo da Monaspice Xe Nerd Font Mono")
    parser.add_argument("--output", type=Path, default=ROOT / "docs/_static/prancha.png")
    args = parser.parse_args()
    board(args.output, args.font)
