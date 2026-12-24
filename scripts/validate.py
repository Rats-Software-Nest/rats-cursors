"""Confere integridade estrutural e renderização do catálogo."""
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET

import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SVG = "{http://www.w3.org/2000/svg}"
CHARCOAL, CREAM, GOLD = "#28211C", "#EBDBB2", "#D79921"
GROUP_SIZES = dict(zip("ABCDEFGH", (5, 2, 3, 4, 14, 5, 10, 9)))
SIZES = (16, 24, 32, 48, 64, 96, 128)
SMALL_LIMIT = 24
PROCESSING = {"wait", "progress", "background-task"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load_catalog():
    return json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))


def svg_file(cursor, size=64):
    """Localiza a fonte do tamanho pedido; até 24 px, usa o desenho simplificado quando existe."""
    relative = Path(cursor["group"]) / f'{cursor["name"]}.svg'
    small = ROOT / "small" / relative
    if size <= SMALL_LIMIT and small.is_file():
        return small
    return ROOT / "cursors" / relative


def render(path, size):
    return render_svg(path.read_bytes(), size)


def render_svg(svg, size):
    png = cairosvg.svg2png(bytestring=svg, output_width=size, output_height=size)
    with Image.open(BytesIO(png)) as image:
        return image.convert("RGBA")


def inspect_svg(path, cursor):
    root = ET.parse(path).getroot()
    x, y = cursor["hotspot"]
    attrs = root.attrib
    require(root.tag == SVG + "svg", f"{path}: raiz SVG obrigatória")
    require((attrs.get("viewBox"), attrs.get("width"), attrs.get("height"))
            == ("0 0 64 64", "64", "64"), f"{path}: grade incorreta")
    require((attrs.get("data-hotspot-x"), attrs.get("data-hotspot-y")) == (str(x), str(y)),
            f"{path}: hotspot difere do catálogo")
    require(root.findtext(SVG + "title") == cursor["label"], f"{path}: título divergente")
    colors = set()
    for element in root.iter():
        allowed = {"svg", "title", "g", "path", "circle", "rect"}
        require(element.tag in {SVG + tag for tag in allowed}, f"{path}: elemento {element.tag} não suportado")
        for attribute, value in element.attrib.items():
            require(not re.search(r"href|^on|style", attribute) and "url(" not in value,
                    f"{path}: referência externa ou comportamento ativo")
            if attribute in {"fill", "stroke"} and value != "none":
                colors.add(value)
    palette = {CHARCOAL, CREAM}
    if cursor["name"] in PROCESSING:
        palette.add(GOLD)
    require(colors == palette, f"{path}: cores incorretas ({sorted(colors)})")


def validate():
    catalog = load_catalog()
    cursors = catalog["cursors"]
    require(catalog["size"] == 64 and tuple(catalog["groups"]) == tuple(GROUP_SIZES),
            "Grade ou grupos incorretos")
    expected_groups = [group for group, size in GROUP_SIZES.items() for _ in range(size)]
    require([cursor["group"] for cursor in cursors] == expected_groups, "Grupos fora da ordem aprovada")
    require([cursor["id"] for cursor in cursors] == list(range(1, 53)), "IDs fora da ordem aprovada")
    names = [cursor["name"] for cursor in cursors]
    require(len(set(names)) == 52, "Identificadores repetidos")
    require(all(re.fullmatch(r"[a-z]+(?:-[a-z]+)*", name) for name in names), "Identificador inválido")
    paths = {svg_file(cursor) for cursor in cursors}
    require(paths == set((ROOT / "cursors").rglob("*.svg")), "SVGs ausentes ou fora do catálogo")
    small = set((ROOT / "small").rglob("*.svg"))
    require(small <= {svg_file(cursor, SMALL_LIMIT) for cursor in cursors},
            "SVGs simplificados fora do catálogo")

    for cursor in cursors:
        coordinates = cursor["hotspot"]
        require(len(coordinates) == 2 and all(type(v) is int and 4 <= v < 60 for v in coordinates),
                f"Hotspot inválido em {cursor['name']}")
        for path in {svg_file(cursor), svg_file(cursor, SMALL_LIMIT)}:
            inspect_svg(path, cursor)

    for size in SIZES:
        seen = {}
        for cursor in cursors:
            path = svg_file(cursor, size)
            image = render(path, size)
            alpha = image.getchannel("A")
            bounds = alpha.getbbox()
            require(bounds and alpha.getextrema()[0] == 0 and alpha.getextrema()[1] >= 224, f"{path}: alpha inválido em {size} px")
            margin = 4 * size // 64
            require(min(bounds[:2]) >= margin and max(bounds[2:]) <= size - margin,
                    f"{path}: desenho invade a margem em {size} px")
            digest = hashlib.sha256(image.tobytes()).digest()
            require(digest not in seen, f"{path}: desenho duplicado de {seen.get(digest)} em {size} px")
            seen[digest] = path

    print(f"52 SVGs e {len(small)} desenhos simplificados validados em 7 tamanhos (364 renderizações).")


if __name__ == "__main__":
    try:
        validate()
    except (ValueError, ET.ParseError) as error:
        raise SystemExit(str(error)) from error
