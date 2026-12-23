from pathlib import Path
import unittest

from fontTools.ttLib import TTFont


ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "release"
FONTS = ROOT / "fonts"
STATIC_STYLES = {
    "Light": 300,
    "Regular": 400,
    "SemiBold": 600,
    "Bold": 700,
}


class GeneratedFontTests(unittest.TestCase):
    def test_release_fonts_are_loadable_and_cover_all_scripts(self):
        required_codepoints = {ord("A"), ord("a"), 0x2D30, 0x0627}
        filenames = [
            *(f"Najma212-{style}" for style in STATIC_STYLES),
            "Najma212-Variable",
        ]

        for filename in filenames:
            for extension in (".ttf", ".woff2"):
                with self.subTest(font=filename + extension):
                    with TTFont(RELEASE / (filename + extension)) as font:
                        cmap = font.getBestCmap()
                        self.assertTrue(required_codepoints <= cmap.keys())

    def test_static_weights_match_their_filenames(self):
        for style, weight in STATIC_STYLES.items():
            with self.subTest(style=style):
                with TTFont(RELEASE / f"Najma212-{style}.ttf") as font:
                    self.assertEqual(font["OS/2"].usWeightClass, weight)

    def test_variable_font_exposes_the_expected_weight_axis(self):
        with TTFont(RELEASE / "Najma212-Variable.ttf") as font:
            weight = next(axis for axis in font["fvar"].axes if axis.axisTag == "wght")
            self.assertEqual(
                (weight.minValue, weight.defaultValue, weight.maxValue),
                (300, 400, 700),
            )

    def test_monospace_fonts_use_one_cell_per_advance(self):
        for style in ("Regular", "Medium", "SemiBold", "Bold"):
            for extension in (".ttf", ".woff2"):
                with self.subTest(font=f"Najma212Mono-{style}{extension}"):
                    with TTFont(FONTS / f"Najma212Mono-{style}{extension}") as font:
                        self.assertEqual(font["post"].isFixedPitch, 1)
                        advances = {
                            advance for advance, _ in font["hmtx"].metrics.values()
                        }
                        self.assertLessEqual(advances, {0, 1050})


if __name__ == "__main__":
    unittest.main()
