---
type: Reference
title: How this vault works
description: Folder layers (raw, wiki, serving), frontmatter fields and the capture-merge flow
status: active
area: meta
updated: 2026-12-14
confidence: 1.0
sources: [template]
---
# How this vault works

Like a data platform: land raw, clean into a wiki, serve outputs.

| Layer | Folder | What goes in |
|---|---|---|
| Landing | `raw/inbox/`, `raw/dump/`, `raw/handoffs/` | New captures, loose notes, session handoffs |
| Archive | `raw/archive/` | Originals after filing |
| Wiki | `wiki/<area>/` | One topic per note, linked with `[[wikilinks]]` |
| Serving | `serving/` | Guides, lists, weekly reviews |
| System | `_system/` | Denylist and rules. Read-only for Claude. |
| Private | `private/` | Never read or written by Claude, kept out of git |

## Frontmatter
Every note outside `raw/` needs: `type`, `title`, `description`, `status`, `updated`. Also used: `area`, `confidence` (0 to 1), `sources`.
The `description` is one specific line. Search ranks it first.

## Flow
capture → `raw/inbox/` → merge → `wiki/` or `serving/` → original kept in `raw/archive/`.

Start: [[start-here]]. Focus: [[now]].
