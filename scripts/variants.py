"""Aplica paleta, lateralidade e pose aos SVGs canônicos."""
from dataclasses import dataclass
from xml.etree import ElementTree as ET

from validate import CHARCOAL, CREAM, SVG, svg_file

ET.register_namespace("", SVG[1:-1])
FPS = 24
GRID = 64


@dataclass(frozen=True)
class Theme:
    name: str
    label: str
    cream: bool = False
    left: bool = False


THEMES = (
    Theme("rats-original-charcoal", "rats Original Charcoal"),
    Theme("rats-original-cream", "rats Original Cream", cream=True),
    Theme("rats-original-charcoal-left", "rats Original Charcoal (canhotos)", left=True),
    Theme("rats-original-cream-left", "rats Original Cream (canhotos)", cream=True, left=True),
)


def find_role(root, role):
    return root.find(f'.//*[@data-role="{role}"]')


def prepend_transform(element, transform):
    previous = element.get("transform")
    element.set("transform", f"{transform} {previous}" if previous else transform)


def prepare_variant(cursor, theme, size=GRID):
    root = ET.parse(svg_file(cursor, size)).getroot()
    hotspot_x, hotspot_y = cursor["hotspot"]
    if theme.cream:
        inverted = {CREAM: CHARCOAL, CHARCOAL: CREAM}
        for element in root.iter():
            for attr in ("fill", "stroke"):
                value = element.get(attr)
                if value in inverted:
                    element.set(attr, inverted[value])
    mirror = find_role(root, "mirror")
    if theme.left and mirror is not None:
        prepend_transform(mirror, f"translate({GRID} 0) scale(-1 1)")
        hotspot_x = GRID - hotspot_x
        root.set("data-hotspot-x", str(hotspot_x))
        badge = find_role(root, "badge")
        if badge is not None:
            center = int(badge.attrib["data-anchor-x"])
            prepend_transform(badge, f"translate({GRID - 2 * center} 0)")
            shell = find_role(badge, "badge-shell")
            if shell is not None:
                prepend_transform(shell, f"translate({2 * center} 0) scale(-1 1)")
    return root, (hotspot_x, hotspot_y)


def frame_svgs(root, animate):
    rotor = find_role(root, "rotor")
    yield ET.tostring(root, encoding="utf-8"), 1000 // FPS if animate and rotor is not None else 0
    if not animate or rotor is None:
        return

    origin = rotor.attrib["data-center"]
    transform = rotor.get("transform")
    for frame in range(1, FPS):
        angle = frame * 360 // FPS
        rotation = f"rotate({angle} {origin})"
        rotor.set("transform", f"{rotation} {transform}" if transform else rotation)
        duration = (frame + 1) * 1000 // FPS - frame * 1000 // FPS
        yield ET.tostring(root, encoding="utf-8"), duration
    if transform is None:
        del rotor.attrib["transform"]
    else:
        rotor.set("transform", transform)


def raster_hotspot(hotspot, size):
    """Escala o ponto na grade contínua e arredonda a metade para cima."""
    return tuple((value * size + GRID // 2) // GRID for value in hotspot)
