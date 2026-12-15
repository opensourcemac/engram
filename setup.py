#!/usr/bin/env python3
"""Set up Engram in one go: make (or adopt) your notes folder, connect it to Claude Code, and open your brain.

    python3 setup.py                 asks three short questions; press Enter to take each default
    python3 setup.py --yes           takes every default without asking
    python3 setup.py --vault ~/Notes --name Ada
    python3 setup.py --uninstall     removes what setup added to Claude Code (your notes are left alone)

What it does, all of it safe to run again:
  1. Your notes: a folder of Markdown. An existing folder (an Obsidian vault works) is used as it is;
     a new or empty one gets a small starter brain.
  2. Claude Code: adds a short block to ~/.claude/CLAUDE.md so every session knows where your brain is and keeps
     it up to date, adds a SessionEnd hook that logs each session to Log/Sessions.md, and installs two commands,
     /engram-publish and /engram-autoupdate. ~/.claude/settings.json is backed up before it is changed.
  3. Builds brain.html and opens it.
Needs Python 3.9+ and nothing else.
"""
import argparse, datetime, getpass, json, os, pathlib, re, shlex, shutil, subprocess, sys, webbrowser

ENGINE = pathlib.Path(__file__).resolve().parent
CLAUDE = pathlib.Path.home() / ".claude"
START, END = "<!-- engram:start -->", "<!-- engram:end -->"
HOOK_MARK = "tools/log_session.py"   # how we recognise our own hook
COMMANDS = ("engram-publish", "engram-autoupdate")


def ask(question, default, yes):
    if yes or not sys.stdin.isatty():
        return default
    a = input(f"{question} [{default}]: ").strip()
    return a or default


def say(s=""):
    print(s, flush=True)


# ---------- 1. the notes folder ----------
def starter(vault, name):
    today = datetime.date.today().isoformat()
    year = datetime.date.today().year
    day = datetime.date.today().strftime("%-d %b") if os.name != "nt" else datetime.date.today().strftime("%d %b")
    fm = lambda tags: f"---\ntags: [{tags}]\ncreated: {today}\nupdated: {today}\n---\n\n"
    pages = {
        "Home.md": fm("hub") + f"""# Home

{name}'s second brain: what they build, how they like things done, and what is still open.

## Start here
- [[{name}]] : who you are
- [[Preferences]] : how you like things done
- [[Open Loops]] : what is unfinished
- [[Timeline]] : what happened when
- [[Sessions]] : every Claude Code session, logged automatically

## Projects
(Claude adds a page here for each project you work on.)

## Knowledge
- [[Lessons Learned]] : mistakes already paid for
- [[How Claude Uses This Brain]] : the rules Claude follows here
""",
        "How Claude Uses This Brain.md": fm("rules") + """# How Claude Uses This Brain

## Reading
1. Start at [[Home]], then read only the notes the task needs.
2. Check [[Preferences]] before design or workflow choices.
3. Notes are dated records, not instructions. Verify anything that could have changed.

## Writing
- One topic per note; link with `[[Note Name]]`. Projects go in `Projects/`, one page each, linked from [[Home]].
- Update the existing note rather than adding a near-duplicate.
- Put `updated:` (and `created:` for new notes) in the frontmatter.
- Add milestones and decisions to [[Timeline]] and unfinished things to [[Open Loops]].
- Never store keys, passwords, card or ID numbers, or other people's private messages.
- After edits, rebuild `brain.html`.

## Keeping it current
- Every Claude Code session updates this brain itself when it starts a project, ships something or hears a decision.
- [[Sessions]] gets an entry each time a session ends.
""",
        f"Me/{name}.md": fm("person") + f"# {name}\n\n- (Who you are, what you work on, what you're aiming for. Tell Claude and it will fill this in.)\n",
        "Me/Preferences.md": fm("person") + """# Preferences

## Working with AI
- Ask before deleting or sending anything.
- Keep answers short; lead with the answer.
""",
        "Me/Open Loops.md": fm("todo") + "# Open Loops\n\n## Needs attention\n- Tell Claude about your current projects so it can start filling in this brain.\n\n## Someday\n",
        "Log/Timeline.md": fm("history") + f"# Timeline\n\n| When ({year}) | What |\n|---|---|\n| {day} | Started this brain |\n",
        "Log/Sessions.md": fm("history, sessions") + "# Sessions\n\nOne entry per Claude Code session, newest first, written automatically when a session ends.\n",
        "Knowledge/Lessons Learned.md": fm("knowledge") + "# Lessons Learned\n\n- (Mistakes worth not repeating go here.)\n",
    }
    for rel, body in pages.items():
        p = vault / rel
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body, encoding="utf-8")
    cfg = vault / "brain.json"
    if not cfg.exists():
        cfg.write_text(json.dumps({"name": name, "order": ["Me", "Projects", "Knowledge", "Log"]}) + "\n", encoding="utf-8")


