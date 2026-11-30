"""Mixa a trilha de um reel: narração + música (Openverse, CC0) + efeitos do kit earshot nos quadros das cues.

  ~/.local/share/uv/tools/earshot/bin/python -I _engine/mix.py <pasta do reel>
Lê <reel>/audio/cues.json (gerado pelo build.py; traz a música e o offset) e _engine/kit/kit.lock.json;
grava <reel>/audio/trilha.wav e <reel>/audio/mix-report.json.
"""
import json, subprocess, sys
from pathlib import Path

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
try:
    from earshot.forge import kit
except ImportError:
    # Sem o earshot do Mac (ex.: Windows). Mesma conta, tirada do relatório de mixagem do R5 feito com o earshot:
    # posição = quadro - (ataque ou pico da tomada, conforme o papel) + ajuste do papel;
    # ganho = (volume da música no ponto + folga do papel) - volume da tomada - 0,75 dB.
    # O volume da música no ponto é medido aqui numa janela de 0,8 s; o do earshot pode diferir em 1 ou 2 dB.
    class kit:
        @staticmethod
        def bed_level(m, t):
            a, b = int(max(t - .4, 0) * SR), int((max(t - .4, 0) + .8) * SR)
            seg = m[a:b]
            if len(seg) < int(.45 * SR):
                return None
            lufs = pyln.Meter(SR).integrated_loudness(seg)
            return None if not np.isfinite(lufs) else max(float(lufs), -45.0)

        @staticmethod
        def gain_db(take, role, bed):
            if bed is None:
                return role["level_db"] - take["peak_db"]
            return (bed + role["bed_db"]) - take["l50_lufs"] - 0.75

        @staticmethod
        def place(take, role, t):
            ancora = take["peak_s"] if role.get("align") == "peak" else take["onset_s"]
            return t - ancora + role.get("offset_ms", 0.0) / 1000

ENGINE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve()
HERE = ROOT / "audio"
SR = 48000

MUSIC_LUFS = -21.0      # música sozinha, sem narração por cima
DUCK_DB = -8.0          # quanto a música desce sob a voz
VO_LUFS = -16.0         # narração (antes da masterização)
TARGET_LUFS = -14.0     # entrega para Reels
CEIL_DBTP = -1.5
SOFTEN = {"key": -9.0, "pop": -4.0, "whoosh.short": -3.0, "land.light": -2.0, "click.confirm": -2.0}
PAN = {"key": 0.2, "pop": 0.35, "whoosh.short": 0.45, "land": 0.15, "bell": 0.2}   # alterna esquerda/direita


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def ramp_env(n, segments, depth_db, attack, release):
    """envelope em dB: 0 fora, depth_db dentro de cada (início, fim), com rampas lineares."""
    t = np.arange(n) / SR
    env = np.zeros(n)
    for a, b in segments:
        g = np.zeros(n)
        g[(t >= a) & (t <= b)] = 1.0
        up = (t >= a - attack) & (t < a)
        g[up] = (t[up] - (a - attack)) / attack
        dn = (t > b) & (t <= b + release)
        g[dn] = 1 - (t[dn] - b) / release
        env = np.minimum(env, depth_db * g)
    return env


