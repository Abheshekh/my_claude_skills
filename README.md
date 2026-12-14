# my_claude_skills

Claude skills I built for my own work as a data engineer, shared for anyone to use.

| Skill | What it does | Created | Updated |
|---|---|---|---|
| [feature-build](skills/feature-build/) | Multi-model feature workflow for Claude Code. Opus plans and sizes each task, builder subagents run on Haiku, Sonnet or Opus by size (in parallel where possible), Haiku tests, the main session verifies. | 2026-11-03 | 2026-11-14 |
| vault-brain | Coming soon: turn any Obsidian vault into a second brain for Claude (MCP server + skills). | — | — |

## Forks

| Skill | Fork | What I added |
|---|---|---|
| linkedin-roast | [Abheshekh/linkedin-roast-skill](https://github.com/Abheshekh/linkedin-roast-skill) (upstream: [alexyc9381](https://github.com/alexyc9381/linkedin-roast-skill), MIT) | Profile-link input, resume roast, resume vs profile mismatch check, missing-facts questions |

## Install a skill

- **Claude Code:** copy the skill folder into `~/.claude/skills/`.
- **Claude app:** zip the skill folder and upload it as a custom skill (if your plan allows custom skills).

Dates live in each skill's `metadata` (`created_at`, `updated_at`).

## License

MIT. See [LICENSE](LICENSE).
