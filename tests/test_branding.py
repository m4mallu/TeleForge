"""Source-level checks for icon packaging; native Windows rendering is separate."""
import struct
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class TestBranding(unittest.TestCase):
    def test_icon_frames(self):
        data = (ROOT / 'teleforge/assets/teleforge.ico').read_bytes()
        reserved, kind, count = struct.unpack_from('<HHH', data)
        self.assertEqual((reserved, kind), (0, 1))
        sizes = set()
        for i in range(count):
            w, h, _, _, _, bits, length, offset = struct.unpack_from('<BBBBHHII', data, 6 + i*16)
            w, h = w or 256, h or 256
            self.assertEqual(w, h)
            self.assertEqual(bits, 32)
            self.assertLessEqual(offset + length, len(data))
            self.assertEqual(data[offset:offset+8], b'\x89PNG\r\n\x1a\n')
            self.assertEqual(struct.unpack_from('>II', data, offset+16), (w, h))
            sizes.add(w)
        self.assertEqual(sizes, {16, 20, 24, 32, 40, 48, 64, 128, 256})
    def test_build_icon_integration(self):
        script = (ROOT / 'build-windows.ps1').read_text()
        self.assertIn(r"'--icon','teleforge\assets\teleforge.ico'", script)
        self.assertIn(r"'--add-data','teleforge\assets\teleforge.ico;assets'", script)
        main = (ROOT / 'teleforge/main.py').read_text()
        self.assertIn("app.setWindowIcon(icon)", main)
        self.assertIn("w.setWindowIcon(icon)", main)
    def test_installer_icon_integration(self):
        setup = (ROOT / 'installer/TeleForge.iss').read_text()
        self.assertIn(r'SetupIconFile=..\teleforge\assets\teleforge.ico', setup)
        self.assertIn(r'UninstallDisplayIcon={app}\TeleForge.exe', setup)
        self.assertEqual(setup.count(r'IconFilename: "{app}\TeleForge.exe"'), 3)
        self.assertEqual(setup.count('AppUserModelID: "TeleForge.M4Mallu"'), 2)
