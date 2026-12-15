#!/usr/bin/env python3
"""Build a galaxy view (brain.html) from a folder of Markdown notes.

    python3 build.py [VAULT] [-o OUT] [--demo]

VAULT defaults to ./example-vault. OUT defaults to VAULT/brain.html.
Optional VAULT/brain.json: {"name": "Ada", "order": ["Projects", "Log"]}; "title" (default "Engram") names the page and the desktop app.
Also reports broken [[links]].
"""
import argparse, base64, json, pathlib, re

ENGINE = pathlib.Path(__file__).resolve().parent


def load(vault):
    notes = {}
    for f in sorted(vault.rglob("*.md")):
        rel = f.relative_to(vault)
        if f.name in ("CLAUDE.md", "README.md") or any(p.startswith(".") for p in rel.parts):
            continue
        text = f.read_text(encoding="utf-8")
        meta = {}
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if m:
            for line in m[1].splitlines():
                k, _, v = line.partition(":")
                meta[k.strip()] = v.strip().strip("[]")
            text = text[m.end():]
        folder = rel.parent.as_posix()
        notes[f.stem] = {"folder": "Core" if folder == "." else folder, "body": text.strip(), "meta": meta, "path": rel.as_posix()}
    return notes


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("vault", nargs="?", default=str(ENGINE / "example-vault"))
    ap.add_argument("-o", "--out")
    ap.add_argument("--demo", action="store_true", help="for a public demo: leave out the vault and engine paths")
    a = ap.parse_args()
    vault = pathlib.Path(a.vault).expanduser().resolve()
    out = pathlib.Path(a.out).expanduser() if a.out else vault / "brain.html"

    notes = load(vault)
    broken = []
    for name, n in notes.items():
        # `[[..]]` inside code spans is an example, not a link
        found = re.findall(r"\[\[([^\]|]+)", re.sub(r"`[^`]*`", "", n["body"]))
        broken += [(name, t) for t in found if t not in notes]
        n["links"] = sorted({t for t in found if t in notes and t != name})

    cfg_file = vault / "brain.json"
    cfg = json.loads(cfg_file.read_text(encoding="utf-8")) if cfg_file.exists() else {}
    cfg.setdefault("title", "Engram")
    # where the notes and the engine live, so the desktop app can save edits and rebuild
    if not a.demo:
        cfg["vault"], cfg["engine"] = str(vault), str(ENGINE)

    js = lambda v: json.dumps(v, ensure_ascii=False).replace("</", "<\\/")
    html = (ENGINE / "viewer.html").read_text(encoding="utf-8")
    # fonts and icon are inlined so brain.html stays a single offline file
    for tag, name in (("__GEIST__", "geist-latin"), ("__GEIST_MONO__", "geist-mono-latin")):
        html = html.replace(tag, base64.b64encode((ENGINE / "fonts" / f"{name}.woff2").read_bytes()).decode())
    icon = (ENGINE / "assets" / "icon.svg").read_text(encoding="utf-8")
    html = html.replace("__ICON_URI__", "data:image/svg+xml;base64," + base64.b64encode(icon.encode()).decode())
    html = html.replace("__TITLE__", cfg["title"].replace("&", "&amp;").replace("<", "&lt;"))
    html = html.replace("/*CONFIG*/{}", js(cfg)).replace("/*DATA*/{}", js(notes))
    out.write_text(html, encoding="utf-8")
    print(f"{len(notes)} notes, {sum(len(n['links']) for n in notes.values())} links, broken: {broken or 'none'} -> {out}")


if __name__ == "__main__":
    main()
