"""Offline catalog, download and licensing checks for historical illustrations."""

import hashlib
from io import BytesIO
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "reeldna" / "scripts"))
import archive_search as archive


CDN = "https://openaccess-cdn.clevelandart.org/1950.90/1950.90_print.jpg"
WORK = {
    "id": 128074, "share_license_status": "CC0", "creation_date_latest": 1912,
    "title": "Café Wepler", "creators": [{"name": "Édouard Vuillard"}],
    "type": "Painting", "url": "https://clevelandart.org/art/1950.90",
    "images": {"print": {"url": CDN}},
}
# Minimal marker fixture, not an illustration.
JPEG = bytes.fromhex("ffd8 ffc0 000b 08 0384 0320 01 011100 ffda 0008 010100003f00 65 ffd9")


def catalog(*rows):
    return json.dumps({"data": rows}).encode()


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "output with spaces"
        sleeper = patch.object(archive.time, "sleep")
        sleeper.start()
        self.addCleanup(sleeper.stop)

    def test_cc0_match_and_digest(self):
        items = [dict(WORK, id=2, type="Sculpture"), WORK]
        with patch.object(archive, "_get", side_effect=[catalog(*items), JPEG]) as get:
            result, = archive.search("cafe", self.folder, 1)
        self.assertEqual(get.call_count, 2)
        self.assertEqual(get.call_args.args[0], CDN)
        self.assertIn("q=cafe&", get.call_args_list[0].args[0])
        self.assertEqual(result["license"], "CC0")
        self.assertEqual(result["artist"], "Édouard Vuillard")
        self.assertEqual(result["year"], "1912")
        self.assertEqual(result["source"], WORK["url"])
        self.assertEqual(result["catalog_id"], 128074)
        self.assertEqual(result["width"], 800)
        self.assertEqual(result["height"], 900)
        self.assertEqual(result["sha256"], hashlib.sha256(JPEG).hexdigest())
        self.assertEqual(Path(result["path"]).parent, self.folder.resolve())
        self.assertEqual(Path(result["path"]).read_bytes(), JPEG)

    def test_reject_before_downloading(self):
        rows = [None, {}, dict(WORK, title="Orange"), dict(WORK, share_license_status="CC BY"),
                dict(WORK, share_license_status=None), dict(WORK, copyright="rights reserved"),
                dict(WORK, creation_date_latest=None), dict(WORK, creation_date_latest=1956),
                dict(WORK, url="https://clevelandart.org.example/art/id"), dict(WORK, images={})]
        for url in (CDN.replace("https:", "http:"), CDN + "?private",
                    CDN.replace(".org/", ".org@other.org/"), CDN.replace("1950.90/", "../")):
            rows.append(dict(WORK, images={"print": {"url": url}}))
        with patch.object(archive, "_get", return_value=catalog(*rows)) as get:
            self.assertEqual(archive.search("cafe", self.folder), [])
        self.assertEqual(get.call_count, 1)
        self.assertFalse(self.folder.exists())

    def test_refuse_private_or_unbounded_text(self):
        with patch.object(archive, "_get") as get:
            for query in ("", "client@example.com", "https://example.org", "1000",
                          "cafe\nsecret", "a whole script of many words", "x" * 61):
                with self.assertRaises(ValueError):
                    archive.search(query, self.folder)
            for limit in (True, 0, 6):
                with self.assertRaises(ValueError):
                    archive.search("coffee", self.folder, limit)
            get.assert_not_called()

    def test_deduplicate_and_fallback(self):
        row = dict(WORK, images={"print": {"url": CDN}, "web": {"url": CDN.replace("print", "web")}})
        with patch.object(archive, "_get", side_effect=[catalog(row, WORK), b"broken", JPEG, JPEG]):
            self.assertEqual(len(archive.search("cafe", self.folder)), 1)
        self.assertEqual(len(list(self.folder.iterdir())), 1)

    def test_refuse_truncated_tiny_and_invalid_media(self):
        for blob in (b"<html>", JPEG[:-2], JPEG.replace(b"\x03\x20", b"\x00\x20")):
            with patch.object(archive, "_get", side_effect=[catalog(WORK), blob]):
                with self.assertRaises(archive.ArchiveError):
                    archive.search("cafe", self.folder)
        self.assertFalse(self.folder.exists())

    def test_provider_failure_does_not_leak_query_or_follow_redirect(self):
        self.assertIsNone(archive._NoRedirect().redirect_request(None, None, 302, "", {}, "https://other.org"))
        with patch.object(archive, "build_opener") as factory:
            factory.return_value.open.side_effect = HTTPError("private", 429, "private", {}, BytesIO())
            with self.assertRaisesRegex(archive.ArchiveError, "^Museum rate limit. Retry later.$"):
                archive.search("cafe", self.folder)
            self.assertEqual(factory.return_value.open.call_count, 1)

    def test_enforce_size_limit(self):
        with patch.object(archive, "build_opener") as factory:
            response = factory.return_value.open.return_value.__enter__.return_value
            response.headers.get_content_type.return_value = "image/jpeg"
            response.read.return_value = b"1234"
            with self.assertRaisesRegex(archive.ArchiveError, "byte limit"):
                archive._get(CDN, "image/jpeg", 3)
            response.read.assert_called_once_with(4)


if __name__ == "__main__":
    unittest.main()
