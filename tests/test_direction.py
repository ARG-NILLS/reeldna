import copy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "skills" / "reeldna" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import direction

BRIEF = HERE / "direction" / "brief.json"


class DirectionTests(unittest.TestCase):
    def setUp(self):
        self.brief = direction.read_json(BRIEF)

    def test_cli_keeps_body_and_brand(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            subprocess.run([sys.executable, str(SCRIPTS / "direction.py"), str(BRIEF),
                            "--out", folder], check=True, capture_output=True)
            selection = direction.read_json(out / "analysis/tool_plan.json")
            self.assertIn(selection["status"], ("planned", "needs_setup"))
            self.assertIn("engine", selection)
            plan = direction.read_json(out / "shot_plan.json")
            self.assertEqual(plan["shots"], self.brief["shots"])
            self.assertEqual(plan["frame_count"], 450)
            self.assertEqual(plan["body_sha256"], direction.digest(self.brief["shots"][1:]))
            guide = (out / "MOTION.md").read_text(encoding="utf-8")
            self.assertIn("#17C99B", guide)
            self.assertIn("Arial", guide)
            self.assertIn("Guía en español", guide)
            self.assertNotIn("245", guide)
            for label, text in zip("ABC", self.brief["openings"]):
                cut = direction.read_json(out / "variants" / (label + ".json"))
                self.assertEqual(cut["selected"], label)
                self.assertEqual(cut["shots"][0]["copy"], text)
                cut["shots"][0]["copy"] = plan["shots"][0]["copy"]
                self.assertEqual(cut["shots"], plan["shots"])
                self.assertEqual(cut["brand"], plan["brand"])

    def test_unapproved_edits_and_duplicate_openings_rejected(self):
        self.brief["selected"] = "B"
        with self.assertRaisesRegex(ValueError, "approved copy"):
            direction.build_variants(self.brief)
        self.brief["shots"][0]["copy"] = self.brief["openings"][1]
        self.assertEqual(direction.build_variants(self.brief)["B"]["shots"], self.brief["shots"])
        self.brief["openings"][2] = self.brief["openings"][0].lower()
        with self.assertRaisesRegex(ValueError, "distinct"):
            direction.build_variants(self.brief)

    def test_invalid_brand_and_shots(self):
        for key, value in [("start_frame", 91), ("start_frame", 89), ("proof", " "),
                           ("medium", "remote"), ("anchors", {"fit": 180}), ("anchors", {}),
                           ("anchors", {"fit": 89}), ("anchors", {"x": True}), ("id", "s1")]:
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                data = copy.deepcopy(self.brief)
                data["shots"][1][key] = value
                direction.build_variants(data)
        for key, value in [("fonts", []), ("voice", None), ("colors", ["#zzzzzz"]),
                           ("assets", ["../../secret"]), ("assets", ["https://example.com/logo.svg"])]:
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                data = copy.deepcopy(self.brief)
                data["brand"][key] = value
                direction.build_variants(data)

    def test_window_and_body_integrity(self):
        plan = direction.build_variants(self.brief)["A"]
        plan["shots"][-1]["copy"] = "New ending"
        with self.assertRaisesRegex(ValueError, "Body changed"):
            direction.validate_plan(plan)
        self.brief["shots"][0]["end_frame"] = 89
        with self.assertRaisesRegex(ValueError, "three seconds"):
            direction.build_variants(self.brief)


if __name__ == "__main__":
    unittest.main()
