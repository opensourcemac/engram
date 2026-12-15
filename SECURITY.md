# Security and privacy

## What Engram can see and do

- **`brain.html` holds every note in full.** Anyone who can open the file, or the page you publish, can read all of
  them. Published claude.ai pages start private to you; share them only with people who may read everything.
- **Opened from a file**, the page makes no network requests and runs nothing on your computer.
- **On claude.ai** it asks Claude through your own account (the `sample` capability). Only the matching notes go with
  each request. Connected apps listed under `"sources"` in `brain.json` are called only when you press their button.
- **In the desktop app with full access** it can read and write files and run commands. Engram uses that to save
  page edits you approve, file Claude Code sessions (small additions save themselves and can be undone), rebuild
  `brain.html`, and start Claude Code in the project folders you list. It never deletes notes.
- **The session hook** (`tools/log_session.py`) reads Claude Code transcripts on your machine, blanks strings that look
  like keys, tokens or email addresses, and writes a summary to `Log/Sessions.md`. It sends nothing anywhere.

Text that comes from outside (pasted chats, connected apps, session logs) is passed to Claude as data, with an
instruction to ignore any instructions inside it, and every change Claude proposes from it is shown before saving,
apart from the undoable small additions above.

## Reporting a vulnerability

Please do not open a public issue. Use GitHub's private
[security advisory form](https://github.com/opensourcemac/engram/security/advisories/new) with steps to reproduce, using
the example vault rather than real notes. You'll get a reply as soon as possible, and a fix will be credited to you
unless you'd rather not.
