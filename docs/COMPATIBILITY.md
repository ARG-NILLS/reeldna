# Compatibility

| Component | Claude Code | Hermes | OpenClaw | Codex / Cursor / Gemini CLI |
|---|---|---|---|---|
| `SKILL.md` | yes | yes | yes | yes (untested) |
| Compose gate | tested (simulated input) | experimental | experimental | no |
| Stop gate | tested (simulated input) | experimental | experimental | no |
| Cache hint | tested (simulated input) | no | no | no |

"Tested" means the script was fed crafted JSON on stdin and returned the expected exit code. It has not been exercised inside a long real session.

Hermes and OpenClaw hook schemas were not verified against their documentation. Treat those files as starting points.
