"""Voice QA tests with no network, models, audio tools or third-party imports."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/reeldna/scripts"
sys.path.insert(0, str(SCRIPTS))
import check_voice as qa

CAPTIONS = """1
00:00:00,000 --> 00:00:01,123
¿Barrés
directo?

2
00:00:01,123 --> 00:00:04,000
Veinticuatro mil en Bluesky.
"""


class VoiceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.srt = self.root / "captions.srt"
        self.srt.write_bytes(("\ufeff" + CAPTIONS.replace("\n", "\r\n")).encode("utf-8"))
        self.transcript = self.root / "transcript.json"
        self.wav = self.root / "recording.wav"

    def test_touching_multiline_cues_bom_and_unbounded_status(self):
        result = qa.check(self.srt)
        self.assertEqual(result["status"], "timing_checked")
        self.assertIsNone(result["duration_s"])
        self.assertEqual(result["srt_cues"], 2)
        self.assertEqual(result["last_end_s"], 4)
        self.assertNotIn(str(self.root), json.dumps(result))

    def test_reject_bad_intervals_numbering_and_missing_separators(self):
        for example in ("", "1", CAPTIONS.replace("01,123", "01,12"),
                        CAPTIONS.replace("04,000", "61,000"),
                        CAPTIONS.replace("01,123", "00,000", 1),
                        CAPTIONS.replace("01,123", "02,000", 1),
                        CAPTIONS.replace("2\n00:", "3\n00:"),
                        CAPTIONS.replace("\n\n2", "\n2"),
                        CAPTIONS.replace("Veinticuatro mil en Bluesky.", " ")):
            with self.subTest(example=example), self.assertRaises(ValueError):
                qa.parse_srt(example)
        for duration in (False, 0, -1, 3.999, float("inf"), float("nan")):
            with self.subTest(duration=duration), self.assertRaises(ValueError):
                qa.parse_srt(CAPTIONS, duration)

    def test_review_preserves_accents_and_cue_anchors(self):
        self.transcript.write_text(json.dumps({"transcript": "Barres directo. 24,000 en Blue Sky.",
                                               "duration": 4}), encoding="utf-8")
        report = qa.check(self.srt, transcript=self.transcript)
        self.assertEqual(report["status"], "review")
        flags = report["flags"]
        self.assertEqual([f["expected"] for f in flags], ["barrés", "bluesky"])
        self.assertEqual([f["heard"] for f in flags], ["barres", "blue sky"])
        self.assertEqual([f["from_srt"] for f in flags], [0, 1.123])
        self.assertEqual([f["cue"] for f in flags], [1, 2])

    def test_plain_text_matching_and_english_cardinals(self):
        plain = self.root / "asr.txt"
        plain.write_text("BARRE\u0301S directo, 24000 en Bluesky!", encoding="utf-8")
        self.assertEqual(qa.check(self.srt, transcript=plain)["status"], "matched")
        self.assertEqual(qa.tokens("21,000 and 4.", "en"),
                         qa.tokens("twenty-one thousand and four", "en"))
        self.assertEqual(qa.tokens("71, 55 y 30", "es"),
                         qa.tokens("setenta y uno cincuenta y cinco y treinta", "es"))

    def test_missing_extra_changed_and_signed_numbers(self):
        cue = qa.parse_srt("1\n00:00:00,000 --> 00:00:01,000\nOnly 4 left")
        for text, change in [("Only four left today", "insert"), ("Only left", "delete"),
                             ("Only 5 left", "replace"), ("Only -4 left", "insert")]:
            with self.subTest(text=text):
                flags = qa.compare(cue, text, "en")
                self.assertEqual(flags[0]["type"], change)
                self.assertEqual(flags[0]["cue"], 1)
        for value in ["04", "4.7", "4,7", "4%"]:
            self.assertNotEqual(qa.tokens(value, "en"), qa.tokens("four", "en"))

    def test_reject_empty_transcript_and_wrong_duration(self):
        for data in ([], {}, {"text": " "}, {"text": 7}, {"text": "ok", "duration": 3}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.transcript.write_text(json.dumps(data), encoding="utf-8")
                qa.check(self.srt, duration=4, transcript=self.transcript)

    def test_only_explicit_local_audio_and_model(self):
        self.wav.write_bytes(b"stub")
        with self.assertRaisesRegex(ValueError, "together"):
            qa.check(self.srt, audio=self.wav)
        with self.assertRaisesRegex(ValueError, "together"):
            qa.check(self.srt, model_dir=self.root)
        with self.assertRaisesRegex(ValueError, "either"):
            qa.check(self.srt, transcript=self.transcript, audio=self.wav, model_dir=self.root)
        with self.assertRaisesRegex(ValueError, "tokenizer.json"):
            qa.check(self.srt, audio=self.wav, model_dir=self.root)
        with self.assertRaisesRegex(ValueError, "local files"):
            qa.check(self.srt, audio=self.wav, model_dir=Path("//example/model"))

    def test_local_model_backend_and_audio_bound(self):
        for part in ("model.bin", "config.json", "tokenizer.json"):
            (self.root / part).touch()
        self.wav.write_bytes(b"local")
        sf, fw, signal = MagicMock(), MagicMock(), MagicMock()
        pcm = MagicMock()
        pcm.__len__.return_value = 192000
        sf.read.return_value = pcm, 48000
        fw.WhisperModel.return_value.transcribe.return_value = (
            [MagicMock(text="Barrés directo 24000 en Bluesky")], None)
        imports = {"soundfile": sf, "faster_whisper": fw, "scipy": MagicMock(), "scipy.signal": signal}
        with patch.dict(sys.modules, imports), patch.dict(os.environ):
            result = qa.check(self.srt, audio=self.wav, model_dir=self.root)
            self.assertEqual(os.environ["HF_HUB_OFFLINE"], "1")
            self.assertTrue(fw.WhisperModel.call_args.kwargs["local_files_only"])
            self.assertEqual(fw.WhisperModel.call_args.args[0], str(self.root.resolve()))
            self.assertEqual(result["status"], "matched")
            self.assertEqual(result["source_duration_s"], 4)
            self.assertNotIn(str(self.root), json.dumps(result))
            pcm.__len__.return_value = 96000
            with self.assertRaisesRegex(ValueError, "exceeds duration"):
                qa.check(self.srt, duration=4, audio=self.wav, model_dir=self.root)

    def test_cli_reports_json_and_protects_inputs(self):
        output = self.root / "qa/voice.json"
        self.transcript.write_text('{"text":"Hello"}', encoding="utf-8")
        cmd = [sys.executable, "-B", str(SCRIPTS / "check_voice.py"), str(self.srt),
               "--lang", "es", "--duration", "4", "--transcript", str(self.transcript)]
        original = self.srt.read_bytes()
        p = subprocess.run(cmd + ["--out", str(output)], capture_output=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(output.read_text(encoding="utf-8"))["status"], "review")
        self.assertEqual(json.loads(subprocess.check_output(cmd))["srt_cues"], 2)
        for source in [self.srt, self.transcript]:
            self.assertNotEqual(subprocess.run(cmd + ["--out", str(source)], capture_output=True).returncode, 0)
        self.assertEqual(original, self.srt.read_bytes())


if __name__ == "__main__":
    unittest.main()
