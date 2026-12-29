"""Shared bits for the tests: paths, a way to run the scripts, and a way to read a built page."""
import importlib.util, json, os, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(rel, name):
    """Import a script from the repo by path."""
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(rel, *args, home=None, stdin=""):
    env = dict(os.environ)
    if home:
        env["HOME"] = env["USERPROFILE"] = str(home)
    return subprocess.run([sys.executable, str(ROOT / rel), *map(str, args)], input=stdin,
                          capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)


def page_json(html, const):
    """The object assigned to `const NAME = {...}` in a built page."""
    start = html.index(f"const {const} = ") + len(f"const {const} = ")
    return json.JSONDecoder().raw_decode(html[start:])[0]


class TempCase(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = pathlib.Path(tmp.name).resolve()
        self.vault = self.tmp / "vault"
        self.vault.mkdir()

    def note(self, rel, text):
        p = self.vault / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p
