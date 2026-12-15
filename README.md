<p align="center"><img src="assets/icon.svg" width="96" alt="Engram icon"></p>

<h1 align="center">Engram</h1>

<p align="center">Your second brain as a galaxy. Markdown notes in, one offline HTML file out.</p>

<p align="center"><sub><i>engram</i>: the trace a memory leaves in the brain.</sub></p>

<p align="center"><a href="https://opensourcemac.github.io/engram/"><b>Try the live demo →</b></a></p>

<p align="center"><a href="https://www.buymeacoffee.com/opensourcemac"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-FFDD00?style=flat&logo=buymeacoffee&logoColor=black" alt="Buy me a coffee"></a></p>

<p align="center"><img src="assets/demo.gif" width="800" alt="Engram showing an example brain: the opening intro, a turning galaxy of notes around a black hole that bends the starlight behind it, time travel replaying how the notes grew, the stars pouring into a rainbow brain with a spine, a page, and the Home dashboard"></p>

---

Engram turns a folder of Markdown notes (an Obsidian vault works as is) into a single `brain.html`:
a slowly turning 3D galaxy where every bullet, table row and paragraph is a star, every page is a bright star
with its ideas around it, folders are constellations, and a black hole at the centre opens your dashboard.

It was built for a brain that Claude (Claude Code or claude.ai) reads and keeps up to date, but any notes work.

## Features

- **Galaxy view**: drag to orbit, scroll to zoom, click a star to read its page, click a group to fly into it.
- **Brain view**: press **Brain** (or `B`) and the stars pour into the shape of a brain with a spine, lit in a rainbow from
  front to back, with signals climbing the spine and pathways firing across it. Each group takes a lobe, each page a patch of it. Press **Galaxy** to go back; Engram remembers your choice.
- **Inbox**: bring things into your brain without filing them yourself. Claude reads new Claude Code sessions
  (straight from `Log/Sessions.md` in the app), anything you paste (a claude.ai or ChatGPT chat, notes, an article)
  and your connected apps, then proposes up to four changes, including new pages. You check every line and save or
  skip each one.
  In the desktop app, Claude Code sessions file themselves: Engram checks `Sessions.md` once a minute, and when a
  session has ended a small addition to an existing page (new lines only, at most six) is saved at once and listed
  with an **Undo**; anything bigger waits in the Inbox. Untick **file automatically** to review everything yourself.
- **Home dashboard**: page, idea and link counts, pages updated per day, ideas by group, most connected pages,
  recent activity and the newest session summaries.
- **Greeting**: it greets you by the day and time and, on claude.ai or in the app, Claude types out a short briefing:
  what changed, recent sessions, something you learned and what needs doing next. "Coming up" reads the
  `Needs attention` list in `Open Loops.md`. Pages that changed since your last visit pulse in the galaxy.
- **Change a page with a prompt**: open any page and type what to add or remove ("add Pong to the list",
  "remove the lisso line"). Claude rewrites the page and shows exactly which lines change; nothing is saved until
  you press **Save**. Saving writes the Markdown file (frontmatter kept, `updated:` set to today) and needs the
  Engram desktop app with full access; elsewhere you can copy the new page instead.
- **Chat**: a conversation with your notes. Claude searches and opens pages itself, cites them, and helps you work
  things out. Tick **think** for a bigger model on harder questions.
- **Time travel**: press the clock and watch the galaxy grow from your first note to today. Stars are dated by
  `created:` frontmatter, dated table rows (like a timeline), dated `## YYYY-MM-DD` headings, and the pages that link to them.
