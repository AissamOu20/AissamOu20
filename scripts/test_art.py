"""Run python -m unittest discover -s scripts from the repository root."""
from pathlib import Path
import json
import re
import unittest
from xml.etree import ElementTree

from art import PROJECTS
from identity import FONT, DISPLAY_NAME, wordmark


ROOT = Path(__file__).resolve().parents[1]


class ProfileTests(unittest.TestCase):
    def test_username(self):
        for char in FONT:
            self.assertIn('class="cell"', wordmark(char))
        self.assertNotEqual(wordmark("A"), wordmark("a"))
        self.assertIn(DISPLAY_NAME, (ROOT/'portrait.svg').read_text(encoding='utf8'))
        with self.assertRaises(ValueError):
            wordmark("invalid/login")

    def test_embedded_images(self):
        readme = (ROOT/'README.md').read_text(encoding='utf8')
        names = set(re.findall(r'\./([\w-]+\.svg)', readme))
        self.assertEqual(names, {p.name for p in ROOT.glob('*.svg')})
        for name in names:
            with self.subTest(name=name):
                self.assertIn('./still/'+name, readme)
                static = (ROOT/'still'/name).read_text(encoding='utf8')
                ElementTree.fromstring(static)
                self.assertNotIn('@keyframes', static)
                data = (ROOT/name).read_text(encoding='utf8')
                self.assertIn('prefers-reduced-motion', data)
                self.assertNotIn('<script', data)
                for node in ElementTree.fromstring(data).iter():
                    for attr, value in node.attrib.items():
                        if attr.endswith('href'):
                            self.assertTrue(value.startswith(('#', 'data:image/')))

    def test_project_links(self):
        readme = (ROOT/'README.md').read_text(encoding='utf8')
        self.assertEqual(re.findall(r'<a href="(.*?)">', readme),
                         ['https://github.com/AissamOu20/projet-ecommerce-bigdata'])
        for key, *_, link in PROJECTS:
            row = next(line for line in readme.splitlines() if f'./{key}.svg"' in line)
            self.assertEqual('<a href=' in row, bool(link))

    def test_logo_labels(self):
        logos = json.loads((ROOT/'scripts/logos.json').read_text(encoding='utf8'))
        for file in ROOT.glob('technologies*.svg'):
            root = ElementTree.parse(file)
            self.assertEqual(list(logos), [text.text for text in root.findall('.//{*}text')])
            self.assertEqual(len(logos), len(root.findall('.//{*}svg')))
