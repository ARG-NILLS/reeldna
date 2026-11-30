import { existsSync, statSync } from "fs";

// EXPERIMENTAL. The OpenClaw event schema is NOT verified: check it against the OpenClaw docs.
// Implements only the stop gate (session:stop). There is no compose gate or cache hint here.
const ROOT = existsSync("./motion") ? "./motion" : existsSync("./.reeldna") ? "." : null;

export async function handle(event: any) {
  if (ROOT && event.type === "session:stop" && existsSync(`${ROOT}/composition/index.html`)) {
    const mp4 = `${ROOT}/output/final.mp4`;
    if (!existsSync(mp4) || statSync(mp4).size === 0) {
      return {
        allow: false,
        message: `[ReelDNA gate] A composition exists but ${mp4} is missing or empty. Render it before finishing.`
      };
    }
  }
  return { allow: true };
}
