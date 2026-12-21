"""Protect the downloadable MP4s' audit bindings across operating systems."""
import hashlib
import json
from pathlib import Path
import unittest


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class PublishedAudits(unittest.TestCase):
    def check_binding(self, audit_path, spec_path, name):
        audit = json.loads(audit_path.read_bytes())
        spec_bytes = spec_path.read_bytes()
        spec = json.loads(spec_bytes)
        self.assertEqual(audit["file"], name + ".mp4")
        self.assertEqual(audit["status"], "technical_pass")
        self.assertTrue(audit["audio"] and audit["decoded"])
        self.assertEqual(audit["resolution"], spec["resolution"])
        self.assertEqual(audit["fps"], spec["fps"])
        self.assertEqual(audit["frames"], spec["fps"] * spec["duration_sec"])
        self.assertEqual(audit["inputs"]["spec"], hashlib.sha256(spec_bytes).hexdigest())
        self.assertNotIn(b"\r", spec_bytes, "Use the same LF bytes as a Git checkout.")

    def test_collection(self):
        for name in ("pulso", "nacar", "cumbre"):
            with self.subTest(film=name):
                folder = EXAMPLES / "collection" / name
                self.check_binding(folder / "audit.json", folder / "style_spec.json", name)

    def test_stories(self):
        folder = EXAMPLES / "megaphone"
        for version in ("A", "B"):
            for size in (1080, 1440):
                name = f"ReelDNA-{version}-{size}"
                with self.subTest(film=name):
                    spec = "style_spec.json" if size == 1440 else "style_spec.1080.json"
                    self.check_binding(folder / "audits" / (name + ".json"), folder / spec, name)

    def test_showcase(self):
        folder = EXAMPLES / "showcase"
        entries = json.loads((folder / "index.json").read_bytes())
        self.assertEqual(len(entries), 10)
        self.assertEqual(len({row["file"] for row in entries}), len(entries))
        audits = {path.relative_to(folder).as_posix() for path in folder.rglob("*audit.json")}
        self.assertEqual({row["audit"] for row in entries}, audits)
        gallery = (folder / "README.md").read_text(encoding="utf-8")
        for row in entries:
            with self.subTest(film=row["file"]):
                self.check_binding(folder / row["audit"], folder / row["spec"], Path(row["file"]).stem)
                self.assertTrue((folder / row["captions"]).is_file())
                self.assertIn("/" + row["file"] + ")", gallery)
