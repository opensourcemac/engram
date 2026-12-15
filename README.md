<p align="center"><img src="assets/icon.svg" width="96" alt="Engram icon"></p>

<h1 align="center">Engram</h1>

<p align="center">Your second brain as a galaxy. Markdown notes in, one offline HTML file out.</p>

<p align="center"><sub><i>engram</i>: the trace a memory leaves in the brain.</sub></p>

<p align="center"><img src="assets/demo.gif" width="800" alt="Engram showing an example brain: a slowly turning galaxy of notes around a black hole, the time-travel slider replaying how the notes grew, a flight into one page, and the Home dashboard"></p>

---

Engram turns a folder of Markdown notes (an Obsidian vault works as is) into a single `brain.html`:
a slowly turning 3D galaxy where every bullet, table row and paragraph is a star, every page is a bright star
with its ideas around it, folders are constellations, and a black hole at the centre opens your dashboard.

It was built for a brain that Claude (Claude Code or claude.ai) reads and keeps up to date, but any notes work.

## Features

- **Galaxy view**: drag to orbit, scroll to zoom, click a star to read its page, click a group to fly into it.
- **Home dashboard**: page, idea and link counts, pages updated per day, ideas by group, most connected pages,
  recent activity and the newest session summaries.
- **Greeting**: "Since you were last here" lists pages that changed since your last visit, and their stars pulse.
  "Coming up" reads the `Needs attention` list in `Open Loops.md`.
- **Time travel**: press the clock and watch the galaxy grow from your first note to today. Stars are dated by
  `created:` frontmatter, dated table rows (like a timeline), dated `## YYYY-MM-DD` headings, and the pages that link to them.
- **Ask your brain**: type a question in the dashboard and press Enter. When the page is opened as a
  [claude.ai artifact](#ask-your-brain-on-claudeai), Claude answers from your notes, cites pages, and lights them up in the galaxy.
  Opened anywhere else, Ask shows the best-matching pages.
- **Session log** (optional): a Claude Code hook that adds a short summary of every session to `Log/Sessions.md`.
- **Offline and private**: no server, no tracking, no network requests. Fonts and data are inlined.

## Quick start

Needs Python 3.9+ and nothing else.

```bash
git clone https://github.com/Jackyg47/engram.git
```

```bash
cd engram && python3 build.py
```

```bash
open example-vault/brain.html
```

Build your own vault:

```bash
python3 build.py ~/path/to/your-vault
```

That writes `~/path/to/your-vault/brain.html`. Use `-o` to write it somewhere else.

## Writing notes for it

Plain Markdown with `[[wikilinks]]`, like Obsidian. A few conventions light up more features:

| What | Where | Used for |
|---|---|---|
| Folders | `Projects/Lighthouse.md` | Each folder is a group of stars |
| Frontmatter | `updated: 2026-12-10`, `created: 2026-02-01` | Dashboard charts, time travel |
| `Home.md` | vault root | The black hole at the centre |
| `Log/Timeline.md` | a table whose first column is a date (`2 Jun`, `2026-06-02`) | Dates the pages each row links to |
| `Me/Open Loops.md` | bullets under `## Needs attention` | "Coming up" in the greeting |
| `Log/Sessions.md` | `## 2026-12-10 09:12 · Title` sections | "Newest conversation summaries" |
| `brain.json` | vault root | `{"name": "Ada", "order": ["Me", "Projects"]}`: your name and the group order |

See [`example-vault`](example-vault) for a small vault that uses all of them.

## Using it with Claude Code

Tell Claude where the brain is, in `~/.claude/CLAUDE.md`:

```markdown
# Shared brain
My brain vault is at `~/my-brain/`. At the start of a session, read `Home.md` there and follow
`How Claude Uses This Brain.md`. After editing notes, run `python3 ~/engram/build.py ~/my-brain`.
```

### Log every session

Add a `SessionEnd` hook to `~/.claude/settings.json`:

```json
{
  "hooks": {
    "SessionEnd": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 -I ~/engram/tools/log_session.py --vault ~/my-brain 2>/dev/null || true",
            "timeout": 60
          }
        ]
      }
    ]
  }
}
```

When a session ends, the hook reads its transcript and adds the title, what you asked, how it ended and which
files changed to `Log/Sessions.md`, then rebuilds `brain.html`. It uses no model and costs nothing.
Strings that look like keys or tokens, and email addresses, are blanked before anything is written.

### Keep it current

A weekly scheduled task (Claude Code desktop or `/schedule`) can re-read your projects and update the notes.
A prompt that works well: *"Read Home.md and How Claude Uses This Brain.md in ~/my-brain. Check what changed this
week in my connected tools (GitHub, issue tracker, deployments) and in Log/Sessions.md. Update the project notes,
Open Loops and Timeline with only what a source shows, never store secrets, then rebuild brain.html."*

## Ask your brain on claude.ai

Ask uses the claude.ai artifact runtime, so Claude answers with the viewer's own Claude account and no API key.
Publish `brain.html` as a private artifact (for example by asking Claude Code with the artifacts connector to
publish it) and give it the `sample` and `desktop` capabilities. It then works on your phone in the Claude app too.

From the Claude desktop app, press **Install app** on the Home panel to get your brain as its own Mac or Windows app.
In the app, turn on the hotkey from the same place: **⌥⇧Space** (Alt+Shift+Space) brings it forward with the Ask box
ready, and pressing it again hides it.

Questions go to Claude's quick tier, its smallest and fastest model, so answers start almost at once and use as little of
your Claude usage as possible. Only the five best-matching pages and up to thirty matching lines are sent with each question.

## Privacy

Your notes never leave your machine unless you publish `brain.html` yourself. `brain.html` contains every note in
full, so share it only with people who may read all of them. `.gitignore` keeps built `brain.html` files out of git.

## Credits

- Fonts: [Geist and Geist Mono](https://github.com/vercel/geist-font) by Vercel, SIL Open Font License 1.1 (see [`fonts`](fonts)).

## License

[MIT](LICENSE)
