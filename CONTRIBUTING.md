# Contributing to ReelDNA

Most valuable contribution: **a real run report**. Run the 7 phases on references you may legally analyze and open an issue with what worked and what broke.

## Rules

- Keep `SKILL.md` under 500 lines. Move detail to `docs/`.
- Hooks must block only with `exit 2` and must never loop (respect `stop_hook_active`).
- A hook change needs a test: show the input you piped in and the exit code you got.
- Never commit API keys, reference videos or generated media.
- Do not add references, scripts or brand assets you do not own.

## Hook test pattern

```bash
echo '{}' | CLAUDE_PROJECT_DIR="$PWD/tmp" bash hooks/claude-code/rea_stop_gate.sh; echo "exit=$?"
```

## Pull requests

One topic per PR. Update `CHANGELOG.md` and, if behavior changes, `docs/COMPATIBILITY.md`.
