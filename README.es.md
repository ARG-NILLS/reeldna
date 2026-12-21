<p align="center"><img src="assets/banner.svg" width="100%" alt="ReelDNA · Motion design agent skill"></p>

<p align="center"><a href="README.md">English</a> · <a href="README.es.md">Español</a>　 /　 <a href="docs/INSTALL.md">Instalación</a> · <a href="examples/collection/">Proyectos</a> · <a href="https://github.com/ARG-NILLS/reeldna/releases/tag/v0.5.0">v0.5.0</a></p>

**ReelDNA** convierte una idea o un estilo de edición en un video que podés volver a producir. Tu agente prepara el guion por planos, compara aperturas y verifica el MP4 final.

## Colección 01 · Tres campañas ficticias

Cada pieza dura 12 segundos. Abrí la vista previa para descargar el video con sonido.

<table>
<tr><td width="33%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.5.0/nacar.mp4"><img width="100%" src="assets/collection/nacar.gif" alt="NÁCAR · Sérum en vidrio ámbar"></a></td><td width="33%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.5.0/pulso.mp4"><img width="100%" src="assets/collection/pulso.gif" alt="PULSO · Festival de música electrónica"></a></td><td width="33%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.5.0/cumbre.mp4"><img width="100%" src="assets/collection/cumbre.gif" alt="CUMBRE · Travesía en la Patagonia"></a></td></tr>
<tr><td align="center"><b>NÁCAR</b><br>Producto 3D<br><a href="examples/collection/nacar/">Código</a> · <a href="assets/collection/nacar.jpg">Afiche</a></td><td align="center"><b>PULSO</b><br>Tipografía y ritmo<br><a href="examples/collection/pulso/">Código</a> · <a href="assets/collection/pulso.jpg">Afiche</a></td><td align="center"><b>CUMBRE</b><br>Ilustración animada<br><a href="examples/collection/cumbre/">Código</a> · <a href="assets/collection/cumbre.jpg">Afiche</a></td></tr>
</table>

1080 × 1920 · 30 fps · Música original · [Descargas y auditorías](examples/collection/)

## Probá el estudio 3D

Girá el personaje, exportá un GLB animado y compará dos aperturas para Stories. [Mika](examples/megaphone/) · [Three.js · WebGPU · WebGL 2 · TSL](skills/reeldna/kit/studio3d/) · [C++17](skills/reeldna/kit/studio3d/particles/)

## Instalación

```sh
npx skills add ARG-NILLS/reeldna --skill reeldna
```

Usá Python 3.10+, FFmpeg y ffprobe. Los proyectos HTML también usan Node.js y HyperFrames. [Dependencias y actualización](docs/INSTALL.md) · [Compatibilidad por agente](docs/COMPATIBILITY.md)

> Usá ReelDNA para un anuncio de café de 12 segundos. Mostrá cómo cambia el grano al molerlo. Proponé tres aperturas y compará dos con el mismo audio. Prepará el piloto y revisalo antes de exportar.

## Flujo de trabajo

![Idea, estilo, tiempos, piloto, revisión, render y auditoría](assets/pipeline.svg)

1. **Definí el estilo.** Partí de un brief original, una referencia autorizada para un perfil limitado o tres para comparar patrones.
2. **Dirigí cada plano.** El agente registra el estilo, las aperturas y los momentos clave en cuadros. Fijá la voz y los eventos antes de animar.
3. **Revisá el piloto.** Seis segundos reúnen la apertura y el momento crítico. Cuatro revisiones cubren comprensión, técnica, estilo y variantes. El editor decide.
4. **Generá y verificá.** Usá HTML, SVG, una escena 3D o cuadros generados con código. El agente decodifica el MP4, contrasta el formato y guarda su huella. Revisá a ojo los cortes y escuchá la mezcla.

[Guía de la skill](skills/reeldna/SKILL.md) · [Análisis](skills/reeldna/references/motion-analysis.md) · [Dirección y revisión](skills/reeldna/references/direction.md) · [Comandos](skills/reeldna/references/production.md)

## Casos y límites

- [Run 01](examples/run-01/) usa tres referencias. [Run 02](examples/run-02/) lleva un estilo a dos idiomas. El [tráiler](assets/demo/reeldna-trailer.es.mp4) incluye [fuentes editables](demo/film/).
- La colección usa ideas originales. La revisión por agentes no mide retención ni ventas. En NÁCAR el detector omitió tres cortes con tonos parecidos.
- Claude Code ofrece controles opcionales mediante hooks. Hermes y OpenClaw siguen en prueba. En otros agentes el flujo depende de las instrucciones.
- Usá material autorizado. Conservá tus referencias en privado. Pedí permiso antes de gastar créditos o publicar contenido.

[Créditos](README.md#credits) · [Contribuir](CONTRIBUTING.md) · [Seguridad](SECURITY.md) · [MIT](LICENSE) · [Cambios](CHANGELOG.md)
