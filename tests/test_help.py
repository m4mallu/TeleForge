import ast
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'teleforge'))
from help_catalog import TOPICS, topic_path, GITHUB, BLOG, TELEGRAM

class TestHelp(unittest.TestCase):
    def test_all_pdfs_bundled(self):
        self.assertEqual(len(TOPICS), 9)
        for filename, title, detail in TOPICS:
            with self.subTest(filename=filename):
                self.assertTrue(title and detail)
                self.assertTrue(topic_path(filename).read_bytes().startswith(b'%PDF-'))

    def test_unknown_topic_rejected(self):
        with self.assertRaises(ValueError):
            topic_path('../main.py')

    def test_developer_links(self):
        self.assertEqual(GITHUB, 'https://github.com/m4mallu')
        self.assertEqual(BLOG, 'https://space4renjith.blogspot.com/')

    def test_telegram_channel_link(self):
        self.assertEqual(TELEGRAM, 'https://t.me/Alienprojectsofficial')
        source = (ROOT / 'teleforge/main.py').read_text()
        self.assertIn('href="{TELEGRAM}"', source)
        self.assertIn('Telegram: @Alienprojectsofficial', source)
        self.assertIn('links.setOpenExternalLinks(True)', source)

    def test_build_bundles_help(self):
        script = (ROOT / 'build-windows.ps1').read_text()
        self.assertIn(r'teleforge\help;help', script)
        self.assertIn('getting-started.pdf', script)
        source = (ROOT / 'teleforge/main.py').read_text()
        ast.parse(source)
        self.assertIn("self.button(header,'Help',self.show_help)", source)
        self.assertIn("self.button(header,'About',self.show_about)", source)
