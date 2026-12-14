#!/usr/bin/env python3
"""SessionEnd hook: add a short summary of a Claude Code session to VAULT/Log/Sessions.md, then rebuild brain.html.

    python3 tools/log_session.py --vault ~/my-brain     (reads the hook's JSON on stdin)

The hook JSON carries session_id, transcript_path, cwd and reason.
No model call: the summary is built from the transcript (title, first asks, last reply, files changed).
Secrets and emails are blanked before anything is written. Never fails the session: errors go to tools/log_session.err.
"""
import argparse, datetime, json, pathlib, re, subprocess, sys

ENGINE = pathlib.Path(__file__).resolve().parent.parent
KEEP = 200

SECRET = re.compile(
    r"(sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|xox[abpr]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16}"
    r"|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]+|[A-Za-z0-9+/_-]{40,}|\b\d{12,19}\b)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def clean(s, n):
    s = re.sub(r"<[^>]{1,80}>.*?</[^>]{1,80}>", " ", s, flags=re.S)   # system/pasted blocks
    s = re.sub(r"```.*?```", " ", s, flags=re.S)
    s = re.sub(r"[*_`#>|\[\]]", "", s)
    s = SECRET.sub("[hidden]", EMAIL.sub("[email]", s))
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + "…"


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(c.get("text", "") for c in content or [] if isinstance(c, dict) and c.get("type") == "text")


def summarise(transcript, cwd):
    asks, replies, files, title, times = [], [], [], "", []
    for line in open(transcript, encoding="utf-8", errors="replace"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        t = d.get("type")
        if t == "custom-title":
            title = d.get("customTitle") or title
        if d.get("isSidechain") or t not in ("user", "assistant"):
            continue
        if d.get("timestamp"):
            times.append(d["timestamp"])
        content = (d.get("message") or {}).get("content")
        if t == "user" and not d.get("toolUseResult") and not d.get("isMeta"):
            s = text_of(content).strip()
            if s and not s.startswith(("<", "[Request interrupted", "Caveat:")) and "tool_result" not in str(content)[:40]:
                asks.append(s)
        if t == "assistant":
            s = text_of(content).strip()
            if s:
                replies.append(s)
            for c in content if isinstance(content, list) else []:
                if c.get("type") == "tool_use" and c.get("name") in ("Write", "Edit", "NotebookEdit"):
                    p = (c.get("input") or {}).get("file_path")
                    if p and p not in files:
                        files.append(p)
    if not asks:
        return None
    start = times[0] if times else datetime.datetime.now().isoformat()
    when = datetime.datetime.fromisoformat(start.replace("Z", "+00:00")).astimezone()
    mins = 0
    if len(times) > 1:
        a, b = (datetime.datetime.fromisoformat(x.replace("Z", "+00:00")) for x in (times[0], times[-1]))
        mins = round((b - a).total_seconds() / 60)
    names = list(dict.fromkeys(pathlib.Path(f).name for f in files))
    return {
        "when": when, "mins": mins, "title": clean(title or asks[0], 70),
        "asked": [clean(a, 160) for a in (asks if len(asks) <= 3 else [asks[0], f"…{len(asks) - 3} more…", asks[-2], asks[-1]])],
        "result": clean(next((r for r in reversed(replies) if len(r) > 150), replies[-1] if replies else ""), 320),
        "files": names[:8] + ([f"+{len(names) - 8} more"] if len(names) > 8 else []),
        "where": pathlib.Path(cwd or "").name or "?",
    }


def entry(sid, s):
    lines = [f"## {s['when']:%Y-%m-%d %H:%M} · {s['title']}", f"<!-- session {sid} -->"]
    lines.append(f"- Where: `{s['where']}`" + (f", about {s['mins']} min" if s["mins"] else ""))
    lines += [f"- Asked: {a}" for a in s["asked"] if a]
    if s["result"]:
        lines.append(f"- Result: {s['result']}")
    if s["files"]:
        lines.append("- Files: " + ", ".join(f"`{f}`" for f in s["files"]))
    return "\n".join(lines)


HEAD = """---
tags: [history, sessions]
updated: {today}
sources: [Claude Code session transcripts]
---

# Sessions

One entry per Claude Code session, newest first, written automatically when a session ends
(a SessionEnd hook). Built from the transcript, not a model, so wording is rough.
Secrets and emails are blanked. Bigger milestones still go in [[Timeline]].
"""


def main(vault):
    NOTE = vault / "Log" / "Sessions.md"
    hook = json.load(sys.stdin)
    sid, transcript = hook.get("session_id", ""), hook.get("transcript_path", "")
    if not sid or not transcript or not pathlib.Path(transcript).exists():
        return
    s = summarise(transcript, hook.get("cwd"))
    if not s:
        return
    old = NOTE.read_text(encoding="utf-8") if NOTE.exists() else ""
    blocks = [b for b in re.split(r"\n(?=## )", old) if b.startswith("## ")]
    blocks = [b.strip() for b in blocks if f"<!-- session {sid} -->" not in b]   # a resumed session replaces its entry
    blocks.insert(0, entry(sid, s))
    blocks.sort(key=lambda b: b[3:19], reverse=True)
    NOTE.parent.mkdir(exist_ok=True)
    NOTE.write_text(HEAD.format(today=datetime.date.today()) + "\n" + "\n\n".join(blocks[:KEEP]) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, "-I", str(ENGINE / "build.py"), str(vault)], capture_output=True, timeout=60)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", required=True)
    vault = pathlib.Path(ap.parse_args().vault).expanduser().resolve()
    try:
        main(vault)
    except Exception as e:  # a broken logger must never get in the way of ending a session
        (vault / ".log_session.err").write_text(f"{datetime.datetime.now()}: {e!r}\n", encoding="utf-8")
