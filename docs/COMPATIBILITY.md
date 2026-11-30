# Compatibility

| Component | Claude Code | Hermes | OpenClaw | Codex / Cursor / Gemini CLI |
|---|---|---|---|---|
| `SKILL.md` | yes | yes (untested) | yes (untested) | yes (untested) |
| Compose gate (blocks) | tested | no (warning only) | no | no |
| Stop gate (blocks) | tested | no | experimental | no |
| Cache hint | tested | experimental | no | no |
| One-command install | `claude plugin install` | manual | manual | manual copy |

**"Tested"** means `tests/hooks.test.sh` feeds the scripts crafted hook JSON on stdin and checks the exit codes (19 cases; CI runs them on every push). The scripts have not yet been exercised through a complete real 7-phase session.

**Hermes and OpenClaw:** their hook schemas were not verified against their documentation. Treat those files as starting points and confirm the event names and return format before relying on them.

**Windows:** the hooks need `bash`. Claude Code on Windows runs hooks through Git Bash, where they work (developed and tested there).
