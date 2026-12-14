# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=1.2,<2"]
# ///
"""vault-brain MCP server: give Claude a markdown vault (Obsidian or plain folder) as a second brain.

Config: VAULT_PATH env var (required). Everything else is a fixed convention:
  raw/inbox/            new captures land here
  raw/archive/          originals after filing
  wiki/, serving/       filed notes
  _system/denylist.txt  one term per line (# comments); writes containing a term are blocked
  private/              never read or written
  log.md                one line per change

Run:       uv run server/vault_brain.py            (uv reads the deps block above)
Self-test: uv run server/vault_brain.py --selftest
"""
import datetime as dt
import os
import re
import sys
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("vault-brain")

INBOX = "raw/inbox"
ARCHIVE = "raw/archive"
DENYLIST = "_system/denylist.txt"
BLOCKED = ("private/", ".git/", ".obsidian/", DENYLIST)
WRITABLE = ("raw/", "wiki/", "serving/", "now.md", "log.md")
FILE_TO = ("wiki/", "serving/")
REQUIRED_KEYS = ("type", "title", "description", "status", "updated")


def vault() -> Path:
    p = os.environ.get("VAULT_PATH", "").strip()
    if not p:
        raise ValueError("VAULT_PATH is not set. Point it at your vault folder.")
    root = Path(p).expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"VAULT_PATH is not a folder: {root}")
    return root


def resolve(rel: str) -> tuple[Path, str]:
    """Vault-relative path -> (absolute path, normalised rel). Rejects escapes and blocked areas."""
    root = vault()
    target = (root / rel.strip().lstrip("/")).resolve()
    try:
        norm = target.relative_to(root).as_posix()
    except ValueError:
        raise ValueError(f"outside the vault: {rel}")
    if norm == "." or any(norm == b.rstrip("/") or norm.startswith(b) for b in BLOCKED):
        raise ValueError(f"blocked path: {rel}")
    return target, norm


def denylist_hits(text: str) -> list[str]:
    f = vault() / DENYLIST
    if not f.exists():
        return []
    terms = [t.strip() for t in f.read_text().splitlines() if t.strip() and not t.startswith("#")]
    low = text.lower()
    return [t for t in terms if t.lower() in low]


def log(change: str) -> None:
    f = vault() / "log.md"
    if not f.exists():
        f.write_text("| Date | Change |\n|---|---|\n")
    with f.open("a") as fh:
        fh.write(f"| {dt.date.today()} | {change} |\n")


def notes(root: Path):
    """Visible notes under root. raw/archive/ is skipped unless root is inside it."""
    in_archive = root.relative_to(vault()).as_posix().startswith(ARCHIVE)
    for md in sorted(root.rglob("*.md")):
        rel = md.relative_to(vault()).as_posix()
        if any(rel.startswith(b) for b in BLOCKED) or (rel.startswith(ARCHIVE + "/") and not in_archive):
            continue
        yield md, rel


