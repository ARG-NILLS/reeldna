# Auto-Instalador de Skills y Hooks: Reverse Video Motion Studio (REA + RAE)

> **Instrucción para el Agente de IA:** Si el usuario te compartió este documento y te pidió "instala esto" o "configura las skills", ejecutá secuencialmente las secciones **1 a 5** según el entorno detectado (**OpenClaw**, **Hermes Agent** o **Claude Code / Codex / Cursor**). No inventes rutas; verificá cada archivo creado antes de reportar éxito.

---

## 1. Detección Automática del Entorno y Dependencias

Ejecutá estas comprobaciones en terminal para detectar qué runtime está activo y qué herramientas faltan:

```bash
# 1. Detectar agente instalado
ls -d ~/.openclaw ~/.hermes ~/.claude 2>/dev/null

# 2. Verificar dependencias base del sistema
which ffmpeg ffprobe python3 pip npx node
which gallery-dl || pip install -U gallery-dl
which yt-dlp || pip install -U yt-dlp
```

Si falta `ffmpeg`, instalarlo según el SO (`brew install ffmpeg` en macOS, `sudo apt install -y ffmpeg` en Ubuntu/Debian) o informar al usuario si requiere permisos de administrador.

---

## 2. Instalación de la Skill Principal (`SKILL.md`)

Elegí la ruta según el entorno detectado (si existen varios, instalá en todos los activos):

| Entorno | Ruta Destino Exacta | Comando de Creación |
| :--- | :--- | :--- |
| **OpenClaw (Global)** | `~/.openclaw/skills/reeldna/SKILL.md` | `mkdir -p ~/.openclaw/skills/reeldna` |
| **OpenClaw (Proyecto)** | `./skills/reeldna/SKILL.md` | `mkdir -p ./skills/reeldna` |
| **Hermes Agent** | `~/.hermes/skills/reeldna/SKILL.md` | `mkdir -p ~/.hermes/skills/reeldna` |
| **Claude Code / Codex** | `~/.claude/skills/reeldna/SKILL.md` | `mkdir -p ~/.claude/skills/reeldna` |

### Contenido

Copiá el archivo `skills/reeldna/SKILL.md` de este kit a la ruta destino (no lo regeneres de memoria: la versión embebida anterior estaba desactualizada).

---

## 3. Instalación de Dependencias de Video (`HyperFrames` + `media-use`)

Ejecutá el instalador oficial de HyperFrames para registrar `/hyperframes` y `/media-use` en el entorno de skills del agente:

```bash
npx skills add heygen-com/hyperframes
```

*Verificación:* Confirmar que las skills `hyperframes` y `media-use` aparecen listadas en el entorno.

---

## 4. Instalación de Hooks Nativos según el Agente

### Opción A — OpenClaw (`~/.openclaw/hooks/video-gates/`)

1. Crear carpeta:
   ```bash
   mkdir -p ~/.openclaw/hooks/video-gates
   ```
2. Crear `~/.openclaw/hooks/video-gates/HOOK.md`:
   ```markdown
   ---
   name: video-gates
   description: Compuertas REA/RAE para caché de assets, validación de style_spec.json y verificación de final.mp4.
   events:
     - command:pre
     - session:stop
   ---
   ```
3. Crear `~/.openclaw/hooks/video-gates/handler.ts`:
   ```typescript
   import { existsSync, statSync } from "fs";

   export async function handle(event: any) {
     if (event.type === "session:stop" && existsSync("./composition")) {
       if (!existsSync("./output/final.mp4") || statSync("./output/final.mp4").size === 0) {
         return {
           allow: false,
           message: "[REA GATE] Falta ./output/final.mp4 válido antes de finalizar."
         };
       }
     }
     return { allow: true };
   }
   ```
4. Verificar registro con: `openclaw hooks list`

---

### Opción B — Hermes Agent (`~/.hermes/agent-hooks/` + `config.yaml`)

1. Crear script de compuerta en `~/.hermes/agent-hooks/video_rea_guard.sh`:
   ```bash
   cat << 'EOF' > ~/.hermes/agent-hooks/video_rea_guard.sh
   #!/usr/bin/env bash
   set -e
   TOOL_NAME="$1"
   if [[ "$TOOL_NAME" == *"higgsfield"* ]] && [ -d "./assets/images" ] && [ "$(ls -A ./assets/images 2>/dev/null)" ]; then
     echo "[RAE CACHE HINT] Existen imágenes en ./assets/images/. Reutilizá caché local antes de generar nuevas."
   fi
   if [ -d "./composition" ] && [ ! -f "./analysis/style_spec.json" ]; then
     echo "[REA BLOCK] Falta ./analysis/style_spec.json antes de componer."
     exit 1
   fi
   EOF
   chmod +x ~/.hermes/agent-hooks/video_rea_guard.sh
   ```
2. Registrar en `~/.hermes/config.yaml` bajo el bloque `hooks:`:
   ```yaml
   hooks:
     pre_tool_call:
       - name: video-rea-guard
         command: "~/.hermes/agent-hooks/video_rea_guard.sh"
   ```

---

### Opción C — Claude Code

1. Copiar los scripts (usan solo bash/grep; ffprobe opcional):
   ```bash
   mkdir -p ~/.claude/hooks/reverse-video
   cp hooks/claude-code/rea_*.sh ~/.claude/hooks/reverse-video/
   ```
2. Fusionar el contenido de `hooks/claude-code/settings.json` dentro de `~/.claude/settings.json` (o `.claude/settings.json` del proyecto) **sin pisar hooks existentes**. Formato correcto: cada matcher contiene un arreglo `hooks` con objetos `{ "type": "command", "command": ... }`.
3. Los hooks bloquean con `exit 2` (única forma de bloquear en Claude Code). Verificá con `/hooks` dentro de Claude Code.

---

## 5. Inicialización de Carpeta Base y Variables de Entorno

1. Crear estructura estándar del workspace cuando el usuario inicie un proyecto de video:
   ```bash
   mkdir -p motion/{references,analysis/frames,assets/{images,icons,voice,audio},composition,output}
   ```
2. Configurar credenciales (opcional, según conectores activos):
   - **OpenClaw:** Agregar `FISH_AUDIO_API_KEY` y `PIXABAY_API_KEY` en `~/.openclaw/openclaw.json` bajo `skills.entries.reeldna.env`.
   - **Hermes:** Guardar `FISH_AUDIO_API_KEY` y `PIXABAY_API_KEY` en `~/.hermes/.env`.
   - **Higgsfield MCP (Opcional):** Conectar `https://mcp.higgsfield.ai/mcp` en la configuración MCP del agente.

---

## 6. Checklist de Verificación Final (El Agente debe reportar esto)

- [ ] `reeldna/SKILL.md` creado en la ruta del agente activo.
- [ ] `heygen-com/hyperframes` (`/hyperframes` + `/media-use`) instalado vía `npx skills add`.
- [ ] `ffmpeg`, `ffprobe` y `gallery-dl` disponibles en PATH.
- [ ] Hook nativo configurado (OpenClaw / Hermes / Claude Code).
- [ ] Estructura `motion/` lista para recibir las 3 referencias iniciales.
