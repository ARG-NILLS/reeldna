# From approved copy to a reviewed pilot

All commands assume the repository root. In an installed skill, use the scripts and agents beside this guide. Python 3.10+ runs direction planning. Pilot preparation also needs FFmpeg and ffprobe with H.264 and AAC support. Keep all drafts and review evidence private to the production workspace.

The CLI also writes `analysis/tool_plan.json`. Pass `--project DIR` to inspect an existing production folder. The tool recommendation is independent of the editorial shot digest. See [routing](routing.md).

## Read the narrative before designing frames

1. Transcribe authorized local references independently. Use the installed HyperFrames transcription command after checking its help, or accept a timed transcript. Check names, numbers, the first sentence and every critical word against the recording. For silent material describe text and actions with frame times.
2. Mark five beats per source with its local ID and time range: question, problem, withheld information, demonstration and close. Distinguish observation from interpretation. Keep the original transcript out of a reusable package.
3. Preserve approved copy. Where the user requested new writing and supplied none, propose up to ten original directions. Confirm the chosen idea. Write a short original takeaway for each of the five beats in the optional `narrative` object.
4. When writing new copy for a controlled comparison, draft three distinct openings for one promise. Vary the words only, with fixed actions, framing, body, ending and voice profile. To compare pictures instead, run a separate controlled experiment. Match guide levels in actual renders. Never infer retention from a reader's preference.
5. Apply [Humanizer for spoken scripts](humanizer/spoken.md) automatically to new or explicitly editable lines, including each opening. Check the source, performance and locked phrases before selecting a take. Use approved lines unchanged. When the script is a file, pass it to pilot review with `--input script=PATH` so an edit invalidates earlier evidence.

## Build the direction package

The complete example at `tests/direction/brief.json` is a 15-second original with five shots. The first three seconds form one shot. Follow the approved timeline's integer fps and zero-based absolute frame indices. Shot ranges include the start and exclude the end. Reference word or event frames from that timeline; never retime a render by editing MOTION.md or a generated cut. Regenerate after any timeline change.

```sh
python skills/reeldna/scripts/direction.py tests/direction/brief.json --out motion
```

- `title`, `fps`, `brand` (colors in #RRGGBB, fonts, voice and project-relative assets), `openings` (A, B and C in order), `selected` and `shots` are required. Set `language` and `selection_reason` when known.
- Each shot carries `id`, `start_frame`, `end_frame`, `copy`, `action`, `information`, `framing`, `camera`, `proof`, `medium` (html, svg or footage), and `anchors` mapping names to absolute frames. For procedurally rendered frames use `footage` and describe the generator in `action`. Optional `candidate_3d` identifies a later comparison. A populated proof field still requires independent inspection.
- `MOTION.md` describes identity. `shot_plan.json` and `variants/A.json` through `C.json` contain the frame plan. The chosen opening must agree exactly with the approved first line. The shared `body_sha256` covers every later shot. The variants are plans. Render controlled comparisons before claiming visual parity.

## Prepare and review

Use a local 9:16 guide render with the exact plan frame count and fps, starting at time zero. The production render remains gated. With a 30 fps source, the following uses frames 0–89 and 180–269. Pilot AAC is re-encoded at 192 kb/s with 4 dB of headroom for intersample peaks. Use the same gain on both listening samples. Measure the master separately. For a speaking piece require the actual guide track. Include changed resources as explicit inputs to invalidate stale votes.

```sh
python skills/reeldna/scripts/review.py pilot --plan motion/shot_plan.json --source motion/guide.mp4 --critical-start-frame 180 --input alternative=motion/opening-b.mp4 --input voice=motion/guide.wav --out motion/review
```

The folder contains `pilot.mp4`, `silent.mp4`, six PNGs around the two segments, and `review.json`. To open a review on a prebuilt six-second 540 × 960 pilot, use `review.py init --plan motion/shot_plan.json --pilot motion/pilot.mp4 --input alternative=motion/opening-b.mp4 --out motion/review/review.json`. Bind a distinct alternative for the A/B review. Include separate local timing maps, font files, diagram proof frames and the reference evidence used by reviewers with repeated `--input name=path`. The artificial join omits the three-step diagram in this example. Inspect its full source segment separately.

Dispatch `agents/technical.md`, `blind.md`, `style.md` and `ab.md` independently. Give each a fresh context and only its requested material, plus the exact revision printed by the tool. People can perform the same checks. A distinct reviewer ID records who reviewed; it does not authenticate them. Never fabricate votes. Each reviewer returns one JSON object with a frame in the six-second pilot, starting at zero. Example of a blocking technical finding:

```json
{
  "revision": "<current revision>",
  "reviewer": "<independent reviewer ID>",
  "frame": 90,
  "summary": "The alignment marker covers a label.",
  "findings": [
    {"severity":"high","frame":90,"symptom":"Label hidden","correction":"Move marker outside label"}
  ]
}
```

Use `findings: []` only after a clean review. Severity values are low, medium, high and critical. The blind reader also supplies `promise` and `demonstration`, the style reviewer supplies `reference`, and the A/B reader supplies `preferred_label`. Keep the label mapping private until the response is complete. If corrected work changes the winning cut, regenerate it and repeat the reviews.

```sh
python skills/reeldna/scripts/review.py record --review motion/review/review.json --role technical --report motion/technical.json
```

Repeat with each role and its own file. Stop at pending for absent evidence, unresolved disagreements or missing authorization. Record a real authorized editorial decision only after reviewing all four reports and documenting the choice and resolutions. For example:

```sh
python skills/reeldna/scripts/review.py approve --review motion/review/review.json --by "editor ID" --reason "Document the chosen opening and resolved findings"
python skills/reeldna/scripts/review.py check --review motion/review/review.json
```

A changed tracked input, missing reviewer, high or critical issue, or missing approval blocks `check`. Rebuild the pilot into the same folder after correction. Old reports remain in history. Log the resolution with the new input or decision and add tests for repeatable errors. Recheck margins after type changes and timing after voice edits. Pilot approval never replaces the final MP4 audit.