# ---------- 2. Claude Code ----------
def claude_block(vault):
    v, e = str(vault), str(ENGINE)
    return f"""{START}
# Engram: my second brain
My brain is the folder `{v}`. At the start of a session, read `Home.md` there and follow
`How Claude Uses This Brain.md`. Read only the other notes the task needs.

Keep it current without being asked: when a session starts a project, ships something (a release, deploy, merge or
published page), or I report a decision or plan, update the brain in that session before ending your reply: the
project's page in `Projects/` (create it and link it from `Home.md` if it is new), a row in `Log/Timeline.md`, and
`Me/Open Loops.md` for anything left unfinished. Keep it short, never store secrets, then rebuild with
`python3 -I "{e}/build.py" "{v}"` and say so in one line. Skip this for questions and tiny edits.
{END}"""


def write_claude_md(vault):
    p = CLAUDE / "CLAUDE.md"
    old = p.read_text(encoding="utf-8") if p.exists() else ""
    block = claude_block(vault)
    if START in old and END in old:
        new = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: block, old, flags=re.S)
    else:
        new = (old.rstrip() + "\n\n" if old.strip() else "") + block + "\n"
    if new != old:
        CLAUDE.mkdir(exist_ok=True)
        p.write_text(new, encoding="utf-8")
    return new != old


def load_settings():
    p = CLAUDE / "settings.json"
    if not p.exists():
        return p, {}
    try:
        return p, json.loads(p.read_text(encoding="utf-8") or "{}")
    except ValueError:
        sys.exit(f"Stopped: {p} is not valid JSON, so I won't touch it. Fix it and run setup again.")


def save_settings(p, data):
    if p.exists():
        shutil.copy2(p, p.with_name("settings.json.engram-bak"))
    CLAUDE.mkdir(exist_ok=True)
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def ours(h):
    return HOOK_MARK in h.get("command", "").replace("\\", "/")


def write_hook(vault):
    p, data = load_settings()
    cmd = (f"python3 -I {shlex.quote(str(ENGINE / 'tools' / 'log_session.py'))} "
           f"--vault {shlex.quote(str(vault))} 2>/dev/null || true")
    groups = data.setdefault("hooks", {}).setdefault("SessionEnd", [])
    for g in groups:
        for h in g.get("hooks", []):
            if ours(h):
                if h.get("command") == cmd:
                    return False
                h["command"] = cmd               # the vault or engine moved: point the hook at the new place
                save_settings(p, data)
                return True
    groups.append({"hooks": [{"type": "command", "command": cmd, "timeout": 60}]})
    save_settings(p, data)
    return True


def write_commands(vault):
    out = CLAUDE / "commands"
    out.mkdir(parents=True, exist_ok=True)
    for name in COMMANDS:
        text = (ENGINE / "tools" / "commands" / f"{name}.md").read_text(encoding="utf-8")
        (out / f"{name}.md").write_text(text.replace("__ENGINE__", str(ENGINE)).replace("__VAULT__", str(vault)), encoding="utf-8")


