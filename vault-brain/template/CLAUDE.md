---
type: Rules
title: Vault rules for Claude
description: Short rules card for Claude when it works in this vault
status: active
area: meta
updated: 2026-12-14
confidence: 1.0
sources: [template]
---
# Vault rules for Claude

1. Use the vault-brain MCP tools (`vault_*`) for every read and write.
2. On "vault load": `vault_check`, read `now.md`, read the newest note in `raw/handoffs/`.
3. New knowledge goes to `raw/inbox/` with `vault_capture`. `vault merge` files it.
4. Ask before writing. Never store secrets or an employer's or client's confidential data.
5. Never open `private/`. `_system/denylist.txt` is enforced by the server.

Layout and conventions: [[how-this-vault-works]].
