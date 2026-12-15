---
description: Build a vault's brain.html and publish it as a private claude.ai page (Ask, Chat, Inbox, phone, Mac app)
argument-hint: "[path to your notes, e.g. ~/my-brain]"
---

Publish an Engram brain as a private claude.ai page. The vault is: $ARGUMENTS (if empty, ask for the folder of notes).

Use the claude.ai artifacts tools (publish_files, get_artifact, read_declaration, declare_capabilities). If they are
not available, stop and say: "Turn on the Claude artifacts connector in Claude Code (claude.ai account), then run
/publish again."

1. Build: `python3 -I build.py "<vault>"` in this folder. Stop and show the error if it fails. Note any broken links
   it reports, but carry on.
2. Read `<vault>/brain.json` if there is one: its `"title"` (default "Engram") and its `"sources"` list.
3. If the tool cannot attach files from the vault's folder, copy `<vault>/brain.html` to a folder it can attach
   (for example `~/.engram-publish/index.html`) and publish that copy.
4. Look for `<vault>/.engram-artifact.json`.
   - **It exists** (`{"slug": "..."}`): call get_artifact for the slug to get its live version and read value, then
     republish with publish_files (slug, base_version, files: `index.html` from the built file, shared_live when the
     read value is users, org or public). Keep the title and icon.
   - **It doesn't**: publish a new artifact with publish_files, title from step 2, icon "Orbit", files `index.html`.
     Then write `{"slug": "<new slug>"}` to `<vault>/.engram-artifact.json`.
5. Make the declaration match: call read_declaration, then, if it differs, declare_capabilities with
   `{"sample": {}, "desktop": {}}`, plus `"mcp": {"servers": [{"server": S.server, "tools": [S.tool]}, ...]}` built
   from every entry S in `"sources"` (merge entries that share a server). Declare before the next publish if you
   republish again in this run.
6. Reply with the page's link and three short lines:
   - Open it and press Home. The first time, choose **Allow use of Claude**.
   - To get the Mac app: open the page in the Claude desktop app and click **Install app**.
   - Run `/publish <vault>` again after you change your notes; it updates the same page.

Never make the page public or share it: it holds every note in full and starts private to the owner.
