# Changelog

## 0.1.0 — 2026-11-29 (beta)

- Renamed from `reverse-video-motion-studio` to **ReelDNA**.
- Claude Code hooks rewritten with the real nested schema; they now block with `exit 2`.
- New gates: compose-requires-style-spec, final.mp4 validation via `ffprobe`, loop-safe Stop hook.
- `SKILL.md` frontmatter reduced to supported fields (`name`, `description`).
- Paths unified under `./motion/`; hooks auto-detect it.
- Hermes and OpenClaw hooks kept as experimental (schemas unverified).
- Removed watermarked diagrams.
