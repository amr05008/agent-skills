# agent-skills

[Agent Skills](https://agentskills.io)-standard skills for [Claude Code](https://claude.com/claude-code) and the `pi` coding agent (the Pi harness). Three skills cover the loop around a chunk of work: cross-examine the change, commit and push it, close out the session.

| Skill | Use it when | Claude Code | Pi |
|---|---|---|---|
| [`grill`](grill/) | After writing or changing code, before it ships. Switches the agent from author to opposing counsel: six adversarial passes, a verdict of SHIP or DON'T SHIP. | `/grill` | `/skill:grill` |
| [`send-it`](send-it/) | A logical chunk is done. Verifies (tests, lint, typecheck, in parallel), stages safely, drafts the commit message from the diff, pushes, offers a PR on feature branches. | `/send-it` | `/skill:send-it` |
| [`wrap-up`](wrap-up/) | Once, at the end of a session. Holistic doc review, a lean session log in `.claude/sessions/`, and a batched pick-list of learnings to promote to auto-memory. | `/wrap-up` | `/skill:wrap-up` |

Each directory holds `SKILL.md` (what either harness loads), a `README.md` with a worked example and design notes, and `scripts/install-skill-links.sh`.

`grill`, `send-it` and `wrap-up` need only `git` and a POSIX shell; `send-it` uses `gh` when it is there. No MCP servers, no harness-specific tools, so they behave the same in both harnesses. Each works standalone; together they form `/grill` → `/send-it` → `/wrap-up`.

**Renamed: `ship` is now `send-it`** (December 2026). Claude Code added a built-in `/ship` that takes precedence over a skill of the same name. If you linked `ship` with its install script, see [`ship/`](ship/) for the two links to remove and how to link `send-it`.

**Retired: `competitive-analysis`** (November 2026). The company-teardown skill that used to live here is now the [Competitive Analysis](https://aaronroy.com/competitive-analysis/) plugin for ChatGPT and Claude ([source](https://github.com/amr05008/competitive-analysis)). If you linked it with its install script, see [`competitive-analysis/`](competitive-analysis/) for the two links to remove.

## Install

One checkout serves both harnesses. Claude Code discovers skills in `~/.claude/skills/<name>`, Pi in `~/.agents/skills/<name>`; the bundled script symlinks a skill into both.

```bash
git clone https://github.com/amr05008/agent-skills.git ~/repos/agent-skills
for s in grill send-it wrap-up; do
  sh ~/repos/agent-skills/$s/scripts/install-skill-links.sh --yes
done
```

Then start a new session (skills load at session start). Use `--dry-run` first to preview what the script would link.

The script creates symlinks and never overwrites a regular file or directory. If a hand-copied version of a skill already sits at `~/.claude/skills/<name>` or `~/.agents/skills/<name>`, remove it first; if a symlink there points at another checkout, add `--force` to repoint it.

## Update

```bash
git -C ~/repos/agent-skills pull
```

Nothing to re-link: the symlinks follow the checkout. A new session picks up the change.

## About this repository

This is a publish target. The three skill directories are generated from the author's working copy by a publish script and replaced wholesale on every publish, so edits made to them here are lost — this README and the `competitive-analysis/` and `ship/` notes are the only files the publisher does not touch. Please open an issue for bugs and suggestions rather than a PR against a skill.
