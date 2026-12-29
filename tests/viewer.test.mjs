// Tests the parts of viewer.html that read, compare and save notes. The page has no modules, so each function is
// lifted out of it by name and run with stand-ins for the desktop app and storage.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const LINES = readFileSync(new URL("../viewer.html", import.meta.url), "utf8").split("\n");

// the source of one top-level function or const: from its first line until it parses and no chained line follows
function source(name){
  const at = LINES.findIndex(l => new RegExp(`^(async function|function|const) ${name}\\b`).test(l));
  assert.notEqual(at, -1, `${name} is not in viewer.html`);
  for(let end = at + 1; end <= LINES.length; end++){
    const src = LINES.slice(at, end).join("\n");
    try { new Function(src); } catch { continue; }
    if(/^\s+\./.test(LINES[end] || "")) continue;
    return src;
  }
  assert.fail(`${name} never parses`);
}
function lift(names, env = {}){
  const src = names.map(source).join("\n");
  return new Function(...Object.keys(env), `${src}\nreturn {${names.join(", ")}};`)(...Object.values(env));
}

// ---------- markdown ----------
const md = lift(["esc", "joinLines", "inline", "markdown", "plain", "cut"]);

test("markdown: headings, lists, tasks, quotes and paragraphs", () => {
  assert.equal(md.markdown("# A\n\n- one\n- two"), "<h1>A</h1><ul><li>one</li><li>two</li></ul>");
  assert.equal(md.markdown("1. one\n2. two"), "<ol><li>one</li><li>two</li></ol>");
  assert.equal(md.markdown("- [x] done\n- [ ] open"), "<ul><li>☑ done</li><li>☐ open</li></ul>");
  assert.equal(md.markdown("first\nsecond"), "<p>first second</p>");
  assert.match(md.markdown("> said"), /^<blockquote>said\s*<\/blockquote>$/);
});
test("markdown: tables", () => {
  assert.equal(md.markdown("| a | b |\n|---|---|\n| 1 | 2 |"),
    "<table><tr><th>a</th><th>b</th></tr><tr><td>1</td><td>2</td></tr></table>");
});
test("inline: links, bold and code", () => {
  assert.equal(md.inline("[[Page]]"), '<a data-n="Page" tabindex="0">Page</a>');
  assert.equal(md.inline("[[Page|label]]"), '<a data-n="Page" tabindex="0">label</a>');
  assert.equal(md.inline("**b** `[[x]]`"), "<b>b</b> <code>[[x]]</code>");
  assert.match(md.inline("[a](https://example.com)"), /<a href="https:\/\/example\.com" target="_blank" rel="noopener">a<\/a>/);
});
test("inline: HTML in a note never becomes HTML on the page", () => {
  for(const s of ["<img src=x onerror=alert(1)>", "`<script>x</script>`", '[[a"onmouseover="x]]', "**<b onclick=x>**"]){
    const html = md.inline(s);
    assert.doesNotMatch(html, /<(img|script)|<b onclick/);
    assert.doesNotMatch(html, /"onmouseover="/);
  }
});
test("inline: only http and https links are clickable", () => {
  for(const u of ["javascript:alert(1)", "data:text/html,x", "file:///etc/passwd"]) assert.doesNotMatch(md.inline(`[a](${u})`), /<a /);
  assert.doesNotMatch(md.inline('[a](https://e.com"onclick="x)'), /"onclick="/);
});
test("plain and cut", () => {
  assert.equal(md.plain("- [x] **See** [[Page|this]] and [that](https://e.com)"), "See this and that");
  assert.equal(md.cut("abcdef", 4), "abc…");
  assert.equal(md.cut("abcd", 4), "abcd");
});

// ---------- links, dates, sessions, shell ----------
test("linksOf: known pages only, once, not itself, not in code", () => {
  const { linksOf } = lift(["linksOf"], { NOTES: { A: {}, B: {}, C: {} } });
  assert.deepEqual(linksOf("[[C]] [[B|x]] [[B]] [[A]] [[Gone]] `[[C]]`", "A"), ["B", "C"]);
});
test("parseWhen: ISO dates, short dates, ranges and rubbish", () => {
  const { parseWhen } = lift(["MONS", "parseWhen"]);
  const day = (y, m, d) => +new Date(y, m - 1, d, 12);
  assert.equal(parseWhen("2026-06-02"), day(2026, 6, 2));
  assert.equal(parseWhen("2 Jun", 2025), day(2025, 6, 2));
  assert.equal(parseWhen("3 to 5 March 2024"), day(2024, 3, 3));
  assert.equal(parseWhen("June 2024"), day(2024, 6, 1));
  for(const s of ["", undefined, "soon"]) assert.ok(Number.isNaN(parseWhen(s)));
});
test("sessionsOf splits on dated headings", () => {
  const { sessionsOf } = lift(["sessionsOf"]);
  const got = sessionsOf("# Sessions\n\n## 2026-12-10 09:12 · A\n- x\n\n## 2026-12-09 08:00 · B\n- y");
  assert.deepEqual(got.map(s => s.when), ["2026-12-10 09:12", "2026-12-09 08:00"]);
  assert.match(got[0].text, /- x/);
});
test("shq: a path can't break out of its quotes", () => {
  const { shq } = lift(["shq"]);
  assert.equal(shq("/a b"), "'/a b'");
  assert.equal(shq("it's; rm x"), "'it'\\''s; rm x'");
});

