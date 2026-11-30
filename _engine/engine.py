"""Motor comum dos reels Garbato (HyperFrames): narração, alinhamento de palavras, legenda palavra por palavra,
cenas, cues de efeito e index.html. Cada reel tem um build.py que define as falas e as cenas e chama Reel.
Modelos de cena prontos para reusar: _engine/cenas.py (catálogo em _engine/CENAS.md).

Narração: voz neural pt-BR Thalita (edge-tts, do MoneyPrinterTurbo); tempos de palavra via `hyperframes transcribe`.
Trilha: _engine/mix.py (música Openverse + kit earshot + narração), rodado pelo build com --mix.
"""
import difflib, hashlib, json, os, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

WINDOWS = os.name == "nt"
if WINDOWS and not sys.flags.utf8_mode:
    # No Windows o Python grava arquivo em cp1252 por padrão e estraga os acentos das cenas:
    # roda o mesmo build de novo em modo UTF-8 e sai com o resultado dele.
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", *sys.argv]).returncode)

ENGINE = Path(__file__).resolve().parent
HF = ["npx.cmd" if WINDOWS else "npx", "--yes", "hyperframes@0.9.17"]
TTS_PY = Path.home() / ".cache/hyperframes/tts-venv/bin/python"
EDGE_PY = Path.home() / ".local/share/uv/tools/mpt/bin/python"      # um edge-tts já instalado como ferramenta do uv, se houver
EDGE = [str(EDGE_PY), "-m", "edge_tts"] if EDGE_PY.exists() else ["uvx", "edge-tts"]   # senão, o uv baixa e roda
VOICE = "pt-BR-ThalitaMultilingualNeural"                           # troque por outra voz do edge-tts se preferir
EDGE_RATE = "+5%"
EARSHOT_PY = Path.home() / ".local/share/uv/tools/earshot/bin/python"
# Mixagem: no Mac, o Python do earshot; onde ele não existe, o uv monta o ambiente e o mix.py usa a conta equivalente.
MIX = [str(EARSHOT_PY), "-I"] if EARSHOT_PY.exists() else \
    ["uv", "run", "--no-project", "--with", "numpy", "--with", "scipy", "--with", "pyloudnorm", "--with", "soundfile",
     "--with", "soxr", "python", "-X", "utf8"]
W, H = 1080, 1920
LEAD, TAIL, CTA_HOLD = 0.20, 0.45, 2.2

FONTS = """
@font-face { font-family: 'Space Grotesk'; src: url('assets/fonts/space-grotesk.woff2') format('woff2'); font-weight: 300 700; }
@font-face { font-family: 'DM Sans'; src: url('assets/fonts/dm-sans.woff2') format('woff2'); font-weight: 300 700; }
"""
BASE_CSS = """
#root { position: absolute; inset: 0; overflow: hidden; color: #EEF2F7; font-family: 'DM Sans', sans-serif; }
.bg { position: absolute; inset: 0;
  background: radial-gradient(900px 600px at 90% 4%, rgba(229,83,60,.22), transparent 60%),
              radial-gradient(800px 600px at 0% 30%, rgba(18,179,155,.18), transparent 60%), #0A0E16; }
.grad { background: linear-gradient(90deg, #F26B4A, #37E5C4); -webkit-background-clip: text; background-clip: text; color: transparent; }
.coral { color:#F26B4A; } .teal { color:#37E5C4; } .muted { color:#93A1B5; }
.tag { position:absolute; left:70px; top:250px; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:30px; letter-spacing:.16em; color:#37E5C4; }
.h2 { position:absolute; left:70px; right:70px; top:300px; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:92px; line-height:1; letter-spacing:-.03em; }
.h1 { position:absolute; left:70px; right:70px; top:300px; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:124px; line-height:.96; letter-spacing:-.04em; }
.num { position:absolute; right:60px; top:150px; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:260px; line-height:1; letter-spacing:-.05em; }
.panel { position:absolute; left:70px; right:70px; background:#121A27; border:2px solid rgba(255,255,255,.09); border-radius:36px; box-shadow:0 40px 90px rgba(0,0,0,.45); overflow:hidden; }
.bar { height:64px; border-bottom:2px solid rgba(255,255,255,.07); display:flex; align-items:center; gap:14px; padding:0 30px; }
.dot { width:18px; height:18px; border-radius:50%; background:#2A3546; }
.bar span { margin-left:14px; font-size:28px; color:#93A1B5; }
.chip { display:inline-flex; align-items:center; gap:14px; padding:18px 28px; border-radius:22px; background:#1B2535; border:2px solid rgba(255,255,255,.08); font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:40px; }
.ch { opacity:0; }
.caret { display:inline-block; width:4px; height:44px; background:#fff; vertical-align:-6px; margin-left:3px; }
.ok { display:inline-grid; place-items:center; width:64px; height:64px; border-radius:50%; background:#0B8A77; color:#fff; font-size:38px; font-weight:700; flex:none; }
.no { display:inline-grid; place-items:center; width:64px; height:64px; border-radius:50%; background:#B23A26; color:#fff; font-size:38px; font-weight:700; flex:none; }
.lbl { position:absolute; font-size:28px; color:#93A1B5; letter-spacing:.1em; }
"""

