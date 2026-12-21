# Compatibility

ReelDNA's core is a standard [Agent Skill](https://agentskills.io) (`SKILL.md`), so it is agent-agnostic. Enforced gates depend on each agent's hook system.

**0.11.0.** [Humanizer](../skills/reeldna/references/humanizer/spoken.md) is bundled. The host agent edits scripts. Python 3.10+ reads the guide and compares protected text locally using the standard library. There is no separate model, service or install. Older production briefs preserve approved copy by default.

**0.9.0.** [Visual Craft Workflow](../skills/reeldna/references/routing.md#visual-craft-workflow) is an optional local skill. The Python planner detects installed guides and marks review frames. The host agent applies the guides. Catalog-only skills can be used by the host even when local discovery reports `builtin`. The integration requires no new hook, package or service. Host entries below refer to ReelDNA installation only.

**Alcance.** La tabla registra instalaciones previas de la skill. No certifica una producción completa en cada agente. En 0.5.0 se prueban el instalador manual, los scripts de validación y el kit SVG. Los proyectos sin HTML requieren validación directa por CLI.

**Coverage.** The agent table records historical installation checks. The 0.5.0 test suite exercises the standalone tools, manual installer, SVG kit and Claude Code hook scripts. A full session in each host remains unverified. The optional OpenMotion interchange was tested at the archive module level. Desktop editing and export require separate verification.

| Agent | Skill | How to install | Enforced gates |
|---|---|---|---|
| Codex (CLI / app) | ✅ verified | `npx skills add ARG-NILLS/reeldna --skill reeldna -a codex` | instructions only |
| Cursor | ✅ verified | `npx skills add ARG-NILLS/reeldna --skill reeldna -a cursor` | instructions only |
| Gemini CLI | ✅ verified | `npx skills add ARG-NILLS/reeldna --skill reeldna -a gemini-cli` | instructions only |
| GitHub Copilot | ✅ verified | `npx skills add ARG-NILLS/reeldna --skill reeldna -a github-copilot` | instructions only |
| Antigravity | ✅ verified | `npx skills add ARG-NILLS/reeldna --skill reeldna -a antigravity` | instructions only |
| Windsurf | ✅ verified | `npx skills add ARG-NILLS/reeldna --skill reeldna -a windsurf` | instructions only |
| Claude Code | ✅ verified | `npx skills add …` or `claude plugin install reeldna@reeldna` | ✅ with the plugin or `install.sh` (tested) |
| Hermes Agent | ✅ via installer | `npx skills add ARG-NILLS/reeldna --skill reeldna -a hermes-agent` | 🧪 advisory port (`hooks/hermes/`) |
| OpenClaw | ✅ via installer | `npx skills add ARG-NILLS/reeldna --skill reeldna -a openclaw` | 🧪 stop gate port (`hooks/openclaw/`) |
| OpenCode, Cline, Goose, Kiro, Roo, Zed, Continue, Amp, Qwen Code and 60+ more | ✅ via installer | `npx skills add ARG-NILLS/reeldna --skill reeldna -a <agent>` | instructions only |

- **verified**: `npx skills add ARG-NILLS/reeldna` installed the skill into that agent's skills folder in our test.
- **via installer**: the agent is in the [`skills` CLI](https://github.com/vercel-labs/skills) list but we have not run the install for it yet.
- **instructions only**: the agent follows the gates written in `SKILL.md`; nothing stops it from skipping one.
- **tested** (hooks): `tests/hooks.test.sh` feeds the scripts crafted hook JSON on stdin and checks the exit codes (23 cases with FFmpeg installed). They have not yet been exercised through a complete real 7-phase session.

**Hermes and OpenClaw hook ports:** their hook schemas were not verified against their documentation. Treat those files as starting points.

**Porting the gates:** the scripts in `hooks/claude-code/` are plain bash (JSON on stdin, exit 2 to block). Any agent with pre-tool and stop hooks can reuse them through an adapter; see [INSTALL.md § D](INSTALL.md#d-enforced-gates-in-other-agents).

**Windows:** the hook scripts need `bash` (Git Bash works; that is where they were developed and tested). See [requirements](INSTALL.md#requirements) for dependencies by feature.
