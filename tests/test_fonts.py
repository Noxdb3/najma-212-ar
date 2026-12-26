from pathlib import Path
import unittest

from fontTools.ttLib import TTFont


ROOT = Path(__file__).resolve().parents[1]
FONTS_TTF = ROOT / "fonts" / "ttf"
FONTS_VF = ROOT / "fonts" / "variable"
FONTS_WEB = ROOT / "fonts" / "webfonts"
MONO_TTF = ROOT / "fonts" / "mono" / "ttf"
MONO_VF = ROOT / "fonts" / "mono" / "variable"
MONO_WEB = ROOT / "fonts" / "mono" / "webfonts"

STATIC_STYLES = {
    "Light": 300,
    "Regular": 400,
    "Medium": 500,
    "SemiBold": 600,
    "Bold": 700,
}

REQUIRED_CODEPOINTS = {ord("A"), ord("a"), 0x2D30, 0x0627}
MONO_CELL = 680
MONO_LIGATURES = {
    "less_equal.liga",
    "greater_equal.liga",
    "exclam_equal.liga",
    "hyphen_greater.liga",
    "equal_greater.liga",
}


class GeneratedFontTests(unittest.TestCase):
    def test_main_fonts_are_loadable_and_cover_all_scripts(self):
        targets = [
            *(FONTS_TTF / f"Najma212-{style}.ttf" for style in STATIC_STYLES),
            FONTS_VF / "Najma212[wght].ttf",
            *(FONTS_WEB / f"Najma212-{style}.woff2" for style in STATIC_STYLES),
            FONTS_WEB / "Najma212[wght].woff2",
        ]
        for path in targets:
            with self.subTest(font=str(path.relative_to(ROOT))):
                with TTFont(path) as font:
                    cmap = font.getBestCmap()
                    self.assertTrue(REQUIRED_CODEPOINTS <= cmap.keys())

    def test_static_weights_match_their_filenames(self):
        for style, weight in STATIC_STYLES.items():
            with self.subTest(style=style):
                with TTFont(FONTS_TTF / f"Najma212-{style}.ttf") as font:
                    self.assertEqual(font["OS/2"].usWeightClass, weight)

    def test_variable_font_exposes_the_expected_weight_axis(self):
        for path in (FONTS_VF / "Najma212[wght].ttf", MONO_VF / "Najma212Mono[wght].ttf"):
            with self.subTest(font=str(path.relative_to(ROOT))):
                with TTFont(path) as font:
                    weight = next(axis for axis in font["fvar"].axes if axis.axisTag == "wght")
                    self.assertEqual(
                        (weight.minValue, weight.defaultValue, weight.maxValue),
                        (300, 400, 700),
                    )

    def test_monospace_fonts_are_loadable_and_cover_all_scripts(self):
        targets = [
            *(MONO_TTF / f"Najma212Mono-{style}.ttf" for style in STATIC_STYLES),
            MONO_VF / "Najma212Mono[wght].ttf",
            *(MONO_WEB / f"Najma212Mono-{style}.woff2" for style in STATIC_STYLES),
            MONO_WEB / "Najma212Mono[wght].woff2",
        ]
        for path in targets:
            with self.subTest(font=str(path.relative_to(ROOT))):
                with TTFont(path) as font:
                    cmap = font.getBestCmap()
                    self.assertTrue(REQUIRED_CODEPOINTS <= cmap.keys())
                    self.assertEqual(font["post"].isFixedPitch, 1)
                    self.assertEqual(round(font["head"].fontRevision, 3), 1.201)

    def test_monospace_latin_and_tifinagh_use_one_cell(self):
        sample = [ord(ch) for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"] + [
            0x2D30, 0x2D4E, 0x2D53
        ]
        for style in STATIC_STYLES:
            with self.subTest(style=style):
                with TTFont(MONO_TTF / f"Najma212Mono-{style}.ttf") as font:
                    cmap = font.getBestCmap()
                    hmtx = font["hmtx"].metrics
                    self.assertEqual(font["OS/2"].usWeightClass, STATIC_STYLES[style])
                    for cp in sample:
                        self.assertEqual(hmtx[cmap[cp]][0], MONO_CELL)
                    for liga in MONO_LIGATURES:
                        self.assertIn(liga, hmtx)
                        self.assertEqual(hmtx[liga][0], 2 * MONO_CELL)


if __name__ == "__main__":
    unittest.main()
