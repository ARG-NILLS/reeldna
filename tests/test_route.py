"""Exercise routing without installing an engine, loading weights or running a provider."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "reeldna" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import direction
import route

TOOLS = {"node", "ffmpeg", "ffprobe", "browser", "three", "gsap", "hyperframes",
         "remotion", "whisper", "faster_whisper", "kokoro_onnx", "piper"}


class RouteTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "new project"
        self.root.mkdir()
        self.brief = direction.read_json(ROOT / "tests/direction/brief.json")

    def pick(self, found=TOOLS, **options):
        return route.plan(dict(self.brief, routing=options), self.root, found)

    def test_legacy_examples_and_frame_counts(self):
        expected = {"megaphone": "canvas", "collection/cumbre": "hyperframes",
                    "collection/pulso": "ffmpeg"}
        for name, engine in expected.items():
            with self.subTest(example=name):
                folder = ROOT / "examples" / name
                brief = direction.read_json(folder / "brief.json")
                result = route.plan(brief, folder, TOOLS)
                self.assertEqual(result["engine"], engine)
                self.assertEqual(result["frames"], brief["shots"][-1]["end_frame"])
                self.assertEqual(result["brief_sha256"], direction.digest(brief))
                self.assertEqual(result["voice"], "none")

    def test_mixed_shots_keep_one_engine(self):
        self.brief["shots"][1]["medium"] = "footage"
        plan = self.pick()
        self.assertEqual(plan["engine"], "hyperframes")
        self.assertEqual(plan["candidate_shots"], ["s3"])
        self.assertEqual(plan["status"], "planned")
        self.assertTrue({"three", "gsap"} <= set(plan["tools"]))
        self.assertNotIn("remotion", plan["tools"])
        self.assertFalse(self.pick(three_d=False)["three_d"])
        self.assertNotIn("three", self.pick(three_d=False)["tools"])
        self.assertNotIn("gsap", self.pick(choreography=False)["tools"])
        self.assertEqual(self.pick(procedural=True)["engine"], "canvas")

    def test_glb_and_missing_dependencies(self):
        self.brief["shots"][2]["candidate_3d"] = False
        self.brief["brand"]["assets"] = ["assets/logo.GLB"]
        plan = self.pick({"browser", "ffmpeg"})
        self.assertTrue(plan["three_d"])
        self.assertEqual(plan["engine"], "canvas")
        self.assertEqual(plan["missing"], ["ffprobe", "three"])
        self.assertEqual(plan["status"], "needs_setup")
        self.assertTrue(plan["fallback"])
        self.assertNotIn("gsap", plan["tools"])
        self.assertEqual(self.pick(set(), three_d=False)["missing"],
                         ["ffmpeg", "ffprobe", "hyperframes", "node"])

    def test_historical_uses_canvas_offline_and_requires_python_playwright(self):
        with patch("socket.create_connection", side_effect=AssertionError("unexpected network")), \
                patch.object(subprocess, "Popen", side_effect=AssertionError("unexpected process")):
            result = self.pick(TOOLS | {"playwright"}, historical=True)
        self.assertEqual(result["engine"], "canvas")
        self.assertTrue(result["historical"])
        self.assertEqual(result["archive"]["license"], "CC0")
        self.assertEqual(result["archive"]["brand"], "--profile")
        self.assertFalse(result["archive"]["as_insert"])
        self.assertEqual(result["status"], "planned")
        self.assertTrue({"browser", "playwright", "ffmpeg", "ffprobe", "archive_search",
                         "brand_profile"} <= set(result["tools"]))
        incomplete = self.pick(TOOLS - {"browser"}, historical=True)
        self.assertEqual(incomplete["missing"], ["browser", "playwright"])
        self.assertEqual(incomplete["status"], "needs_setup")

    def test_archive_style_requires_profile_and_honors_opt_out(self):
        for style in ("historical", "archive"):
            with self.subTest(style=style):
                self.brief["style"] = style
                self.brief["brand"].pop("profile", None)
                self.assertNotIn("historical", self.pick())
                self.brief["brand"]["profile"] = "local-brand"
                result = self.pick()
                self.assertEqual(result["engine"], "canvas")
                self.assertEqual(result["archive"]["brand"], "brand.profile")
                disabled = self.pick(historical=False)
                self.assertEqual(disabled["engine"], "hyperframes")
                self.assertNotIn("archive", disabled)
                self.assertNotIn("playwright", disabled["tools"])
                self.assertNotIn("archive_search", disabled["tools"])

    def test_historical_preserves_existing_and_explicit_engines(self):
        direction.write_file(self.root / "hyperframes.json", {})
        for opts, expected in [({}, "hyperframes"), ({"engine": "ffmpeg"}, "ffmpeg")]:
            with self.subTest(engine=expected):
                result = self.pick(TOOLS | {"playwright"}, historical=True, **opts)
                self.assertEqual(result["engine"], expected)
                self.assertTrue(result["archive"]["as_insert"])
                self.assertTrue(any("insert" in note for note in result["fallback"]))

    def test_project_evidence_precedes_auto_but_never_explicit_engine(self):
        package = self.root / "package.json"
        direction.write_file(package, {"dependencies": {"react": "19"}})
        self.assertEqual(self.pick()["engine"], "hyperframes")
        direction.write_file(package, {"devDependencies": {"@remotion/cli": "4"}})
        plan = self.pick(TOOLS - {"remotion"}, procedural=True)
        self.assertEqual(plan["engine"], "remotion")
        self.assertEqual(plan["missing"], ["remotion"])
        direction.write_file(self.root / "index.html", '<div data-composition-id="movie"><canvas></canvas></div>')
        with self.assertRaisesRegex(ValueError, "Multiple project engines"):
            self.pick()
        self.assertEqual(self.pick(engine="ffmpeg")["engine"], "ffmpeg")
        direction.write_file(package, {})
        self.assertEqual(self.pick(TOOLS - {"hyperframes"})["engine"], "hyperframes")
        direction.write_file(self.root / "index.html", "<canvas id='root'></canvas>")
        self.assertEqual(self.pick()["engine"], "canvas")

    def test_audio_requires_an_explicit_choice(self):
        inactive = self.pick(captions=True)
        self.assertEqual(inactive["voice"], "none")
        self.assertFalse({"kokoro_onnx", "piper", "whisper", "faster_whisper"} & set(inactive["tools"]))
        recorded = self.pick(voice="recorded", captions=True)
        self.assertIn("faster_whisper", recorded["tools"])
        self.assertNotIn("kokoro_onnx", recorded["tools"])
        local = self.pick(TOOLS - {"faster_whisper"}, voice="local", captions=True)
        self.assertTrue({"kokoro_onnx", "whisper"} <= set(local["tools"]))
        absent = self.pick(TOOLS - {"kokoro_onnx", "piper", "whisper", "faster_whisper"},
                           voice="local", captions=True)
        self.assertEqual(absent["missing"], ["local-tts"])
        self.assertTrue(any("manual" in reason for reason in absent["fallback"]))

    def test_inventory_reads_files_without_executing_project_code(self):
        module = self.root / "node_modules/three/build/three.module.js"
        direction.write_file(module, "throw new Error('must not run')")
        direction.write_file(self.root / "assets/gsap.min.js", "throw new Error('must not run')")
        with patch.object(route.shutil, "which", return_value=None), \
                patch.object(route.importlib.util, "find_spec", return_value=None), \
                patch.object(subprocess, "Popen", side_effect=AssertionError("unexpected process")):
            found = route.inventory(self.root)
        self.assertTrue({"gsap", "three"} <= found)
        self.assertNotIn("whisper", found)
        self.assertNotIn("node", found)

    def test_reject_unknown_settings_and_invalid_direction(self):
        for opts in ({"voice": True}, {"voice": "cloud"}, {"engine": "react"}, {"engine": []},
                     {"caption": True}, {"three_d": 1}, {"procedural": "false"}, {"choreography": None},
                     {"historical": "false"}):
            with self.subTest(opts=opts), self.assertRaises(ValueError):
                self.pick(**opts)
        self.brief["shots"][0]["end_frame"] = 1
        with self.assertRaisesRegex(ValueError, "three seconds"):
            self.pick()

    def test_cli_stdout_and_saved_plan_agree_and_input_is_protected(self):
        source = self.root / "brief.json"
        direction.write_file(source, self.brief)
        original = source.read_bytes()
        cmd = [sys.executable, "-B", SCRIPTS / "route.py", source, "--project", self.root]
        expected = json.loads(subprocess.check_output(cmd))
        self.assertEqual(list(self.root.iterdir()), [source])
        out = self.root / "analysis/tool_plan.json"
        subprocess.run([*cmd, "--out", out], check=True, capture_output=True)
        self.assertEqual(direction.read_json(out), expected)
        result = subprocess.run([*cmd, "--out", source], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(source.read_bytes(), original)

    def test_direction_cli_routes_automatically_and_preserves_input(self):
        out = self.root / "motion"
        source = self.root / "brief.json"
        project = self.root / "canvas"
        direction.write_file(source, self.brief)
        direction.write_file(project / "index.html", "<canvas id='story'></canvas>")
        cmd = [sys.executable, "-B", SCRIPTS / "direction.py", source,
               "--project", project, "--out", out]
        subprocess.run(cmd, check=True, capture_output=True)
        result = direction.read_json(out / "analysis/tool_plan.json")
        self.assertEqual(result["engine"], "canvas")
        self.assertEqual(result["brief_sha256"], direction.digest(self.brief))
        self.assertEqual(result["frames"], direction.read_json(out / "shot_plan.json")["frame_count"])
        self.assertEqual(direction.read_json(source), self.brief)
        changed = dict(self.brief, routing={"engine": "unrecognized"})
        direction.write_file(source, changed)
        self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
        self.assertEqual(direction.read_json(out / "analysis/tool_plan.json"), result)


if __name__ == "__main__":
    unittest.main()
