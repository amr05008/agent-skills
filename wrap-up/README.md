# /wrap-up

An Agent Skills-standard skill for Claude Code and the Pi coding harness that closes out a working session. Run it once at the end of a session to do the expensive semantic work that shouldn't happen on every commit: holistic doc review, a rewritten "Where we left off" block, lessons promoted to `AGENTS.md`, a session log where the repo keeps them, and machine-local learnings promoted to Claude's auto-memory.

## The problem

After a working session with Claude Code, there's a class of work that's too heavy to do on every commit but matters for the long run:

- Did we leave the README accurate? The CLAUDE.md? The ROADMAP?
- What did we actually decide today, and will future-me (or future-Claude) know why?
- Are there preferences, facts, or decisions worth teaching Claude so I don't have to re-explain next session?

Doing this ad-hoc means it usually doesn't happen. Doing it after every commit means you stop running the tool.

## What /wrap-up does

Run it once at end of session:

1. Scopes the session's cumulative work (with a dirty-start check so uncommitted WIP from *before* this session doesn't get silently bundled in)
2. Reads README / AGENTS.md / CLAUDE.md / ROADMAP holistically, proposes updates and cuts, and proposes a rewrite of the repo's "Where we left off" block to the current state
3. Writes a lean session log to `.claude/sessions/` — but only where the repo already git-tracks that directory *and* the new file could actually be committed, and never where the repo says it keeps none
4. Extracts durable learnings from the conversation and offers them as one batched pick-list: lessons for `AGENTS.md` first, Claude's auto-memory only for what is about you or this machine
5. Commits any resulting changes, and checks an open pull request's description says what changed, why, how it was tested and what is left

## A worked example

```
you:    ok, wrapping up
claude: [/wrap-up]
  Scope: 2 commits, 3 files, +87/-12
  Dirty-start check: all uncommitted changes are from this session ✓
  Docs: README current. CLAUDE.md references a renamed function — proposed edit:
    - Run `buildSync()` to trigger a rebuild.
    + Run `build()` to trigger a rebuild.
  Apply? [Y/n]: y
  Session log: .claude/sessions/2026-04-20-add-sync-flags.md — create? [Y/n]: y
  Lessons and memory:
    1. [AGENTS.md] sync command's --dry-run output goes to stderr (non-obvious)
    2. [feedback] user prefers argparse over click for small CLIs (validated)
  Save which? [numbers / all / none]: 1
  Added 1 line to AGENTS.md.
  Committing doc update + AGENTS.md + session log...
```

## Where things go

`/wrap-up` splits what a session produced between four homes so none ends up bloated:

- **`AGENTS.md`** — lessons, decisions and conventions any agent in the repo needs and the code can't show. It travels with the repo, so every machine and every harness reads it. Kept short: wrap-up proposes cuts as well as additions.
- **"Where we left off" block** — what is in flight, what is next, what is waiting on you. Rewritten each session, never appended to. The pull request description carries the same for finished work.
- **Session log** — per-session narrative. Human-readable, visible to teammates, and portable between your laptops *via git* — which is exactly why wrap-up writes one only where the repo tracks `.claude/sessions/`. Where the log couldn't be committed — `.claude/` gitignored, or a pattern covering the new file — none of those benefits exist, so it skips and says why. A repo opts in by git-adding one log.
- **Auto-memory** — durable preferences and project facts that should shape **future** sessions. Machine-local (doesn't sync between laptops). It's Claude Code's store, but `/wrap-up` writes to it from Pi too, so a learning captured under Pi shapes the next Claude Code session on that machine. If a project has no memory store yet, wrap-up says so and skips rather than creating one.

Rule of thumb: if it needs to survive the move between machines or tools, it goes in the repo: `AGENTS.md`, the state block, or a log where the repo keeps them. If it's about you or this machine, it's a memory.

## What /wrap-up will NOT do

- Edit code (beyond doc updates it explicitly proposes)
- Make architectural or product decisions
- Close issues or update Linear / Jira / Notion trackers
- Save anything to memory without your confirmation
- Run meaningfully if invoked repeatedly — this skill is once-per-session
- Re-run tests or verify the codebase — that's the job of your per-commit flow

## Install

One checkout serves both harnesses. Claude Code discovers skills in `~/.claude/skills/<name>`; Pi discovers them in `~/.agents/skills/<name>`. The bundled script links this directory into both:

```bash
scripts/install-skill-links.sh --dry-run   # preview
scripts/install-skill-links.sh --yes       # apply (add --force to repoint a link to another checkout)
```

Then start a new session (skills load at session start) and run `/wrap-up` in Claude Code or `/skill:wrap-up` in Pi at the end of a working session. Both load the same `SKILL.md`.

### Dependencies

- **`git`** (required)
- **`gh`** (optional): used only to read an open pull request's description. Without it wrap-up says the check was skipped
- A project in a git repo (session logs go to `.claude/sessions/` in the repo root)

### Using on multiple machines

Skill directories don't auto-sync between machines. Keep this skill in a git repo you pull on each machine and run `scripts/install-skill-links.sh --yes` there; it only creates symlinks, so it's safe to re-run.

Session logs live in each project repo and sync via git — in the repos that track them. Where the log couldn't be committed, wrap-up skips it and says so, so don't count on one being there. Auto-memory is machine-local — if something needs to survive the move between laptops, put it in the repo's `AGENTS.md` or its own docs.

## Customization

Natural-language overrides — no flags needed:

| You say | Claude does |
|---|---|
| "wrap up but skip the session log" | Skips Step 3 (it also self-skips in repos that don't track `.claude/sessions/`) |
| "don't save any memories" | Skips the auto-memory half of Step 4; lessons for the instruction file are still offered |
| "wrap up fast" | Skips the holistic doc read — does the state block, session log, lessons and memory only |
| "just the doc review" | Only runs Step 2 |

## Design notes (for anyone modifying)

- **`/wrap-up` is intentionally expensive.** It does the once-per-session work that shouldn't run on every commit. If something needs to run per-commit, it doesn't belong here.
- **Memory promotion is batched.** Per-item prompts ("save this? save this? save this?") create friction that makes users skip the whole step. Show the numbered list once, let the user pick with `[numbers / all / none]`.
- **Dirty-start check before bundling.** If uncommitted work predates the session, ask before sweeping it into the session log or commit. Silently bundling unfamiliar WIP is a trust-breaker.

Source of truth: `SKILL.md` in this directory. The YAML frontmatter (`description`) controls when either harness invokes the skill — change carefully. The skill needs only `git` and a shell; it never depends on an MCP, so it behaves the same in Claude Code and Pi.

## Pairs well with /send-it and /grill (optional)

`/wrap-up`'s final step — committing whatever any step changed in the repo (doc updates, the state block, instruction-file lessons, a session log) — will delegate to `/send-it` (`/skill:send-it` in Pi) if you have that companion skill installed (it's designed for the per-commit loop: verification, commit message drafting, push, PR creation). If you don't have `/send-it`, `/wrap-up` still works; it just prompts you to commit manually. `/grill` completes the trio as the adversarial pre-commit review, run before `/send-it`. None of the three requires the others.

## Feedback

This is v1. Expect to tune it. Edits to `SKILL.md` take effect next session.
