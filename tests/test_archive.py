"""Offline contract for archive selection, brand isolation and cached art."""

import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "reeldna" / "scripts"))
import archive


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "local project"
        self.home = self.root / "private brands"
        self.profile = self.home / "new-name" / "profile.json"
        self.profile.parent.mkdir(parents=True)
        self.brand = dict(name="New Name", cta="Hablemos", signature="A tu lado.",
                          brand_only=True, exclude=["Old Name"], paper="#FAF8F6",
                          ink="#050607", accent="#654321", muted="#867565",
                          font="title.ttf", body_font="body.woff2", logo="mark.png", hashes={})
        for key in ("font", "body_font", "logo"):
            asset = self.profile.parent / self.brand[key]
            asset.write_bytes(key.encode())
            self.brand["hashes"][key] = archive.sha(asset)
        archive.save(self.profile, self.brand)
        # An unexpected lookup fails immediately, even on a connected machine.
        network = patch.object(archive, "search", side_effect=AssertionError("unexpected lookup"))
        self.lookup = network.start()
        self.addCleanup(network.stop)

    def plan(self, *shots):
        return archive.plan({"shots": [dict(start_frame=i * 60, end_frame=(i + 1) * 60, **shot)
                                       for i, shot in enumerate(shots)]}, self.brand)

    def record(self, name, query="coffee"):
        path = self.root / "archive" / (name + ".jpg")
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(name.encode())
        return dict(path=str(path), title="Coffee", date_end=1881, license="CC0",
                    source="https://www.clevelandart.org/art/1920.1",
                    query=query, sha256=archive.sha(path))

    def test_accented_terms_weights_variety_and_explicit_choice(self):
        plan = self.plan({"copy": "CAFÉ y taza", "action": "mozo cliente"},
                         {"headline": "Taza", "caption": "Otra taza", "action": "archivo"},
                         {"headline": "Café", "subject": "printing press"},
                         {"headline": "¿Otra vez se repite?"})
        self.assertEqual([s["queries"][0] for s in plan["shots"]],
                         ["coffee", "library", "printing press", "parrot"])
        self.assertEqual([s["motion"] for s in plan["shots"]], list(archive.MOTIONS))
        self.assertEqual(plan["frames"], 330)
        self.lookup.assert_not_called()

    def test_private_terms_never_reach_search(self):
        plan = self.plan({"headline": "Taza de Ana", "caption": "ana@example.org",
                          "action": "Reserva privada ref-7702", "information": "New Name"})
        self.lookup.side_effect = None
        self.lookup.return_value = []
        self.assertFalse(archive.fetch(plan, self.root))
        self.lookup.assert_called_once_with("coffee", self.root / "archive", limit=2)
        for value in ("Ana", "../coffee", "coffee?name=Ana", "New Name", "coffee, tea"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.plan({"headline": "Café", "subject": value})

    def test_missing_topic_never_uses_arbitrary_art(self):
        plan = self.plan({"headline": "¿Qué sigue?"})
        self.assertEqual(plan["shots"][0]["queries"], [])
        self.assertFalse(archive.fetch(plan, self.root))
        self.assertNotIn("art", plan["shots"][0])
        self.lookup.assert_not_called()

    def test_brand_only_applies_to_all_display_copy(self):
        for key in ("headline", "caption", "kicker"):
            for value in ("OLD NAME", "en GitHub", "ReelDNA", "Hindsight", "https://example.org"):
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    self.plan({"headline": "Café", key: value})
        for key in ("name", "cta", "signature"):
            with self.subTest(key=key), patch.dict(self.brand, {key: "Old Name"}):
                with self.assertRaises(ValueError):
                    self.plan({"headline": "Café"})
        archive.public_text({"brand_only": False}, "GitHub")

    def test_profiles_aliases_and_path_confinement(self):
        with patch.dict(os.environ, {"REELDNA_BRANDS": str(self.home)}):
            archive.save(self.home / "aliases.json", {"old-name": "new-name", "bad": "../outside"})
            self.assertEqual(archive.profile_path("old-name"), self.profile)
            self.assertEqual(archive.load_brand(self.profile), self.brand)
            for slug in ("../new-name", "/tmp", "", None, "bad"):
                with self.subTest(slug=slug), self.assertRaises(ValueError):
                    archive.profile_path(slug)

    def test_brand_assets_and_integrity(self):
        outside = self.home / "outside.png"
        outside.write_bytes(b"logo")
        for bad in ({"paper": self.brand["ink"]}, {"accent": "blue"}, {"name": " "},
                    {"logo": "../outside.png"}, {"logo": str(outside)}, {"logo": "title.ttf"},
                    {"logo": "missing.png"}, {"font": "https://example.org/font.ttf"}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                archive.save(self.profile, dict(self.brand, **bad))
                archive.load_brand(self.profile)
        archive.save(self.profile, self.brand)
        (self.profile.parent / "body.woff2").write_bytes(b"replaced")
        with self.assertRaises(ValueError):
            archive.load_brand(self.profile)

    def test_lookup_once_distinct_selection_offline_replay_and_tampering(self):
        plan = self.plan({"headline": "Taza"}, {"headline": "Otra taza"})
        self.lookup.side_effect = None
        self.lookup.return_value = [self.record("one"), self.record("two")]
        self.assertTrue(archive.fetch(plan, self.root))
        self.lookup.assert_called_once()
        a, b = (s["art"] for s in plan["shots"])
        self.assertNotEqual(a["sha256"], b["sha256"])
        self.assertFalse(Path(a["path"]).is_absolute())
        self.lookup.reset_mock()
        self.lookup.side_effect = AssertionError("cache should suffice")
        self.assertTrue(archive.fetch(plan, self.root, offline=True))
        (self.root / a["path"]).write_bytes(b"changed after selection")
        self.assertFalse(archive.fetch(plan, self.root, offline=True))
        self.assertEqual(plan["shots"][0]["art"]["sha256"], b["sha256"])
        self.assertNotIn("art", plan["shots"][1])
        self.lookup.assert_not_called()

    def test_cache_provenance_and_query_must_match(self):
        row = self.record("work")
        row["path"] = "archive/work.jpg"
        for bad in ({"license": "unknown"}, {"date_end": 1931}, {"source": "http://example.org"},
                    {"source": "https://clevelandart.org.example.org/art/1920.1"},
                    {"source": "https://www.clevelandart.org/unrelated"},
                    {"date_end": 1881.25}, {"date_end": True},
                    {"query": "train"}, {"path": "../other.jpg"}, {"sha256": "invalid"}):
            with self.subTest(bad=bad):
                archive.save(self.root / "archive" / "coffee.json", [dict(row, **bad)])
                self.assertFalse(archive.fetch(self.plan({"headline": "Café"}), self.root, offline=True))
        self.lookup.assert_not_called()

    def test_mismatched_search_result_is_never_selected_or_cached(self):
        self.lookup.side_effect = None
        self.lookup.return_value = [self.record("train", query="train")]
        plan = self.plan({"headline": "Taza"})
        self.assertFalse(archive.fetch(plan, self.root))
        self.assertNotIn("art", plan["shots"][0])
        self.assertFalse((self.root / "archive" / "coffee.json").exists())


if __name__ == "__main__":
    unittest.main()
