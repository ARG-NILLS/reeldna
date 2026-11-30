# ReelDNA brand

Source of truth for colour, type and the mark. Machine-readable tokens: [`palette/tokens.json`](palette/tokens.json), [`palette/tokens.css`](palette/tokens.css).

<p align="center"><img src="logo/lockup-horizontal-gradient.svg" width="70%" alt="ReelDNA lockup"></p>

## The idea

A play button whose three sides are DNA ladders, inside an open reel ring. Video (play) built from its own code (DNA). Two strands, two colours: **helix** green and **ultra** violet.

## Core palette

| Token | Hex | Role |
|---|---|---|
| `void` | `#0B0D12` | Ground. Backgrounds of every dark surface. |
| `graphite` | `#131722` | Surface. Cards, code blocks, panels. |
| `slate` | `#232A38` | Lines. Borders, dividers, inactive strokes. |
| `fog` | `#8F98AD` | Muted text. Captions, secondary labels. |
| `paper` | `#F2F4F8` | Ink on dark, ground on light. |
| `helix` | `#14E39A` | Primary accent. One focus per frame: the word DNA, the payoff, the CTA. |
| `ultra` | `#8B6CFF` | Secondary accent. The second strand; never competes with helix in the same word. |
| `signal` | `#4F7BFF` | Tertiary. Links and the electric-blue mark variant only. |
| `gate` | `#F5A524` | Status only: hooks, gates, warnings. Never decorative. |
| `fault` | `#FF5470` | Status only: errors and failed checks. |

Strand gradient (mark only): `#14E39A` → `#8B6CFF` at 135°.

<p align="center"><img src="palette/palette.svg" width="100%" alt="Palette sheet"></p>

## Contrast (WCAG 2.x, computed)

| Foreground | Background | Ratio | Body text (4.5) | Large text (3.0) |
|---|---|---|---|---|
| `paper` | `void` | 17.65:1 | pass | pass |
| `fog` | `void` | 6.72:1 | pass | pass |
| `helix` | `void` | 11.55:1 | pass | pass |
| `ultra` | `void` | 5.26:1 | pass | pass |
| `signal` | `void` | 5.19:1 | pass | pass |
| `gate` | `void` | 9.52:1 | pass | pass |
| `fault` | `void` | 6.25:1 | pass | pass |
| `paper` | `graphite` | 16.25:1 | pass | pass |
| `void` | `paper` | 17.65:1 | pass | pass |
| `void` | `helix` | 11.55:1 | pass | pass |

## Rules

- **Ration the accent.** `helix` marks one focus per frame or screen: the word *DNA*, the payoff, the call to action.
- **Gradient lives only in the mark.** Never on backgrounds, cards or type.
- **Flat, no glow.** The glowing renders in `reference/` are presentation mockups; production files are flat vectors.
- **Status colours are not brand colours.** `gate` and `fault` only mean "check" and "failed".
- **On light grounds** use `lockup-horizontal-on-light.svg` (void ink, helix-700 accent).
- **Clear space** around the mark: at least the ring stroke × 4 on every side. Minimum size: 24 px for the mark, 120 px wide for the lockup.

## Type

| Role | Family | Use |
|---|---|---|
| Display | Bricolage Grotesque Bold, tracking −3% | Wordmark, titles |
| Body | Instrument Sans | Paragraphs, UI |
| Mono | Geist Mono | Code, file names, labels |

All three are SIL Open Font License 1.1. Wordmark text in the SVGs is converted to outlines.

## Files

| File | Use |
|---|---|
| `logo/mark-gradient.svg` | Primary mark |
| `logo/mark-green.svg`, `mark-electric.svg`, `mark-white.svg`, `mark-void.svg` | Single-colour and alternate marks |
| `logo/app-icon.svg` | Avatar, favicon, social icon |
| `logo/lockup-{horizontal,stacked}-{gradient,green,electric,white}.svg` | Mark + wordmark on dark |
| `logo/lockup-horizontal-on-light.svg` | Light backgrounds |
| `reference/logo-concepts.png` | Concept board supplied by the project owner (MOMENTUM) as the brief for the mark. Reference only: every production file in `logo/` was redrawn from scratch as flat vectors. Released with the repo under the MIT license |
