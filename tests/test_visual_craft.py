"""End-to-end visual direction with an isolated user installation."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills/reeldna/scripts"
sys.path.insert(0, str(SCRIPTS))
import direction
import route
import visual_craft

NAME = "visual-craft-workflow"
ENTRY = f"---\nname: {NAME}\ndescription: Visual direction\n---\nPrivate guidance.\n"


class VisualCraftTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name).resolve()
        self.home = self.project / "isolated home"
        self.home.mkdir()
        self.skill = self.home / ".agents/skills" / NAME
        env = patch.dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        env.start()
        self.addCleanup(env.stop)
        for key in ("CODEX_HOME", "CLAUDE_HOME", "CLAUDE_CONFIG_DIR", "ULTRON_HUB"):
            os.environ.pop(key, None)
        self.brief = direction.read_json(ROOT / "tests/direction/brief.json")

    def plan(self, **options):
        brief = dict(self.brief, routing=options)
        return route.plan(brief, self.project, {"ffmpeg", "ffprobe", "browser"})

    def test_auto_preserves_the_render_route_and_missing_dependencies(self):
        before = self.plan(historical=True)
        self.assertEqual(before["visual_craft"]["status"], "builtin")
        direction.write_file(self.skill / "SKILL.md", ENTRY)
        after = self.plan(historical=True)
        self.assertEqual(after["visual_craft"]["status"], "selected")
        self.assertEqual(set(after["tools"]), set(before["tools"]) | {NAME})
        self.assertEqual(after["visual_craft"]["review_frames"],
                         [0, 30, 89, 90, 96, 123, 156, 179, 180, 245, 269, 270, 303, 359, 360, 387, 449])
        for key in ("engine", "archive", "frames", "fps", "brief_sha256", "missing", "status"):
            self.assertEqual(after[key], before[key], key)

    def test_explicit_opt_out_and_strict_boolean(self):
        direction.write_file(self.skill / "SKILL.md", ENTRY)
        with patch.object(visual_craft, "load_guides", side_effect=AssertionError("unexpected discovery")):
            disabled = self.plan(visual_craft=False)
        self.assertEqual(disabled["visual_craft"]["status"], "disabled")
        self.assertNotIn(NAME, disabled["tools"])
        self.assertEqual(self.plan(visual_craft=True)["visual_craft"]["status"], "selected")
        for value in ("false", 1, None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.plan(visual_craft=value)

    def test_ignore_project_skills_and_relative_environment_roots(self):
        direction.write_file(self.project / ".agents/skills" / NAME / "SKILL.md", ENTRY)
        direction.write_file(self.project / "skills" / NAME / "SKILL.md", ENTRY)
        source = self.project / "brief.json"
        direction.write_file(source, self.brief)
        with patch.dict(os.environ, CODEX_HOME="."):
            result = subprocess.check_output([sys.executable, "-B", SCRIPTS / "route.py", source],
                                             cwd=self.project)
        self.assertEqual(json.loads(result)["visual_craft"]["status"], "builtin")

    def test_fall_through_invalid_custom_home_to_hub(self):
        hub = self.home / "skills hub"
        direction.write_file(self.home / "skills" / NAME / "SKILL.md", "unrelated file")
        direction.write_file(hub / "skills/frontend-design" / NAME / "SKILL.md", ENTRY)
        with patch.dict(os.environ, ULTRON_HUB=str(hub), CODEX_HOME=str(self.home)):
            self.assertEqual(self.plan()["visual_craft"]["status"], "selected")

    def test_invalid_installations_fall_back(self):
        self.skill.mkdir(parents=True)
        for data in (b"\xff", b"", b"no metadata", ENTRY.replace(NAME, "other").encode(),
                     ENTRY.encode() + b"a" * 131072, ENTRY.encode() + b"\0",
                     ENTRY.replace("description:", "name: other\ndescription:").encode(),
                     ENTRY.split("Private")[0].encode()):
            with self.subTest(data=data):
                (self.skill / "SKILL.md").write_bytes(data)
                self.assertEqual(self.plan()["visual_craft"]["status"], "builtin")

    def test_read_only_available_guides_without_persisting_their_text(self):
        direction.write_file(self.skill / "SKILL.md", ENTRY)
        direction.write_file(self.skill / "references/motion.md", "Private motion notes.")
        direction.write_file(self.skill / "references/quality-review.md", "   ")
        plan = self.plan()
        self.assertCountEqual(plan["visual_craft"]["guides"], ["SKILL.md", "references/motion.md"])
        self.assertNotIn("Private", json.dumps(plan))
        self.assertNotIn(self.home.name, json.dumps(plan))

    def test_never_follow_guide_outside_installation(self):
        direction.write_file(self.skill / "SKILL.md", ENTRY)
        link = self.skill / "references/motion.md"
        link.parent.mkdir()
        outside = self.home / "outside.md"
        direction.write_file(outside, "Outside the skill.")
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError):
            self.skipTest("Symlink creation unavailable on this host")
        self.assertEqual(self.plan()["visual_craft"]["guides"], ["SKILL.md"])

    def test_local_reader_outputs_only_the_motion_workflow(self):
        direction.write_file(self.skill / "SKILL.md", ENTRY)
        guides = ["visual-direction", "motion", "quality-review"]
        for name in guides + ["ui-tooling"]:
            direction.write_file(self.skill / f"references/{name}.md", f"Local content {name}.")
        direction.write_file(self.skill / "scripts/main.py", "raise RuntimeError('unexpected execution')")
        result = subprocess.check_output([sys.executable, "-B", SCRIPTS / "visual_craft.py"],
                                         cwd=self.project, encoding="utf-8")
        self.assertIn("Private guidance.", result)
        for name in guides:
            self.assertIn(f"Local content {name}.", result)
        self.assertNotIn("Local content ui-tooling.", result)

    def test_direction_cli_changes_guidance_only(self):
        source = self.project / "brief.json"
        direction.write_file(source, self.brief)
        out = self.project / "motion"
        cmd = [sys.executable, "-B", SCRIPTS / "direction.py", source, "--out", out]
        subprocess.run(cmd, check=True, capture_output=True)
        notes = out / "MOTION.md"
        self.assertNotIn("Visual Craft Workflow", notes.read_text(encoding="utf-8"))
        cuts = {p: p.read_bytes() for p in [out / "shot_plan.json", *(out / "variants").glob("*.json")]}
        direction.write_file(self.skill / "SKILL.md", ENTRY)
        subprocess.run(cmd, check=True, capture_output=True)
        self.assertEqual(direction.read_json(out / "analysis/tool_plan.json")["visual_craft"]["status"],
                         "selected")
        text = notes.read_text(encoding="utf-8")
        self.assertIn("Visual Craft Workflow", text)
        self.assertNotIn("Private guidance.", text)
        self.assertNotIn(str(self.home), text)
        for path, original in cuts.items():
            self.assertEqual(path.read_bytes(), original)
