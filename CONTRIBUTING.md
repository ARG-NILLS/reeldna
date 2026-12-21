# Contributing to ReelDNA

The most valuable contribution is **a real run report**: run the 7 phases on references you may legally analyze and open an issue (there is a template) with what worked and what broke. Do not attach the reference videos.

## Rules

- Keep `SKILL.md` under 500 lines. Move detail to `docs/`.
- Hooks block only with `exit 2`, never loop (respect `stop_hook_active`), and exit 0 outside a ReelDNA workspace.
- Every hook change needs a case in `tests/hooks.test.sh`.
- Never commit API keys, reference videos, downloaded media or third-party audio.
- Do not add references, scripts or brand assets you do not own.
- Be kind: see the [code of conduct](CODE_OF_CONDUCT.md). Security issues go through [SECURITY.md](SECURITY.md), not public issues.

## Before opening a PR

```bash
python -m pip install numpy opencv-python-headless
python -B -m unittest discover -s tests -p 'test_*.py'
bash tests/hooks.test.sh
npm install --no-save --package-lock=false --ignore-scripts gsap@3.15.1
bash tests/install.test.sh
shellcheck -x -S warning install.sh tests/*.sh hooks/claude-code/*.sh hooks/hermes/*.sh
claude plugin validate .
```

CI runs the Python, hook, installer, JSON and ShellCheck checks on main, feature branches and pull requests. Run the Claude plugin validator locally when available.

## Pull requests

One topic per PR. Update `CHANGELOG.md`, and `docs/COMPATIBILITY.md` if behavior changes.
