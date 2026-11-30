"""Tempos de palavra de uma narração, para quando o `hyperframes transcribe` não tem Whisper (ex.: Windows).
Grava <pasta>/transcript.json no mesmo formato dele: [{"text", "start", "end", "id"}, ...].

  uv run --no-project --with faster-whisper python -X utf8 _engine/transcreve.py <audio.wav> <pasta> [idioma]
"""
import json, subprocess, sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

wav, pasta = Path(sys.argv[1]), Path(sys.argv[2])
idioma = sys.argv[3] if len(sys.argv) > 3 else "pt"
# o áudio é lido pelo ffmpeg (16 kHz, mono) para não depender do leitor embutido, que quebra entre versões
bruto = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"],
                       capture_output=True, check=True).stdout
audio = np.frombuffer(bruto, np.float32)
modelo = WhisperModel("small", device="cpu", compute_type="int8")
segmentos, _ = modelo.transcribe(audio, language=idioma, word_timestamps=True, vad_filter=False, beam_size=5)
palavras = []
for seg in segmentos:
    for w in seg.words or []:
        texto = w.word.strip()
        if texto:
            palavras.append({"text": texto, "start": round(w.start, 2), "end": round(w.end, 2), "id": f"w{len(palavras)}"})
if not palavras:
    sys.exit(f"nenhuma palavra reconhecida em {wav}")
(pasta / "transcript.json").write_text(json.dumps(palavras, ensure_ascii=False, indent=2), encoding="utf-8")
print(" ".join(p["text"] for p in palavras))
