import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/reeldna/scripts"
sys.path.insert(0, str(SCRIPTS))
import audit_render as audit


class AuditTests(unittest.TestCase):
    def test_specs(self):
        spec = audit.validate_spec(audit.load(ROOT / "examples/run-01/style_spec.json"))
        migrated = audit.migrate(spec)
        self.assertEqual(len(migrated["references"]), 3)
        self.assertEqual(migrated["references"][1]["end_s"], 15.1)
        with self.assertRaises(ValueError):
            audit.validate_spec(audit.load(ROOT / "templates/style_spec.template.json"))
        for bad in (dict(fps=True), dict(style_name=" "), dict(confidence="limited"),
                    dict(references=[]), dict(exceptions=[dict(field="duration", reason="")])):
            with self.assertRaises(ValueError):
                audit.validate_spec(dict(migrated, **bad))
        single = dict(migrated, references=migrated["references"][:1], confidence="limited")
        audit.validate_spec(single)

    def test_assets(self):
        for lang in ("composition", "composition.es"):
            doc = audit.inventory(ROOT / f"examples/run-02/{lang}")
            missing = [p for p in doc["missing"] if p.endswith((".mp3", ".wav"))]
            self.assertEqual(len(missing), 6)
            self.assertIn("assets/bgm/track.wav", missing)
            self.assertEqual(len([v for v in doc["assets"] if v["path"].startswith("assets/vo/")
                                  and v["sha256"]]), 9)
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "index.html").write_text('<img src="../outside.png">', encoding="utf-8")
            with self.assertRaises(ValueError):
                audit.inventory(tmp)

    def test_corrupt_mp4(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "corrupt.mp4"
            file.write_bytes(b"1234ftyp1234")
            with self.assertRaises((ValueError, OSError)):
                audit.measure(file)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "need ffmpeg/ffprobe")
    def test_rendered_cut_window_and_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = audit.load(ROOT / "examples/run-01/style_spec.json")
            spec.update(fps=10, aspect_ratio="1:1", duration_sec=4, resolution="64x64")
            path, video, report = root / "style_spec.json", root / "final.mp4", root / "audit.json"
            path.write_text(json.dumps(spec), encoding="utf-8")
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i",
                            "color=black:s=64x64:r=10:d=4,drawbox=color=white:t=fill:enable='between(t,1,2.99)'",
                            "-f", "lavfi", "-i", "sine=d=4", "-c:v", "mpeg4", "-c:a", "aac", str(video)], check=True)
            subprocess.run([sys.executable, "-B", str(SCRIPTS / "audit_render.py"), "render", str(video),
                            "--lang", "es", "--spec", str(path), "--out", str(report)], check=True)
            doc = audit.verify(video, report, "es", spec=path)
            self.assertEqual((doc["cuts"], doc["hook_cuts"]), (2, 1))
            self.assertTrue(doc["audio"])
            with self.assertRaisesRegex(ValueError, "language"):
                audit.verify(video, report, "en", spec=path)
            path.write_text(json.dumps(spec, indent=1), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "inputs changed"):
                audit.verify(video, report, "es", spec=path)
            video.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "wrong or incomplete"):
                audit.verify(video, report, "es", spec=path)


if __name__ == "__main__":
    unittest.main()
