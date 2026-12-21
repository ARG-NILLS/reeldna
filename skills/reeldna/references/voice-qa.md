# Voice and subtitle checks

Use these checks for narrated pieces. Skip speech generation for silent or music-only work. Keep the dry voice track, transcript, cue sheet and mixed edit together in the project. Keep private takes and recognition reports out of public packages unless cleared.

## Choose a take

1. Write one short test line with the brand, a number, a question and the final action. Mark the intended stress, pause and pace. Confirm permission for the voice and any generation cost first.
2. Compare three performances of that line at the same loudness. For voice selection, hold the direction fixed. To compare delivery, hold the voice fixed and vary one instruction. Label the takes A, B and C without naming the provider.
3. For Argentine Spanish, ask a regional listener to check voseo, stress and question melody. Try “¿Lo probás en tres minutos? Escuchá cómo suena.” For US English, try “Could you spot your own work in three seconds?” Check the intended English market before choosing a voice. Spelling alone cannot establish an accent.
4. Listen on a phone, first dry and then under the score. Check consonants at cuts, breaths, brand pronunciation and whether the action lands before the exit. Log the chosen take, reason, duration and permission. Update the [timeline](production.md) after each change.

## Run the check

Run from the repository root. For a standalone skill installation replace `skills/reeldna/scripts` with the installed script directory. The first two commands use only Python 3.10+ and the standard library.

```sh
python -B skills/reeldna/scripts/check_voice.py captions.srt --duration 30
python -B skills/reeldna/scripts/check_voice.py captions.srt --lang en --duration 30 --transcript observed.json --out voice-review.json
```

Supply UTF-8 SRT with consecutive cue numbers starting at 1. Use plain text, comma milliseconds and blank lines between cues. Gaps and touching boundaries are allowed. Empty cues, overlaps, reversed intervals and timestamps outside a supplied duration fail. Supply the rendered duration in seconds to check the end boundary.

Use an independent transcription for the second command. A UTF-8 text file or JSON object with `transcript` or `text` works. Optional numeric `duration` in seconds adds a separate upper bound. Set `--lang es` for Spanish (default) or `--lang en` for English.

### Optional offline recognition

If a multilingual [faster-whisper](https://github.com/SYSTRAN/faster-whisper) model, SoundFile and SciPy are already available, use the dry WAV aligned to the full edit, including its pauses. Point to the local CTranslate2 folder containing `model.bin`, `config.json`, `tokenizer.json` and the model vocabulary. A model name or hosted URL is insufficient.

```sh
python -B skills/reeldna/scripts/check_voice.py captions.srt --duration 30 --lang es --audio dry.wav --model-dir ./models/whisper --out voice-review.json
```

The command reads local files, downmixes to mono, resamples to 16 kHz and runs CPU int8 recognition with offline mode and local files only. It never installs packages or downloads weights. Without a prepared model, provide an existing transcript or run the timing check alone. The script writes only the requested report, or prints JSON to stdout.

## Interpret the result

| Status | Meaning | Next step |
| --- | --- | --- |
| `timing_checked` | SRT structure and supplied bounds passed. Speech was not compared. | Confirm the duration and listen to the edit. |
| `matched` | The normalized word sequences agree. | Check pacing, accent, sync, numbers and names by ear. |
| `review` | The word sequences differ. | Inspect every flag against the dry take and the final mix. |

All three statuses exit successfully. Invalid input or an unavailable requested backend exits with an error. A flag points to the start of a nearby SRT cue in seconds. It cannot establish the exact instant a word was spoken. `expected` and `heard` are normalized snippets. The comparison ignores case and most punctuation, preserves accents and expands small counts from 0 to 99 and their whole thousands. It interprets a comma followed by three zeroes in counts like `24,000` as a thousands separator. Check ambiguous separators, units and decimal values manually.

In the EN FIN. pilot, recognition returned “barres” and “Blue Sky” for “barrés” and “Bluesky”. Listening confirmed the intended stress and spelling. Keep a review note when retaining the captions. The command leaves source media and captions unchanged. A matching transcript cannot establish regional authenticity, factual accuracy or editorial approval.
