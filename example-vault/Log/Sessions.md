---
tags: [history, sessions]
updated: 2026-12-10
---

# Sessions

One entry per Claude Code session, newest first, written automatically when a session ends
(a SessionEnd hook). Built from the transcript, not a model, so wording is rough.
Secrets and emails are blanked. Bigger milestones still go in [[Timeline]].

## 2026-12-10 09:12 · Garden Bot deep sleep
<!-- session example-2 -->
- Where: `garden-bot`, about 40 min
- Asked: why does the battery die in four days
- Result: The board never entered deep sleep because the radio stayed on. Turning it off between readings should give about three weeks.
- Files: `main.cpp`, `config.h`

## 2026-12-08 10:30 · Lighthouse highlight search
<!-- session example-1 -->
- Where: `lighthouse`, about 55 min
- Asked: make search across highlights faster
- Result: Added an index on highlight text; search on 5,000 highlights went from 900 ms to 40 ms.
- Files: `search.ts`, `db.ts`
