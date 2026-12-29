# /send-it

An Agent Skills-standard skill for Claude Code, Pi, Antigravity, and other harnesses that ends the "I finished a thing, now what?" plumbing loop. Run it any time you've finished a logical chunk of work — it verifies, commits, pushes, and offers to open a PR, using drafts you approve rather than prompts you answer.

## The problem

You finish a chunk of work with an agent. Now you need to:

- Run tests / lint / typecheck
- Stage the right files without accidentally committing `.env` or a pasted token
- Write a commit message matching the repo's style
- Push to the right branch
- Open a PR stating what changed, why, how it was tested, and what is left

Doing that seven times in a session burns minutes on plumbing and breaks your flow.

## What /send-it does

Run it any time you've finished a logical unit of work:

1. Checks if there's anything to ship (exits cleanly if not)
2. Spots docs the diff just made stale — targeted grep, with stricter checks on `AGENTS.md` and `CLAUDE.md`
3. Runs your project's tests, lint, and typecheck **in parallel**, auto-detected from `package.json` / `pyproject.toml` (`uv run` when `uv.lock` exists) / `Cargo.toml` / `go.mod` / `Makefile`, falling back to standalone `tests/test_*.py` (`python3 -m unittest`)
4. Stages files safely — no `git add -A`; checks filenames and audits full touched files on public or unknown-visibility repos. Before reading diffs, flags sensitive filenames and scans working files, index and `HEAD` with the bundled Python 3 helper (stops if unavailable). Reports only path, line number and type; excludes entire flagged files (both rename paths) from later diffs, drafting from paths and `--stat`.
5. Drafts a commit message matching your repo's style
6. Commits and pushes — pausing first if you're on the default branch unless the committed default branch's `AGENTS.md`/`CLAUDE.md` allows it or you already OK'd it this session
7. On a feature branch with no open PR, drafts and offers to open one via `gh pr create` (what changed, why, how it was tested, what is left)

You approve the commit message and PR body before they go out. Nothing ships silently.

## A worked example

```
you:    let's add a --dry-run flag to the sync command
agent:  <writes the code>

you:    send it
agent:  [/send-it]
  Verify: npm test ✓  npm run lint ✓  npm run typecheck ✓
  README "Usage" section references the sync command — proposed edit:
    - `sync` writes to the target immediately
    + `sync` writes to the target immediately (or use `--dry-run` to preview)
  Apply? [Y/n]: y
  Commit: "Add --dry-run flag to sync command"
  Push? [Y/n]: y
  Branch `feat/dry-run` has no open PR — open one? [Y/n]: y
  PR: https://github.com/you/repo/pull/42 (draft)
  Left: cross-model /grill review, then ready + merge approval
```

## What /send-it will NOT do

- Deploy, release, or touch production — this is ship-to-remote, not ship-to-prod
- Force-push or rewrite history — never without explicit request, never to `main`
- Merge PRs — `/send-it` opens them; merging is still your call
- Work outside git repos
- Auto-update an existing PR body (mentions the PR, doesn't touch it)
- Run when there's nothing to ship (cleanly exits — safe to invoke speculatively)

## Install

One checkout serves every harness. Claude Code discovers skills in `~/.claude/skills/<name>`; Pi, Antigravity, and other Agent Skills harnesses discover them in `~/.agents/skills/<name>`.

From this directory (just `send-it`):

```bash
scripts/install-skill-links.sh --dry-run   # preview
scripts/install-skill-links.sh --yes       # apply (add --force to repoint a link)
```

Or from the repo root: `scripts/install.sh --yes send-it` (omit `send-it` to link all active skills).

Start a new session and run `/send-it` in Claude Code, `/skill:send-it` in Pi, or say "send it" in Antigravity or any other harness.

### Dependencies

- **`git` and `python3`** (required for the credential scan)
- **`gh`** (GitHub CLI) — optional but recommended; needed for repo visibility checks and PR creation. Install from [cli.github.com](https://cli.github.com); authenticate with `gh auth login`.
- Your project's existing verification commands (`npm test`, `uv run pytest`, `cargo test`, etc.) — `/send-it` auto-detects them.

### Using on multiple machines

Keep this repo cloned on each machine, pull updates, and run `scripts/install.sh --yes` (or this skill's `scripts/install-skill-links.sh --yes`). Symlinks follow the checkout; no hardcoded paths.

## Customization

Natural-language overrides — no flags needed:

| You say | The agent does |
|---|---|
| "send it, don't push" | Commits locally, skips the push |
| "send it fast" / "skip verify" | Commits without running tests / lint / typecheck |
| "show me what /send-it would do" | Dry run — lists everything without committing |
| "just push, no PR" | Skips the PR creation step |
| "send it with a ready PR" | Drops `--draft` on the PR |

## Design notes (for anyone modifying)

- **`/send-it` is intentionally cheap.** It runs many times per session, so the doc check is diff-driven rather than a full README re-read.
- **Drafts, not prompts.** The agent drafts the commit message, PR body, and doc edits from the diff; you approve or edit.
- **Default-branch trust boundary.** Query the push remote's HEAD directly, then ask if unresolved. Reuse that answer for PRs. Only trust committed instructions on that remote's default branch; unreadable means no opt-in.

Source of truth: `SKILL.md` in this directory. Keep its YAML frontmatter `description` trigger-only.

## Pairs well with /grill and /wrap-up (optional)

- **`/grill`** — adversarial review of the change before committing or merging.
- **`/wrap-up`** — end-of-session rituals: holistic `README.md` / `AGENTS.md` review, rewriting "Where we left off", and promoting lessons to `AGENTS.md`.

Use them together or standalone; none requires the others.
