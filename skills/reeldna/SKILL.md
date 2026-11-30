---
name: reeldna
description: Aplica ingeniería inversa a 3 videos de referencia (Reels / motion graphics) para extraer su estilo (contact sheet + style_spec.json) y producir videos nuevos con HyperFrames, voz e imágenes por MCP/API, con auditoría de paridad y empaquetado como skill reutilizable. Usar cuando el usuario pida replicar el estilo de un reel, hacer ingeniería inversa de un video, crear un video con hyperframes o invoque /reverse-video.
---

# ReelDNA — Reverse Video Motion Studio (REA + RAE)

Sistema operativo paso a paso para que un agente de IA replique cualquier estilo de edición de video (Motion Graphics, Reels narrativos, piezas con B-roll o edición de video propio) aplicando ingeniería inversa sistemática, sin abrir editores manuales tradicionales.

Basado en el flujo de 7 pasos documentado en [Ingeniería inversa para editar vídeos con Claude (Lorena Bordonaba)](https://www.youtube.com/watch?v=7Z8BTSx8TNs) y estructurado con los principios de [REA (Reverse Engineer Anything)](https://github.com/songshikang0111/awesome-REA-cases/blob/main/INDEX.en.md) y [RAE (Reverse API Engineer)](https://medium.com/@technicalbot/rae-termux-reverse-engineer-any-website-793c4f8fc292).

---

## 1. Arquitectura de Principios (REA + RAE)

El agente **debe** operar bajo estas dos capas de ingeniería en cada ejecución:

| Capa | Principio Operativo | Aplicación Concreta en este Flujo |
| :--- | :--- | :--- |
| **REA (Reverse Engineer Anything)** | **Descomposición sin código fuente** | Nunca imitar "de memoria". Descargar 3 referencias coherentes, extraer frames y construir un `contact_sheet.png` + `style_spec.json` con métricas observables (ritmo de corte, tipografía, paleta, entradas/salidas). |
| **REA (Reverse Engineer Anything)** | **Paridad conductual verificable** | No copiar contenido ni guiones ajenos: abstraer la *gramática visual* que hace que el formato funcione y auditar el render final contra `style_spec.json` antes de entregar. |
| **RAE (Reverse API Engineer)** | **Encapsulación de herramientas (CLI / API / MCP)** | Tratar cada plataforma externa (Pinterest, Higgsfield, Fish Audio, Pixabay, HyperFrames) como una interfaz determinista con contrato de entrada/salida, manejo de autenticación y *fallback* local. |
| **RAE (Reverse API Engineer)** | **Control de estado y presupuesto vía Hooks** | Aplicar compuertas (`PreToolUse`, `PostToolUse`, `Stop`) para optimizar consumo de tokens/créditos, reutilizar caché local de assets y evitar renders rotos. |

---

## 2. Estructura de Directorios del Proyecto

> Todas las rutas `./references`, `./analysis`, `./assets`, `./composition`, `./output` de esta skill son relativas a la raíz del workspace de video (`./motion/`). Los hooks detectan `./motion` automáticamente.

Antes de ejecutar cualquier descarga o generación, el agente debe inicializar esta estructura en la carpeta de trabajo (por ejemplo, `./motion/`):

```text
motion/
├── references/          # Videos de referencia descargados (3 muestras del mismo estilo)
├── analysis/
│   ├── frames/          # Frames extraídos por escena o intervalo
│   ├── contact_sheet.png# Hoja de contacto visual consolidada
│   └── style_spec.json  # Contrato técnico de estilo (REA)
├── assets/
│   ├── images/          # Imágenes locales, descargadas de tableros o generadas por MCP
│   ├── icons/           # Íconos y recursos gráficos reutilizables
│   ├── voice/           # Locución propia o generada vía Fish Audio API
│   └── audio/           # Música y SFX (media-use / Pixabay API)
├── composition/         # Proyecto HTML/CSS/JS de HyperFrames
├── output/              # Renders finales (.mp4) y previews
└── .claude/skills/      # Skill empaquetada a nivel proyecto (antes de promover a global)
```

---

## 3. Matriz de Integraciones y Contratos RAE

Cada capacidad externa tiene una herramienta primaria, su protocolo de conexión y un *fallback* obligatorio si el servicio no está disponible o el usuario prefiere no consumir créditos.

| Capacidad | Herramienta Primaria | Protocolo / Instalación | Fallback Determinista |
| :--- | :--- | :--- | :--- |
| **Descarga de referencias y recursos** | [`gallery-dl`](https://github.com/mikf/gallery-dl) | CLI local (`pip install gallery-dl` / `yt-dlp`) sobre enlaces de Pinterest, Instagram o tableros públicos | Archivos cargados manualmente por el usuario en `./references/` o `./assets/` |
| **Descomposición y métricas A/V** | `ffmpeg` + `ffprobe` | CLI local para extracción de frames, contact sheet y medición de duración | Inspección de escenas provista por el entorno del agente |
| **Motor de montaje y render** | [HyperFrames](https://github.com/heygen-com/hyperframes) | Skill CLI: `npx skills add heygen-com/hyperframes` (`hyperframes preview` / `hyperframes render`) | Ninguno (dependencia mínima obligatoria del pipeline) |
| **SFX y recursos rápidos** | [`/media-use`](https://github.com/heygen-com/hyperframes/blob/main/skills/media-use/SKILL.md) | Incluida en el paquete de HyperFrames (clicks, whooshes, transiciones, íconos) | Librería local en `./assets/audio/` |
| **Generación visual en vivo** | [Higgsfield MCP](https://higgsfield.ai/blog/Generate-AI-Videos-From-Claude-with-Higgsfield-MCP) ([Nano Banana / Pro](https://higgsfield.ai/es/nano-banana-intro)) | Conector MCP: `https://mcp.higgsfield.ai/mcp` (autenticación OAuth; **consume créditos MCP**, ver [reglas de créditos](https://higgsfield.ai/creator-hub/help-center/integrations/what-is-higgsfield-mcp)) | Modo **100% Motion Graphics HTML/CSS** en HyperFrames o carpeta local `./assets/images/` |
| **Voz en off (TTS / Clonación)** | [Fish Audio](https://fish.audio/text-to-speech/) ([Drama 3](https://opper.ai/fish-audio/fish-drama-3)) | [API REST](https://docs.fish.audio/api-reference/introduction) (env `FISH_AUDIO_API_KEY`; etiquetas expresivas `[pausa]`, `[énfasis]` entre corchetes; ~$10/millón de bytes) | Audio grabado por el usuario en `./assets/voice/` |
| **Música y audio libre** | Pixabay Audio API | API abierta vía HTTP (env `PIXABAY_API_KEY`) para búsqueda y descarga automatizada | Pistas locales en `./assets/audio/` o `/media-use` |

---

## 4. Hooks del Agente (archivos reales, no pseudo-config)

Los hooks viven en `hooks/claude-code/` del kit, NO en el frontmatter de esta skill. Instalación en Claude Code:

1. Copiar `rea_*.sh` a `~/.claude/hooks/reverse-video/`.
2. Fusionar `hooks/claude-code/settings.json` dentro de `~/.claude/settings.json` (o `.claude/settings.json` del proyecto), sin pisar hooks existentes.

| Hook | Evento / matcher | Efecto |
| :--- | :--- | :--- |
| `rea_compose_gate.sh` | PreToolUse `Write\|Edit` | Bloquea (exit 2) escribir en `composition/` si falta `analysis/style_spec.json`. |
| `rea_cache_hint.sh` | PreToolUse `mcp__higgsfield.*` | No bloquea; avisa que reutilices `assets/images/` antes de gastar créditos. |
| `rea_stop_gate.sh` | Stop | Bloquea el cierre (exit 2) si hay `composition/` y falta un `output/final.mp4` válido (tamaño > 0 y pista de video por ffprobe). Respeta `stop_hook_active` para no entrar en bucle. |

Las fases 2 y 4 (contact sheet, duración de audio con ffprobe, ruteo de modelos) son disciplina del agente descrita en las fases, no hooks automáticos.

---

## 5. Flujo de Ejecución Paso a Paso (7 Fases)

El agente debe avanzar secuencialmente respetando cada compuerta (*Gate*). **Prohibido saltar fases.**

### Fase 1 — Curaduría de Referencias y Scoping
- **Objetivo:** Definir un único lenguaje visual coherente antes de escribir código o prompts.
- **Entrada requerida del usuario:** 3 enlaces de video de referencia con un estilo consistente (ej. resultados de Pinterest bajo términos como `Reel Motion Graphics`, o archivos locales).
- **Regla REA:** Si el usuario entrega estilos contradictorios, detenerse y pedir confirmación sobre qué estilo priorizar. Un proyecto = un estilo.
- **Compuerta (Gate 1):** 3 referencias válidas confirmadas + modo de producción elegido (`híbrido con imágenes`, `100% HTML motion graphics`, o `edición de video propio`).

### Fase 2 — Ingesta y Descomposición REA (Contact Sheet + Style Spec)
- **Optimización de costo:** Usar un modelo rápido / de razonamiento corto para ejecutar la descarga y extracción técnica.
- **Acciones:**
  1. Verificar e instalar `gallery-dl` (y `yt-dlp` si algún reel requiere extracción de video directo) y `ffmpeg`.
  2. Descargar las 3 referencias en `./references/`.
  3. Extraer frames representativos (alta densidad en los primeros 3 segundos para capturar el *hook*, luego 1 fps + cambios de escena).
  4. Generar `./analysis/contact_sheet.png` (grilla cronológica con timestamps).
  5. Inspeccionar la hoja de contacto y redactar `./analysis/style_spec.json` con este esquema mínimo:

```json
{
  "style_name": "nombre-del-estilo",
  "aspect_ratio": "9:16",
  "fps": 30,
  "hook_pattern": {
    "duration_sec": 3.0,
    "visual_trigger": "descripción exacta del gancho visual y tipográfico",
    "cut_density_per_sec": 1.5
  },
  "typography": {
    "hierarchy": ["título impactante", "subtítulo narrativo", "etiqueta destacada"],
    "animation_style": "pop-in / kinetic / typewriter / slide",
    "safe_zones": "márgenes libres para UI de Reels/Shorts"
  },
  "color_palette": {
    "background": "#000000",
    "primary_text": "#FFFFFF",
    "accent": "#14E39A"
  },
  "visual_layers": ["fondo", "imagen/recorte", "tipografía cinética", "overlays"],
  "audio_design": {
    "pacing": "rápido / pausado",
    "sfx_cues": ["click en aparición de texto", "whoosh en transición de escena"],
    "music_mood": "descripción del clima musical"
  },
  "viral_mechanics": "qué hace que el formato retenga atención sin copiar contenido ajeno"
}
```

- **Compuerta (Gate 2):** Existen `./analysis/contact_sheet.png` y `./analysis/style_spec.json` completos. Mostrar la preview al usuario si solicita validar el análisis antes de producir.

### Fase 3 — Preparación del Entorno de Edición (RAE Setup)
- **Acciones:**
  1. Instalar el paquete mínimo obligatorio de [HyperFrames](https://hyperframes.heygen.com/guides/skills):
     ```bash
     npx skills add heygen-com/hyperframes
     ```
  2. Verificar disponibilidad de las skills `/hyperframes` (composición y render HTML→MP4) y `/media-use` (SFX, música e íconos).
  3. Validar conectores opcionales según el modo elegido en Fase 1:
     - **Imágenes vía MCP:** Comprobar conexión activa con `https://mcp.higgsfield.ai/mcp` (autenticación OAuth completada).
     - **Voz vía API:** Comprobar `FISH_AUDIO_API_KEY` (o ruta del audio local provisto por el usuario).
     - **Audio libre:** Comprobar `PIXABAY_API_KEY` si se delegará la descarga de música de fondo.
- **Compuerta (Gate 3):** HyperFrames operativo y conectores necesarios verificados (o *fallbacks* locales declarados).

### Fase 4 — Guion, Generación de Voz y Adquisición de Assets
- **Regla de orden (Audio-First):** Siempre generar o cargar la voz **antes** de cerrar los tiempos de animación, para que cada corte y palabra clave se sincronice al milisegundo con la locución.
- **Acciones:**
  1. **Guion:** Usar el guion del usuario (o redactar uno adaptado al ritmo de `style_spec.json` si el usuario pide un guion de prueba).
  2. **Locución (Voz):**
     - Si se usa **Fish Audio (Drama 3)**: insertar etiquetas expresivas entre corchetes para naturalidad (pausas, énfasis, cambios de tono), invocar la API con la voz elegida/clonada y guardar en `./assets/voice/narration.mp3`.
     - Medir duración exacta y timestamps de frases con `ffprobe` / transcripción para mapear cada escena.
  3. **Assets Visuales (con Hook de caché):**
     - Revisar `./assets/images/` y `./assets/icons/` primero.
     - Si faltan imágenes y está activo **Higgsfield MCP**: generar usando **Nano Banana / Nano Banana Pro** con prompts coherentes con `color_palette` y `visual_layers` de `style_spec.json`.
     - Si el modo es **100% Motion Graphics HTML**: omitir generación de imágenes y resolver todo con SVG, CSS y tipografía animada en HyperFrames.
     - Si el modo es **edición de video propio**: ingestar el clip del usuario y sincronizar overlays/tipografías sobre su pista base.
  4. **Efectos de Sonido y Música:**
     - Solicitar SFX puntuales (*clicks*, *whooshes*, *pops*) mediante `/media-use` alineados a `sfx_cues`.
     - Opcionalmente descargar música libre con la API de Pixabay en `./assets/audio/`.
- **Compuerta (Gate 4):** Todos los assets referenciados existen en disco y `./assets/voice/narration.mp3` (si aplica) tiene duración medida.

### Fase 5 — Composición y Montaje en HyperFrames
- **Acciones:**
  1. Traducir `style_spec.json` + guion sincronizado + rutas de `./assets/` a una composición en `./composition/` usando `/hyperframes`.
  2. Mapear explícitamente cada beat temporal (ej. `0.0s–3.0s` Hook, `3.0s–X.Xs` Desarrollo, cierre) respetando tipografías, safe zones de video vertical (`9:16`), transiciones y cues de SFX.
  3. Abrir la interfaz visual en navegador para revisión interactiva si el usuario desea ajustar capas o textos manualmente:
     ```bash
     hyperframes preview
     ```
- **Compuerta (Gate 5):** Composición compilada sin errores de consola ni rutas de assets rotas.

### Fase 6 — Auditoría de Paridad REA y Render Final
- **Acciones:**
  1. Ejecutar el render final a MP4:
     ```bash
     hyperframes render --output ./output/final.mp4
     ```
  2. **Checklist de Paridad REA (obligatorio antes de entregar):**
     - [ ] El archivo `./output/final.mp4` existe y tiene tamaño > 0 bytes.
     - [ ] Resolución y relación de aspecto coinciden con `style_spec.json` (ej. `1080x1920`, 30 fps).
     - [ ] El gancho de los primeros 3 segundos replica la densidad visual y tipográfica del contrato.
     - [ ] El audio (voz + SFX + música) no satura y está sincronizado con los cortes visuales.
     - [ ] Cero textos cortados, superposiciones ilegibles o imágenes faltantes.
  3. Si falla cualquier punto, corregir en `./composition/` y re-renderizar (máximo 2 iteraciones automáticas antes de pedir feedback al usuario).

### Fase 7 — Empaquetado como Skill Reutilizable y Escalado en Masa
- **Objetivo:** Pasar de producir 1 video artesanal a producir decenas con consistencia total invocando solo el nombre de la skill + un nuevo guion.
- **Acciones:**
  1. Empaquetar el flujo validado y el `style_spec.json` como una skill dedicada (ej. `motion-graphic-reel`) usando un generador estructurado de skills (como Anthropic Skill Creator o el estándar `SKILL.md` del agente).
  2. **Promoción de Scope:** Por defecto, la skill se guarda en el scope de proyecto (`.claude/skills/`). Cuando el usuario confirme que el estilo funciona, instalarla en **scope local/global** para poder invocarla desde cualquier carpeta o proyecto futuro.
  3. **Escalado sin desperdicio de créditos (Biblioteca Permanente):**
     - Conectar tableros públicos de Pinterest de recursos reutilizables (ej. `recursos-reels` con íconos, texturas y elementos recurrentes) y descargarlos en lote con `gallery-dl` dentro de `./assets/` para reutilizarlos en múltiples videos.
     - Mantener la librería de SFX (`/media-use`) y música (Pixabay API) indexada localmente para producción en serie.

---

## 6. Prompts Maestros Listos para Usar por Fase

El agente o el usuario pueden disparar cada etapa con instrucciones directas:

1. **Extracción REA (Modelo Rápido):**
   > *"Instala `gallery-dl` y descarga estos 3 videos de referencia en `./references/`. Descomponlos en escenas, genera `./analysis/contact_sheet.png` y crea `./analysis/style_spec.json` detallando ritmo de cortes, tipografía, paleta, transiciones y mecánicas visuales para replicar el estilo sin copiar el contenido."*

2. **Producción Completa (Modelo Principal):**
   > *"Usando `./analysis/style_spec.json` y este guion en español: `[PEGAR GUION]`, genera la voz con Fish Audio (Drama 3) usando etiquetas expresivas, crea las imágenes faltantes con Nano Banana vía Higgsfield MCP (reutilizando primero lo que ya esté en `./assets/`), arma el montaje sincronizado con HyperFrames, agrega SFX con `/media-use` y renderiza `./output/final.mp4`."*

3. **Empaquetado y Escalado Global:**
   > *"Empaqueta todo el proceso y el contrato de estilo validado como una skill llamada `motion-graphic-reel` para generar nuevos videos solo pasándote un guion. Luego instálala en scope local/global para usarla desde cualquier proyecto."*

---

## 7. Reglas de Seguridad, Calidad y Anti-Errores

- **No copiar propiedad intelectual:** La ingeniería inversa extrae estructura, timing y lenguaje visual, jamás guiones, marcas ni material protegido de las referencias.
- **Control estricto de créditos:** Informar antes de disparar lotes masivos de generación de imágenes vía Higgsfield MCP y priorizar siempre la carpeta local `./assets/` o animaciones puras en HTML/CSS.
- **Cero alucinación de rutas o comandos:** Verificar siempre la existencia real de cada archivo en `./assets/` y la salida de `ffprobe` / `hyperframes render` antes de reportar éxito.
- **Iteración limpia:** Si una herramienta externa falla (rate limit, token vencido, URL privada de Pinterest), activar de inmediato el *fallback* definido en la Sección 3 e informar la causa exacta al usuario.
