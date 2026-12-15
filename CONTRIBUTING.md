# Contributing to Engram

Thanks for helping. Engram is small on purpose: one Python script (`build.py`) and one HTML file (`viewer.html`),
no build step, no dependencies beyond Python 3.

## Run it locally

```bash
git clone https://github.com/opensourcemac/engram.git
cd engram
python3 build.py              # builds example-vault/brain.html from Ada's example notes
open example-vault/brain.html
```

Edit `viewer.html`, run `python3 build.py` again and reload. For your own notes: `python3 build.py ~/my-brain`.

The Claude features (briefing, Ask, Chat, Inbox, page edits) only run when the page is published on claude.ai
(see the README). Opened from a file, they fall back quietly. To try them locally you can stand in for Claude in the
browser console, for example `samplerP = Promise.resolve(async p => ({text: "…"}))`.

## Ground rules

- **Keep it one file.** `brain.html` must stay a single offline page: no external requests except the ones the README
  lists (xterm.js for the experimental build bar).
- **Never write secrets.** Anything that writes notes (prompts, the session hook) must keep refusing passwords, keys,
  tokens, card and ID numbers.
- **Nothing is saved without the person seeing it**, except the small, undoable additions that auto-filing makes.
  New write paths need a preview and a way back.
- **Examples use the fictional vault.** Put no real person's notes in issues, screenshots or the example vault.
- **Plain words** in the interface and docs: short sentences, no jargon.

## Pull requests

1. One change per pull request, with a line on what it does and how you checked it.
2. Run `python3 build.py` and open the example: no console errors, the galaxy and brain views both draw.
3. If you change what the page sends to Claude or writes to disk, say so in the description.

## Reporting bugs

Open an issue with the bug template. Leave your notes out: describe the shape of the note that breaks it, or
reproduce it with the example vault. Security problems go to [SECURITY.md](SECURITY.md) instead.