CTA_CSS = """
#en-mark { position:absolute; left:50%; top:330px; width:190px; height:190px; margin-left:-95px; border-radius:44px; overflow:hidden; background:#16212F; border:2px solid rgba(255,255,255,.16); }
#en-fill { position:absolute; inset:0; background:linear-gradient(135deg,#E5533C,#12B39B); }
#en-g { position:absolute; inset:0; display:grid; place-items:center; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:118px; color:#fff; }
#en-word { position:absolute; left:0; right:0; top:560px; text-align:center; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:70px; letter-spacing:-.02em; }
#en-lead { position:absolute; left:80px; right:80px; top:670px; text-align:center; font-size:44px; line-height:1.25; color:#93A1B5; }
#en-btn { position:absolute; left:50%; top:880px; width:780px; margin-left:-390px; padding:38px 0; border-radius:28px; background:#E5533C;
  text-align:center; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:60px; color:#fff; box-shadow:0 24px 60px rgba(229,83,60,.4); }
#en-small { position:absolute; left:0; right:0; top:1060px; text-align:center; font-size:38px; color:#93A1B5; }
#en-url { position:absolute; left:30px; right:30px; top:1150px; text-align:center; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:46px; letter-spacing:-.02em; }
"""


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def dur(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)]).stdout.strip())


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


