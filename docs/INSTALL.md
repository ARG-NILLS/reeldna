# Installing ReelDNA

ReelDNA is an Agent Skill (`skills/reeldna/SKILL.md`) for any AI agent, plus optional guard hooks that enforce its gates. Pick one path.

## Inicio rápido en español

1. Instalá la skill desde tu proyecto con `npx skills add ARG-NILLS/reeldna --skill reeldna`. Elegí un agente y abrí una sesión nueva. Para instalar a mano, copiá la carpeta completa `skills/reeldna/`.
2. Prepará Python 3.10+, FFmpeg y ffprobe. Para medir referencias, instalá `python -m pip install numpy opencv-python-headless` en un entorno aislado. Si tu intérprete se llama `python3`, usá ese nombre.
3. Revisá el plan automático y sus dependencias. Para HTML y SVG editables podés usar HyperFrames. Los generadores locales de [la colección](../examples/collection/) detallan sus propios requisitos. Las fuentes del kit incluyen sus licencias.
4. Para actualizar desde 0.4.x, guardá tus cambios locales y actualizá juntos la skill y los hooks. El instalador manual conserva `settings.json`. Probá los comandos de [verificación](#verify) desde una copia del repositorio.

## 0.11.0 · Humanizer

Actualizá la carpeta completa de ReelDNA y abrí una sesión nueva. El agente usa la guía incluida al crear guiones. No requiere instalar otra skill. Para probarla, pedí un guion de quince segundos en español rioplatense con dos personas que se ponen de acuerdo para retirar un pedido.

Update the whole ReelDNA folder and start a new session. The [spoken editing guide](../skills/reeldna/references/humanizer/spoken.md) and checker work offline. Run `python -B skills/reeldna/scripts/humanize.py guide` from a checkout to inspect the complete instructions.

## 0.9.0 · Visual Craft Workflow

Actualizá la carpeta completa `skills/reeldna` y abrí una sesión nueva. Si ya tenés Visual Craft Workflow, se activa automáticamente en las tareas visuales. Podés seguir usando ReelDNA sola. Conservá tus perfiles privados aparte.

Update the entire skill folder and start a fresh session. Visual Craft Workflow is optional and installed separately. From a checkout, inspect the [local selection](../skills/reeldna/references/routing.md#visual-craft-workflow) with this offline command.

```sh
python -B skills/reeldna/scripts/route.py tests/direction/brief.json
```

Look for `visual_craft.status` in the plan. Use `routing.visual_craft` set to false to skip it for one brief.

## 0.8.0 · Archivo animado / Historical motion

Update the full skill folder. The [optional archive renderer](../skills/reeldna/references/archive.md) needs Python Playwright, Chrome and FFmpeg. Keep brand files in a private folder outside the install. Las marcas se conservan aparte y cada proyecto elige su propio perfil.

## 0.7.0 · Tool selection / Selección automática

[Download the standalone skill ZIP](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/ReelDNA-skill-v0.7.0.zip) or update the complete `skills/reeldna` folder. Preserve local customizations and use a fresh agent session. The new planner and SRT-only checks use the Python standard library. Extra model weights and services are optional.

La actualización incluye la carpeta completa. Conservá las personalizaciones locales. Si usás una carpeta enlazada, actualizá su destino una sola vez. El planificador no instala dependencias. Revisá `missing` y `fallback` antes de exportar.

From a checkout / Desde el repositorio

```sh
python -B skills/reeldna/scripts/direction.py examples/showcase/news/river/brief.json --project . --out motion
python -B skills/reeldna/scripts/check_voice.py examples/showcase/news/river/captions.srt --transcript examples/showcase/news/river/transcript.json --duration 30 --lang es
```

Inspect `motion/analysis/tool_plan.json`. A status of `needs_setup` identifies missing render prerequisites. It does not prevent you from reading the plan. See [routing](../skills/reeldna/references/routing.md) and [offline voice checks](../skills/reeldna/references/voice-qa.md).

## Studio 3D · 0.6.0

[Descargá el visor](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-Studio-3D.html) y abrilo en un navegador con WebGPU o WebGL 2. Para generar escenas nuevas, consultá el [kit](../skills/reeldna/kit/studio3d/). Si usás 0.5.x, actualizá la carpeta completa de la skill para incorporar el kit.

[Download the offline viewer](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-Studio-3D.html) and open the HTML file in a browser with WebGPU or WebGL 2. When upgrading from 0.5.x, refresh the entire skill directory. Building the 3D examples uses Node.js, Three.js and esbuild. C++17 is only needed to regenerate the particle preset. [Build instructions](../examples/megaphone/).

## Requirements

| Component | Required for | Setup |
|---|---|---|
| Python 3.10+ | Planning, audits, Claude Code validation hooks | Use `python` or `python3` on PATH |
| FFmpeg and ffprobe | Media measurements, pilot generation, decoding and encoding | `brew install ffmpeg` · `sudo apt install ffmpeg` · `winget install Gyan.FFmpeg` |
| NumPy and OpenCV | Motion analysis | `python -m pip install numpy opencv-python-headless` in a virtual environment |
| Node.js and npx | HTML projects using HyperFrames | [Node.js](https://nodejs.org) and the [production guide](../skills/reeldna/references/production.md) |
| Bash | Manual Claude Code install and hooks | Git Bash on Windows |
| gallery-dl or yt-dlp | Optional authorized downloads | Prefer local files |

The [collection](../examples/collection/) includes per-project build instructions. The standard workflow can run on local assets. Paid image or narration services are optional. Obtain approval before spending credits. Keep credentials outside the repository.

**Upgrading from 0.4.x.** Preserve local customizations and update the entire skill and hooks together using your original installation method. Keep existing classic specs or migrate a measured profile with `python skills/reeldna/scripts/audit_render.py migrate examples/run-01/style_spec.json --out migrated.json`. A legacy MP4 alone no longer passes the delivery gate.

## A. Any AI agent (recommended)

ReelDNA is a standard [Agent Skill](https://agentskills.io). The open-source [`skills` CLI](https://github.com/vercel-labs/skills) installs it into the skills folder of each agent it detects:

```bash
npx skills add ARG-NILLS/reeldna --skill reeldna                       # project scope, detected agents
npx skills add ARG-NILLS/reeldna --skill reeldna -g                    # user-wide
npx skills add ARG-NILLS/reeldna --skill reeldna -a codex -a cursor    # specific agents
npx skills add heygen-com/hyperframes                  # for HTML compositions
```

See [compatibility](COMPATIBILITY.md) for installation coverage and verification limits.

In these agents the phase gates are **instructions** the agent follows from `SKILL.md`. For enforced gates, use Claude Code (B or C) or port the hooks to your agent (see D).

To install by hand instead, copy `skills/reeldna/` into the agent's skills folder as described in its documentation (for example `.agents/skills/reeldna/`).

## B. Claude Code plugin (skill + enforced gates)

```bash
claude plugin marketplace add ARG-NILLS/reeldna
claude plugin install reeldna@reeldna
```

Start a new session and check the three plugin entries in `/hooks`. The plugin supplies its own hook configuration. Disable any time with `claude plugin disable reeldna@reeldna`. If you also installed the skill with `npx skills`, that's fine: the hooks only come from the plugin.

## C. Manual install for Claude Code

```bash
git clone https://github.com/ARG-NILLS/reeldna.git
cd reeldna
bash install.sh
```

`install.sh` copies the skill to `~/.claude/skills/reeldna/` and the hooks to `~/.claude/hooks/reeldna/` (or under `$CLAUDE_HOME` if set). It then prints a `hooks` block with the real install path. Merge that block into `~/.claude/settings.json` **without overwriting your existing hooks**: each event (`PreToolUse`, `Stop`) is an array, so append ReelDNA's entries to it. Check the result with `/hooks` inside Claude Code.

## D. Enforced gates in other agents

The hook scripts in `hooks/claude-code/` are plain bash: they read a JSON event on stdin (`tool_input.file_path`, `stop_hook_active`), use `CLAUDE_PROJECT_DIR` or the current directory as the project root, and block with exit code 2. Any agent with pre-tool and stop hooks can call them through a small adapter. Contributions of tested adapters are welcome.

Experimental ports already in the repo (schemas not verified against their docs; read the files before using them):

- **Hermes Agent:** `hooks/hermes/video_rea_guard.sh` + `hooks/hermes/config_snippet.yaml`. Advisory only: prints the cache hint and a warning, never blocks.
- **OpenClaw:** `hooks/openclaw/video-gates/` (`HOOK.md` + `handler.ts`). Stop gate only.

## When do the enforced gates activate?

Only inside a ReelDNA workspace: a project with a `motion/` folder (the skill creates it), or a project whose root contains a `.reeldna` marker file. Everywhere else they exit immediately, so a global install does not affect your other projects.

| Hook | Blocks when |
|---|---|
| Compose gate | A tool writes a file under `composition/` and `analysis/style_spec.json` is missing, incomplete or contains invalid values |
| Stop gate | `composition/index.html` exists and delivery lacks a matching MP4 and audit. Drafts and pending pilots can stop. The second attempt is allowed to prevent loops. |
| Cache hint | Never blocks; adds a reminder before Higgsfield calls when `assets/images/` has files |

Set `analysis/stage.json` explicitly. Use `{"stage":"draft"}` during production, `{"stage":"pilot_pending"}` during review and e.g. `{"stage":"delivery","lang":"es"}` for delivery. Without a marker the stop hook assumes delivery. The hook checks the style spec and any accompanying timeline and manifest. For a procedural build without HTML, run the [audit commands](../skills/reeldna/references/production.md) directly.

## Verify

From the repository root, validate the included style and build a shot plan into a new folder without rendering a video.

```bash
python skills/reeldna/scripts/audit_render.py spec examples/run-01/style_spec.json
python skills/reeldna/scripts/direction.py tests/direction/brief.json --out motion-test
```

For contributor checks, see [CONTRIBUTING.md](../CONTRIBUTING.md).
