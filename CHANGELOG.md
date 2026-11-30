# Changelog

## 0.1.1 — 2026-11-30 (beta)

- Fixed: the slash command is `/reeldna` (docs said `/reverse-video`, which does not exist).
- Hooks now install to `~/.claude/hooks/reeldna/` (was `reverse-video/`). If you installed 0.1.0, update the paths in your `settings.json`.
- Shell scripts are committed as executable (needed by the Hermes hook).
- Status badge uses the brand `gate` color `#F5A524`.

## 0.1.0 — 2026-11-29 (beta)

- Renamed from `reverse-video-motion-studio` to **ReelDNA**.
- Claude Code hooks rewritten with the real nested schema; they now block with `exit 2`.
- New gates: compose-requires-style-spec, final.mp4 validation via `ffprobe`, loop-safe Stop hook.
- `SKILL.md` frontmatter reduced to supported fields (`name`, `description`).
- Paths unified under `./motion/`; hooks auto-detect it.
- Hermes and OpenClaw hooks kept as experimental (schemas unverified).
- Removed watermarked diagrams.