def links(text: str) -> list[str]:
    """[[wikilink]] targets, ignoring code spans and fenced blocks."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    return [m.strip() for m in re.findall(r"\[\[([^\]|#]+)", text)]


def frontmatter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    block = text[4:].split("\n---", 1)[0]
    return dict(re.findall(r"(?m)^([A-Za-z_-]+):\s*(.*)$", block))


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "note"


@mcp.tool()
def vault_read(path: str) -> str:
    """Read one note by vault-relative path, e.g. 'now.md' or 'wiki/tech/spark.md'."""
    target, _ = resolve(path)
    if not target.is_file():
        return f"not found: {path}"
    return target.read_text()


@mcp.tool()
def vault_list(folder: str = "") -> str:
    """List notes with their one-line descriptions. folder is vault-relative ('' = whole vault)."""
    root = resolve(folder)[0] if folder else vault()
    rows = [f"{rel}: {frontmatter(md.read_text()).get('description', '')}" for md, rel in notes(root)]
    return "\n".join(rows) or f"(no notes in {folder or 'the vault'})"


@mcp.tool()
def vault_search(query: str, folder: str = "") -> str:
    """Search notes: description matches first, then full-text matches. Case-insensitive."""
    root = resolve(folder)[0] if folder else vault()
    q = query.lower()
    desc, body = [], []
    for md, rel in notes(root):
        text = md.read_text()
        d = frontmatter(text).get("description", "")
        if q in d.lower() or q in rel.lower():
            desc.append(f"[desc] {rel}: {d}")
        elif q in text.lower():
            body.append(f"[body] {rel}")
    return "\n".join(desc + body) or f"no matches for '{query}'"


@mcp.tool()
def vault_capture(title: str, content: str, area: str = "general", description: str = "",
                  confidence: float = 0.8, sources: str = "chat") -> str:
    """Save a new note to raw/inbox/ with frontmatter. Blocked if it contains a denylist term.
    Use this for anything new; 'vault merge' files inbox notes later."""
    hits = denylist_hits(f"{title} {description} {content}")
    if hits:
        return f"BLOCKED: denylist terms {', '.join(hits[:5])}. Scrub and retry."
    today = dt.date.today().isoformat()
    target, rel = resolve(f"{INBOX}/{today}-{slug(title)}.md")
    if target.exists():
        return f"exists: {rel}. Pick another title."
    target.parent.mkdir(parents=True, exist_ok=True)
    fm = (f"---\ntype: Note\ntitle: {title}\ndescription: {description or title}\nstatus: inbox\n"
          f"area: {area}\nupdated: {today}\nconfidence: {confidence}\nsources: [{sources}]\n---\n")
    target.write_text(f"{fm}# {title}\n\n{content.strip()}\n")
    log(f"capture: {rel}")
    return f"saved: {rel}"


@mcp.tool()
def vault_write(path: str, content: str, append: bool = False) -> str:
    """Create, replace or append to a note under raw/, wiki/, serving/, or now.md / log.md.
    Blocked if the content contains a denylist term."""
    target, rel = resolve(path)
    if not any(rel == w or rel.startswith(w) for w in WRITABLE):
        return f"REJECTED: not writable. Allowed: {', '.join(WRITABLE)}"
    if not rel.endswith(".md"):
        return "REJECTED: only .md files"
    hits = denylist_hits(content)
    if hits:
        return f"BLOCKED: denylist terms {', '.join(hits[:5])}. Scrub and retry."
    target.parent.mkdir(parents=True, exist_ok=True)
    if append and target.exists():
        with target.open("a") as fh:
            fh.write(("" if content.startswith("\n") else "\n") + content)
    else:
        target.write_text(content)
    if rel != "log.md":
        log(f"{'append' if append else 'write'}: {rel}")
    return f"{'appended' if append else 'written'}: {rel}"


@mcp.tool()
def vault_file(inbox_note: str, dest: str) -> str:
    """File an inbox note, then move the original to raw/archive/. Used by 'vault merge'.
    dest = a folder under wiki/ or serving/ -> new note there (status active), or
    dest = an existing .md note there -> the inbox note's body is appended to it (dedupe)."""
    src, src_rel = resolve(inbox_note)
    if not src_rel.startswith(INBOX + "/") or not src.is_file():
        return f"REJECTED: not an inbox note: {inbox_note}"
    target, dest_rel = resolve(dest)
    if not any(dest_rel == f.rstrip("/") or dest_rel.startswith(f) for f in FILE_TO):
        return f"REJECTED: file only into {', '.join(FILE_TO)}"
    text = src.read_text()
    if dest_rel.endswith(".md"):
        if not target.is_file():
            return f"not found: {dest_rel}. Give a folder to create a new note."
        body = text.split("\n---\n", 1)[1] if text.startswith("---\n") else text
        body = re.sub(r"(?m)\A\s*# .*\n", "", body).strip()
        with target.open("a") as fh:
            fh.write(f"\n\n## Added {dt.date.today()}\n\n{body}\n")
        out_rel = dest_rel
    else:
        name = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", src.name)
        out = target / name
        out_rel = f"{dest_rel}/{name}"
        if out.exists():
            return f"exists: {out_rel}. Pass that note as dest to append instead."
        target.mkdir(parents=True, exist_ok=True)
        out.write_text(text.replace("\nstatus: inbox\n", "\nstatus: active\n", 1))
    arch, arch_rel = resolve(f"{ARCHIVE}/{src.name}")
    arch.parent.mkdir(parents=True, exist_ok=True)
    src.rename(arch)
    log(f"file: {src_rel} -> {out_rel}")
    return f"filed: {out_rel} (original in {arch_rel})"


