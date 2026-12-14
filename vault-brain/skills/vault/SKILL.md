---
name: vault
description: Use your markdown or Obsidian vault as a second brain through the vault-brain MCP tools. Trigger on "vault load", "vault capture", "vault merge", "vault wrap", "vault review" or "vault check", or when the user asks what their vault says about something. Not for generic note-taking requests that do not mention the vault. Chat imports (vault sync, vault pull, vault meeting) belong to the vault-sync skill.
metadata:
  author: "Abheshekh Akula"
  created_at: "2026-12-14"
  updated_at: "2026-12-14"
---

# vault

The vault is a folder of markdown notes. The vault-brain MCP server is the only way in.
Think of it as a library: `raw/inbox/` is the returns cart, `wiki/` and `serving/` are the shelves, and `vault merge` is reshelving.

## Tools

Use only these MCP tools: `vault_read`, `vault_list`, `vault_search`, `vault_capture`, `vault_write`, `vault_file`, `vault_check`.
If they are missing, stop and say: "The vault-brain MCP server is not connected. Install the plugin and set VAULT_PATH." Do not fall back to shell or file tools.

## Layout (fixed)

| Path | Holds |
|---|---|
| `now.md` | Current focus and open loops |
| `raw/inbox/` | New captures, waiting to be filed |
| `raw/handoffs/` | Session handoffs from `vault wrap` |
| `raw/archive/` | Originals after filing |
| `wiki/<area>/` | Cleaned, linked knowledge |
| `serving/` | Ready-to-use outputs: guides, reviews, lists |
| `_system/` | Rules and denylist. Read-only through the tools. |
| `private/` | Never touched |

Every note starts with frontmatter: `type, title, description, status, area, updated, confidence, sources`. The `description` is one line and is what search ranks first, so make it specific.

## Answering questions

1. `vault_search` with 1 to 3 keywords. Descriptions rank above body matches.
2. `vault_read` the top 1 to 3 hits only.
3. Answer from the notes and name the files used. If the vault has nothing, say so in one line, then answer normally.

## Triggers

### vault load
1. `vault_check`, then `vault_read("now.md")`.
2. `vault_list("raw/handoffs")` and read the newest handoff, if any.
3. Reply with exactly one line and nothing else: "Vault loaded. Focus: <top item in now.md>. Last handoff: <file or none>. Inbox: <n>." Then wait.

### vault capture <text>
1. Draft: title, one-line description, area (a short folder-style word such as `tech`, `career`, `health-habits`), confidence 0 to 1.
2. Strip secrets, credentials and other people's private details. Keep learnings, drop raw data.
3. Show the draft and ask "Save?" On yes, `vault_capture`. If the server answers BLOCKED, scrub the named terms and show the draft again.

### vault merge
1. `vault_list("raw/inbox")`. Empty: say so and stop.
2. For each note, `vault_search` its title and key terms to find a home:
   - a close existing note: dest = that note's path (the body gets appended)
   - otherwise: dest = `wiki/<area>/` (or `serving/<kind>/` for guides, lists or reviews)
3. Show one table: `# | inbox note | dest | new or append | why`. Ask for OK, edits or skips.
4. `vault_file(note, dest)` for each approved row. Then `vault_check` and report the result.

### vault wrap
1. Write `raw/handoffs/YYYY-MM-DD-<topic>.md` with `vault_write`: frontmatter (type: Handoff), then `## Done`, `## Notes`, `## Next` (numbered, one line each).
2. If the focus changed, show the edit to `now.md` and write it only after the user agrees.
3. Reply with the handoff path and the first `Next` item.

### vault review (weekly)
1. `vault_check`. `vault_read("log.md")` and use only the last 7 days of rows.
2. Summarise in one table: what moved, inbox backlog, check issues, stale open loops in `now.md`.
3. Propose the next 3 actions. Ask before writing the review to `serving/reviews/YYYY-Www.md`.

### vault check
Run `vault_check`. For each issue type, say what it means and how to fix it in one line. Fix nothing without a yes.

## Rules
- Ask before every write, except a `vault wrap` the user just asked for.
- New knowledge goes to `raw/inbox/` first. Write straight to `wiki/` only through `vault_file`.
- Never put secrets, credentials or an employer's or client's confidential data in the vault. Keep the lesson, drop the data. Test: could you say it in an interview elsewhere?
- A BLOCKED reply from the server is final for that text. Scrub it; never reword it to slip past the denylist.
