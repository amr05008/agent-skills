---
name: wrap-up
description: Use at the end of a working session — triggered by /wrap-up in Claude Code, /skill:wrap-up in Pi, or "wrap up" / "let's close out" — for the once-per-session closeout that /send-it skips. Not for individual commits (use /send-it). Works across Claude Code, Pi, Antigravity, and other Agent Skills harnesses.
compatibility: Requires git and a POSIX shell inside a git repository. No MCP or harness-specific tool. The send-it skill (same skills directory) handles the final commit. gh is optional, used only to read an open pull request; its absence is reported, never read as "no pull request". Memory promotion writes to the local Claude Code auto-memory store when the project already has one.
---

# Wrap-Up

End-of-session closeout. Does the once-per-session semantic work that `/send-it` is deliberately too lightweight to cover.

## When to Use

- User invokes `/wrap-up` at the end of a working session (once per session, not after every commit)
- For per-commit work (verification, commit, push, PR), use `/send-it`

## Harness Portability

- One Agent Skills-standard workflow across harnesses: `/wrap-up` in Claude Code, `/skill:wrap-up` in Pi, or invoked naturally in Antigravity and other harnesses reading `~/.agents/skills/wrap-up`. Everything below uses `git`, `gh` (optional), the shell, and repo files; no MCP or harness-specific tool is required.
- "Run in parallel" means: issue commands concurrently if the harness supports sibling tool calls, otherwise sequentially.
- Cross-skill references name the skill, not a slash command. "Invoke `send-it`" means load `send-it/SKILL.md` from the same skills directory and follow it.
- Machine setup: `scripts/install-skill-links.sh --dry-run` / `--yes` (links `~/.agents/skills/wrap-up` and `~/.claude/skills/wrap-up`).

## What `/wrap-up` Will Not Do