// ---------- diffs and the rule for saving without asking ----------
const diff = lift(["esc", "lineDiff", "diffHtml", "isSmall"]);

test("lineDiff: adds, removals, and both sides can be rebuilt from it", () => {
  assert.deepEqual(diff.lineDiff("a\nb", "a\nx\nb"), [["same", "a"], ["add", "x"], ["same", "b"]]);
  assert.deepEqual(diff.lineDiff("a\nb", "a"), [["same", "a"], ["del", "b"]]);
  const a = "1\n2\n3\n4\n5", b = "0\n2\n3\nfour\n5\n6", d = diff.lineDiff(a, b);
  assert.equal(d.filter(x => x[0] !== "add").map(x => x[1]).join("\n"), a);
  assert.equal(d.filter(x => x[0] !== "del").map(x => x[1]).join("\n"), b);
});
test("diffHtml escapes note text", () => {
  assert.doesNotMatch(diff.diffHtml([["add", "<img src=x>"]]), /<img/);
});
test("isSmall: only a few added lines on an existing page", () => {
  const ok = { added: 6, removed: 0 };
  assert.equal(diff.isSmall(ok), true);
  for(const c of [{ added: 7 }, { added: 0 }, { removed: 1 }, { new: true }, { skip: "x" }]) assert.equal(diff.isSmall({ ...ok, ...c }), false);
});

// ---------- saving ----------
const BASE = "# P\n- old line", TODAY = "2026-12-29";
function app(files, notes = { P: { path: "P.md", body: BASE, meta: {}, links: [] } }){
  const kept = {};
  const D = { fs: {
    readFile: async f => { if(!(f in files)) throw new Error("ENOENT"); return files[f]; },
    writeFile: async (f, t) => { files[f] = t; },
    exists: async f => f in files } };
  const env = { D, NOTES: notes, CFG: { vault: "/v/" }, EDITS_KEY: "k", today: () => TODAY,
    localStorage: { getItem: k => kept[k] ?? null, setItem: (k, v) => { kept[k] = v; } } };
  return { ...lift(["linksOf", "vaultPath", "saveErr", "writeNote", "writeNew"], env), files, notes, kept };
}

test("writeNote: saves the body, keeps frontmatter and sets updated", async () => {
  const a = app({ "/v/P.md": `---\ntags: [x]\nupdated: 2026-01-01\n---\n\n${BASE}\n` });
  assert.equal(await a.writeNote("P", BASE, BASE + "\n- new"), null);
  assert.equal(a.files["/v/P.md"], `---\ntags: [x]\nupdated: ${TODAY}\n---\n\n${BASE}\n- new\n`);
  assert.equal(a.notes.P.body, BASE + "\n- new");
  assert.equal(JSON.parse(a.kept.k).P.base, BASE);
});
test("writeNote: adds updated or frontmatter when missing", async () => {
  const a = app({ "/v/P.md": `---\ntags: [x]\n---\n${BASE}\n` });
  await a.writeNote("P", BASE, BASE);
  assert.match(a.files["/v/P.md"], /^---\ntags: \[x\]\nupdated: 2026-12-29\n---\n/);
  const b = app({ "/v/P.md": BASE + "\n" });
  await b.writeNote("P", BASE, BASE);
  assert.match(b.files["/v/P.md"], /^---\nupdated: 2026-12-29\n---\n/);
});
test("writeNote: refuses when the page changed inside the app", async () => {
  const a = app({ "/v/P.md": BASE });
  assert.match(await a.writeNote("P", "# P\n- something else", "x"), /changed meanwhile/);
  assert.equal(a.files["/v/P.md"], BASE);
});
test("writeNote: a failed read is reported and nothing changes", async () => {
  const a = app({});
  assert.match(await a.writeNote("P", BASE, "x"), /Couldn't save/);
  assert.equal(a.notes.P.body, BASE);
});
test("writeNew: makes a page, and never replaces one", async () => {
  const a = app({ "/v/Projects/Old.md": "keep" });
  assert.equal(await a.writeNew("New", "Projects", "# New"), null);
  assert.match(a.files["/v/Projects/New.md"], /# New\n$/);
  assert.match(await a.writeNew("Old", "Projects", "x"), /already there/);
  assert.equal(a.files["/v/Projects/Old.md"], "keep");
});
test("writeNew: a page name can't leave its folder", async () => {
  const a = app({});
  await a.writeNew("../../x", "Core", "x");
  assert.deepEqual(Object.keys(a.files), ["/v/..-..-x.md"]);
});

// ---------- known bug ----------
test("writeNote: keeps lines added to the file since the page was built", { todo: "it only compares with the copy inside the page" }, async () => {
  const a = app({ "/v/P.md": `${BASE}\n- added in Obsidian\n` });
  await a.writeNote("P", BASE, BASE + "\n- filed by the app");
  assert.match(a.files["/v/P.md"], /added in Obsidian/);
});