@mcp.tool()
def vault_check() -> str:
    """Health check: note count, inbox backlog, notes missing frontmatter, broken [[wikilinks]], denylist leaks."""
    all_notes = list(notes(vault()))
    stems = {md.stem.lower() for md, _ in all_notes}
    inbox = [rel for _, rel in all_notes if rel.startswith(INBOX + "/")]
    missing, broken, leaks = [], [], []
    for md, rel in all_notes:
        if rel == "log.md":
            continue
        text = md.read_text()
        fm = frontmatter(text)
        if not rel.startswith("raw/") and any(k not in fm for k in REQUIRED_KEYS):
            missing.append(rel)
        for link in links(text):
            if Path(link).name.lower() not in stems:
                broken.append(f"{rel} -> {link}")
        if denylist_hits(text):
            leaks.append(rel)
    ok = not (missing or broken or leaks)
    out = [f"{'vault ok' if ok else 'vault has issues'}: {len(all_notes)} notes, {len(inbox)} in inbox"]
    for label, items in (("missing frontmatter", missing), ("broken links", broken), ("denylist hits", leaks)):
        if items:
            out.append(f"{label} ({len(items)}): " + "; ".join(items[:10]))
    return "\n".join(out)


def _selftest() -> None:
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    for d in ("raw/inbox", "wiki", "private", "_system"):
        (tmp / d).mkdir(parents=True)
    (tmp / "_system/denylist.txt").write_text("# secret terms\nacme corp\n")
    (tmp / "private/secret.md").write_text("hidden")
    (tmp / "now.md").write_text("---\ntype: Focus\ntitle: Now\ndescription: current focus\nstatus: active\nupdated: 2026-01-01\n---\n# Now\nSee [[spark-tips]].\n")
    os.environ["VAULT_PATH"] = str(tmp)

    def raises(fn, *a):
        try:
            fn(*a)
        except ValueError:
            return True
        return False

    assert raises(vault_read, "private/secret.md"), "private must be blocked"
    assert raises(vault_read, "../etc/passwd"), "escape must be blocked"
    assert raises(vault_read, "_system/denylist.txt"), "denylist must not be readable"
    assert "current focus" in vault_list()
    assert vault_capture("Leak", "works at Acme Corp", "work").startswith("BLOCKED")
    r = vault_capture("Spark tips", "Use AQE for skew.", "tech", "spark skew fixes")
    assert r.startswith("saved: raw/inbox/"), r
    inbox_rel = r.split("saved: ")[1]
    assert "[desc]" in vault_search("skew")
    assert "broken links (1)" in vault_check(), "[[spark-tips]] not filed yet"
    assert vault_write("_system/x.md", "x").startswith("REJECTED")
    assert vault_write("wiki/a.md", "acme corp").startswith("BLOCKED")
    assert raises(vault_file, inbox_rel, "private/")
    assert vault_file(inbox_rel, "wikifoo/").startswith("REJECTED")
    r = vault_file(inbox_rel, "wiki/tech")
    assert r.startswith("filed: wiki/tech/spark-tips.md"), r
    filed = (tmp / "wiki/tech/spark-tips.md").read_text()
    assert "status: active" in filed and not (tmp / inbox_rel).exists()
    assert (tmp / "raw/archive").is_dir()
    chk = vault_check()
    assert chk.startswith("vault ok"), chk
    (tmp / "wiki/bad.md").write_text("no frontmatter [[nowhere]]")
    chk = vault_check()
    assert "missing frontmatter (1)" in chk and "broken links (1)" in chk, chk
    r = vault_capture("Spark tips", "Broadcast small tables.", "tech", "more spark")
    r = vault_file(r.split("saved: ")[1], "wiki/tech/spark-tips.md")
    assert r.startswith("filed: wiki/tech/spark-tips.md"), r
    merged = (tmp / "wiki/tech/spark-tips.md").read_text()
    assert "Use AQE" in merged and "Broadcast small tables." in merged and merged.count("---\n") == 2
    assert "raw/archive" not in vault_search("spark"), "archive hidden from search"
    assert "raw/archive" in vault_list("raw/archive"), "archive listable on purpose"
    assert links("see `[[code]]` and [[real]]\n```\n[[fenced]]\n```") == ["real"]
    assert "capture:" in (tmp / "log.md").read_text()
    del os.environ["VAULT_PATH"]
    assert raises(vault_list), "missing VAULT_PATH must error"
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
    else:
        mcp.run()
