# Megaphone · Original score and Spanish dialogue

Two 15-second cuts share a 120 BPM score, the same four answers and identical timing. The question comes from off screen. The marketer's reply starts just after the three-second cut.

| Time | Spanish copy |
|---|---|
| 0–3 s · A | ¿Otra vez arrancando de cero? |
| 0–3 s · B | ¿Y si tu próximo reel ya tuviera estilo? |
| 3–6 s | Dale tres referencias a ReelDNA. |
| 6–9 s | Detecta el ritmo, los cortes y el color. |
| 9–12 s | Cambiá el guion. Conservá tu estilo. |
| 12–15 s | Probá ReelDNA. Gratis en GitHub. |

## Local build

Use Python 3.13 in a virtual environment. Create a fresh working folder outside the repository. Store [kokoro-v1.0.fp16.onnx and voices-v1.0.bin](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0) there. The voice script checks both input hashes before loading the model. Generated files are overwritten on the next run. From the repository root, replace `../mix` with the folder you created.

```sh
python -m pip install kokoro-onnx==0.6.1 phonemizer==3.4.0 espeakng-loader==0.2.4 onnxruntime==1.31.0 numpy==2.4.4 scipy==1.18.1 soundfile==0.14.0
python -B examples/megaphone/audio/voice.py ../mix
python -B examples/megaphone/audio/dialogue.py ../mix
python -B examples/megaphone/audio/score.py ../mix
```

- [Voice](voice.py) runs [Kokoro 82M](https://huggingface.co/hexgrad/Kokoro-82M) locally through [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx). The model card lists the weights under Apache 2.0. No model files are bundled. The two synthetic voices blend stock styles. The frontend uses Latin American Spanish phonemes with voseo in the copy. Phonetic spellings in the synthesis text control the pronunciation of product names.
- [Dialogue](dialogue.py) generates mono speech, sample boundaries in `A-cues.json` and `B-cues.json`, and a 450-value mouth envelope per cut. Each value approximates jaw opening at 30 fps from lower speech frequencies. Suppress the first 90 values on the on-screen character because the opening speaker is off screen.
- [Score](score.py) synthesizes percussion, bass, keys, a short bell motif and transitions. It lowers the instrumental under speech, adds early reflections and checks that the answers are identical across both mixes. `A.wav` and `B.wav` are the stereo 48 kHz, 24-bit masters. `music.wav` contains only the score and sound effects.
- For a new script, rebuild speech and check pronunciation. The dialogue builder rejects takes that extend beyond their beat. Listen again after encoding the video and measure true peak from the final AAC stream. Local CPU, runtime and phonemizer versions can affect synthesis.
