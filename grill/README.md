# /grill

An Agent Skills-standard skill for Claude Code, Pi, Antigravity, and other harnesses that does adversarial pre-commit and pull-request review. Run it after code is written, before it ships or merges — it switches the agent from author to opposing counsel and cross-examines the change instead of admiring it.

## The problem

The agent that just wrote the code is the worst reviewer of it. It already believes the logic is correct, the inputs are handled, and the tests would pass — that's why it stopped writing. Ask "does this look right?" and you get agreement, not review.

The place this bites hardest: unattended automations. A scheduled job that swallows an exception and returns success doesn't fail loudly at 3am — it goes quiet, which looks exactly like "nothing to report."

## What /grill does

Treats the change as a witness making claims, none accepted without evidence:

1. **Establishes the record** — diffs against `HEAD` (local) or a PR / merge-base (branch/PR review), reads every touched file in full, reads `AGENTS.md`, and states the one-line claim on trial. For PRs, rules come from `baseRefOid`, content from `headRefOid`. Tests run in a separate clean worktree at that head or are reported as not run.
2. **Uses independent eyes** — cross-model/cross-harness review is strongest (different model families catch different blind spots); otherwise dispatches a fresh-eyes subagent when the harness has one, or grills inline after setting author reasoning aside
3. **Cross-examines in six passes** — logic correctness, hostile inputs, production reality (cold starts, silent external-call failures, env drift), dead code & secrets, whether tests were actually run (plus prose boolean-seam checks), and what is missing from the diff
4. **Reports verdict first** — **SHIP** or **DON'T SHIP** on line one, split into **Blocking** vs. **Follow-up** (+ `❓ Unverified`), with `file:line`, concrete failing case, simplest fix, and **what was run vs. not run**

## A worked example

```markdown
you:    /grill
agent:  **Verdict: DON'T SHIP** — 1 blocking issue (webhook errors report success).
        *Record:* 1 file changed, +10 lines · *Claim:* post weekly average to status webhook · *Seat:* cross-model

        ### Blocking
        - `stats.py:10` — `except Exception: pass` then `return True` inverts failure
          into success. Failing case: webhook 500/timeout exits 0 silently.
          Simplest fix: propagate the error or exit non-zero.

        ### Follow-up
        - `stats.py:7` — `weekly_average([])` raises `ZeroDivisionError` on an empty week.
          Fix: guard empty input explicitly.
        - `stats.py:1` — `requests` isn't declared; cold CI gets `ImportError`.

        ### Conceded
        - Happy-path math is right; `timeout=5` is present.

        ### Verification
        - Ran: `python3 -m pytest -v` (3 passed).
        - Didn't run: live webhook call (no staging URL).
```

## What /grill will NOT do

- Fix the code — it reports; you decide what gets fixed
- Commit, push, merge, or deploy — committing is `/send-it`, merging is your call
- Invent objections to look thorough — well-supported claims get conceded in one line
- Rubber-stamp — "looks right" is not evidence

## Install

One checkout serves every harness. Claude Code discovers skills in `~/.claude/skills/<name>`; Pi, Antigravity, and other Agent Skills harnesses discover them in `~/.agents/skills/<name>`.

From this directory (just `grill`):

```bash
scripts/install-skill-links.sh --dry-run   # preview
scripts/install-skill-links.sh --yes       # apply (add --force to repoint a link)
```

Or from the repo root: `scripts/install.sh --yes grill` (omit `grill` to link all active skills).

Start a new session and run `/grill` in Claude Code, `/skill:grill` in Pi, or ask naturally ("grill this", "grill PR #12") in Antigravity or any other harness.

### Dependencies

- **`git`** (required)
- **`gh`** (optional, for `grill PR #N` diffs)

## Customization

Natural-language overrides — no flags needed:

| You say | The agent does |
|---|---|
| "grill PR #42" | Diffs and reviews the pull request instead of the local working tree |
| "grill this inline" | Skips the subagent and reviews in-session |
| "grill just the error handling" | Runs only the relevant pass |
| "quick grill" | Passes 1–3 only (logic, inputs, production) |

## Design notes (for anyone modifying)

- **The courtroom framing is load-bearing.** "Burden of proof is on the code" produces materially different review behavior than "check for bugs" — the default agent posture is to confirm, not contest.
- **Cross-model > subagent > inline.** Prose alone can't undo author bias, and same-model reviews share blind spots. Reviewing a PR from a second model catches bugs the author model systematically misses.
- **Verdict first, Blocking split from Follow-up.** You should know in the first sentence whether anything blocks and why, plus exactly what was and wasn't run.
- **Frivolous objections are a defect**, not thoroughness. A review that flags everything flags nothing.

Source of truth: `SKILL.md` in this directory. Keep its YAML frontmatter `description` trigger-only (symptoms and situations, not workflow steps).

## Pairs well with /send-it and /wrap-up (optional)

`/grill` → `/send-it` → `/wrap-up` is the intended loop: cross-examine the change, commit/push/PR it, then close out the session. Each skill works standalone.
