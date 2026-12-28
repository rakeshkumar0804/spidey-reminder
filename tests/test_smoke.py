"""Static smoke tests: every desktop module parses, and packaging inputs exist.

Does not import the GUI modules, so it runs without PyQt5 or Windows.
Run: python -m unittest discover -s tests
"""
import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULES = ["companion.py", "config.py", "overlay.py", "reminder_engine.py",
           "settings_dialog.py", "tray.py"]


class SmokeTest(unittest.TestCase):
    def test_modules_parse(self):
        for name in MODULES:
            source = (ROOT / name).read_text(encoding="utf-8")
            ast.parse(source, filename=name)

    def test_packaging_inputs_exist(self):
        for name in ["requirements.txt", "spiderman_hanging.png", "tray_icon.png"]:
            self.assertTrue((ROOT / name).exists(), f"missing {name}")


if __name__ == "__main__":
    unittest.main()