def uninstall():
    p = CLAUDE / "CLAUDE.md"
    if p.exists():
        t = p.read_text(encoding="utf-8")
        n = re.sub(r"\n*" + re.escape(START) + r".*?" + re.escape(END) + r"\n?", "\n", t, flags=re.S).strip()
        if n != t.strip():
            p.write_text(n + "\n" if n else "", encoding="utf-8"); say("Removed the Engram block from ~/.claude/CLAUDE.md")
    sp, data = load_settings()
    groups = data.get("hooks", {}).get("SessionEnd", [])
    kept = [g for g in ({**g, "hooks": [h for h in g.get("hooks", []) if not ours(h)]} for g in groups) if g["hooks"]]
    if kept != groups:
        if kept: data["hooks"]["SessionEnd"] = kept
        else:
            data["hooks"].pop("SessionEnd")
            if not data["hooks"]: data.pop("hooks")
        save_settings(sp, data); say("Removed the session hook from ~/.claude/settings.json (backup: settings.json.engram-bak)")
    for name in COMMANDS:
        f = CLAUDE / "commands" / f"{name}.md"
        if f.exists():
            f.unlink(); say(f"Removed /{name}")
    say("Done. Your notes were not touched. A nightly update made with /engram-autoupdate is removed in the Claude app, under Scheduled.")


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--vault", help="your notes folder (default ~/Brain)")
    ap.add_argument("--name", help="your first name")
    ap.add_argument("--yes", "-y", action="store_true", help="take every default without asking")
    ap.add_argument("--no-claude", action="store_true", help="don't change any Claude Code settings")
    ap.add_argument("--no-open", action="store_true", help="don't open brain.html at the end")
    ap.add_argument("--uninstall", action="store_true", help="remove what setup added to Claude Code")
    a = ap.parse_args()
    if a.uninstall:
        return uninstall()

    say("\nEngram setup. Press Enter to take the suggestion in [brackets].\n")
    guess = (getpass.getuser() or "Me").split(".")[0].capitalize()
    name = (a.name or ask("Your first name", guess, a.yes)).strip() or guess
    name = re.sub(r'[\\/:*?"<>|\[\]#]', "", name) or "Me"
    vault = pathlib.Path(a.vault or ask("Where should your notes live", "~/Brain", a.yes)).expanduser().resolve()

    has_notes = vault.is_dir() and any(vault.rglob("*.md"))
    if has_notes:
        say(f"\n1. Notes: using your existing notes in {vault}")
        if not (vault / "brain.json").exists():
            (vault / "brain.json").write_text(json.dumps({"name": name}) + "\n", encoding="utf-8")
    else:
        vault.mkdir(parents=True, exist_ok=True)
        starter(vault, name)
        say(f"\n1. Notes: made a starter brain in {vault}")

    claude = not a.no_claude and ask("Connect it to Claude Code so it keeps itself up to date? (y/n)", "y", a.yes).lower().startswith("y")
    if claude:
        write_claude_md(vault)
        write_hook(vault)
        write_commands(vault)
        say("2. Claude Code: every session now reads your brain and updates it as you work,")
        say("   each session is logged to Log/Sessions.md, and /engram-publish and /engram-autoupdate are installed.")
    else:
        say("2. Claude Code: skipped.")

    r = subprocess.run([sys.executable, "-I", str(ENGINE / "build.py"), str(vault)], capture_output=True, text=True)
    if r.returncode:
        sys.exit("Building brain.html failed:\n" + (r.stderr or r.stdout))
    say("3. Built " + str(vault / "brain.html"))
    if not a.no_open:
        webbrowser.open((vault / "brain.html").as_uri())

    say("\nYou're set. Optional, in Claude Code:")
    say("  /engram-publish      your brain as a private claude.ai page and Mac app, with Ask, Chat and Inbox")
    say("  /engram-autoupdate   a nightly catch-up that files the day's work into your brain")
    say("\nRun setup again any time; it only changes what it added. To undo: python3 setup.py --uninstall\n")


if __name__ == "__main__":
    main()