- Edit code (beyond doc updates it explicitly proposes)
- Make architectural or product decisions
- Close issues or update Linear / Jira / Notion trackers
- Write session logs or create `.claude/sessions/`
- Save anything to memory without confirmation
- Re-run tests retroactively (that is `/send-it`'s job before each commit)

## Workflow

### 1. Scope the session (with dirty-start check)

Run in parallel:
- `git log --since="6 hours ago" --oneline` (adjust window if the session was longer)
- `git diff <first-session-commit>^..HEAD --stat`
- `git status --short` (for uncommitted work)

Also review the conversation context for decisions or investigations that did not land in commits.

**Dirty-start check.** Uncommitted work may predate this session. Compare modified file mtimes against the session's first commit time (`stat -f %m <file>` on macOS, `stat -c %Y <file>` on Linux). If any look older, ask explicitly:
> "I see N uncommitted files. Are these from this session, or leftover from before? `[this session / leftover / mixed — let me pick]`"

Exclude leftover work unless told to include it.

### 2. Holistic doc review & "Where we left off"

Read in full and compare against the session's cumulative changes:
- `README.md`
- `AGENTS.md` and `CLAUDE.md` (every one in the repo, not just root)
- `ROADMAP.md` (if present)
- `docs/**/*.md` (read those overlapping the session's work)

Check: accuracy, completed ROADMAP items, undocumented features, install/usage drift, stale paths/commands, and any lines telling agents to read or write session logs (stale — see Step 3). Show what is outdated, propose specific edits, and apply after confirmation. Skip silently if nothing is stale.

**Which file is "the instruction file" (worked out once per repo for Steps 2 and 4):**

| The repo has | The instruction file is |
|---|---|
| `AGENTS.md`, and `CLAUDE.md` imports it (`@AGENTS.md`) or symlinks to it | `AGENTS.md` (every harness reads it) |
| `AGENTS.md` only | `AGENTS.md`. Note once that Claude Code falls back to it without a `CLAUDE.md` only from v2.1.277 (and only when no `CLAUDE.md` sits above); offer a one-line `CLAUDE.md` holding `@AGENTS.md`, don't create unasked |
| `CLAUDE.md` only | `CLAUDE.md`. Note once that other harnesses don't read it; don't create `AGENTS.md` unasked |
| Both, and `CLAUDE.md` doesn't import `AGENTS.md` | Ambiguous (Claude Code loads `CLAUDE.md`; other harnesses load `AGENTS.md`). Ask which to write to |
| Neither | None yet. If something needs writing, propose creating `AGENTS.md` plus a one-line `CLAUDE.md` holding `@AGENTS.md` |

Name the actual filename in proposals, the pick-list, and the summary.

**Prune as well as add.** The instruction file loads into every session of every harness, so keep only what the code cannot show: pitfalls, rationale, conventions, approval rules. Propose cutting folder layouts, architecture overviews, step-by-step procedures (move to a skill), and rules a hook or CI check can enforce. Past ~200 lines, propose cuts before additions.

**Where we left off.** In-flight state lives in one short block that is **rewritten, never appended to** (proposed and confirmed like any doc edit):
- **Repo has a state block** (a "Where we left off" section, or one named by the instruction file; ignore generic `## Status` badges and pointers outside the repo): propose rewriting it to what is in flight, what is next, and what is waiting on the user, removing finished items. If nothing is left, propose reducing it to `Nothing in flight.`
- **No state block, unfinished work remains:** if the branch has an open PR (or `send-it` will open one in Step 5), put what is left in the PR description instead. Otherwise propose a ~10-line block in the instruction file.
- **No state block, nothing left:** write nothing.

### 3. No session logs (and retire leftovers)

Session logs are retired. Never write one, and never create `.claude/sessions/` or `.claude/decisions/`. Everything they used to hold has a cross-machine, cross-harness home:
- Repo lessons and decisions → the **instruction file** (Step 4a)
- Project-specific decisions → **next to the thing** (`README.md` or `docs/`)
- What changed, why, how tested, what is left → **commit body and PR description** (Step 5)
- Work in flight → **"Where we left off" block** (Step 2)
- User/machine-only preferences → **auto-memory** (Step 4, last resort)

When you meet two leftovers, propose cleaning them up:
1. **Stale log instructions** in the instruction file → propose deleting those lines in Step 2.
2. **Tracked `.claude/sessions/` or `.claude/decisions/` files** → propose deleting them (git history keeps them). Before removal, check the instruction file, skills, README and all other tracked docs for citations (including relative links). Move cited content into `docs/` or the instruction file and update every citation. Hold the `git rm` until Step 5 so the deletion lands in its own revertible commit.

### 4. Curate lessons and memory — promote AND demote (batched)

**Memory is the last resort, not the first.** It loads into every session on one machine only.

**4a. Pick the right home (stop at the first that fits):**
1. **Hook / CI check can enforce it?** → write/extend the hook or test (agent can't forget).
2. **Task know-how?** → write/extend a **skill**.
3. **Re-readable from the repo?** → don't store it.
4. **Repo lesson, decision, or convention any agent needs that the code can't show?** → the repo's **instruction file** (1–2 lines with the reason; grep first to update rather than duplicate). List under the real filename (`[AGENTS.md]` / `[CLAUDE.md]`), even when the project has no memory store.
5. **About the user or this machine, with no repo home?** → *then* a memory file.

**4b. Promote genuine memories** (only what survives 4a: `user`, `feedback`, `project`, `reference`). Drop code patterns, file paths, git history, debugging recipes, anything already in `AGENTS.md`/`CLAUDE.md`, and ephemeral state. Deduplicate against `MEMORY.md` (and `REFERENCE.md` if present).

**Resolve the local memory store** (shared across harnesses on the same machine):
1. Use `CLAUDE_MEMORY_DIR` or `autoMemoryDirectory` from Claude Code settings (`.claude/settings.local.json` > `.claude/settings.json` > `~/.claude/settings.json`) if set.
2. Otherwise `~/.claude/projects/<slug>/memory/`, where `<slug>` is the absolute repo root (or main worktree root for linked worktrees; launch dir outside git) with every non-alphanumeric character replaced by `-` (or `CLAUDE_CODE_PROJECT_DIR_NAME` if set).
3. If the directory does not exist, print `memory: no store at <path> for this project — skipping memory` and skip memory promotions/demotions (instruction-file lessons still proceed). Never create the store or write to another project's store.

Match the existing files' frontmatter: **standard auto-memory** (`name` / `description` / `metadata.type`, plus a one-line pointer in `MEMORY.md`) or **tiered index** (files carrying `tier: law | active | reference | archive`, regenerated via the store's index-builder script rather than hand-edited).

**4c. Demote / retire** stale entries from the existing memory index: finished/abandoned `project` entries, lessons moved to a hook/skill/`AGENTS.md`, settled tool assessments, or anything outdated. Retire to `archive` (or remove from `MEMORY.md` and move to `archive/` if not version-controlled) rather than parking stale facts in a warm tier.

Present all instruction-file lessons, memory promotions, and retirements as **one numbered list** and ask once: `Apply which? [numbers], all, or none.` Skip silently if nothing applies.

### 5. Ship remaining changes & verify open PR

- If any step changed files in the repo, invoke `send-it` (load `send-it/SKILL.md` from the same skills directory and follow it). Do not commit manually when `send-it` is installed; if `send-it` is not installed, leave the changes ready and ask the user to commit.
- When Step 3 deletes old `.claude/sessions/` or `.claude/decisions/` files, run `send-it` twice: first for doc/lesson edits, then for the deletion alone so it can be reverted by itself.
- On a non-default branch, inspect the open PR (`gh pr view` when `gh` is available) and verify its description covers **what changed, why, how it was tested, and what is left**. Propose edits if incomplete; never rewrite unasked. If `gh` is unavailable, unauthenticated, or the remote isn't GitHub, report that the PR check was skipped and why — never treat a failed lookup as "no open PR".

### 6. Summary

```
Session scope:  <N commits, M files, ±LOC>
Docs updated:   <list or "none">
Left off:       <where the state block was rewritten, or "nothing in flight">
Lessons:        <N lines added to <instruction file>>  (or "none")
Memory:         <N added, M retired>  (or "none" / "skipped — no store")
PR check:       <URL verified / edits proposed / skipped — reason>
Shipped:        <sha list from /send-it, or "nothing to commit">
```

## Common Mistakes

| Mistake | Do instead |
|---|---|
| Write a session log or create `.claude/sessions/` | Retired — use `AGENTS.md`, "Where we left off", and the PR description |
| Save a repo lesson to machine-local memory | Put it in `AGENTS.md` so every machine and harness gets it |
| Append to "Where we left off" | Rewrite it to current state; git history keeps the past |
| Only add to `AGENTS.md` | Prune layouts, procedures, and enforceable rules in Step 2 |
| Commit manually at the end | Delegate to `send-it` so verification and safety checks run |
| Ask per-item for lessons/memories | Present one numbered pick-list and ask once |
| Bundle pre-session uncommitted WIP silently | Run the dirty-start check in Step 1 first |
| Treat failed `gh pr view` as "no open PR" | Report the lookup failed and why |
