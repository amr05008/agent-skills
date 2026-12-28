# ship (renamed to send-it)

> **Renamed, December 2026.** This skill is now [`send-it`](../send-it/): same workflow, new name. Claude Code added a built-in `/ship` that takes precedence over a skill named `ship`, so this one could no longer be invoked there. The last version published under the old name is at commit [`b6a98ab`](https://github.com/amr05008/agent-skills/tree/b6a98ab/ship).

If you linked this skill with its install script, those links no longer point at a skill. Remove them and link `send-it` instead:

```bash
rm ~/.claude/skills/ship ~/.agents/skills/ship
sh ~/repos/agent-skills/send-it/scripts/install-skill-links.sh --yes
```

Then start a new session and use `/send-it` in Claude Code, `/skill:send-it` in Pi, or say "send it" in Antigravity or any other harness.
