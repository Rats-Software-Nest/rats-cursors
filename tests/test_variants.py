import unittest

from validate import CHARCOAL, CREAM, GOLD, PROCESSING, SIZES, load_catalog, render_svg
from variants import FPS, THEMES, find_role, frame_svgs, prepare_variant, raster_hotspot

CURSORS = {cursor["name"]: cursor for cursor in load_catalog()["cursors"]}
MIRRORED = {
    "default", "pointer", "help", "context-menu", "progress", "grab", "grabbing",
    "copy", "dnd-move", "alias", "dnd-ask", "no-drop", "pencil", "brush", "eraser",
    "eyedropper", "zoom-in", "zoom-out", "open-hand", "closed-hand",
}


class VariantsTest(unittest.TestCase):
    def test_left_hotspots_and_semantic_directions(self):
        right, _, left, _ = THEMES
        for name, cursor in CURSORS.items():
            with self.subTest(name=name):
                right_svg, (x, y) = prepare_variant(cursor, right)
                left_svg, (lx, ly) = prepare_variant(cursor, left)
                self.assertEqual((lx, ly), (64 - x, y) if name in MIRRORED else (x, y))
                images = [render_svg(next(frame_svgs(svg, False))[0], 64).tobytes()
                          for svg in (right_svg, left_svg)]
                self.assertEqual(images[0] != images[1], name in MIRRORED)

    def test_badges_do_not_mirror_symbols(self):
        _, _, left, _ = THEMES
        help_svg, _ = prepare_variant(CURSORS["help"], left)
        progress_svg, _ = prepare_variant(CURSORS["progress"], left)
        self.assertEqual(find_role(help_svg, "badge").attrib["transform"], "translate(-28 0)")
        self.assertNotIn("transform", find_role(help_svg, "badge")[1].attrib)
        self.assertEqual(find_role(progress_svg, "badge").attrib["transform"], "translate(-30 0)")
        self.assertEqual(find_role(progress_svg, "rotor").attrib["data-center"], "47 47")

    def test_cream_swaps_fill_and_outline_but_keeps_gold(self):
        _, cream, _, cream_left = THEMES
        for theme in (cream, cream_left):
            root, _ = prepare_variant(CURSORS["wait"], theme)
            self.assertEqual((root[1].get("fill"), root[1].get("stroke")), (CREAM, CHARCOAL))
            self.assertEqual(find_role(root, "rotor").get("stroke"), GOLD)

    def test_pointer_hotspots_in_all_output_sizes(self):
        self.assertEqual([raster_hotspot((9, 5), size) for size in SIZES],
                         [(2, 1), (3, 2), (5, 3), (7, 4), (9, 5), (14, 8), (18, 10)])
        self.assertEqual([raster_hotspot((55, 5), size) for size in SIZES],
                         [(14, 1), (21, 2), (28, 3), (41, 4), (55, 5), (83, 8), (110, 10)])

    def test_animation_and_static_pose(self):
        for name in PROCESSING:
            with self.subTest(name=name):
                root, _ = prepare_variant(CURSORS[name], THEMES[0])
                frames = list(frame_svgs(root, True))
                self.assertEqual(len(frames), FPS)
                self.assertEqual(sum(delay for _, delay in frames), 1000)
                self.assertEqual({delay for _, delay in frames}, {41, 42})
                self.assertEqual(list(frame_svgs(root, False)), [(frames[0][0], 0)])
