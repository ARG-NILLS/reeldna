<p align="center">
  <img src="assets/banner.svg" alt="ReelDNA — ingeniería inversa del estilo de edición de un reel, como skill para cualquier agente de IA" width="100%">
</p>

<p align="center">
  <a href="assets/demo/reeldna-trailer.mp4"><img src="assets/demo/reeldna-trailer.gif" alt="Trailer de ReelDNA (22 s)" width="100%"></a>
  <br><sub>Trailer hecho con el método de ReelDNA: un estilo descompuesto en <a href="demo/film/analysis/style_spec.json"><code>style_spec.json</code></a> y renderizado con HyperFrames. Es una demo de una sola referencia en 16:9, no una corrida completa de 3 referencias. <a href="assets/demo/reeldna-trailer.es.mp4">MP4 en español</a> · <a href="assets/demo/reeldna-trailer.mp4">MP4 en inglés</a> · <a href="demo/film-es">código (ES)</a></sub>
</p>

<p align="center">
  <a href="README.md">English</a> · <b>Español</b>
</p>

---

**ReelDNA** le enseña a tu agente de IA a mirar tres reels de referencia, extraer la *gramática* que los hace funcionar (ritmo de cortes, tipografía, paleta, transiciones, gancho) y producir videos nuevos con ese estilo, sin editor manual.

> **Vos das:** 3 videos de referencia + un guion.
> **Recibís:** una contact sheet, `style_spec.json` (el contrato de estilo), un `final.mp4` renderizado y una skill reutilizable que hace el próximo video solo con un guion nuevo.

