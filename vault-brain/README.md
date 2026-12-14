# vault-brain

Turn any markdown or Obsidian vault into a second brain for Claude.

Claude can search your notes, capture new ones, file them into a wiki, write session handoffs and pull learnings from chats and meetings. A denylist blocks names you never want stored, and `private/` is never touched.

Based on the personal vault system I've used daily since 2026-11-08, rebuilt to work with any vault.

## Install (Claude Code)

```
/plugin marketplace add Abheshekh/my_claude_skills
/plugin install vault-brain@my-claude-skills
```

Then set your vault folder: `/plugin configure vault-brain@my-claude-skills` (or `/config` → **Vault folder · vault-brain**), then `/reload-plugins`. `/mcp` should show `vault-brain` with 7 tools.

From a terminal, in one step:

```
claude plugin marketplace add Abheshekh/my_claude_skills
claude plugin install vault-brain@my-claude-skills --config vault_path=/path/to/your/vault
```

Needs [uv](https://docs.astral.sh/uv/). It picks a suitable Python and installs the MCP SDK on first run.

No vault yet? Copy [`template/`](template/) somewhere and point the plugin at it.

## Use

| Say | What happens |
|---|---|
| `vault load` | Health check, current focus, last handoff, inbox count |
| `vault capture <text>` | Drafts a note, asks, saves it to `raw/inbox/` |
| `vault merge` | Finds a home for each inbox note (new note or append to an existing one), asks, files it |
| `vault wrap` | Writes a handoff: Done, Notes, Next |
| `vault review` | Weekly summary and next 3 actions |
| `vault check` | Explains any issues found |
| `vault sync` | Pulls durable learnings from this chat |
| `vault pull chats` | Same, from recent chats (needs past-chat search) |
| `vault meeting` | Turns a transcript into decisions, actions and learnings |
| `vault pull dump` | Processes loose notes in `raw/dump/` |
| "what does my vault say about X" | Searches, reads the top notes, answers with sources |

Every sync step asks before writing anything.

## Vault layout

Organised like a data platform: land raw, clean into a wiki, serve outputs.

| Folder | Holds |
|---|---|
| `now.md` | Current focus and open loops |
| `raw/inbox/` | New captures |
| `raw/handoffs/`, `raw/dump/` | Session handoffs, loose notes |
| `raw/archive/` | Originals after filing (hidden from search) |
| `wiki/<area>/` | Filed knowledge |
| `serving/` | Guides, lists, reviews |
| `_system/denylist.txt` | Terms that block a write (one per line) |
| `private/` | Never read or written |

Notes outside `raw/` carry frontmatter: `type, title, description, status, updated` (plus `area, confidence, sources`). Search ranks the one-line `description` first.

## MCP tools

| Tool | Does | Guard |
|---|---|---|
| `vault_read` | Read a note | Blocks `private/`, `.git`, `.obsidian`, the denylist file, paths outside the vault |
| `vault_list` | Notes with descriptions | |
| `vault_search` | Description matches, then full text | |
| `vault_capture` | New note in `raw/inbox/` | Denylist |
| `vault_write` | Write or append | Only `raw/`, `wiki/`, `serving/`, `now.md`, `log.md`; denylist |
| `vault_file` | Inbox note to `wiki/`/`serving/`, original to archive | Only from the inbox |
| `vault_check` | Notes, inbox backlog, missing frontmatter, broken `[[links]]`, denylist leaks | |

Every change adds a line to `log.md`.

## Other MCP clients

The server is one file. Any MCP client can run it:

```
VAULT_PATH=/path/to/vault uv run server/vault_brain.py
```

Self-test: `uv run server/vault_brain.py --selftest`

## Limits (v0.1)

- Trigger words are fixed (`vault …`).
- Folder names are fixed.
- `vault pull chats` needs a client with past-chat search.
- Dump mode reads `.md` files only.

## License

MIT
