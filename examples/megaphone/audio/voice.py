"""Synthesize both opening questions and the common answer on a local CPU."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import onnxruntime as ort
import soundfile as sf
from kokoro_onnx import Kokoro

FILES = {
    "kokoro-v1.0.fp16.onnx": "c1610a859f3bdea01107e73e50100685af38fff88f5cd8e5c56df109ec880204",
    "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d",
}
# Spell the product phonetically. The printed copy uses ReelDNA.
LINES = [
    ("A", "Otra vez, arrancando de cero?!", "em_alex", 1.0),
    ("B", "Y si tu próximo ril, ya tuviera estilo?!", "em_alex", 1.05),
    ("reply", "¡Dale tres referencias a Ríl de ene a!", "ef_dora", 1.03),
    ("proof", "Detecta el ritmo, los cortes, y el color.", "ef_dora", 1.07),
    ("benefit", "Cambiá el guión. ¡Conservá tu estilo!", "ef_dora", 1.05),
    ("close", "Probá Ríl de ene a. ¡Gratis en Guít jab!", "ef_dora", 1.10),
]


def generate(root):
    for name, expected in FILES.items():
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected model file {name}")
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    options.inter_op_num_threads = 1
    sess = ort.InferenceSession(
        str(root / "kokoro-v1.0.fp16.onnx"), options, providers=["CPUExecutionProvider"]
    )
    engine = Kokoro.from_session(sess, str(root / "voices-v1.0.bin"))
    pieces = []
    for key, text, style, rate in LINES:
        phonemes = engine.tokenizer.phonemize(text, lang="es-419").replace("ʝ", "ʃ")
        voice = 0.77 * engine.get_voice_style(style) + 0.23 * engine.get_voice_style(
            "af_heart" if style == "ef_dora" else "em_santa"
        )
        x, sr = engine.create(
            phonemes,
            voice=voice,
            speed=rate,
            is_phonemes=True,
            sentence_pause=0.13,
            clause_pause=0.03,
        )
        print(key, phonemes, round(len(x) / sr, 2), flush=True)
        sf.write(root / f"take-{key}.wav", x, sr, subtype="FLOAT")
        pieces.extend([x, np.zeros(int(0.2 * sr))])
    sf.write(root / "takes.wav", np.concatenate(pieces), sr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    generate(parser.parse_args().root)
