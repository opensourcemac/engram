---
description: Publish your Engram brain as a private claude.ai page and Mac app (Ask, Chat, Inbox), or update it
---

Publish the Engram brain in `__VAULT__` as a private claude.ai page. The engine is `__ENGINE__`.

Use the claude.ai artifacts tools (publish_files, get_artifact, read_declaration, declare_capabilities). If they are
not available, stop and say: "Turn on the Claude artifacts connector in Claude Code (signed in with a claude.ai
account), then run /engram-publish again."

1. Build: `python3 -I "__ENGINE__/build.py" "__VAULT__"`. Stop and show the error if it fails.
2. Read `__VAULT__/brain.json`: its `"title"` (default "Engram") and its `"sources"` list, if any.
3. If the tool cannot attach files from `__VAULT__`, copy `brain.html` to `~/.engram-publish/index.html` and publish
   that copy instead. Never copy it into a git repository.
4. Look for `__VAULT__/.engram-artifact.json`.
   - **It exists** (`{"slug": "..."}`): get_artifact for the slug gives its live version and read value; republish
     with publish_files (slug, base_version, `index.html`, and shared_live when the read value is users, org or
     public). Keep the title and icon.
   - **It doesn't**: publish a new artifact with publish_files, the title from step 2, icon "Orbit", and the file as
     `index.html`. Write `{"slug": "<new slug>"}` to `__VAULT__/.engram-artifact.json`.
5. Make the declaration match: read_declaration, then, if it differs, declare_capabilities with
   `{"sample": {}, "desktop": {}}`, plus `"mcp": {"servers": [{"server": S.server, "tools": [S.tool]}, ...]}` from
   every entry S in `"sources"` (merge entries that share a server).
6. Reply with the page's link and three short lines:
   - Open it and press Home. The first time, choose **Allow use of Claude**.
   - For the Mac app: open the page in the Claude desktop app and click **Install app**.
   - Run /engram-publish again whenever you want the page to show your latest notes, or set up /engram-autoupdate.

Never make the page public or share it: it holds every note in full and starts private to its owner.
