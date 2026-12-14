---
name: vault-sync
description: Pull durable learnings from chats, meetings and dump notes into your markdown or Obsidian vault through the vault-brain MCP tools, with a scrub and a confirmation step. Trigger on "vault sync" (this chat), "vault pull chats" (recent past chats), "vault meeting" (a meeting transcript or notes) or "vault pull dump" (notes in raw/dump/). Loading, merging and wrapping belong to the vault skill.
metadata:
  author: "Abheshekh Akula"
  created_at: "2026-12-14"
  updated_at: "2026-12-14"
---

# vault-sync

Moves what is worth keeping out of a conversation and into the vault inbox. Nothing is written until the user picks it.
Think of it as panning for gold: surface everything, wash out what can't be kept, show the nuggets, keep only what the user picks.

## Tools

Vault writes use only `vault_capture` (plus `vault_search` / `vault_list` / `vault_read` to check for duplicates). If the vault-brain tools are missing, stop and say the server is not connected.

## The five steps (every mode)

1. **Surface.** Collect candidates from the source (see modes). A candidate is something still true and useful in a month: a decision, a fix that worked, a how-to, a preference, a fact about an ongoing project. Skip chit-chat, one-off status and anything already in the vault (`vault_search` its key terms).
2. **Scrub.** Remove secrets, keys, passwords, account numbers, other people's private details, and an employer's or client's confidential data (names of internal systems, customers, figures). Keep the general lesson. Test: could the user say it in an interview elsewhere?
3. **Present.** One numbered table: `# | title | area | one-line description | confidence | source`. Under it, list what was dropped in the scrub as counts only ("2 items held client data").
4. **Ask.** "Which numbers should I save? (all / 1,3 / none)". Wait. Allow edits.
5. **Write and confirm.** `vault_capture` each picked item with `sources` set to the source (`chat`, `chat:<title>`, `meeting:<date>`, `dump:<file>`). Reply: "Saved N to the inbox. Run `vault merge` to file them." If the server answers BLOCKED, scrub and re-show that item.

## Modes

### vault sync
Source: this conversation only. Include the user's corrections to you; they are usually the most durable items.

### vault pull chats
Source: the user's recent chats, through whatever past-chat search tools this session has. Default window: the last 7 days; the user can name another.
- No such tools: say so in one line and offer `vault sync` in each chat instead.
- Group candidates by chat. Skip chats whose topic already has a capture from the same date (check with `vault_search`).

### vault meeting
Source, in order: a transcript or notes the user pasted or attached; else a connected meeting or note-taking tool (find the meeting by the name or date the user gave); else ask for the transcript.
- Shape each meeting into one candidate: title `Meeting: <topic> (<date>)`, body with `## Decisions`, `## My actions`, `## Learnings`.
- No verbatim quotes. Name people only if the user agrees; otherwise use roles ("the client lead").

### vault pull dump
Source: notes in `raw/dump/` (`vault_list("raw/dump")`). For other file types, ask the user to attach them.
- One candidate per useful idea, not per file. Note the file in `sources`.

## Rules
- Never write before step 4's answer.
- Write only to the inbox. Filing is `vault merge`'s job.
- A BLOCKED reply is final for that text. Scrub; never reword to slip past the denylist.
