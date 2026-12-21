"""End-to-end motion checks with generated clips and no downloaded media."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import cv2 as cv
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "reeldna" / "scripts"))
import analyze_motion as am


def clip(path, frames, variable=False):
    h, w = frames[0].shape[:2]
    args = ["ffmpeg", "-nostdin", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
            "-s", f"{w}x{h}", "-r", "20", "-i", "pipe:0"]
    if variable:
        args += ["-vf", "setpts=if(lt(N\\,4)\\,N\\,2*N-4)", "-vsync", "0"]
    subprocess.run(args + ["-c:v", "ffv1", str(path)], input=np.stack(frames).tobytes(), check=True)
    return path


class TestMotion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.root = Path(folder.name)
        rng = np.random.default_rng(913)
        h, w = 432, 244
        size = (w, h)

        def texture(width, height):
            a = rng.integers(20, 220, (height//5, width//5), dtype=np.uint8)
            return cv.cvtColor(cv.resize(a, (width, height)), cv.COLOR_GRAY2BGR)

        background = texture(w, h)
        detail = texture(80, 92)
        white = np.full_like(background, 255)
        moving, zoom, dominant = [], [], []
        for i in range(12):
            matrix = cv.getRotationMatrix2D((w/2, h/2), 0, 1+i*.014)
            zoom.append(cv.warpAffine(background, matrix, size))
            x = 35+i*4
            for layer, canvas in [(moving, background), (dominant, white)]:
                img = canvas.copy()
                img[140:232, x:x+80] = detail
                layer.append(img)
        cases = {"fixed": [background]*12, "zoom": zoom, "object": moving,
                 "flash": [background]*5 + [white]*2 + [background]*5,
                 "cut": [background]*6 + [texture(w, h)]*6, "blank": [white]*12,
                 "dominant": dominant}
        cls.clips = {k: clip(cls.root / (k+".mkv"), v) for k, v in cases.items()}
        cls.variable = clip(cls.root / "variable.mkv", zoom, variable=True)

    def measure(self, kind):
        video = am.Video.open(self.clips[kind])
        source, _ = am.analyze(video)
        self.assertEqual(source["frame_count"], 12)
        self.assertEqual(sum(source["counts"].values()), 11)
        self.assertIn("typography", source["shots"][0]["style"])
        self.assertTrue(source["style"]["palette"])
        return source

    def test_static(self):
        result = self.measure("fixed")
        self.assertEqual(result["counts"], {"fixed": 11})
        self.assertEqual(result["shots"][0]["actions"][0]["approximate_curve"], "constant")

    def test_zoom(self):
        result = self.measure("zoom")
        self.assertEqual(result["classification"], "zoom")
        self.assertAlmostEqual(result["shots"][0]["actions"][0]["end"][3], 1.154, delta=.015)

    def test_object_moves_on_fixed_background(self):
        result = self.measure("object")
        self.assertEqual(result["classification"], "object")
        action = result["shots"][0]["actions"][0]
        self.assertEqual(action["layer"], "local")
        self.assertAlmostEqual(action["end"][1]-action["start"][1], 44., delta=3.)

    def test_flash_has_return_and_no_cut(self):
        result = self.measure("flash")
        self.assertEqual(result["classification"], "flash")
        self.assertEqual(result["events"][0]["return_frame"], 7)
        self.assertEqual(len(result["shots"]), 1)

    def test_cut_has_two_shots(self):
        result = self.measure("cut")
        self.assertEqual(result["classification"], "cut")
        self.assertEqual([s["first_frame"] for s in result["shots"]], [0, 6])
        self.assertEqual(result["shots"][0]["end_s"], .3)

    def test_blank_is_unknown(self):
        result = self.measure("blank")
        self.assertEqual(result["counts"], {"unknown": 11})
        self.assertEqual(result["frames"][1]["confidence"], 0.)

    def test_dominant_subject_is_not_camera(self):
        result = self.measure("dominant")
        self.assertEqual(result["classification"], "unknown")
        self.assertNotIn("camera", result["counts"])

    def test_real_pts_three_sources_and_comparison(self):
        output = self.root / "qa"
        am.run([self.variable, self.clips["object"], self.clips["cut"]], output,
               pilot=self.clips["zoom"], previous=self.clips["fixed"],
               pairs=["start:0:0:0", "accent:.32:.25:.25", "exit:.81:.5:.5"])
        report = json.loads((output / "motion.json").read_text(encoding="utf-8"))
        self.assertEqual(len(report["sources"]), 3)
        self.assertLess(report["variation"]["cuts_per_s"]["min"], report["variation"]["cuts_per_s"]["max"])
        self.assertEqual(report["sources"][0]["frames"][5]["time_s"], .3)
        self.assertEqual(report["sources"][0]["frames"][6]["time_s"], .4)
        accent = report["comparison"]["pairs"][1]
        self.assertEqual(accent["reference"]["frame"], 5)
        self.assertEqual(accent["pilot"]["rgb_mad_vs_reference"], 0)
        self.assertLess(accent["change_in_mad"], 0)
        for file in ("contact.png", "pairs.png"):
            self.assertIsNotNone(cv.imread(str(output / file)))

    def test_bad_input_rejected(self):
        with self.assertRaises(ValueError):
            am.run([self.variable]*2, self.root)
        with self.assertRaises(ValueError):
            am.run([self.variable]*3, self.root)
        with self.assertRaises(ValueError):
            am.run([self.variable], self.root, previous=self.variable)
        with self.assertRaises(ValueError):
            am.Video.open(self.variable).locate(99.)


if __name__ == "__main__":
    unittest.main()