- **Ask your brain**: type a question in the dashboard and press Enter. When the page is opened as a
  [claude.ai artifact](#ask-phone-and-mac-app), Claude answers from your notes, cites pages, and lights them up in the galaxy.
  Opened anywhere else, Ask shows the best-matching pages.
- **Build and fix (experimental)**: in the Mac app, type a task under "Coming up" and Claude Code opens in that
  project's folder, inside Engram, with the task already sent.
- **Mac app with a hotkey**: install it from the Claude desktop app as Engram, then press ⌥⇧Space anywhere to ask.
- **Session log** (optional): a Claude Code hook that adds a short summary of every session to `Log/Sessions.md`.
- **Offline and private**: no server, no tracking, no network requests. Fonts and data are inlined. (The one exception:
  the build bar loads its terminal, xterm.js, from jsDelivr the first time you use it in the Mac app.)

## Quick start

One command, on a Mac or Linux with Python 3.9+:

```bash
git clone https://github.com/opensourcemac/engram.git ~/engram && python3 ~/engram/setup.py
```

It asks three things, and Enter takes the suggestion each time: your first name, where your notes should live
(`~/Brain`, or your Obsidian vault), and whether to connect Claude Code. Then it opens your brain.

- **New folder**: you get a small starter brain to grow.
- **Existing notes**: used as they are. Nothing in them is changed.
- **Claude Code**: every session reads your brain and keeps it up to date as you work (new projects, releases,
  decisions), and each session is logged to `Log/Sessions.md`.

Two optional commands, typed in Claude Code:

| Command | What it does |
|---|---|
| `/engram-publish` | Your brain as a private claude.ai page with Ask, Chat and Inbox, and as a Mac app |
| `/engram-autoupdate` | A nightly task that files the day's work into your brain and refreshes the page |

Run setup again any time; it only changes what it added. `python3 ~/engram/setup.py --uninstall` removes it from
Claude Code and leaves your notes alone. Just want to look first? `python3 build.py` builds the example brain into
`example-vault/brain.html`.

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
| `brain.json` | vault root | `{"name": "Ada", "order": ["Me", "Projects"]}`: your name and the group order; add `"title"` to rename the page and app (default "Engram") |
| `brain.json` `"sources"` | `[{"label": "Linear issues", "server": "Linear", "tool": "list_issues", "input": {}}]` | Connected apps in the Inbox. `server` is the connector's name on claude.ai; the published page must also declare it (`capabilities: {mcp: {servers: [{server, tools}]}}`) |

See [`example-vault`](example-vault) for a small vault that uses all of them.

## What setup changes

Everything setup adds is marked so it can be found and removed again:

- `~/.claude/CLAUDE.md`: a block between `<!-- engram:start -->` and `<!-- engram:end -->` that tells Claude where
  your brain is and to keep it current. Anything else in the file is left as it is.
- `~/.claude/settings.json`: a `SessionEnd` hook that runs `tools/log_session.py`. Your other settings and hooks
  stay; the old file is kept as `settings.json.engram-bak`. When a session ends, the hook reads its transcript
  and adds the title, what you asked, how it ended and which files changed to `Log/Sessions.md`, then rebuilds
  `brain.html`. It uses no model and costs nothing, and strings that look like keys, tokens or email addresses
  are blanked first.
- `~/.claude/commands/`: `engram-publish.md` and `engram-autoupdate.md`.

Prefer to do it by hand? Add the block and the hook yourself; `setup.py` shows exactly what goes in each.

## Ask, phone and Mac app

Open `brain.html` from a file and you get the galaxy, time travel and search. Publish it as a private page on claude.ai
and three more things work, all on your own Claude account with no API key:

- **Ask your brain**: Claude answers questions from your notes.
- **Phone**: the same page opens in the Claude app on iPhone and Android.
- **Mac or Windows app**: install it from the Claude desktop app, with its own window, Dock icon and a global hotkey.

### 1. Publish it as a private claude.ai page

In [Claude Code](https://docs.claude.com/en/docs/claude-code), signed in with your claude.ai account and with the
Claude artifacts connector turned on, type:

```text
/engram-publish
```

(Without setup, run `claude "/publish ~/my-brain"` from the `engram` folder instead.)

It builds `brain.html`, publishes it as a private page called Engram (or your `"title"`), turns on what the page
needs (Claude, the desktop app, and any `"sources"`), and gives you the link. The page starts private: only you can
open it. Run it again after you change your notes and it updates the same page (it remembers the page in
`.engram-artifact.json` in your notes folder), or let `/engram-autoupdate` do it every night.

### 2. Ask it a question

Open the page, click **Home**, type a question in the box and press Enter. The first time, claude.ai asks
**Give this artifact access?**: choose **Allow use of Claude**. The answer streams in with links to the pages it used,
and **Show in the galaxy** flies to them.

The greeting's briefing, Ask and Chat all go to Claude's quick tier (Chat's **think** box switches to the default tier).
The briefing is written once per part of the day and replayed on reload. Questions go to Claude's quick tier, its smallest and fastest model, so answers start almost at once and use as little
of your Claude usage as possible. Only the five best-matching pages and up to thirty matching lines are sent with each question.

### 3. Install the Mac app

1. Open the page in the **Claude desktop app** (from the Artifacts list, or the artifact pane beside a chat).
2. Click **Install app** on the Home panel, or choose **Install as app** from the artifact's **⋯** menu, and confirm.
   The app is called **Engram** (set `"title"` in `brain.json` to change it) and uses the black-hole icon.
3. Open the app, click **Home**, then **Turn on ⌥⇧Space hotkey** and allow it.

Now **⌥⇧Space** (Alt+Shift+Space on Windows) brings Engram forward with the Ask box ready, from anywhere.
Press it again to hide it. The app always shows the latest version you published.

### 4. Build and fix from Engram (experimental)

Under **Coming up** there is a bar: type a task, pick the project, press Enter. In the Mac app this opens
[Claude Code](https://docs.claude.com/en/docs/claude-code) in that project's folder, in a terminal inside Engram, with
your task already sent. You approve its edits and commands there exactly as in a normal terminal. Hover an item under
Coming up and click **fix** to fill the bar with it. **Hide** keeps the session running; **End session** stops it.

Set it up once:

1. Install Claude Code: `npm install -g @anthropic-ai/claude-code` (sign in the first time it opens).
2. Clone the projects you want to work on, then list them in `brain.json`:

   ```json
   {"name": "Ada", "projects": {"Lighthouse": "~/code/lighthouse", "Garden Bot": "~/code/garden-bot"}}
   ```

   A key can be a page or a folder of your vault, so a Coming-up item that links to that page picks the right project.
3. The first time you press Enter, allow Engram **full access**. The Claude desktop app warns that this lets the app
   run programs and change files: Engram uses it only to start Claude Code in the folders you listed.

In a browser or on your phone nothing can run, so the same bar asks your brain instead.

## Privacy

Your notes never leave your machine unless you publish `brain.html` yourself. `brain.html` contains every note in
full, so share it only with people who may read all of them. `.gitignore` keeps built `brain.html` files out of git.

## Contributing

Issues and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). For security problems, see
[SECURITY.md](SECURITY.md). The [live demo](https://opensourcemac.github.io/engram/) is `docs/index.html`, built with
`python3 build.py --demo -o docs/index.html`.

## Credits

- Fonts: [Geist and Geist Mono](https://github.com/vercel/geist-font) by Vercel, SIL Open Font License 1.1 (see [`fonts`](fonts)).

## License

[MIT](LICENSE)

## Support

Engram is free and made for fun. If it's useful to you, you can [buy me a coffee](https://www.buymeacoffee.com/opensourcemac).
