"""Regression checks for the SVGs embedded in the profile."""
from pathlib import Path
import re
import unittest
from xml.etree import ElementTree

from identity import FONT, wordmark
from activity import render
from datetime import date


class ProfileTests(unittest.TestCase):
    def test_username(self):
        for char in FONT:
            self.assertIn('class="cell"', wordmark(char))
        self.assertNotEqual(wordmark("A"), wordmark("a"))
        with self.assertRaises(ValueError):
            wordmark("invalid/login")

    def test_embedded_images(self):
        root = Path(__file__).resolve().parents[1]
        readme = (root / 'README.md').read_text(encoding='utf8')
        names = set(re.findall(r'\./([\w-]+\.svg)', readme))
        self.assertEqual(len(names), 14)
        for name in names:
            with self.subTest(name=name):
                self.assertIn(name+'#still', readme)
                data = (root / name).read_text(encoding='utf8')
                self.assertIn('prefers-reduced-motion', data)
                self.assertNotIn('<script', data)
                for node in ElementTree.fromstring(data).iter():
                    for attr, value in node.attrib.items():
                        if attr.endswith('href'):
                            self.assertTrue(value.startswith(('#', 'data:image/')))

    def test_one_cell_per_active_day_and_per_repo(self):
        history = [['2027-01-01T01:00:00Z', '2027-01-01T02:00:00Z'],
                   ['2027-01-02T00:00:00Z']]
        svg = render(history, {'Python': 2}, date(2027, 1, 2))
        self.assertEqual(svg.count('class="light"'), 2)
        self.assertEqual(svg.count('class="logo"'), 2)
        self.assertEqual(svg.count('class="bar"'), 4)