Es una **[Agent Skill](https://agentskills.io) abierta** (`SKILL.md`): funciona en cualquier agente de IA que lea skills, con **hooks de guardia** opcionales que hacen cumplir el flujo donde el agente los soporta. Sin servidor MCP, sin binarios, sin cuentas, y ReelDNA no recolecta nada (HyperFrames tiene su propia telemetría desactivable: `npx hyperframes telemetry`).

## Hecho con ReelDNA

<table>
  <tr>
    <td align="center" width="50%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.4.1/reeldna-run02-narrated.es.mp4"><img src="assets/demo/run02-preview.es.gif" alt="Run 02, español: reel de grabados narrado por la voz de ReelDNA (vista previa, sin sonido)" width="300"></a></td>
    <td align="center" width="50%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.4.1/reeldna-run02-narrated.en.mp4"><img src="assets/demo/run02-preview.en.gif" alt="Run 02, inglés: reel de grabados narrado por la voz de ReelDNA (vista previa, sin sonido)" width="300"></a></td>
  </tr>
  <tr>
    <td align="center"><b>Run 02 · Español</b> · 22 s · 9:16<br><sub><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.4.1/reeldna-run02-narrated.es.mp4">▶ Ver con sonido</a></sub></td>
    <td align="center"><b>Run 02 · English</b> · 22 s · 9:16<br><sub><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.4.1/reeldna-run02-narrated.en.mp4">▶ Watch with sound</a></sub></td>
  </tr>
</table>

Un reel vertical para historias, Reels, TikTok y Shorts. El agente copió el estilo de edición de un reel de referencia y lo reconstruyó con la marca propia de ReelDNA. Las imágenes son grabados de dominio público de The Met, la música se generó localmente con MusicGen y la narración es una voz local de Chatterbox. Cada frase se eligió entre 8 y 12 tomas, puntuadas por calidad de voz y verificadas contra el guion. Cómo se hizo: [examples/run-02](examples/run-02/README.md).

## Instalación

**Cualquier agente de IA** (Codex, Cursor, Gemini CLI, Copilot, Claude Code, Windsurf, Antigravity, OpenCode y más de 70):

```bash
npx skills add ARG-NILLS/reeldna         # detecta tus agentes e instala la skill
npx skills add heygen-com/hyperframes    # el motor de render que usa ReelDNA
```

Elegí agentes puntuales con `-a` (por ejemplo `-a codex -a cursor`) o instalala para tu usuario con `-g`.

**Claude Code con compuertas obligatorias** (suma los tres hooks):

```bash
claude plugin marketplace add ARG-NILLS/reeldna
claude plugin install reeldna@reeldna
```

Después pedile a tu agente *"replicá el estilo de estos 3 reels: <links>"*. Te pide el guion y un modo de producción: **híbrido con imágenes**, **100% motion graphics HTML** (sin créditos) o **edición de video propio**.

Requiere `ffmpeg`/`ffprobe`, `node`/`npx` y Python 3 (`pip install gallery-dl yt-dlp`). Instalación manual y detalles por agente: [docs/INSTALL.md](docs/INSTALL.md).

## Cómo funciona

<p align="center">
  <img src="assets/pipeline.svg" alt="Flujo de ReelDNA" width="100%">
</p>

1. **Curaduría:** 3 referencias de un mismo estilo y un modo de producción.
2. **Descomposición:** mediciones con ffprobe, detección de cortes, frames, contact sheet, `style_spec.json` *(compuerta)*.
3. **Setup:** HyperFrames y solo los conectores que tu modo necesita.
4. **Primero el audio:** voz y tiempos por palabra antes de animar; reutilizar assets locales antes de generar.
5. **Composición** en HyperFrames, validada con `hyperframes check`.
6. **Render y auditoría de paridad:** resolución, fps y densidad de cortes del gancho medidos contra el spec *(compuerta)*.
7. **Empaquetado:** el estilo validado se vuelve su propia skill.

| Hook | Evento | Qué hace |
|---|---|---|
| `rea_compose_gate.sh` | `PreToolUse` | Bloquea escribir en `composition/` hasta que exista `analysis/style_spec.json` |
| `rea_stop_gate.sh` | `Stop` | Con una composición creada, no deja cerrar hasta que `output/final.mp4` sea un video real |
| `rea_cache_hint.sh` | `PreToolUse` · Higgsfield | Recuerda reutilizar `assets/images/` antes de gastar créditos |

Todos los agentes siguen las fases y compuertas de `SKILL.md`; donde el agente soporta hooks (hoy, el plugin de Claude Code) además se hacen cumplir. Los hooks solo actúan dentro de un workspace de ReelDNA (un proyecto con `motion/` o un marcador `.reeldna`). En cualquier otro proyecto salen sin hacer nada.

## Estado

**Beta.** La skill se instala en todos los agentes que probamos, los hooks tienen tests (`tests/hooks.test.sh`) y el plugin de Claude Code se instala limpio. El pipeline de 7 fases ya se validó una vez de punta a punta con 3 referencias reales: [Run 01](examples/run-01/README.md). Las compuertas funcionaron, la auditoría detectó una diferencia real que se corrigió en una iteración y el estilo quedó empaquetado como skill. [Run 02](examples/run-02/README.md) toma el estilo de un reel puntual y lo lleva a una pieza de grabados en inglés y español, con arte de dominio público y música local. Los hooks de Hermes y OpenClaw son experimentales. La skill está escrita en inglés y el agente te responde en tu idioma.

## Uso responsable

ReelDNA extrae **estructura, tiempos y lenguaje visual**: nunca guiones, voces, música, logos ni footage de las referencias. La skill le indica al agente descargar solo referencias que tengas permiso de analizar, respetar los términos de cada plataforma, no saltear logins ni protecciones, dejar las referencias fuera del resultado y del repo, y avisar antes de cualquier generación paga.

## Créditos, contribuciones y licencia

Créditos completos en el [README en inglés](README.md#credits). Para contribuir: [CONTRIBUTING.md](CONTRIBUTING.md), [código de conducta](CODE_OF_CONDUCT.md) y [seguridad](SECURITY.md). Licencia [MIT](LICENSE).
