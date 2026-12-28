# /wrap-up

An Agent Skills-standard skill for Claude Code, Pi, Antigravity, and other harnesses that closes out a working session. Run it once at the end of a session to do the semantic work that shouldn't happen on every commit: holistic doc review, `AGENTS.md` pruning, a rewritten "Where we left off" block, lessons promoted to `AGENTS.md`, optional machine-local memory curation, and an open PR check. No session logs.

## The problem

After a working session with an agent, there's work that is too heavy to do on every commit but matters over time:

- Did we leave `README.md`, `AGENTS.md`, and `ROADMAP.md` accurate?
- Is `AGENTS.md` growing bloated with stale layouts or procedures?
- Does the open PR actually record what changed, why, how it was tested, and what is left?
- What lessons should travel with the repo so future sessions (on any machine or harness) don't repeat mistakes?

Doing this ad-hoc means it doesn't happen. Doing it after every commit means you stop running the tool.

## What /wrap-up does

Run it once at end of session:

1. Scopes the session's cumulative work (with a dirty-start check so pre-session WIP isn't silently bundled in)
2. Reads `README.md`, `AGENTS.md`, `CLAUDE.md`, `ROADMAP.md`, and relevant `docs/` holistically, proposes updates and cuts, and rewrites "Where we left off"
3. Writes **no session log** — if a repo still tracks old `.claude/sessions/` or `.claude/decisions/` files or mentions them in instructions, proposes cleaning them up, preserving cited content and repairing links from instructions, skills, README and other tracked docs before deletion
4. Extracts durable learnings into one batched pick-list: `AGENTS.md` first, optional machine-local auto-memory only for user/machine preferences (and retires stale memory entries)
5. Delegates commits to `/send-it` and verifies any open PR description covers what changed, why, how it was tested, and what is left

## A worked example

```
you:    ok, wrapping up
agent:  [/wrap-up]
  Scope: 2 commits, 3 files, +87/-12
  Dirty-start check: all uncommitted changes are from this session ✓
  Docs: README current. AGENTS.md references a renamed function — proposed edit:
    - Run `buildSync()` to trigger a rebuild.
    + Run `build()` to trigger a rebuild.
  Apply? [Y/n]: y
  Lessons and memory:
    1. [AGENTS.md] sync command's --dry-run output goes to stderr (non-obvious)
    2. [feedback]  prefer argparse over click for small CLIs
  Apply which? [numbers / all / none]: 1
  Added 1 line to AGENTS.md.
  Delegating to /send-it...
```

## Where things go

`/wrap-up` routes session outputs to three homes so none gets bloated:

- **`AGENTS.md`** — lessons, decisions, and conventions any agent in the repo needs that the code can't show. Travels with the repo across every machine and harness. Pruned as well as updated.
- **"Where we left off" block (or PR description)** — what is in flight, what is next, what is waiting on you. Rewritten each session, never appended to. Finished work lives in commits and PR descriptions.
- **Auto-memory (optional, last resort)** — machine-local preferences with no repo home. Only touched if the project already has a memory store on this machine.

There are no session logs.

## What /wrap-up will NOT do

- Edit code (beyond doc updates it explicitly proposes)
- Make architectural or product decisions
- Close issues or update Linear / Jira / Notion trackers
- Write session logs or create `.claude/sessions/`
- Save anything to memory without your confirmation
- Re-run tests retroactively — that's `/send-it`'s job before each commit

## Install

One checkout serves every harness. Claude Code discovers skills in `~/.claude/skills/<name>`; Pi, Antigravity, and other Agent Skills harnesses discover them in `~/.agents/skills/<name>`.

From this directory (just `wrap-up`):

```bash
scripts/install-skill-links.sh --dry-run   # preview
scripts/install-skill-links.sh --yes       # apply (add --force to repoint a link)
```

Or from the repo root: `scripts/install.sh --yes wrap-up` (omit `wrap-up` to link all active skills).

Start a new session and run `/wrap-up` in Claude Code, `/skill:wrap-up` in Pi, or say "wrap up" in Antigravity or any other harness.

### Dependencies

- **`git`** (required)
- **`gh`** (optional): used only to read an open PR's description; absence is reported, never treated as "no PR"

### Using on multiple machines

Keep this repo cloned on each machine, pull updates, and run `scripts/install.sh --yes` (or this skill's `scripts/install-skill-links.sh --yes`). Anything written into `AGENTS.md` and PR descriptions syncs via git; auto-memory stays machine-local.

## Customization

Natural-language overrides — no flags needed:

| You say | The agent does |
|---|---|
| "don't save any memories" | Skips the auto-memory half of Step 4; `AGENTS.md` lessons are still offered |
| "wrap up fast" | Skips the holistic doc read — updates "Where we left off", lessons, and memory only |
| "just the doc review" | Runs only Step 2 |

## Design notes (for anyone modifying)

- **`/wrap-up` is intentionally once-per-session.** Anything cheap enough to run per commit belongs in `/send-it`.
- **Lessons and memory are batched.** Show one numbered list and ask once (`[numbers / all / none]`) instead of per-item prompts.
- **Dirty-start check before bundling.** Never sweep pre-session uncommitted WIP into a wrap-up commit without asking.

Source of truth: `SKILL.md` in this directory. Keep its YAML frontmatter `description` trigger-only.

## Pairs well with /send-it and /grill (optional)

`/wrap-up`'s final step delegates committing repo edits to `/send-it` if installed (otherwise leaves the edits ready for you to commit manually). `/grill` completes the trio as adversarial pre-commit and PR review. None requires the others.
