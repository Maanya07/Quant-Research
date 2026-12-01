"""Tests that the environment is pinned (spec section 15). Run with:
    python -m unittest -v test_environment
"""

import ast
import importlib.metadata as md
import platform
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOCAL = {p.stem for p in ROOT.glob("*.py")}
# Not imported by name, but required at run time: pandas.read_excel / ExcelWriter use it.
INDIRECT = {"openpyxl"}


def third_party_imports() -> set[str]:
    mods = set()
    for f in ROOT.glob("*.py"):
        for node in ast.walk(ast.parse(f.read_text())):
            if isinstance(node, ast.Import):
                mods |= {a.name.split(".")[0] for a in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                mods.add(node.module.split(".")[0])
    return {m for m in mods if m not in sys.stdlib_module_names and m not in LOCAL}


def pins() -> dict[str, str]:
    out = {}
    for line in (ROOT / "requirements.txt").read_text().splitlines():
        line = line.split("#")[0].strip()
        if line:
            m = re.fullmatch(r"([A-Za-z0-9_.\-]+)==([A-Za-z0-9_.\-]+)", line)
            if not m:
                raise AssertionError(f"requirements.txt line is not an exact pin: {line!r}")
            out[m.group(1).lower()] = m.group(2)
    return out


class TestPinnedRequirements(unittest.TestCase):
    def test_every_imported_package_is_pinned_exactly(self):
        p = pins()
        for pkg in sorted(third_party_imports() | INDIRECT):
            self.assertIn(pkg, p, f"{pkg} is imported but not pinned in requirements.txt")

    def test_pins_match_the_installed_versions(self):
        for pkg, ver in pins().items():
            self.assertEqual(md.version(pkg), ver, f"{pkg}: installed {md.version(pkg)}, pinned {ver}")

    def test_readme_records_the_python_version(self):
        readme = (ROOT / "README.md").read_text()
        self.assertRegex(readme, r"Python \d+\.\d+\.\d+")
        self.assertIn(f"Python {platform.python_version()}", readme)


class TestReadmeRunInstructions(unittest.TestCase):
    """The README documents every entry point and every command-line flag (spec section 15)."""

    def test_every_script_and_flag_is_documented(self):
        readme = (ROOT / "README.md").read_text()
        for cmd in ("python merge_data.py", "python analysis.py", "python analysis.py --price-share-robust",
                    "python exploratory.py", "python -m unittest discover"):
            self.assertIn(cmd, readme)
        for script in ("merge_data.py", "analysis.py"):
            flags = set(re.findall(r'add_argument\("(--[a-z-]+)"', (ROOT / script).read_text()))
            self.assertTrue(flags)
            for flag in flags:
                self.assertIn(flag, readme, f"{script} {flag} is not documented in README.md")


if __name__ == "__main__":
    unittest.main()
