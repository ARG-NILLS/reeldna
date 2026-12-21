# ReelDNA

[English](README.md) · [Español](README.es.md)　 /　 [📦 Instalación](docs/INSTALL.md) · [🎬 Ejemplos](examples/showcase/) · [v0.11.0](CHANGELOG.md)

**Convertí una idea en un video que puedas volver a producir.** ReelDNA elige herramientas según el proyecto, organiza los planos y revisa el audio, los subtítulos y el MP4.

**[🗂️ Archivo animado](skills/reeldna/references/archive.md)** · Buscá obras históricas CC0 según el guion, animá detalles y usá tu logo y tus tipografías.

[![ReelDNA junto a un ojo ilustrado, un televisor y tipografía animada](assets/showcase/hero.jpg)](examples/showcase/)

```sh
npx skills add ARG-NILLS/reeldna --skill reeldna
```

> Usá ReelDNA para una noticia con humor en 30 segundos y formato vertical. Armá un diálogo a dos voces. Animá un objeto para contar la historia y probá si el remate se entiende sin sonido.

## EN FIN. · Dos historias de 30 segundos

Un resultado de fútbol se convierte en un audio familiar interminable. En la segunda historia, dos alumnas le devuelven la pregunta al entrevistador. Mirá los videos subtitulados o explorá cómo se armó cada plano.

**[▶ El audio del tío](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/01-El-audio-del-tio.mp4)** · **[▶ ¿Quién entrevistó a quién?](https://github.com/ARG-NILLS/reeldna/releases/download/v0.7.0/02-Quien-entrevisto-a-quien.mp4)** · [Planos y verificaciones](examples/showcase/)

<details>
<summary>Ver las tres aperturas animadas de EN FIN.</summary>

![Pelota, televisor y balde en tres aperturas animadas](assets/showcase/preview.gif)

[Alternativa estática](assets/showcase/news.jpg)
</details>

## Qué elige la skill

- **[Humanizer](skills/reeldna/references/humanizer/spoken.md).** Antes de grabar, el agente revisa cómo suenan el guion nuevo y sus aperturas. Si traés un texto, lo conserva salvo que pidas reescribirlo. La guía completa viene incluida.
- **[Visual Craft Workflow](skills/reeldna/references/routing.md#visual-craft-workflow).** Si está instalada, se activa automáticamente para composición, movimiento y revisión del piloto sin sonido. ReelDNA marca los cuadros para revisar en el plan técnico y también funciona por su cuenta.
- **Motor.** Respeta la preferencia explícita y detecta el proyecto existente. Para uno nuevo evalúa HyperFrames, Canvas o FFmpeg. Reconoce proyectos Remotion.
- **Capas.** Sugiere Three.js para un objeto en 3D y GSAP para coordinar movimientos. Señala qué falta antes de renderizar.
- **Voz.** Revisa tiempos SRT y contrasta el texto con una transcripción. El reconocimiento local es opcional.

[Cómo decide](skills/reeldna/references/routing.md) · [Herramientas](skills/reeldna/references/tools.md) · [Subtítulos](skills/reeldna/references/voice-qa.md) · [Firma en cuatro voces](examples/showcase/#firma)

## Studio 3D · Mika

[![Mika con su megáfono en el visor 3D de ReelDNA](assets/studio/mika.png)](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-Studio-3D.html)

**[Descargá el visor](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-Studio-3D.html)** y abrilo en el navegador. Girá el personaje, probá los efectos y exportá el modelo animado. También podés [descargar el GLB](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-Mika.glb) directamente.

### Dos aperturas para una misma campaña

[![Cinco planos de la historia de ReelDNA](assets/studio/stories.jpg)](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-B-1440.mp4)

Cada historia dura 15 segundos. Cambian la pregunta inicial y la primera línea de voz. Los últimos 12 segundos muestran los mismos ejemplos y la misma invitación.

[Historia A · ¿Otra vez de cero?](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-A-1440.mp4) · [Historia B · ¿Y si tu reel ya tuviera estilo?](https://github.com/ARG-NILLS/reeldna/releases/download/v0.6.0/ReelDNA-B-1440.mp4) · [Código y descargas](examples/megaphone/) · [Kit 3D](skills/reeldna/kit/studio3d/)

## Colección 01 · Tres campañas ficticias

Cada pieza dura 12 segundos. Abrí la vista previa para descargar el video con sonido.

<table>
<tr><td width="33%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.5.0/nacar.mp4"><img width="100%" src="assets/collection/nacar.gif" alt="NÁCAR · Sérum en vidrio ámbar"></a></td><td width="33%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.5.0/pulso.mp4"><img width="100%" src="assets/collection/pulso.gif" alt="PULSO · Festival de música electrónica"></a></td><td width="33%"><a href="https://github.com/ARG-NILLS/reeldna/releases/download/v0.5.0/cumbre.mp4"><img width="100%" src="assets/collection/cumbre.gif" alt="CUMBRE · Travesía en la Patagonia"></a></td></tr>
<tr><td align="center"><b>NÁCAR</b><br>Producto 3D<br><a href="examples/collection/nacar/">Código</a> · <a href="assets/collection/nacar.jpg">Afiche</a></td><td align="center"><b>PULSO</b><br>Tipografía y ritmo<br><a href="examples/collection/pulso/">Código</a> · <a href="assets/collection/pulso.jpg">Afiche</a></td><td align="center"><b>CUMBRE</b><br>Ilustración animada<br><a href="examples/collection/cumbre/">Código</a> · <a href="assets/collection/cumbre.jpg">Afiche</a></td></tr>
</table>

1080 × 1920 · 30 fps · Música original · [Descargas y auditorías](examples/collection/)

## Requisitos

Usá Python 3.10+, FFmpeg y ffprobe. Las composiciones de HyperFrames también requieren Node.js. [Dependencias y actualización](docs/INSTALL.md) · [Compatibilidad por agente](docs/COMPATIBILITY.md)

> Usá ReelDNA para un anuncio de café de 12 segundos. Mostrá cómo cambia el grano al molerlo. Proponé tres aperturas y compará dos con el mismo audio. Prepará el piloto y revisalo antes de exportar.

## Flujo de trabajo

![Idea, estilo, tiempos, piloto, revisión, render y auditoría](assets/pipeline.svg)

1. **Definí el estilo.** Partí de un brief original. Estudiá una referencia autorizada para entender una técnica o compará tres para detectar patrones.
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
