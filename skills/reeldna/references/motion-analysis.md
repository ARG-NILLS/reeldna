# Motion analysis

Use one local clip for a limited observation or three distinct, coherent clips to compare variation. Keep source files and comparison sheets in a private analysis folder. Only carry approved abstract rules into the reusable skill. Run with Python 3, NumPy, OpenCV (opencv-python-headless works), ffmpeg and ffprobe on PATH.

~~~sh
python skills/reeldna/scripts/analyze_motion.py ref.mp4 --out motion/analysis/measure-01
python skills/reeldna/scripts/analyze_motion.py a.mp4 b.mp4 c.mp4 --out motion/analysis/measure-02
python skills/reeldna/scripts/analyze_motion.py a.mp4 --out motion/analysis/review-03 \
  --pilot current.mp4 --previous previous.mp4 \
  --pairs start:0:0:0 emphasis:1.35:1.50:1.40 exit:2.80:2.90:2.85
~~~

Each pair contains a label and seconds in reference, pilot and optionally previous, in that order. Omit both the last number and --previous when there is no earlier version. For three sources the first is the comparison anchor. Choose equivalent actions by eye. Seconds start at the first video PTS. The selected frame is the one visible at that time. The end is exclusive. Use a fresh output directory for each pass.

## Evidence

- **motion.json** records SHA-256, original size, time base, frame PTS, relative seconds, tool versions and estimated events. Frame numbers start at zero. The first frame establishes the baseline. Each later measurement describes the interval from the previous frame. Shot boundaries and target frame ranges are half open. The classification field summarizes a clip, with cuts and flashes taking priority. Inspect shots and events for mixed footage.
- **contact.png** samples the opening, later footage, event starts and last frame. Compare it against the source at normal speed.
- **pairs.png** places corresponding instants in input order. Each pair starts with review pending. Record what changed, its frame numbers and the decision separately. Mean absolute RGB difference is sensitive to crops and timing. Positive change indicates greater pixel difference than the previous pass. Only use it for comparable compositions. Different aspect ratios yield null.

## Reading the measurements

1. Decode every frame in presentation order. Coordinates refer to the analysis image, 432 pixels along its long edge. The contact sheet and color analysis use smaller samples. Luma contrast uses standard deviation. Texture uses Laplacian variance. Palette entries average color bins. The saturated candidate can reveal a small accent. Repeated baseline-aligned components suggest glyph height. Verify typeface, weight and text hierarchy manually.
2. Forward and backward optical tracks support a robust similarity transform. Inspect consensus, coverage and residual motion together. Positive angles appear clockwise in image coordinates. A zoom describes apparent scale. A foreground filling the screen can still fool the estimator. Poor background support or texture yields unknown. Nearly unchanged central graphics can receive low-confidence fixed labels.
3. A transient brightness change returning within 160 ms is a flash candidate, including some short inserts. Large pixel changes with weak tracking are cut candidates. Inspect adjacent frames for wipes, fades and whip pans. This detector and FFmpeg scene scores answer different questions.
4. Actions group consecutive intervals by apparent motion. Trajectory samples contain seconds, x, y, scale and degrees. Global motion starts at the frame center with relative offsets. Local motion starts at the median moving feature and integrates residual displacement. It can drift or switch subjects. A rough easing estimate compares speed thirds. Confidence is heuristic. Blank footage yields unknown. Neither confidence nor cut rate measures retention.
5. For three clips compare source palettes, action timing and the reported ranges. Confirm coherence before defining brand targets in the style spec. Recheck mismatches against original sources and reserve the previous version for regression review. This tool never approves a delivery.

Run `python tests/test_motion.py -v` for controlled clips, ambiguous backgrounds, variable frame timing, source validation and three-way visual comparison.
