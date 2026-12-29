import json, unittest

from helpers import TempCase, load, run

log = load("tools/log_session.py", "log_session")


def msg(kind, text, ts="2026-12-10T09:00:00Z", **extra):
    return {"type": kind, "timestamp": ts, "message": {"content": text}, **extra}


class Clean(unittest.TestCase):
    def test_blanks_secrets_and_emails(self):
        # built from parts so that secret scanners don't flag this file
        for secret in ("sk-" + "a1" * 12, "xoxb-" + "1234567890ab", "AKIA" + "ABCD1234EFGH5678",
                       "eyJ" + "a" * 12 + "." + "b" * 12 + "." + "c" * 12, "4111" + "1" * 12, "f0" * 24):
            with self.subTest(secret[:6]):
                out = log.clean(f"use {secret} now", 200)
                self.assertNotIn(secret, out)
                self.assertIn("[hidden]", out)
        self.assertEqual(log.clean("mail ada@example.com today", 200), "mail [email] today")

    def test_drops_code_tags_and_markdown(self):
        self.assertEqual(log.clean("a <note>hidden</note> **b**\n```\ncode\n```\nc", 200), "a b c")

    def test_cuts_at_a_word(self):
        out = log.clean("one two three four", 10)
        self.assertEqual(out, "one two…")

    def test_ordinary_text_is_untouched(self):
        self.assertEqual(log.clean("Fix the 2026 build in 3 steps", 200), "Fix the 2026 build in 3 steps")


class Sessions(TempCase):
    def end(self, *lines, sid="s1", cwd="/code/lamp"):
        t = self.tmp / f"{sid}.jsonl"
        t.write_text("\n".join(x if isinstance(x, str) else json.dumps(x) for x in lines), encoding="utf-8")
        hook = {"session_id": sid, "transcript_path": str(t), "cwd": cwd}
        r = run("tools/log_session.py", "--vault", self.vault, stdin=json.dumps(hook))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((self.vault / ".log_session.err").exists())
        return self.read()

    def read(self):
        p = self.vault / "Log" / "Sessions.md"
        return p.read_text(encoding="utf-8") if p.exists() else ""

    def test_writes_an_entry_and_builds(self):
        edit = {"type": "tool_use", "name": "Edit", "input": {"file_path": "/code/lamp/main.py"}}
        text = self.end({"type": "custom-title", "customTitle": "Lamp work"}, msg("user", "Make it dim"),
                        msg("assistant", [{"type": "text", "text": "Done."}, edit], ts="2026-12-10T09:30:00Z"))
        for part in ("· Lamp work", "<!-- session s1 -->", "- Where: `lamp`, about 30 min", "- Asked: Make it dim",
                     "- Result: Done.", "- Files: `main.py`"):
            self.assertIn(part, text)
        self.assertTrue((self.vault / "brain.html").exists())

    def test_secrets_never_reach_the_note(self):
        key = "sk-" + "a1" * 12
        text = self.end(msg("user", f"my key is {key}"), msg("assistant", f"I saved {key}"))
        self.assertIn("[hidden]", text)
        self.assertNotIn(key, text)

    def test_a_resumed_session_replaces_its_entry(self):
        self.end(msg("user", "First ask"))
        text = self.end(msg("user", "First ask"), msg("user", "Second ask"))
        self.assertEqual(text.count("<!-- session s1 -->"), 1)
        self.assertIn("Second ask", text)

    def test_newest_first(self):
        self.end(msg("user", "Newer", ts="2026-12-12T09:00:00Z"), sid="new")
        text = self.end(msg("user", "Older", ts="2026-12-01T09:00:00Z"), sid="old")
        self.assertLess(text.index("session new"), text.index("session old"))

    def test_ignores_subagents_meta_and_bad_lines(self):
        text = self.end("not json", msg("user", "Real ask"), msg("user", "Side ask", isSidechain=True),
                        msg("user", "Meta ask", isMeta=True), msg("user", "<system>x</system>"))
        self.assertIn("Real ask", text)
        self.assertNotIn("Side ask", text)
        self.assertNotIn("Meta ask", text)

    def test_long_sessions_are_shortened(self):
        text = self.end(*[msg("user", f"ask number {i}") for i in range(6)])
        for part in ("ask number 0", "…3 more…", "ask number 4", "ask number 5"):
            self.assertIn(part, text)
        self.assertNotIn("ask number 2", text)

    def test_nothing_asked_writes_nothing(self):
        self.assertEqual(self.end(msg("assistant", "Hello")), "")

    def test_a_broken_hook_never_fails_the_session(self):
        r = run("tools/log_session.py", "--vault", self.vault, stdin="not json")
        self.assertEqual(r.returncode, 0)
        self.assertTrue((self.vault / ".log_session.err").exists())

    def test_a_missing_transcript_writes_nothing(self):
        hook = json.dumps({"session_id": "s", "transcript_path": str(self.tmp / "gone.jsonl")})
        self.assertEqual(run("tools/log_session.py", "--vault", self.vault, stdin=hook).returncode, 0)
        self.assertEqual(self.read(), "")


if __name__ == "__main__":
    unittest.main()
