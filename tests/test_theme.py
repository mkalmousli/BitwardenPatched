from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import theme


class ThemeTests(unittest.TestCase):
    def test_blue_turns_green_with_the_same_luminance(self):
        blue = (23, 93, 220)
        r, g, b = theme.green(blue)
        self.assertTrue(g > r and g > b)
        self.assertAlmostEqual(theme.luminance((r, g, b)), theme.luminance(blue), delta=.005)

    def test_other_colours_are_untouched(self):
        for colour in [(220, 38, 38), (255, 255, 255), (0, 0, 0), (245, 158, 11)]:
            self.assertEqual(theme.green(colour), colour)

    def test_alpha_position_and_code_numbers(self):
        self.assertTrue(theme.recolor("#FF175DDC", True).startswith("#FF"))
        self.assertTrue(theme.recolor("#175DDC80", False).endswith("80"))
        self.assertNotEqual(theme.recolor("Color(color = 0xFF175DDC)", True), "Color(color = 0xFF175DDC)")
        for code in ["(counter & 0x07583700) >> 8", "&#175123;", "#175ddc-anchor"]:
            self.assertEqual(theme.recolor(code, False), code)
