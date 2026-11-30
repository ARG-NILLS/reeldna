import { existsSync, statSync } from "fs";

// Esquema de eventos de OpenClaw NO verificado: confirmá contra su doc.
const ROOT = existsSync("./motion") ? "./motion" : ".";

export async function handle(event: any) {
  if (event.type === "session:stop" && existsSync(`${ROOT}/composition`)) {
    if (!existsSync(`${ROOT}/output/final.mp4`) || statSync(`${ROOT}/output/final.mp4`).size === 0) {
      return {
        allow: false,
        message: "[REA GATE] Falta ./output/final.mp4 válido antes de finalizar."
      };
    }
  }
  return { allow: true };
}
