import json, unittest

from helpers import ROOT, TempCase, page_json, run


class Build(TempCase):
    def build(self, *args):
        r = run("build.py", self.vault, *args)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.out = r.stdout
        return (self.vault / "brain.html").read_text(encoding="utf-8")

    def notes(self):
        return page_json(self.build(), "NOTES")

    def test_folder_body_and_path(self):
        self.note("Home.md", "# Home\n")
        self.note("Projects/Deep/Lamp.md", "# Lamp\n- a bulb\n")
        n = self.notes()
        self.assertEqual(n["Home"]["folder"], "Core")
        self.assertEqual(n["Lamp"]["folder"], "Projects/Deep")
        self.assertEqual(n["Lamp"]["path"], "Projects/Deep/Lamp.md")
        self.assertEqual(n["Lamp"]["body"], "# Lamp\n- a bulb")

    def test_frontmatter_is_split_from_the_body(self):
        self.note("A.md", "---\ntags: [x, y]\nupdated: 2026-01-02\n---\n\n# A\n")
        n = self.notes()["A"]
        self.assertEqual(n["meta"], {"tags": "x, y", "updated": "2026-01-02"})
        self.assertEqual(n["body"], "# A")

    def test_skips_hidden_folders_and_repo_files(self):
        for rel in ("Keep.md", "README.md", "CLAUDE.md", ".obsidian/Plugin.md", "Sub/.trash/Old.md"):
            self.note(rel, "# x\n")
        self.assertEqual(set(self.notes()), {"Keep"})

    def test_links(self):
        self.note("A.md", "[[B]] [[B|again]] [[A]] [[Gone]] `[[Example]]`\n")
        self.note("B.md", "# B\n")
        self.assertEqual(self.notes()["A"]["links"], ["B"])
        self.assertIn("('A', 'Gone')", self.out)
        self.assertNotIn("Example", self.out)

    def test_reports_no_broken_links(self):
        self.note("A.md", "[[B]]\n")
        self.note("B.md", "[[A]]\n")
        self.build()
        self.assertIn("2 notes, 2 links, broken: none", self.out)

    def test_a_note_cannot_close_the_script_tag(self):
        nasty = "</script><script>alert(1)</script>"
        self.note("A.md", nasty + "\n")
        html = self.build()
        self.assertNotIn(nasty, html)
        self.assertEqual(page_json(html, "NOTES")["A"]["body"], nasty)

    def test_title_is_escaped(self):
        self.note("A.md", "# A\n")
        self.note("brain.json", json.dumps({"title": "Tom & <b>Co"}))
        self.assertIn("<title>Tom &amp; &lt;b>Co</title>", self.build())

    def test_unicode_survives(self):
        self.note("Ångström.md", "# Ångström\n- blåbär 🫐 日本語\n")
        self.assertIn("blåbär 🫐 日本語", self.notes()["Ångström"]["body"])

    def test_config_has_paths_unless_demo(self):
        self.note("A.md", "# A\n")
        cfg = page_json(self.build(), "CFG")
        self.assertEqual((cfg["title"], cfg["vault"], cfg["engine"]), ("Engram", str(self.vault), str(ROOT)))
        html = self.build("--demo")
        self.assertNotIn("vault", page_json(html, "CFG"))
        self.assertNotIn(str(self.vault), html)

    def test_out_option(self):
        self.note("A.md", "# A\n")
        out = self.tmp / "elsewhere.html"
        self.assertEqual(run("build.py", self.vault, "-o", out).returncode, 0)
        self.assertTrue(out.exists())
        self.assertFalse((self.vault / "brain.html").exists())

    def test_empty_vault_builds(self):
        self.assertEqual(self.notes(), {})

    def test_every_placeholder_is_filled(self):
        self.note("A.md", "# A\n")
        html = self.build()
        for tag in ("__GEIST__", "__GEIST_MONO__", "__ICON_URI__", "__TITLE__", "/*DATA*/", "/*CONFIG*/"):
            self.assertNotIn(tag, html)

    def test_example_vault_has_no_broken_links(self):
        r = run("build.py", ROOT / "example-vault", "-o", self.tmp / "demo.html")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("broken: none", r.stdout)

    # ---------- known bugs ----------
    @unittest.expectedFailure
    def test_same_file_name_in_two_folders_keeps_both(self):
        """Notes are keyed by file name alone, so the second one silently replaces the first."""
        self.note("A/Notes.md", "alpha\n")
        self.note("B/Notes.md", "beta\n")
        bodies = {n["body"] for n in self.notes().values()}
        self.assertEqual(bodies, {"alpha", "beta"})

    @unittest.expectedFailure
    def test_heading_links_resolve_to_the_page(self):
        """Obsidian's [[Page#Heading]] is reported as broken and draws no link."""
        self.note("A.md", "[[B#Plans]]\n")
        self.note("B.md", "# B\n## Plans\n")
        self.assertEqual(self.notes()["A"]["links"], ["B"])


if __name__ == "__main__":
    unittest.main()
