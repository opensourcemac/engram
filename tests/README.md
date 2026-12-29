# Tests

```bash
python3 -m unittest discover -s tests
```

Python 3.9+ and nothing to install. The viewer tests also need Node 20+; without it they are skipped.

Every test works in a temporary folder with made-up notes. Nothing touches your real `~/.claude` or your vault.

Tests for known bugs are marked `expectedFailure` (Python) or `todo` (Node), so the suite stays green. When you fix
one, remove its marker so it guards the fix. Python reminds you with an "unexpected success"; Node does not.
