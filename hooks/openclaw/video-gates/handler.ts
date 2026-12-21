import { existsSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

// EXPERIMENTAL. The OpenClaw event schema is NOT verified: check it against the OpenClaw docs.
// Implements only the stop gate (session:stop). There is no compose gate or cache hint here.
const ROOT = existsSync("./motion") ? "./motion" : existsSync("./.reeldna") ? "." : null;

export async function handle(event: any) {
  if (ROOT && event.type === "session:stop" && existsSync(`${ROOT}/composition/index.html`)) {
    const tool = fileURLToPath(new URL("../../../skills/reeldna/scripts/audit_render.py", import.meta.url));
    const result = spawnSync(process.platform === "win32" ? "python" : "python3",
      ["-B", tool, "gate", ROOT], { encoding: "utf8", windowsHide: true });
    if (result.status !== 0) {
      return {
        allow: false,
        message: "[ReelDNA gate] Delivery needs the MP4 and matching audit. " + (result.stderr || result.error?.message || "")
      };
    }
  }
  return { allow: true };
}