def main():
    cues = json.loads((HERE / "cues.json").read_text())
    if not (ENGINE / "kit" / "kit.lock.json").exists():
        sys.exit("A trilha (--mix) precisa de um kit de efeitos sonoros em _engine/kit, que não vem neste repositório.\n"
                 "Sem ele o reel sai só com a narração: rode o build sem --mix. Veja a seção 'Trilha' do README.")
    lock = json.loads((ENGINE / "kit" / "kit.lock.json").read_text())
    MUSIC, MUSIC_OFFSET = Path(cues["music"]["file"]), cues["music"]["offset"]
    total = cues["duration"]
    n = int(round(total * SR))
    meter = pyln.Meter(SR)

    # ---- música: corta no comprimento do filme, fade-out no fim, nível base, duck sob a voz ----
    m = load(MUSIC)
    off = int(round(MUSIC_OFFSET * SR))
    m = m[off:] if off >= 0 else np.pad(m, ((-off, 0), (0, 0)))
    m = m[:n]
    if len(m) < n:
        m = np.pad(m, ((0, n - len(m)), (0, 0)))
    m *= 10 ** ((MUSIC_LUFS - meter.integrated_loudness(m)) / 20)
    voice = [(v["start"], v["end"]) for v in cues["voice"]]
    env_db = ramp_env(n, voice, DUCK_DB, attack=0.12, release=0.35)
    # "stop down" antes do swell/hit (regra do kit launch): a música cede 8 dB por 0,4 s e volta no golpe
    stops = [c["t"] for c in cues["cues"] if c["role"] in lock["mix"]["stop_down"]["before"]]
    env_db = np.minimum(env_db, ramp_env(n, [(t - 0.4, t) for t in stops], -8.0, attack=0.1, release=0.06))
    t = np.arange(n) / SR
    fade = np.clip((total - t) / 1.8, 0, 1) * np.clip(t / 0.35, 0, 1)   # entra em 0,35 s, sai nos últimos 1,8 s
    m *= (10 ** (env_db / 20) * fade)[:, None]

    # ---- narração ----
    vo = np.zeros((n, 2))
    for v in cues["voice"]:
        x, _ = sf.read(ROOT / "assets" / "vo" / f'{v["scene"]}.wav', always_2d=True)
        if _ != SR:
            import soxr
            x = soxr.resample(x, _, SR)
        x = np.repeat(x[:, :1], 2, axis=1)
        a = int(round(v["start"] * SR))
        vo[a:a + len(x)] += x[: n - a]
    vo *= 10 ** ((VO_LUFS - meter.integrated_loudness(vo)) / 20)

    # ---- efeitos: tomada em rodízio, nível contra a música (já com duck), posição pelo ponto de sync ----
    fx = np.zeros((n, 2))
    report = []
    keyset = [c for c in cues["cues"] if c["role"] == "key"]
    gap = lock["roles"]["key"]["min_gap_ms"] / 1000          # rajada rápida: mantém só teclas >= gap (sem atrasar o quadro)
    keep_keys = []
    for c in keyset:
        if not keep_keys or c["t"] - keep_keys[-1] >= gap:
            keep_keys.append(c["t"])
    plan = [c for c in cues["cues"] if c["role"] != "key"] + \
           [{"id": f"key:{i}", "role": "key", "t": float(t)} for i, t in enumerate(keep_keys)]
    used = {}
    for c in sorted(plan, key=lambda c: c["t"]):
        role = lock["roles"][c["role"]]
        i = used.get(c["role"], 0); used[c["role"]] = i + 1
        take = role["takes"][i % len(role["takes"])]
        x, sr = sf.read(ENGINE / "kit" / take["file"], always_2d=True)
        if x.shape[1] == 1:
            x = np.repeat(x, 2, axis=1)
        bed = kit.bed_level(m, c["t"]) if c["t"] > 0.06 else None
        g = kit.gain_db(take, role, bed)
        g += SOFTEN.get(c["role"], 0.0)   # crítica earshot: hits salientes demais -> só os grandes ficam em destaque
        pan = PAN.get(c["role"], 0.0) * (1 if i % 2 == 0 else -1)
        start = kit.place(take, role, c["t"])
        a = int(round(start * SR))
        if a < 0:
            x, a = x[-a:], 0
        th = (pan + 1) * np.pi / 4                                   # pan equal-power
        seg = x[: n - a] * 10 ** (g / 20) * np.array([np.cos(th), np.sin(th)]) * np.sqrt(2)
        fx[a:a + len(seg)] += seg
        report.append({"id": c["id"], "role": c["role"], "take": take["file"], "cue_s": c["t"], "start_s": start,
                       "bed_lufs": None if bed is None else round(bed, 1), "gain_db": round(g, 2), "pan": pan})

    # ---- soma + master ----
    for nome, st in (("musica", m), ("voz", vo), ("efeitos", fx)):
        print(f"  {nome}: pico {20*np.log10(np.max(np.abs(st))+1e-12):.1f} dBFS, {meter.integrated_loudness(st):.1f} LUFS")
    mix = m + vo + fx
    if "--stems" in sys.argv:
        for nome, st in (("musica", m), ("voz", vo), ("efeitos", fx)):
            sf.write(HERE / f"stem-{nome}.wav", (st * 10 ** ((TARGET_LUFS - meter.integrated_loudness(mix)) / 20)).astype(np.float32), SR)
    # master: normaliza para TARGET_LUFS e passa um limitador de pico com lookahead (5 ms) até o true peak caber
    import soxr
    from scipy.ndimage import maximum_filter1d, uniform_filter1d

    def limit(x, ceil_db):
        thr = 10 ** (ceil_db / 20)
        need = np.minimum(1.0, thr / (np.max(np.abs(x), axis=1) + 1e-12))     # ganho exigido por amostra
        la = int(0.005 * SR)
        red = maximum_filter1d(1.0 - need, size=2 * la + 1)                     # segura a redução em volta do pico
        red = uniform_filter1d(red, size=la)                                     # ataque/soltura suaves
        red = np.maximum(red, maximum_filter1d(1.0 - need, size=3))             # nunca menos que o exigido
        return x * (1.0 - red)[:, None]

    def true_peak(x):
        return 20 * np.log10(np.max(np.abs(soxr.resample(x, SR, SR * 4))) + 1e-12)

    tp = None
    for _ in range(4):
        mix *= 10 ** ((TARGET_LUFS - meter.integrated_loudness(mix)) / 20)
        mix = limit(mix, CEIL_DBTP - 0.6)
        tp = true_peak(mix)
        if tp <= CEIL_DBTP and abs(meter.integrated_loudness(mix) - TARGET_LUFS) < 0.3:
            break
    if tp > CEIL_DBTP:
        mix *= 10 ** ((CEIL_DBTP - tp) / 20)
        tp = true_peak(mix)
    sf.write(HERE / "trilha.wav", mix.astype(np.float32), SR, subtype="PCM_24")
    out = {"music": MUSIC.name, "lufs_final": round(meter.integrated_loudness(mix), 2), "true_peak_dbtp": round(tp, 2),
           "keys_kept": len(keep_keys), "keys_total": len(keyset), "effects": report}
    (HERE / "mix-report.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f'{ROOT.name}/trilha.wav: {out["lufs_final"]} LUFS, true peak {out["true_peak_dbtp"]} dBTP, '
          f'{len(report)} efeitos ({out["keys_kept"]}/{out["keys_total"]} teclas)')


if __name__ == "__main__":
    sys.exit(main())