class Reel:
    """legenda: {cena: texto exibido}; tts: {cena: texto falado} (grafia fonética, opcional);
    music: (arquivo em _engine/music, segundo da música, cena em que esse segundo deve cair)."""

    def __init__(self, build_file, legenda, tts=None, music=None, cta_lead="Sistemas, automação e IA para a sua empresa.",
                 cta_small="e receba o diagnóstico grátis", speed=1.08, holds=None,
                 marca="Garbato Solution", palavra="OPERAÇÃO", url="garbatosolution.com.br"):
        """marca, palavra e url aparecem no cartão final: nome, "Comente <palavra>" e o endereço."""
        self.root = Path(build_file).resolve().parent
        self.marca, self.palavra, self.url = marca, palavra, url
        self.legenda, self.tts = legenda, {**legenda, **(tts or {})}
        self.order = list(legenda)
        self.music, self.speed = music, speed
        self.cta_lead, self.cta_small = cta_lead, cta_small
        self.sfx_list = []
        self.holds = holds or {}          # segundos extras de tela por cena (leitura)

    # ---------- preparo: assets, narração, transcrição ----------
    def prepare(self):
        a = self.root / "assets"
        (a / "vo").mkdir(parents=True, exist_ok=True)
        if not (a / "fonts").exists():
            shutil.copytree(ENGINE / "fonts", a / "fonts")
        hf = self.root / "hyperframes.json"
        if not hf.exists():
            hf.write_text(json.dumps({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
                                      "paths": {"blocks": "compositions", "assets": "assets"}}, indent=2))
        for s in self.order:
            text = self.tts[s]
            h = hashlib.sha1(f"{text}|{VOICE}|{EDGE_RATE}".encode()).hexdigest()[:12]
            wav, stamp = a / "vo" / f"{s}.wav", a / "vo" / f"{s}.hash"
            tx = self.root / "vo-tx" / s / "transcript.json"
            if wav.exists() and stamp.exists() and stamp.read_text() == h and tx.exists():
                continue
            mp3 = wav.with_suffix(".mp3")
            for tent in range(4):                       # o serviço online às vezes recusa uma chamada: tenta de novo
                try:
                    run(EDGE + ["--voice", VOICE, f"--rate={EDGE_RATE}", "--text", text, "--write-media", str(mp3)])
                    break
                except subprocess.CalledProcessError as e:
                    if tent == 3:
                        raise RuntimeError(f"edge-tts falhou em {s}: {e.stderr[-400:]}")
                    import time; time.sleep(3 * (tent + 1))
            run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3), "-ac", "1", "-ar", "48000", str(wav)])
            mp3.unlink()
            d = self.root / "vo-tx" / s
            shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
            shutil.copy(wav, d / wav.name)
            falhou = subprocess.run(HF + ["transcribe", str(d / wav.name), "-d", str(d), "-m", "small", "-l", "pt", "--json"],
                                    capture_output=True, text=True)
            if falhou.returncode or not tx.exists():        # sem Whisper no HyperFrames (Windows): mesmo modelo, pelo uv
                run(["uv", "run", "--no-project", "--with", "faster-whisper", "python", "-X", "utf8",
                     str(ENGINE / "transcreve.py"), str(d / wav.name), str(d), "pt"])
            stamp.write_text(h)
            heard = " ".join(x["text"] for x in json.loads(tx.read_text()))
            print(f"  voz {s}: {heard}")
        self._timeline()

    def _align(self, s):
        asr = json.loads((self.root / "vo-tx" / s / "transcript.json").read_text())
        words = self.legenda[s].split()
        a, b = [norm(x["text"]) for x in asr], [norm(x) for x in words]
        times = [None] * len(words)
        for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
            for k in range(blk.size):
                times[blk.b + k] = (asr[blk.a + k]["start"], asr[blk.a + k]["end"])
        first, last = asr[0]["start"], asr[-1]["end"]
        i = 0
        while i < len(words):
            if times[i] is None:
                j = i
                while j < len(words) and times[j] is None:
                    j += 1
                t0 = times[i - 1][1] if i else first
                t1 = times[j][0] if j < len(words) else last
                step = (t1 - t0) / (j - i)
                for k in range(i, j):
                    times[k] = (t0 + step * (k - i), t0 + step * (k - i + 1))
                i = j
            else:
                i += 1
        return list(zip(words, times))

    def _timeline(self):
        self.VO = {s: dur(self.root / "assets" / "vo" / f"{s}.wav") for s in self.order}
        self.WORDS = {s: self._align(s) for s in self.order}
        self.START, self.DUR = {}, {}
        t = 0.0
        for s in self.order:
            self.START[s] = t
            self.DUR[s] = round(LEAD + self.VO[s] + TAIL + self.holds.get(s, 0) + (CTA_HOLD if s == "cta" else 0), 2)
            t += self.DUR[s]
        self.TOTAL = round(t, 2)

    # ---------- ajudantes de cena ----------
    def wt(self, s, needle, end=False, nth=0):
        """tempo (relativo à cena) da n-ésima palavra da legenda que contém `needle`."""
        hits = [(a, b) for w, (a, b) in self.WORDS[s] if norm(needle) in norm(w)]
        if len(hits) <= nth:
            raise KeyError(f"{s}: {needle}")
        a, b = hits[nth]
        return round(LEAD + (b if end else a), 3)

    def speech_end(self, s):
        return round(LEAD + self.VO[s], 3)

    @staticmethod
    def typed(text, start, cps=26, caret=True, sel="SEL"):
        spans = "".join(f'<span class="ch">{c}</span>' for c in text)
        js = f'tl.to({sel} + " .ch", {{ opacity: 1, duration: 0.01, stagger: {1/cps:.4f} }}, {start:.3f});'
        return spans + ('<span class="caret"></span>' if caret else ""), js, start + len(text) / cps

    def sfx(self, role, s, at, cue_id):
        self.sfx_list.append((role, round(self.START[s] + at, 3), cue_id))

    def keys(self, s, start, text, cps, tag):
        for i, c in enumerate(text):
            if c != " ":
                self.sfx(role="key", s=s, at=start + i / cps, cue_id=f"{tag}:key:{i}")

    @staticmethod
    def intro(selectors, at=0.0):
        """entrada padrão de cabeçalho: tag/título sobem e aparecem."""
        sel = json.dumps(selectors)
        return f'tl.fromTo({sel}, {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: .45, ease: "power3.out", stagger: .07 }}, {at});'

    # ---------- cartão final (CTA) ----------
    def scene_cta(self, s="cta"):
        t_com = self.wt(s, "comente")
        html = f"""
    <div id="en-mark"><div id="en-fill"></div><div id="en-g">{self.marca[:1].upper()}</div></div>
    <div id="en-word">{self.marca}</div>
    <div id="en-lead">{self.cta_lead}</div>
    <div id="en-btn">Comente {self.palavra}</div>
    <div id="en-small">{self.cta_small}</div>
    <div id="en-url" class="grad">{self.url}</div>
    """
        js = f"""
    tl.fromTo("#en-mark", {{ scale: .6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: .45, ease: "back.out(1.8)" }}, 0);
    tl.fromTo("#en-fill", {{ yPercent: 100 }}, {{ yPercent: 0, duration: .5, ease: "power2.inOut" }}, .25);
    tl.fromTo("#en-word", {{ opacity: 0, clipPath: "inset(0 100% 0 0)" }}, {{ opacity: 1, clipPath: "inset(0 0% 0 0)", duration: .5, ease: "power2.out" }}, .55);
    tl.fromTo("#en-lead", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: .38, ease: "power3.out" }}, .9);
    tl.fromTo("#en-btn", {{ opacity: 0, scale: .85 }}, {{ opacity: 1, scale: 1, duration: .4, ease: "back.out(2)" }}, {min(t_com - .1, 1.4):.3f});
    tl.fromTo(["#en-small", "#en-url"], {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: .3, stagger: .15 }}, {t_com + .5:.3f});
    tl.to("#en-btn", {{ scale: 1.04, duration: .35, ease: "sine.inOut", yoyo: true, repeat: 5 }}, {t_com + 1.0:.3f});
    """
        self.sfx("hit", s, 0.30, "cta:marca")
        self.sfx("drop", s, 0.30, "cta:sub")
        self.sfx("pop", s, min(t_com - .1, 1.4) + .05, "cta:botao")
        return CTA_CSS, html, js

    # ---------- montagem ----------
    def _wrap(self, sid, css, html, js, first):
        fade = "" if first else 'tl.fromTo("#root", { opacity: 0 }, { opacity: 1, duration: .18 }, 0);'
        return f"""<template>
  <style>{FONTS}{BASE_CSS}{css}</style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
    <div class="bg"></div>{html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {fade}
    {js}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""

    def _captions(self):
        groups = []
        for s in self.order:
            cur = []
            for w, (a, b) in self.WORDS[s]:
                cur.append((w, self.START[s] + LEAD + a, self.START[s] + LEAD + b))
                if len(cur) == 3 or re.search(r"[.,:?!]$", w):
                    groups.append(cur); cur = []
            if cur:
                groups.append(cur)
        divs, js = [], []
        for gi, g in enumerate(groups):
            g0 = g[0][1] - 0.05
            g1 = groups[gi + 1][0][1] - 0.05 if gi + 1 < len(groups) and groups[gi + 1][0][1] - g[-1][2] < 0.6 else g[-1][2] + 0.25
            spans = " ".join(f'<span class="cw" id="cw{gi}_{wi}">{w}</span>' for wi, (w, _, _) in enumerate(g))
            divs.append(f'<div class="cg" id="cg{gi}">{spans}</div>')
            js.append(f'tl.set("#cg{gi}", {{ opacity: 1 }}, {g0:.3f}); tl.set("#cg{gi}", {{ opacity: 0 }}, {g1:.3f});')
            js.append(f'tl.fromTo("#cg{gi}", {{ y: 18, scale: .94 }}, {{ y: 0, scale: 1, duration: .16, ease: "power2.out" }}, {g0:.3f});')
            for wi, (_, a, b) in enumerate(g):
                js.append(f'tl.set("#cw{gi}_{wi}", {{ color: "#37E5C4", scale: 1.08 }}, {a:.3f}); tl.set("#cw{gi}_{wi}", {{ color: "#FFFFFF", scale: 1 }}, {b + 0.02:.3f});')
        css = """
    #caps { position:absolute; inset:0; }
    .cg { position:absolute; left:60px; right:60px; top:1440px; text-align:center; opacity:0;
      font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:76px; line-height:1.08; letter-spacing:-.02em; color:#fff;
      text-shadow:0 6px 24px rgba(0,0,0,.75), 0 2px 4px rgba(0,0,0,.6); }
    .cw { display:inline-block; margin:0 .13em; }
    """
        body = "\n".join("    " + j for j in js)
        return f"""<template>
  <style>{FONTS}{css}</style>
  <div id="caps" data-composition-id="caps" data-width="{W}" data-height="{H}">
    {''.join(divs)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{body}
    window.__timelines["caps"] = tl;
  </script>
</template>
"""

    def build(self, builders):
        comp = self.root / "compositions"
        comp.mkdir(exist_ok=True)
        self.sfx_list = []
        clips, audio = [], []
        trilha = self.root / "audio" / "trilha.wav"
        for i, s in enumerate(self.order):
            css, html, js = (builders.get(s) or (lambda: self.scene_cta(s)))()
            (comp / f"{s}.html").write_text(self._wrap(s, css, html, js, first=(i == 0)))
            clips.append(f'      <div id="{s}" data-composition-id="{s}" data-composition-src="compositions/{s}.html" data-start="{self.START[s]:.2f}" '
                         f'data-duration="{self.DUR[s]:.2f}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>')
            if not trilha.exists():
                audio.append(f'      <audio id="vo-{s}" class="clip" src="assets/vo/{s}.wav" data-start="{self.START[s] + LEAD:.3f}" data-duration="{self.VO[s]:.3f}" data-volume="1" data-track-index="3"></audio>')
            if i and s != "cta":
                self.sfx_list.append(("whoosh.short", round(self.START[s], 3), f"{s}:entra"))
            if s == "cta":
                self.sfx_list.append(("swell", round(self.START[s], 3), "cta:entra"))
        (comp / "caps.html").write_text(self._captions())
        clips.append(f'      <div id="caps" data-composition-id="caps" data-composition-src="compositions/caps.html" data-start="0" '
                     f'data-duration="{self.TOTAL:.2f}" data-track-index="2" data-track-kind="captions" data-width="{W}" data-height="{H}"></div>')
        music = None
        if self.music:
            f, src_t, scene = self.music
            music = {"file": str(ENGINE / "music" / f), "offset": round(src_t - self.START[scene], 3)}
        cues = {"fps": 30, "duration": self.TOTAL, "music": music,
                "cues": [{"id": c, "role": r, "t": t} for r, t, c in sorted(self.sfx_list, key=lambda x: x[1])],
                "voice": [{"scene": sc, "start": round(self.START[sc] + LEAD, 3), "end": round(self.START[sc] + LEAD + self.VO[sc], 3)} for sc in self.order]}
        (self.root / "audio").mkdir(exist_ok=True)
        (self.root / "audio" / "cues.json").write_text(json.dumps(cues, ensure_ascii=False, indent=1))
        if trilha.exists():
            audio.append(f'      <audio id="trilha" class="clip" src="audio/trilha.wav" data-start="0" data-duration="{self.TOTAL:.3f}" data-volume="1" data-track-index="4"></audio>')
        (self.root / "index.html").write_text(f"""<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #0A0E16; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{self.TOTAL:.2f}" data-width="{W}" data-height="{H}">
{chr(10).join(clips)}
{chr(10).join(audio)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
        print(f"{self.root.name}: {self.TOTAL}s ·", " ".join(f"{s}@{self.START[s]:.2f}+{self.DUR[s]}" for s in self.order))

    def main(self, builders):
        """python3 build.py            -> narração (se mudou) + cenas + index
           python3 build.py --mix      -> + trilha (música + efeitos + voz) e index apontando pra ela
           python3 build.py --revisar  -> + checagem medida e folhas de imagem (escreve REVISAO.md)"""
        self.prepare()
        self.build(builders)
        if "--mix" in sys.argv:
            subprocess.run(MIX + [str(ENGINE / "mix.py"), str(self.root)], check=True)
            self.build(builders)
        if "--revisar" in sys.argv:
            self.revisar()

    # ---------- revisão automática ----------
    def revisar(self):
        """Mede o reel antes de renderizar e escreve REVISAO.md na pasta dele.
        `hyperframes check` aponta o que dá para medir (texto cortado ou sobreposto, contraste fraco, trecho parado,
        frase que some antes de dar tempo de ler); `snapshot --review` gera as folhas de imagem de cada cena, de cada
        corte e da versão em largura de celular. Os números não substituem olhar as folhas."""
        nomes = {"lint": "código", "runtime": "execução", "layout": "enquadramento", "motion": "movimento",
                 "contrast": "contraste", "craft": "ritmo e leitura", "audio": "som"}
        r = subprocess.run(HF + ["check", "--json", str(self.root)], capture_output=True, text=True)
        try:
            rep = json.loads(r.stdout)
        except json.JSONDecodeError:
            raise RuntimeError(f"a checagem não devolveu um resultado legível: {(r.stderr or r.stdout)[-400:]}")
        achados = []
        for chave, nome in nomes.items():
            for f in (rep.get(chave) or {}).get("findings", []):
                quando = f.get("time", f.get("t", f.get("at")))
                achados.append((f.get("severity", "aviso"), nome, f.get("code") or f.get("rule") or f.get("id") or "",
                                f.get("message") or f.get("detail") or json.dumps(f, ensure_ascii=False)[:200],
                                f"{quando:.1f}s" if isinstance(quando, (int, float)) else ""))
        s = subprocess.run(HF + ["snapshot", "--review", "--json", str(self.root)], capture_output=True, text=True)
        folhas = []
        try:
            def cata(x):
                if isinstance(x, dict):
                    for v in x.values(): cata(v)
                elif isinstance(x, list):
                    for v in x: cata(v)
                elif isinstance(x, str) and re.search(r"review-[\w-]+\.jpg$", x):
                    folhas.append(x)
            cata(json.loads(s.stdout))
        except json.JSONDecodeError:
            print("  (não consegui gerar as folhas de imagem:", (s.stderr or s.stdout)[-200:], ")")
        folhas = sorted(set(folhas))
        linhas = [f"# Revisão automática — {self.root.name}", "",
                  f"Duração: {self.TOTAL}s · {len(self.order)} cenas · checagem: {'sem erros' if rep.get('ok') else 'COM ERROS'}", ""]
        if achados:
            linhas += ["| gravidade | área | quando | o que | regra |", "|---|---|---|---|---|"]
            linhas += [f"| {g} | {a} | {q} | {m} | {c} |" for g, a, c, m, q in achados]
        else:
            linhas += ["Nenhum problema medido."]
        linhas += ["", "## Folhas para olhar", ""] + [f"- {f}" for f in folhas]
        linhas += ["", "O som foi medido, não ouvido. As folhas precisam ser olhadas: número limpo não garante cena boa."]
        (self.root / "REVISAO.md").write_text("\n".join(linhas) + "\n")
        print(f"revisão: {len(achados)} achado(s), {len(folhas)} folha(s) · {self.root / 'REVISAO.md'}")
        for g, a, c, m, q in achados:
            print(f"  [{g}] {a} {q} {m} ({c})")
        return rep, achados, folhas
