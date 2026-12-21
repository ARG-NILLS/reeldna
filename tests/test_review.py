import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "skills" / "reeldna" / "scripts"))
import direction
import review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plan = self.root / "shot_plan.json"
        self.file = self.root / "review.json"
        self.pilot = self.root / "pilot.mp4"
        self.alt = self.root / "alt.mp4"
        self.pilot.write_bytes(b"primary")
        self.alt.write_bytes(b"comparison")
        self.brief = direction.read_json(HERE / "direction" / "brief.json")
        direction.generate(self.brief, self.root)
        self.new()

    def new(self):
        with patch.object(review, "probe", return_value={"frames": 180}):
            self.data = review.init(self.plan, self.pilot, self.file, {"alternative": self.alt})

    def report(self, role):
        return {"reviewer": role, "summary": "evidence", "revision": self.data["revision"],
                "findings": [], "frame": 6, "promise": "choose", "demonstration": "fit",
                "preferred_label": "B", "reference": "local reference 1, frame 0"}

    def submit(self, high=False):
        for role in review.ROLES:
            report = self.report(role)
            if high and role == "technical":
                report["findings"].append({"severity": "high", "frame": 3,
                                           "symptom": "overlap", "correction": "adjust margin"})
            review.record(self.file, role, report)

    def test_acceptance_and_invalidation(self):
        with self.assertRaisesRegex(ValueError, "Pending reviews"):
            review.approve(self.file, "editor", "ready")
        self.submit()
        with self.assertRaisesRegex(ValueError, "Pending editorial"):
            review.check(self.file)
        review.approve(self.file, "editor", "legible")
        self.assertEqual(review.check(self.file)["status"], "approved")
        self.new()
        self.assertEqual(self.data["status"], "approved")
        self.brief["brand"]["fonts"][0] = "Another font"
        direction.generate(self.brief, self.root)
        with self.assertRaisesRegex(ValueError, "Stale review"):
            review.check(self.file)
        self.new()
        self.assertEqual(self.data["reports"], {})
        self.assertEqual(self.data["history"][0]["decision"]["by"], "editor")

    def test_high_severity_blocks_and_old_reports_cannot_be_replayed(self):
        self.submit(high=True)
        with self.assertRaisesRegex(ValueError, "Blocking findings"):
            review.approve(self.file, "editor", "ready")
        old = self.report("blind")
        self.pilot.write_bytes(b"revised")
        self.new()
        with self.assertRaisesRegex(ValueError, "different pilot"):
            review.record(self.file, "blind", old)

    def test_invalid_frames_same_reviewer_and_modified_review(self):
        review.record(self.file, "technical", self.report("technical"))
        for bad in ({"reviewer": "Technical"}, {"promise": ""}, {"frame": 180}):
            with self.assertRaises(ValueError):
                review.record(self.file, "blind", {**self.report("blind"), **bad})
        altered = direction.read_json(self.file)
        altered["status"] = "approved"
        direction.write_file(self.file, altered)
        with self.assertRaisesRegex(ValueError, "Invalid review"):
            review.check(self.file)

    def test_blind_comparison_needs_a_distinct_bound_input(self):
        with self.assertRaisesRegex(ValueError, "distinct"):
            review.extra_inputs(["frame_0=example.png"])
        self.alt.write_bytes(self.pilot.read_bytes())
        self.new()
        with self.assertRaisesRegex(ValueError, "distinct comparison"):
            review.record(self.file, "ab", self.report("ab"))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "requires FFmpeg")
    def test_real_pilot_preserves_audio_and_silent_copy(self):
        source = self.root / "full.mp4"
        review.run("ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=90x160:r=30:d=15",
                   "-f", "lavfi", "-i", "sine=duration=15", "-c:v", "libx264", "-c:a", "aac", str(source))
        folder = self.root / "preview"
        with self.assertRaisesRegex(ValueError, "Critical range"):
            review.build_pilot(self.plan, source, folder, 390, {})
        with self.assertRaisesRegex(ValueError, "expected 540x960"):
            review.init(self.plan, source, folder / "review.json", {})
        data = review.build_pilot(self.plan, source, folder, 180, {})
        self.assertEqual(data["media"], {"width": 540, "height": 960, "fps": 30, "frames": 180, "audio": True})
        self.assertFalse(review.probe(folder / "silent.mp4", 30, 180, pilot=True)["audio"])
        self.assertEqual(len(list(folder.glob("frame-*.png"))), 6)
        self.assertTrue((folder / "frame-0090.png").exists())


if __name__ == "__main__":
    unittest.main()
