"""Runs viewer.test.mjs with Node, so one command covers everything."""
import re, shutil, subprocess, unittest

from helpers import ROOT

NODE = shutil.which("node")


def major():
    return int(re.match(r"v(\d+)", subprocess.run([NODE, "--version"], capture_output=True, text=True).stdout)[1])


@unittest.skipUnless(NODE and major() >= 20, "needs Node 20+")
class Viewer(unittest.TestCase):
    def test_viewer(self):
        r = subprocess.run([NODE, "--test", str(ROOT / "tests" / "viewer.test.mjs")], capture_output=True, text=True,
                           encoding="utf-8", timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
