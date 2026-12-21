"""Exercise brand selection and extraction using synthetic, isolated packs."""

from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/reeldna/scripts"))
import direction
import profiles
import route
import archive


class InstalledProfiles(unittest.TestCase):
    def test_packaged_resources_work_on_a_clean_install(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, REELDNA_BRANDS=tmp):
            entries = [data for data, _ in profiles.catalog()]
            self.assertTrue(entries)
            for data in entries:
                slug = profiles.match(data["name"].upper())
                self.assertEqual(slug, data["slug"])
                with profiles.resolve(slug) as path:
                    profile = archive.load_brand(path)
                    self.assertTrue(profile["brand_only"])
                    self.assertNotIn("source", profile)
                    for key, checksum in profile["hashes"].items():
                        self.assertEqual(archive.sha(path.parent / profile[key]), checksum)
                    self.assertIn("closing", profile["styles"])
                    self.assertTrue(profile["rules"])
                    self.assertTrue(profile["fonts"])
                self.assertFalse(path.exists())


class ProfileTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.packs = Path(tmp.name).resolve() / "sample packs"
        self.packs.mkdir()
        self.private = self.packs.parent / "private profiles"
        for mock in (patch.object(profiles, "PACKS", self.packs),
                     patch.dict(os.environ, REELDNA_BRANDS=str(self.private))):
            mock.start()
            self.addCleanup(mock.stop)
        self.profile = dict(name="Firma-Demo", slug="firma-demo", voice="Voz de prueba",
                            paper="#FCFAF8", ink="#060708", accent="#654321", muted="#8293A4",
                            fonts=["Display Demo", "Body Demo"], logo="mark.png",
                            font="title.ttf", body_font="body.woff2")
        self.assets = {"mark.png": b"logo", "title.ttf": b"title", "body.woff2": b"body"}
        self.pack(self.profile)

    def pack(self, profile, extra=None):
        with ZipFile(self.packs / (profile["slug"] + ".zip"), "w") as bundle:
            bundle.writestr("profile.json", json.dumps(profile))
            for name, data in {**self.assets, **(extra or {})}.items():
                bundle.writestr(name, data)

    def test_match_whole_name_with_case_and_punctuation(self):
        self.assertEqual(profiles.match("Armá un reel para FIRMA-DEMO."), "firma-demo")
        self.assertEqual(profiles.match("Firma-Demo, firma-demo"), "firma-demo")
        for text in ("", "Sin marca", "prefirma-demo", "Firma-Demostración"):
            with self.subTest(text=text):
                self.assertIsNone(profiles.match(text))

    def test_ambiguous_request_does_not_pick_a_winner(self):
        self.pack(dict(self.profile, name="Otra-Muestra", slug="otra-muestra"))
        with self.assertRaises(ValueError):
            profiles.match("Compará Firma-Demo y Otra-Muestra.")

    def test_pack_assets_exist_only_for_the_resolve_context(self):
        with profiles.resolve("firma-demo") as path:
            self.assertEqual(path.name, "profile.json")
            self.assertEqual(direction.read_json(path), self.profile)
            for name, data in self.assets.items():
                self.assertEqual((path.parent / name).read_bytes(), data)
        self.assertFalse(path.exists())
        self.assertFalse((self.private / "firma-demo").exists())

    def test_private_profile_takes_priority_and_survives(self):
        private = self.private / "firma-demo/profile.json"
        direction.write_file(private, dict(self.profile, voice="Private selection"))
        for name, data in self.assets.items():
            (private.parent / name).write_bytes(data)
        with profiles.resolve("firma-demo") as path:
            self.assertEqual(path.resolve(), private.resolve())
        self.assertEqual(direction.read_json(private)["voice"], "Private selection")

    def test_only_slugs_are_accepted(self):
        for slug in ("../firma-demo", "a/b", r"a\b", "/absolute", "C:/folder", ".."):
            with self.subTest(slug=slug), self.assertRaises(ValueError):
                with profiles.resolve(slug):
                    self.fail("Unsafe profile path accepted")

    def test_reject_unsafe_archive_names(self):
        for name in ("../outside.png", r"..\outside.png", "/absolute.png", "C:/outside.png"):
            self.pack(self.profile, {name: b"invalid"})
            with self.subTest(name=name), self.assertRaises(ValueError):
                with profiles.resolve("firma-demo"):
                    self.fail("Unsafe archive path accepted")

    def test_no_executable_members(self):
        self.pack(self.profile, {"setup.py": b"raise AssertionError('unexpected execution')"})
        with self.assertRaises(ValueError):
            with profiles.resolve("firma-demo"):
                self.fail("Archive containing executable code accepted")

    def test_archive_routing_uses_the_resolved_profile(self):
        brief = direction.read_json(ROOT / "tests/direction/brief.json")
        brief.update(style="archive", brand={"name": "Firma-Demo"})
        plan = route.plan(brief, self.packs.parent, {"ffmpeg", "ffprobe", "browser", "playwright"})
        self.assertTrue(plan["historical"])
        self.assertEqual(plan["archive"]["brand"], "brand.profile")
        self.assertEqual(brief["brand"], {"name": "Firma-Demo"})

    def test_direction_defaults_and_overrides_preserve_the_brief(self):
        brief = direction.read_json(ROOT / "tests/direction/brief.json")
        brief["brand"] = {"name": "Firma-Demo"}
        original = deepcopy(brief)
        for cut in direction.build_variants(brief).values():
            brand = cut["brand"]
            self.assertEqual(brand["profile"], "firma-demo")
            self.assertEqual(brand["fonts"], self.profile["fonts"])
            self.assertEqual(brand["voice"], self.profile["voice"])
            self.assertIsInstance(brand["assets"], list)
            self.assertCountEqual(brand["colors"], [self.profile[key] for key in
                                                   ("paper", "ink", "accent", "muted")])
        self.assertEqual(brief, original)
        overrides = dict(voice="Locución aprobada", fonts=["Otro tipo"], colors=["#123456"],
                         assets=["images/mark.png"])
        brief["brand"].update(overrides)
        revised = direction.build_variants(brief)["A"]["brand"]
        self.assertEqual(revised["profile"], "firma-demo")
        for key, value in overrides.items():
            self.assertEqual(revised[key], value)
