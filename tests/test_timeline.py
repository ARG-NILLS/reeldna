"""Offline timing regressions, including the original bilingual Run 02 inputs."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/reeldna/scripts"
RUN = ROOT / "examples/run-02"
sys.path.insert(0, str(SCRIPTS))
import timeline


def write_audio(path, length):
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, 8000, 0, "NONE", "uncompressed"))
        w.writeframes(b"\x12\x01" * int(length * 8000))


def intervals(index):
    return [dict(id=sid, start=float(st), duration=float(du))
            for sid, st, du in re.findall(r'data-composition-id="(s\d+)" .*?data-start="([\d.]+)" data-duration="([\d.]+)"',
                                         index.read_text(encoding="utf-8"))]


class TimelineTests(unittest.TestCase):
    def test_gap_at_411(self):
        with self.assertRaisesRegex(ValueError, "gap at frame 411"):
            timeline.coverage([dict(id="s04", start=0, duration=6.85), dict(id="s05", start=6.86, duration=1)], 60)

    def test_audio_gates_and_changes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            wav = folder / "main.wav"
            write_audio(wav, 2.25)
            plan = dict(fps=30, lang="es", scenes=[
                dict(id="a", start=0, duration=1), dict(id="b", start=1, duration=1)],
                lines=[dict(id="v", file=wav.name, scenes=["a"], text="ADN 123", passed=True, permission="own")],
                events=[dict(id="label", line="v", offset_s=0.2, critical=True), dict(id="impact", source_s=1)])
            doc = timeline.build(plan, folder)
            with self.assertRaisesRegex(ValueError, "estimated"):
                timeline.check(doc, True, folder)
            doc["events"][0]["reviewed"] = True
            timeline.check(doc, True, folder)
            self.assertEqual(doc["events"][1]["frame"], doc["scenes"][1]["start_frame"])
            for key, bad in (("passed", False), ("permission", "pending"), ("lang", "en")):
                old = doc["lines"][0][key]
                doc["lines"][0][key] = bad
                with self.assertRaises(ValueError):
                    timeline.check(doc, True, folder)
                doc["lines"][0][key] = old
            write_audio(wav, 3.5)
            with self.assertRaisesRegex(ValueError, "changed WAV"):
                timeline.check(doc, True, folder)
            changed = timeline.build(plan, folder)
            self.assertGreater(changed["events"][1]["frame"], doc["events"][1]["frame"])

    def test_run02_retime_real_wavs(self):
        # Build in an isolated folder. No original composition, audio or generated HTML is modified.
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            scripts = home / "skills/reeldna/scripts"
            scripts.mkdir(parents=True)
            shutil.copy(SCRIPTS / "timeline.py", scripts)
            tools = home / "examples/run-02/tools"
            motion = tools / "motion"
            motion.mkdir(parents=True)
            for file in ("build_run02.py", "mark.svg.html"):
                shutil.copy(RUN / "tools" / file, tools)
            for lang in ("en", "es"):
                rows = json.loads((RUN / f"narration.{lang}.json").read_text(encoding="utf-8"))
                for row in rows:
                    target = motion / row["file"]
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(RUN / row["file"], target)
                (motion / f"vo_{lang}.json").write_text(json.dumps(rows), encoding="utf-8")
                cmd = [sys.executable, "-B", str(tools / "build_run02.py"), lang]
                blocked = subprocess.run(cmd, capture_output=True, text=True)
                self.assertIn("unapproved take", blocked.stderr)
                result = subprocess.run(cmd + ["--preview"], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                doc = json.loads((motion / f"timeline.{lang}.json").read_text(encoding="utf-8"))
                self.assertEqual(len(doc["lines"]), 9)
                self.assertEqual(len(doc["scenes"]), 14)
                self.assertEqual(len(doc["events"]), 17)
                self.assertEqual(doc["hook_end_frame"], 180)
                self.assertEqual(doc["lang"], lang)
                html = motion / ("composition" if lang == "en" else "composition_es") / "index.html"
                times = intervals(html)
                self.assertEqual(len(times), 14)
                timeline.coverage(times, 60, doc["frames"])
                self.assertEqual(sum(s["start_frame"] <= 411 < s["end_frame"] for s in doc["scenes"]), 1)
                self.assertTrue(all(line["sha256"] and line["duration_s"] for line in doc["lines"]))
                print(f"Run 02 {lang}: {doc['frames']} frames, 9 WAVs, 17 effects, preview only")


if __name__ == "__main__":
    unittest.main()
