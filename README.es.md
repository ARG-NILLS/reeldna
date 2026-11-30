<p align="center">
  <img src="assets/banner.svg" alt="ReelDNA — ingeniería inversa del estilo de edición de cualquier reel" width="100%">
</p>

<p align="center">
  <a href="assets/demo/reeldna-trailer.mp4"><img src="assets/demo/reeldna-trailer.gif" alt="Trailer de ReelDNA (22 s)" width="100%"></a>
  <br><sub>Este trailer es una corrida de ReelDNA: un showreel de referencia → <code>style_spec.json</code> → HyperFrames. <a href="assets/demo/reeldna-trailer.mp4">MP4 con sonido</a> · <a href="demo/film">código</a></sub>
</p>

<p align="center">
  <a href="README.md">English</a> · <b>Español</b>
</p>

---

**ReelDNA** le enseña a tu agente de IA a mirar tres reels de referencia, extraer la *gramática* que los hace funcionar (ritmo de cortes, tipografía, paleta, transiciones, gancho) y producir videos nuevos con ese estilo, sin editor manual.

Es una **Agent Skill** (`SKILL.md`) más **hooks de guardia**. No es un servidor MCP ni trae binarios.

> **Vos das:** 3 videos de referencia + un guion.
> **Recibís:** `style_spec.json` (el contrato de estilo) y un `final.mp4` renderizado. Después el estilo se empaqueta como skill reutilizable.

## Cómo funciona

<p align="center">
  <img src="assets/pipeline.svg" alt="Flujo de ReelDNA" width="100%">
</p>

1. **Curaduría:** 3 referencias coherentes. Un proyecto, un estilo.
2. **Descomposición:** frames → contact sheet → `style_spec.json` *(compuerta)*.
3. **Setup:** HyperFrames y conectores.
4. **Assets:** primero la voz, después imágenes y SFX.
5. **Composición** en HyperFrames.
6. **Auditoría y render** de `final.mp4` *(compuerta)*.
7. **Empaquetado** como skill reutilizable.

Las compuertas son hooks: el agente no puede componer sin `style_spec.json` ni cerrar sin un `final.mp4` válido.

## Instalación rápida

```bash
git clone https://github.com/<tu-usuario>/reeldna.git
cd reeldna
bash install.sh
```

Después, en Claude Code: `/reverse-video` o *"replicá el estilo de estos 3 reels: <links>"*.

`install.sh` copia la skill a `~/.claude/skills/reeldna/` y los hooks a `~/.claude/hooks/reverse-video/`, e imprime el bloque para fusionar en tu `settings.json`. No edita tu configuración por vos.

Requisitos y pasos completos: [docs/INSTALL.md](docs/INSTALL.md).

## Estado

**Beta.** Los scripts de hooks están probados con entradas simuladas. El pipeline completo de 7 fases todavía no se validó de punta a punta con referencias reales. Los hooks de Hermes y OpenClaw son experimentales.

## Uso responsable

ReelDNA extrae **estructura, tiempos y lenguaje visual**, nunca guiones, marcas ni material protegido. Usá solo referencias que tengas permiso de analizar y respetá los términos de cada plataforma.

## Créditos

Flujo adaptado del video de Lorena Bordonaba, con principios de REA y RAE y render con HyperFrames (HeyGen). Links en el [README en inglés](README.md#credits).

## Licencia

[MIT](LICENSE)
