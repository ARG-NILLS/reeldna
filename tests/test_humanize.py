"""Exercise offline script editing guidance and read-only checks."""

from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/reeldna"
sys.path.insert(0, str(SKILL / "scripts"))
import direction
import humanize
import route


class HumanizeTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name) / "edición privada"
        self.project.mkdir()

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", SKILL / "scripts/humanize.py", *args],
            cwd=self.project, capture_output=True, encoding="utf-8",
        )

    def check(self, original, revision, *options, ok=True):
        files = {"original.txt": original.encode(), "revision.txt": revision.encode()}
        for name, data in files.items():
            (self.project / name).write_bytes(data)
        result = self.cli("check", *files, *options)
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)
        report = json.loads(result.stdout)
        self.assertIs(report["ok"], ok)
        self.assertIsInstance(report["issues"], list)
        self.assertEqual(bool(report["issues"]), not ok)
        self.assertEqual({p.name: p.read_bytes() for p in self.project.iterdir()}, files)
        return result.stdout + result.stderr

    def test_guide_loads_both_complete_references_outside_install(self):
        result = self.cli("guide")
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("guide.md", "spoken.md"):
            guide = (SKILL / "references/humanizer" / name).read_text(encoding="utf-8").strip()
            self.assertTrue(guide)
            self.assertIn(guide, result.stdout)
        self.assertFalse(list(self.project.iterdir()))

    def test_voseo_and_reordered_sentences_keep_details(self):
        self.check("Tenés 3 días para probarlo. Cuesta $25. ¿Querés que te avise?",
                   "Cuesta $25. Podés probarlo 3 días. ¿Te aviso?")

    def test_bad_stage_or_damaged_guide_cannot_plan_an_edit(self):
        source = direction.read_json(ROOT / "tests/direction/brief.json")
        for stage in ("force", True, None, []):
            with self.subTest(stage=stage), self.assertRaisesRegex(ValueError, "routing.script"):
                route.plan(dict(source, routing={"script": stage}), self.project, set())
        (self.project / "guide.md").write_text("Incomplete.", encoding="utf-8")
        with patch.object(humanize, "ROOT", self.project):
            self.assertEqual(route.plan(source, self.project, set())["humanizer"]["mode"], "preserve")
            with self.assertRaisesRegex(ValueError, "Bundled guide changed"):
                route.plan(dict(source, routing={"script": "draft"}), self.project, set())

    def test_file_read_error_and_empty_draft_do_not_pass(self):
        result = self.cli("check", "missing.txt", "missing.txt")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout), {"ok": False, "issues": ["input"]})
        self.check("Texto.", " ", ok=False)
        self.check("Retirá tu pedido.\r\n", "Retirá tu pedido.\n", "--locked", ok=False)

    def test_terms_and_qualifiers_may_be_protected(self):
        source = "El envío puede demorar hasta 3 días hábiles."
        self.check(source, "El envío demora 3 días hábiles.", "--keep", "puede demorar hasta", ok=False)
        self.check("We may ship by May 3 if both tests pass.", "We will ship by May 3.",
                   "--keep", "may", "--keep", "if both tests pass", ok=False)

    def test_english_contractions_are_not_quoted_passages(self):
        self.check("We don't need to wait. We'll send it when you're ready.",
                   "No need to wait. We'll send it when you're ready.")

    def test_locked_copy_requires_identical_text(self):
        line = "¿Me hacés lo de ayer?\nSí, dale."
        self.check(line, line, "--locked")
        self.check(line, line.replace("dale.", "dale!"), "--locked", ok=False)

    def test_number_format_units_intervals_and_multiplicity(self):
        for before, after in (("64,4k", "64,4"), ("64,4k", "64.4k"), ("64,4k", "64k"),
                              ("$120", "120"), ("7%", "7"), ("-8", "8"),
                              ("3–5", "3 y 5"), ("4 y 4", "4"), ("4", "4 y 4")):
            with self.subTest(before=before, after=after):
                self.check(before, after, ok=False)

    def test_direct_quotes_preserve_punctuation(self):
        for quote in ("«Dale, voy.»", "“Dale, voy.”", '"Dale, voy."'):
            with self.subTest(quote=quote):
                self.check("Su respuesta fue " + quote, "Contestó " + quote)
                self.check(quote, quote.replace(",", ""), ok=False)

    def test_link_target_is_exact(self):
        self.check("Entrá a https://example.org/abc?via=web",
                   "Mirá https://example.org/abc?via=chat", ok=False)

    def test_keep_literals_must_exist_in_both_versions(self):
        line = "El sábado abre el taller. Reservá tu lugar."
        options = ("--keep", "sábado", "--keep", "Reservá tu lugar.")
        self.check(line, "Abrimos el sábado. Reservá tu lugar.", *options)
        self.check(line, line.replace("sábado", "domingo"), *options, ok=False)
        self.check(line, line.replace("Reservá", "Pedí"), *options, ok=False)
        self.check(line, line, "--keep", "miércoles", ok=False)

    def test_rejection_does_not_disclose_content_or_paths(self):
        output = self.check("«NOTA_CONFIDENCIAL» 543621 https://example.org/privado",
                            "OTRO_BORRADOR", "--keep", "NOTA_CONFIDENCIAL", ok=False)
        for secret in ("NOTA_CONFIDENCIAL", "543621", "example.org", "OTRO_BORRADOR",
                       "original.txt", "revision.txt", self.project.parent.name):
            self.assertNotIn(secret, output)

    def test_editing_is_planned_before_approval_without_changing_the_cut(self):
        source = direction.read_json(ROOT / "tests/direction/brief.json")
        expected = direction.build_variants(source)
        baseline = route.plan(source, self.project, set())
        self.assertEqual(baseline["humanizer"]["mode"], "preserve")
        for state, mode in (("approved", "preserve"), ("draft", "edit")):
            brief = dict(deepcopy(source), routing={"script": state})
            before = deepcopy(brief)
            plan = route.plan(brief, self.project, set())
            self.assertEqual(plan["humanizer"]["mode"], mode)
            if state == "draft":
                self.assertIn("humanizer", plan["tools"])
            for key in ("engine", "frames", "fps", "missing", "status"):
                self.assertEqual(plan[key], baseline[key])
            self.assertEqual(brief, before)
            self.assertEqual(direction.build_variants(brief), expected)
