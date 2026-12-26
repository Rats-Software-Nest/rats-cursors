"""Gera variantes SVG, binários Xcursor multiescala e pacotes instaláveis."""
import argparse
from ctypes import CDLL, POINTER, Structure, c_char_p, c_int, c_uint32, string_at
from dataclasses import dataclass
import gzip
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

from validate import PROCESSING, ROOT, SIZES, load_catalog, render_svg, require, svg_file
from variants import FPS, THEMES, frame_svgs, prepare_variant, raster_hotspot

ALIASES = {
    "default": ("left_ptr", "arrow", "top_left_arrow"),
    "pointer": ("hand2", "hand1", "pointing_hand"),
    "text": ("xterm", "ibeam"),
    "vertical-text": ("vertical_text",),
    "wait": ("watch",),
    "progress": ("left_ptr_watch", "half-busy"),
    "help": ("question_arrow", "whats_this"),
    "context-menu": ("context_menu",),
    "move": ("fleur", "size_all"),
    "grab": ("openhand",),
    "grabbing": ("closedhand",),
    "n-resize": ("top_side",),
    "ne-resize": ("top_right_corner",),
    "e-resize": ("right_side",),
    "se-resize": ("bottom_right_corner",),
    "s-resize": ("bottom_side",),
    "sw-resize": ("bottom_left_corner",),
    "w-resize": ("left_side",),
    "nw-resize": ("top_left_corner",),
    "ew-resize": ("sb_h_double_arrow", "size_hor", "h_double_arrow"),
    "ns-resize": ("sb_v_double_arrow", "size_ver", "v_double_arrow"),
    "nesw-resize": ("size_bdiag", "fd_double_arrow"),
    "nwse-resize": ("size_fdiag", "bd_double_arrow"),
    "row-resize": ("split_v",),
    "col-resize": ("split_h",),
    "not-allowed": ("forbidden", "crossed_circle"),
    "copy": ("dnd-copy",),
    "alias": ("dnd-link", "link"),
    "no-drop": ("dnd-none",),
    "crosshair": ("tcross",),
    "pencil": ("draft",),
}


@dataclass(frozen=True)
class Frame:
    size: int
    hotspot: tuple[int, int]
    delay: int
    alpha: bytes


class XcursorImage(Structure):
    _fields_ = [
        ("version", c_uint32), ("size", c_uint32), ("width", c_uint32), ("height", c_uint32),
        ("xhot", c_uint32), ("yhot", c_uint32), ("delay", c_uint32), ("pixels", POINTER(c_uint32)),
    ]


class XcursorImages(Structure):
    _fields_ = [("count", c_int), ("images", POINTER(POINTER(XcursorImage))), ("name", c_char_p)]


def open_decoder():
    lib = CDLL("libXcursor.so.1")
    lib.XcursorFilenameLoadAllImages.argtypes = [c_char_p]
    lib.XcursorFilenameLoadAllImages.restype = POINTER(XcursorImages)
    lib.XcursorImagesDestroy.argtypes = [POINTER(XcursorImages)]
    lib.XcursorImagesDestroy.restype = None
    return lib


def verify_binary(lib, path, expected):
    loaded = lib.XcursorFilenameLoadAllImages(os.fsencode(path))
    require(bool(loaded), f"{path}: a libXcursor não abriu o arquivo")
    try:
        data = loaded.contents
        require(data.count == len(expected), f"{path}: número de quadros incorreto")
        for index, frame in enumerate(expected):
            actual = data.images[index].contents
            size = frame.size
            label = f"{path}, {size} px, quadro {index}"
            require((actual.size, actual.width, actual.height) == (size, size, size),
                    f"{label}: tamanho incorreto")
            require((actual.xhot, actual.yhot) == frame.hotspot, f"{label}: hotspot incorreto")
            # xcursorgen usa um delay padrão em arquivos estáticos, que têm só um quadro por tamanho.
            require(frame.delay == 0 or actual.delay == frame.delay, f"{label}: duração incorreta")
            alpha_offset = 3 if sys.byteorder == "little" else 0
            pixels = string_at(actual.pixels, size * size * 4)
            require(pixels[alpha_offset::4] == frame.alpha, f"{label}: máscara de pixels divergente")
    finally:
        lib.XcursorImagesDestroy(loaded)


