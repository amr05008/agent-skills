# agent-skills

[Agent Skills](https://agentskills.io)-standard skills for [Claude Code](https://claude.com/claude-code), the `pi` coding agent, Antigravity, and any other harness that loads `~/.agents/skills/`. Three skills cover the loop around a chunk of work: cross-examine the change, commit and push it, close out the session.

| Skill | Use it when | Claude Code | Pi | Antigravity / other |
|---|---|---|---|---|
| [`grill`](grill/) | Before committing or merging a PR. Switches the agent to opposing counsel: six adversarial passes, cross-model preferred, verdict first (`SHIP` / `DON'T SHIP`), Blocking vs. Follow-up. | `/grill` | `/skill:grill` | `"grill this"`, `"grill PR #N"` |
| [`send-it`](send-it/) | A logical chunk is done. Runs tests/lint/typecheck in parallel, scans for secrets and stale docs (`AGENTS.md` / `CLAUDE.md`), drafts the commit and PR, pushes safely. | `/send-it` | `/skill:send-it` | `"send it"`, `"ship it"` |
| [`wrap-up`](wrap-up/) | Once, at the end of a session. Holistic doc review, `AGENTS.md` pruning, rewritten "Where we left off" block, batched lessons/memory, and open PR check. No session logs. | `/wrap-up` | `/skill:wrap-up` | `"wrap up"`, `"let's close out"` |

Each skill directory holds `SKILL.md` (what harnesses load), a `README.md` with a worked example and design notes, and `scripts/install-skill-links.sh`.

All three require `git` and a POSIX shell. `send-it` also requires Python 3 (`python3`) for its credential scanner. `gh` is optional (used for PR diffs, visibility checks, and PR creation/review). No MCP servers and no harness-specific tools, so they behave the same across harnesses. Each works standalone; together they form `/grill` → `/send-it` → `/wrap-up`. They also pair well with [personal-context](https://github.com/amr05008/personal-context) for standing agent rules (`working-with-agents.md`) and writing-voice guides.

## Install

One checkout serves every harness. Claude Code discovers skills in `~/.claude/skills/<name>`; Pi, Antigravity, and other Agent Skills harnesses discover them in `~/.agents/skills/<name>`.

```bash
git clone https://github.com/amr05008/agent-skills.git ~/repos/agent-skills
sh ~/repos/agent-skills/scripts/install.sh --dry-run   # preview
sh ~/repos/agent-skills/scripts/install.sh --yes       # link all active skills
```

You can also link a subset (`scripts/install.sh --yes grill send-it`) or run a skill's own `scripts/install-skill-links.sh`. Start a new session to pick up newly linked skills.

The scripts create symlinks and never overwrite regular files or directories. If a hand-copied skill sits at `~/.claude/skills/<name>` or `~/.agents/skills/<name>`, remove it first; if an existing symlink points at another checkout, add `--force` to repoint it (`--dry-run --force` previews repoints).

## Update

```bash
git -C ~/repos/agent-skills pull
```

Nothing to re-link: the symlinks follow the checkout. A new session picks up the change.

## Testing

```bash
python3 -m unittest discover -s tests -v
```

Validates frontmatter, relative links, public-hygiene rules, script parity, and installer behavior in isolated temp directories. The scanner test checks that matches in working files, the index, and `HEAD` reveal only the path, line number, and credential type.

## Retired and renamed skills

- **Renamed: `ship` is now `send-it`** (December 2026). Claude Code added a built-in `/ship` that takes precedence over a skill of the same name. See [`ship/`](ship/) for the links to remove.
- **Retired: `competitive-analysis`** (November 2026). Now the [Competitive Analysis](https://aaronroy.com/competitive-analysis/) plugin for ChatGPT and Claude ([source](https://github.com/amr05008/competitive-analysis)). See [`competitive-analysis/`](competitive-analysis/) for the links to remove.

## Contributing

Issues and pull requests are welcome. See [`AGENTS.md`](AGENTS.md) for conventions and checks.

## License

MIT — see [`LICENSE`](LICENSE).
