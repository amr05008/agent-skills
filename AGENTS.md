# AGENTS.md

Source of truth for Aaron Roy's public [Agent Skills](https://agentskills.io) (`grill`, `send-it`, `wrap-up`). This repository is **public**.

## Where things are

| Path | Purpose |
|---|---|
| `grill/` | Adversarial pre-commit and PR review skill |
| `send-it/` | Per-chunk verify, commit, push, and PR skill |
| `wrap-up/` | End-of-session closeout skill (no session logs) |
| `scripts/install.sh` | Links all (or named) active skills into `~/.agents/skills/` and `~/.claude/skills/` |
| `tests/` | Stdlib-only validation and installer behavior tests |
| `ship/`, `competitive-analysis/` | Retired/renamed skill stubs (keep intact for old links) |

## Conventions

- Each active skill directory contains `SKILL.md` (the Agent Skills source of truth), `README.md`, and `scripts/install-skill-links.sh`.
- `scripts/install-skill-links.sh` must stay **byte-identical** across all active skills; `tests/test_skills.py` enforces this.
- Keep `SKILL.md` frontmatter `description` trigger-only (symptoms and situations, not workflow steps).
- **Public-repo rule:** skill files (`grill/`, `send-it/`, `wrap-up/`) must stay generic and stranger-ready — no local paths (`/Users/...`, `/home/...`), private machine or repo names, personal names, internal services, or credential shapes.
- Never commit directly to `main`. Use a feature branch and open a pull request stating what changed, why, how it was tested, and what is left.
- If your global skill symlinks point directly at this checkout, work on feature branches in a separate git worktree (`git worktree add`) so unreviewed edits don't go live across harnesses mid-branch.
- No session logs. Lasting lessons belong in this file; finished work belongs in commits and pull request descriptions.

## Checks

Run before committing:

```sh
python3 -m unittest discover -s tests -v
```
