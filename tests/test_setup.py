import json, re, unittest

from helpers import ROOT, TempCase, run


class Setup(TempCase):
    def setUp(self):
        super().setUp()
        self.home = self.tmp / "home"
        self.claude = self.home / ".claude"
        self.home.mkdir()

    def setup_py(self, *args, ok=True):
        r = run("setup.py", "--yes", "--no-open", "--name", "Ada", "--vault", self.vault, *args, home=self.home)
        if ok:
            self.assertEqual(r.returncode, 0, r.stderr)
        return r

    def uninstall(self):
        r = run("setup.py", "--uninstall", home=self.home)
        self.assertEqual(r.returncode, 0, r.stderr)

    def settings(self):
        return json.loads((self.claude / "settings.json").read_text(encoding="utf-8"))

    def write_settings(self, data):
        self.claude.mkdir(exist_ok=True)
        text = data if isinstance(data, str) else json.dumps(data)
        (self.claude / "settings.json").write_text(text, encoding="utf-8")

    def test_new_vault_gets_a_starter_brain(self):
        self.setup_py()
        for rel in ("Home.md", "How Claude Uses This Brain.md", "Me/Ada.md", "Me/Open Loops.md", "Log/Timeline.md",
                    "Log/Sessions.md", "brain.json", "brain.html"):
            self.assertTrue((self.vault / rel).exists(), rel)

    def test_starter_brain_has_no_broken_links(self):
        self.setup_py()
        self.assertIn("broken: none", run("build.py", self.vault).stdout)

    def test_existing_notes_are_not_changed(self):
        p = self.note("Mine.md", "# Mine\n")
        self.setup_py()
        self.assertEqual(p.read_text(encoding="utf-8"), "# Mine\n")

    def test_existing_brain_json_is_kept(self):
        self.note("Mine.md", "# Mine\n")
        p = self.note("brain.json", '{"name": "Grace"}')
        self.setup_py()
        self.assertEqual(p.read_text(encoding="utf-8"), '{"name": "Grace"}')

    def test_installs_block_hook_and_commands(self):
        self.setup_py()
        self.assertIn(str(self.vault), (self.claude / "CLAUDE.md").read_text(encoding="utf-8"))
        hook = self.settings()["hooks"]["SessionEnd"][0]["hooks"][0]
        self.assertIn("log_session.py", hook["command"])
        self.assertIn(str(self.vault), hook["command"])
        for name in ("engram-publish", "engram-autoupdate"):
            text = (self.claude / "commands" / f"{name}.md").read_text(encoding="utf-8")
            self.assertNotRegex(text, r"__(ENGINE|VAULT)__")
            self.assertIn(str(self.vault), text)

    def test_running_twice_changes_nothing(self):
        self.setup_py()
        before = [(self.claude / f).read_text(encoding="utf-8") for f in ("CLAUDE.md", "settings.json")]
        self.setup_py()
        after = [(self.claude / f).read_text(encoding="utf-8") for f in ("CLAUDE.md", "settings.json")]
        self.assertEqual(before, after)

    def test_moving_the_vault_updates_the_one_hook(self):
        self.setup_py()
        self.vault = self.tmp / "moved"
        self.setup_py()
        groups = self.settings()["hooks"]["SessionEnd"]
        self.assertEqual(len(groups), 1)
        self.assertIn("moved", groups[0]["hooks"][0]["command"])
        self.assertEqual((self.claude / "CLAUDE.md").read_text(encoding="utf-8").count("engram:start"), 1)

    def test_vault_path_with_spaces_and_a_quote(self):
        self.vault = self.tmp / "Ada's big brain"
        self.setup_py()
        import shlex
        words = shlex.split(self.settings()["hooks"]["SessionEnd"][0]["hooks"][0]["command"])
        self.assertIn(str(self.vault), words)

    def test_other_settings_survive_install_and_uninstall(self):
        mine = {"model": "x", "hooks": {"SessionEnd": [{"hooks": [{"type": "command", "command": "echo bye"}]}]}}
        self.write_settings(mine)
        (self.claude / "CLAUDE.md").write_text("# My rules\n\nBe kind.\n", encoding="utf-8")
        self.setup_py()
        self.assertEqual(len(self.settings()["hooks"]["SessionEnd"]), 2)
        self.assertEqual(json.loads((self.claude / "settings.json.engram-bak").read_text(encoding="utf-8")), mine)
        self.uninstall()
        self.assertEqual(self.settings(), mine)
        self.assertEqual((self.claude / "CLAUDE.md").read_text(encoding="utf-8"), "# My rules\n\nBe kind.\n")

    def test_uninstall_leaves_notes_and_removes_the_rest(self):
        self.setup_py()
        self.uninstall()
        self.assertTrue((self.vault / "Home.md").exists())
        self.assertEqual(self.settings(), {})
        self.assertEqual(list((self.claude / "commands").iterdir()), [])

    def test_uninstall_without_install(self):
        self.uninstall()

    def test_invalid_settings_are_left_alone(self):
        self.write_settings("{not json")
        self.assertNotEqual(self.setup_py(ok=False).returncode, 0)
        self.assertEqual((self.claude / "settings.json").read_text(encoding="utf-8"), "{not json")

    def test_no_claude_option(self):
        self.setup_py("--no-claude")
        self.assertFalse(self.claude.exists())
        self.assertTrue((self.vault / "brain.html").exists())

    def test_name_is_safe_as_a_file_name(self):
        r = run("setup.py", "--yes", "--no-open", "--no-claude", "--name", "../A/d:a", "--vault", self.vault, home=self.home)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.vault / "Me" / "..Ada.md").exists())

    # ---------- known bug ----------
    @unittest.expectedFailure
    def test_existing_vault_has_every_page_claude_is_told_to_read(self):
        """With existing notes the starter pages are skipped, but CLAUDE.md still says to read and follow them."""
        self.note("Mine.md", "# Mine\n")
        self.setup_py()
        block = (self.claude / "CLAUDE.md").read_text(encoding="utf-8")
        told = re.findall(r"`([^`/]+\.md)`", block)
        self.assertTrue(told)
        self.assertEqual([f for f in told if not (self.vault / f).exists()], [])


if __name__ == "__main__":
    unittest.main()