def compile_cursor(lib, path, variants_dir, cursor, theme, staging, animate):
    name = cursor["name"]
    expected_count = FPS if animate and name in PROCESSING else 1
    sources = {}
    for size in SIZES:
        source = svg_file(cursor, size)
        if source in sources:
            continue
        variant, hotspot = prepare_variant(cursor, theme, size)
        frames = list(frame_svgs(variant, animate))
        require(len(frames) == expected_count, f"{name}: identificação da animação incorreta")
        if expected_count > 1:
            require(sum(delay for _, delay in frames) == 1000 and len({svg for svg, _ in frames}) == FPS,
                    f"{name}: ciclo da animação incorreto")
        sources[source] = frames, hotspot
        # O artefato repete a estrutura das fontes: <grupo>/ e small/<grupo>/.
        parent = variants_dir / source.parent.relative_to(ROOT / "cursors") if source == svg_file(cursor) \
            else variants_dir / source.parent.relative_to(ROOT)
        parent.mkdir(parents=True, exist_ok=True)
        (parent / f"{name}.svg").write_bytes(frames[0][0] + b"\n")

    config = []
    expected = []
    for size in SIZES:
        frames, hotspot = sources[svg_file(cursor, size)]
        x, y = raster_hotspot(hotspot, size)
        require(0 <= x < size and 0 <= y < size, f"{name}: hotspot fora de {size} px")
        for number, (source, delay) in enumerate(frames):
            png = f"{size}-{number}.png"
            raster = render_svg(source, size)
            alpha = raster.getchannel("A")
            bounds = alpha.getbbox()
            margin = size // 16
            require(bounds and min(bounds[:2]) >= margin and max(bounds[2:]) <= size - margin,
                    f"{theme.name}/{name}: margem inválida em {size} px, quadro {number}")
            raster.save(staging / png)
            delay_arg = f" {delay}" if delay else ""
            config.append(f"{size} {x} {y} {png}{delay_arg}\n")
            expected.append(Frame(size, (x, y), delay, alpha.tobytes()))
    subprocess.run(["xcursorgen", "-", str(path)], input="".join(config), text=True, cwd=staging, check=True)
    verify_binary(lib, path, expected)
    return len(expected)


def archive_theme(theme_dir, archive):
    entries = [theme_dir, *sorted(theme_dir.rglob("*"))]
    with archive.open("wb") as output:
        with gzip.GzipFile(fileobj=output, filename="", mode="wb", mtime=0) as zipped:
            with tarfile.open(fileobj=zipped, mode="w") as tar:
                for entry in entries:
                    arcname = entry.relative_to(theme_dir.parent).as_posix()
                    info = tar.gettarinfo(entry, arcname)
                    info.uid = info.gid = info.mtime = 0
                    info.uname = info.gname = ""
                    info.mode = 0o755 if info.isdir() else 0o777 if info.issym() else 0o644
                    if info.isfile():
                        with entry.open("rb") as file:
                            tar.addfile(info, file)
                    else:
                        tar.addfile(info)
    with tarfile.open(archive, "r:gz") as tar:
        expected_names = [entry.relative_to(theme_dir.parent).as_posix() for entry in entries]
        require(tar.getnames() == expected_names, f"{archive}: membros incorretos")
        for info, entry in zip(tar.getmembers(), entries):
            if entry.is_symlink():
                require(info.issym() and info.linkname == os.readlink(entry), f"{archive}: alias incorreto")
            elif entry.is_file():
                with tar.extractfile(info) as content:
                    require(content.read() == entry.read_bytes(), f"{archive}: conteúdo divergente em {info.name}")


def build(output, animate):
    require(shutil.which("xcursorgen"), "Instale xcursorgen para compilar os temas")
    require(not output.exists() and not output.is_symlink(), f"Escolha um diretório novo: {output}")
    lib = open_decoder()
    catalog = load_catalog()["cursors"]
    names = {cursor["name"] for cursor in catalog}
    aliases = [name for values in ALIASES.values() for name in values]
    require(ALIASES.keys() <= names and len(set(aliases)) == len(aliases) and names.isdisjoint(aliases),
            "Há aliases duplicados ou conflitantes com o catálogo")
    output.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    with TemporaryDirectory(prefix=".rats-cursors-", dir=output.parent) as temporary:
        tmp = Path(temporary)
        result, staging = tmp / "result", tmp / "frames"
        staging.mkdir()
        (result / "packages").mkdir(parents=True)
        checksums = []
        for theme in THEMES:
            theme_dir = result / "themes" / theme.name
            binaries = theme_dir / "cursors"
            binaries.mkdir(parents=True)
            (theme_dir / "index.theme").write_text(
                f"[Icon Theme]\nName={theme.label}\nComment=Cursores rats Original\nInherits=Adwaita\n",
                encoding="utf-8",
            )
            variants_dir = result / "svg" / theme.name
            theme_frames = 0
            for cursor in catalog:
                theme_frames += compile_cursor(
                    lib, binaries / cursor["name"], variants_dir, cursor, theme, staging, animate,
                )
            for target, alias_names in ALIASES.items():
                for name in alias_names:
                    (binaries / name).symlink_to(target)
            archive = result / "packages" / f"{theme.name}.tar.gz"
            archive_theme(theme_dir, archive)
            checksums.append(f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n")
            total += theme_frames
            print(f"{theme.name}: 52 cursores, {theme_frames} quadros validados")
        (result / "packages" / "SHA256SUMS").write_text("".join(checksums), encoding="utf-8")
        require(not output.exists() and not output.is_symlink(), f"Diretório criado durante a compilação: {output}")
        result.rename(output)
    print(f"4 pacotes, 208 cursores e {total} quadros Xcursor validados em {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "xcursor")
    parser.add_argument("--static", action="store_true", help="Usa um quadro por tamanho, para movimento reduzido")
    args = parser.parse_args()
    try:
        build(args.output.absolute(), animate=not args.static)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(str(error)) from error
