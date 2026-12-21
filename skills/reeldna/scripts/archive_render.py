"""Local frame renderer for the optional archive kit. No cloud account required."""
import base64
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from archive import local, save, sha


def embed(path):
    if path.stat().st_size > 32 * 1024 * 1024:
        raise ValueError("Reduce oversized asset before rendering")
    mime = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
            ".woff2": "font/woff2", ".ttf": "font/ttf", ".otf": "font/otf"}[path.suffix.lower()]
    return "data:" + mime + ";base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def probe(path):
    cmd = ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path]
    return json.loads(subprocess.check_output(cmd))


def encode(page, cfg, target, audio):
    fps = cfg["fps"]
    cmd = ["ffmpeg", "-v", "error", "-xerror", "-y", "-f", "image2pipe", "-framerate", str(fps),
           "-vcodec", "mjpeg", "-i", "pipe:0"]
    if audio:
        cmd += ["-i", audio.resolve(), "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac",
                "-ar", "48000", "-b:a", "224k"]
    cmd += ["-map_metadata", "-1", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-threads", "6",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-metadata", "artist=" + cfg["brand"]["name"], "-movflags", "+faststart", target]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as job:
        try:
            for start in range(0, cfg["frames"], 6):
                frames = page.evaluate("""([lo,hi]) => {
                  const frames = [];
                  for (let i = lo; i < hi; ++i)
                    frames.push(window.draw(i).toDataURL('image/jpeg',.985).split(',')[1]);
                  return frames;
                }""", [start, min(start+6, cfg["frames"])])
                for frame in frames:
                    job.stdin.write(base64.b64decode(frame, validate=True))
        finally:
            job.stdin.close()
        if job.wait():
            raise RuntimeError("FFmpeg export failed")


def render(cfg, brand, folder, root, audio):
    from playwright.sync_api import sync_playwright

    seconds = cfg["frames"] / cfg["fps"]
    if audio:
        info = probe(audio.resolve())
        streams = [s for s in info["streams"] if s["codec_type"] == "audio"]
        if len(streams) != 1 or abs(float(streams[0].get("duration", info["format"]["duration"])) - seconds) > .04:
            raise ValueError("Supply a single fully timed audio mix")
    keys = ("name", "ink", "paper", "accent", "muted", "paper_ink", "motion", "dark_first",
            "outro_background", "signature", "cta")
    cfg["brand"] = {k: brand[k] for k in keys if k in brand}
    for k in ("logo", "font", "body_font"):
        cfg["brand"][k+"_url"] = embed(local(folder, brand[k], {".jpg", ".png", ".ttf", ".otf", ".woff2"}))
    for shot in cfg["shots"]:
        shot["image_url"] = embed(local(root, shot["art"]["path"], {".jpg", ".jpeg"}))
    player = Path(__file__).resolve().parents[1] / "kit" / "archive" / "player.html"
    with TemporaryDirectory(dir=root) as temp:
        target = Path(temp) / "film.mp4"
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel=os.environ.get("REELDNA_BROWSER", "chrome"), headless=True)
            page = browser.new_page()
            page.goto(player.as_uri())
            state = page.evaluate("cfg => window.prepare(cfg)", cfg)
            if state["frames"] != cfg["frames"]:
                raise ValueError("Frame clock mismatch")
            encode(page, cfg, target, audio)
            browser.close()
        media = probe(target)
        video = media["streams"][0]
        if (video.get("codec_name") != "h264" or int(video["nb_frames"]) != cfg["frames"]
                or (video["width"], video["height"]) != (1080, 1920)
                or bool(audio) != any(s["codec_type"] == "audio" for s in media["streams"])
                or abs(float(media["format"]["duration"])-seconds) > .05):
            raise ValueError("Encoded streams do not match the plan")
        subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", target, "-f", "null", "-"], check=True)
        report = dict(inputs=cfg["inputs"], frames=cfg["frames"], fps=cfg["fps"], seconds=seconds,
                      decoded=True, audio=sha(audio) if audio else None, sha256=sha(target),
                      sources=sha(root / "sources.json"), player=sha(player.with_suffix(".js")))
        target.replace(root / "film.mp4")
        save(root / "proof.json", report)
        print(root / "film.mp4")
