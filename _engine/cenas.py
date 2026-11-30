"""Biblioteca de cenas dos reels Garbato: os modelos que já funcionaram nos reels R1 a R4, prontos para reusar.

Uso, dentro do build.py de um reel:

    from engine import Reel
    from cenas import Cenas
    R = Reel(__file__, legenda={...}); R.prepare()
    C = Cenas(R)
    R.main({"hook": lambda: C.gancho_lista("hook", tag="CHECKLIST", titulo="...", itens=[...]),
            "dor":  lambda: C.cartoes("dor", tag="...", titulo="...", cartoes=[...])})

Cada modelo devolve (css, html, js), como as cenas escritas à mão, então dá para misturar os dois no mesmo reel.

Tempo ("quando"): em todo modelo, o momento de cada entrada pode ser
  - uma palavra da narração da cena ("risco"): a entrada acontece quando ela é falada;
  - um número: segundos desde o começo da cena;
  - None: o modelo distribui sozinho.

Tons: "coral" (alerta), "teal" (positivo), "ambar" (atenção), "neutro".
Títulos aceitam <span class="coral|teal|grad|muted">…</span> e <br>.
Área útil: de 250 a 1380 px de altura. A legenda falada ocupa a faixa de 1440 px para baixo.

Catálogo com imagem de cada modelo: _engine/CENAS.md e _engine/cenas.jpg (gerados por _demo-cenas/build.py).
"""
import json
import shutil
from pathlib import Path

TONS = {
    "coral":  {"bg": "#3A1A16", "fg": "#F26B4A", "forte": "#E5533C"},
    "teal":   {"bg": "#0E3B2E", "fg": "#37E5C4", "forte": "#0B8A77"},
    "ambar":  {"bg": "#3A3113", "fg": "#F2C94C", "forte": "#B58B12"},
    "neutro": {"bg": "#1B2535", "fg": "#C9D3E0", "forte": "#2A3546"},
}
BARRA = '<div class="bar"><div class="dot"></div><div class="dot"></div><div class="dot"></div><span>{}</span></div>'
PLANILHA = ["1.280", "940", "2.115", "#?", "860", "3.402", "12%", "715", "1.090", "OK?", "4.210", "98", "530", "2.760", "NÃO", "1.845",
            "620", "3.180", "7%", "1.375"]


class Cenas:
    def __init__(self, reel):
        self.R = reel

    # ---------- ajudantes ----------
    def _t(self, s, quando, padrao):
        """segundos (relativos à cena) de uma entrada: palavra falada, número ou o padrão do modelo."""
        if quando is None:
            return round(float(padrao), 3)
        if isinstance(quando, (int, float)):
            return round(float(quando), 3)
        if isinstance(quando, tuple):                      # ("palavra", n): a n-ésima ocorrência
            return self.R.wt(s, quando[0], nth=quando[1])
        return self.R.wt(s, quando)

    def _cab(self, s, tag, titulo, grande=False, num=None, tag_tom="teal", top=None):
        """cabeçalho padrão: etiqueta + título (+ número gigante ao fundo)."""
        html, js, sel = "", "", []
        if num is not None:
            html += f'<div class="num grad" id="{s}-num" style="opacity:.16">{num}</div>'
            js += f'tl.fromTo("#{s}-num", {{ opacity: 0, x: 60 }}, {{ opacity: .16, x: 0, duration: .6, ease: "power3.out" }}, .05);\n'
        if tag:
            html += f'<div class="tag" id="{s}-tag" style="color:{TONS[tag_tom]["fg"]}">{tag}</div>'
            sel.append(f"#{s}-tag")
        if titulo:
            st = f' style="top:{top}px"' if top else ""
            html += f'<div class="{"h1" if grande else "h2"}" id="{s}-tit"{st}>{titulo}</div>'
            sel.append(f"#{s}-tit")
        if sel:
            js += self.R.intro(sel) + "\n"
        return html, js

    def _imagem(self, caminho):
        """copia uma imagem sua para assets/img do reel e devolve o caminho relativo."""
        src = Path(caminho).expanduser()
        if not src.is_absolute():
            src = (self.R.root / src).resolve()
        if not src.exists():
            raise FileNotFoundError(f"imagem não encontrada: {src}")
        dst = self.R.root / "assets" / "img"
        dst.mkdir(parents=True, exist_ok=True)
        if not (dst / src.name).exists() or (dst / src.name).stat().st_mtime < src.stat().st_mtime:
            shutil.copy2(src, dst / src.name)
        return f"assets/img/{src.name}"

    # =====================================================================
    # GANCHOS
    # =====================================================================
    def gancho_carimbo(self, s, tag, titulo, carimbo, quando=None, selo=None, quando_selo=None, fundo=True):
        """Título grande, planilha apagada ao fundo e um carimbo que bate na palavra-chave. (R1 · hook)
        selo: ("?", "só ela sabe") — círculo com um rótulo embaixo, opcional."""
        R = self.R
        t_c = self._t(s, quando, R.speech_end(s) - .6)
        css = f"""
    #{s}-grid {{ display:grid; grid-template-columns:repeat(4,1fr); gap:4px; padding:24px; }}
    #{s}-grid div {{ height:66px; border-radius:6px; background:#1B2535; display:flex; align-items:center; justify-content:flex-end; padding:0 16px;
      font-size:30px; font-variant-numeric:tabular-nums; color:#C9D3E0; }}
    #{s}-sheet {{ top:820px; height:420px; }}
    #{s}-who {{ position:absolute; left:50%; top:930px; margin-left:-170px; width:340px; text-align:center; }}
    #{s}-ava {{ width:170px; height:170px; margin:0 auto; border-radius:50%; background:linear-gradient(135deg,#2A3546,#1B2535);
      border:4px solid #37E5C4; display:grid; place-items:center; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:80px; color:#37E5C4; }}
    #{s}-only {{ margin-top:18px; padding:12px 22px; border-radius:18px; background:#0A0E16; border:2px solid rgba(55,229,196,.5); font-size:32px; font-weight:600; }}
    #{s}-stamp {{ position:absolute; right:110px; top:760px; padding:16px 34px; border:6px solid #F26B4A; border-radius:18px; color:#F26B4A;
      font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:64px; letter-spacing:.08em; transform:rotate(-9deg); background:rgba(10,14,22,.85); }}
    """
        html, js = self._cab(s, tag, titulo, grande=True)
        if fundo:
            cells = "".join(f"<div>{PLANILHA[i % len(PLANILHA)]}</div>" for i in range(20))
            html += f'<div class="panel" id="{s}-sheet"><div id="{s}-grid" data-layout-ignore>{cells}</div></div>'
            js += f'tl.fromTo("#{s}-sheet", {{ opacity: 0, y: 60 }}, {{ opacity: .55, y: 0, duration: .6, ease: "power3.out" }}, .25);\n'
            js += f'tl.to("#{s}-sheet", {{ x: 6, duration: .05, yoyo: true, repeat: 5 }}, {t_c + .17:.3f});\n'
        if selo:
            t_s = self._t(s, quando_selo, max(.6, t_c - 1.2))
            html += f'<div id="{s}-who"><div id="{s}-ava">{selo[0]}</div><div id="{s}-only">{selo[1]}</div></div>'
            js += f'tl.fromTo("#{s}-who", {{ opacity: 0, scale: .7 }}, {{ opacity: 1, scale: 1, duration: .45, ease: "back.out(2)" }}, {t_s - .05:.3f});\n'
            R.sfx("land", s, t_s + .05, f"{s}:selo")
        html += f'<div id="{s}-stamp">{carimbo}</div>'
        js += f'tl.fromTo("#{s}-stamp", {{ opacity: 0, scale: 2.2, rotation: -20 }}, {{ opacity: 1, scale: 1, rotation: -9, duration: .32, ease: "power4.in" }}, {max(t_c - .15, .1):.3f});\n'
        R.sfx("hit", s, t_c + .17, f"{s}:carimbo")
        return css, html, js

    def gancho_lista(self, s, tag, titulo, itens, quando=None, acender=None, tom="teal"):
        """Título grande e uma lista numerada que entra em cascata. (R2 e R4 · hook)
        acender: palavra em que os textos passam de apagados para acesos (opcional)."""
        R = self.R
        t0 = self._t(s, quando, .5)
        cor = TONS[tom]
        apagado = acender is not None
        css = f"""
    #{s}-list {{ position:absolute; left:70px; right:70px; top:780px; display:flex; flex-direction:column; gap:24px; }}
    .{s}-row {{ display:flex; align-items:center; gap:30px; padding:28px 32px; border-radius:28px; background:#121A27; border:2px solid rgba(255,255,255,.09);
      font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:48px; }}
    .{s}-n {{ width:84px; height:84px; flex:none; border-radius:22px; display:grid; place-items:center; background:{cor["forte"] if tom == "coral" else "#1B2535"};
      font-size:50px; color:{"#fff" if tom == "coral" else cor["fg"]}; }}
    .{s}-t {{ color:{"#5B6880" if apagado else "#EEF2F7"}; }}
    """
        html, js = self._cab(s, tag, titulo, grande=True)
        html += f'<div id="{s}-list">' + "".join(
            f'<div class="{s}-row"><div class="{s}-n">{i + 1}</div><div class="{s}-t">{t}</div></div>' for i, t in enumerate(itens)) + "</div>"
        js += f'tl.fromTo(".{s}-row", {{ opacity: 0, x: -60 }}, {{ opacity: 1, x: 0, duration: .4, ease: "power3.out", stagger: .18 }}, {t0:.3f});\n'
        if apagado:
            js += f'tl.to(".{s}-t", {{ color: "#EEF2F7", duration: .3, stagger: .12 }}, {self._t(s, acender, t0 + 1) - .2:.3f});\n'
        for i in range(len(itens)):
            R.sfx("pop", s, t0 + i * .18, f"{s}:item{i}")
        return css, html, js

    def lado_a_lado(self, s, tag, titulo, esquerda="ANTES", direita="DEPOIS", quando_direita=None, selo=None):
        """Duas metades frente a frente: o jeito ruim (coral) e o jeito bom (teal). (R3 · hook)
        selo: texto pequeno no canto, ex.: "exemplo ilustrativo"."""
        R = self.R
        t2 = self._t(s, quando_direita, R.speech_end(s) * .55)
        css = f"""
    .{s}-half {{ position:absolute; top:720px; width:440px; height:560px; border-radius:30px; overflow:hidden; border:3px solid; }}
    #{s}-l {{ left:70px; border-color:#F26B4A; background:#121A27; }} #{s}-r {{ right:70px; border-color:#37E5C4; background:#0F1C1F; }}
    .{s}-half h5 {{ font-family:'Space Grotesk',sans-serif; font-size:36px; letter-spacing:.14em; padding:24px 28px 10px; }}
    #{s}-mini {{ display:grid; grid-template-columns:repeat(3,1fr); gap:4px; padding:12px 24px; }}
    #{s}-mini i {{ height:40px; border-radius:5px; background:#1B2535; display:block; }}
    .{s}-kp {{ margin:14px 24px; height:96px; border-radius:18px; background:#13302B; }}
    .{s}-kp.c {{ background:#3A1A16; }}
    #{s}-selo {{ position:absolute; right:84px; top:262px; font-size:28px; color:#93A1B5; padding:6px 16px; border:2px solid rgba(147,161,181,.4); border-radius:12px; }}
    """
        html, js = self._cab(s, tag, titulo, grande=True)
        if selo:
            html += f'<div id="{s}-selo">{selo}</div>'
        cells = "<i></i>" * 27
        html += f"""<div class="{s}-half" id="{s}-l"><h5 class="coral">{esquerda}</h5><div id="{s}-mini" data-layout-ignore>{cells}</div></div>
    <div class="{s}-half" id="{s}-r"><h5 class="teal">{direita}</h5><div class="{s}-kp"></div><div class="{s}-kp c"></div><div class="{s}-kp"></div></div>"""
        js += f"""tl.fromTo("#{s}-l", {{ opacity: 0, x: -80 }}, {{ opacity: 1, x: 0, duration: .45, ease: "power3.out" }}, .3);
    tl.fromTo("#{s}-r", {{ opacity: 0, x: 80 }}, {{ opacity: 1, x: 0, duration: .45, ease: "power3.out" }}, {t2 - .1:.3f});
    """
        R.sfx("land", s, .35, f"{s}:esq")
        R.sfx("land", s, t2, f"{s}:dir")
        return css, html, js

    # =====================================================================
    # DOR / PROBLEMA
    # =====================================================================
    def cartoes(self, s, tag, titulo, cartoes, tremer=True, num=None):
        """Até três cartões empilhados, cada um entrando na sua palavra; no fim, todos tremem. (R1 · caos)
        cartoes: [(quando, rótulo, texto, tom), ...]"""
        R = self.R
        n = len(cartoes)
        css = f"""
    .{s}-cz {{ position:absolute; left:70px; right:70px; padding:30px 36px; border-radius:30px; border:2px solid rgba(255,255,255,.1); }}
    .{s}-cz small {{ display:block; font-size:28px; letter-spacing:.1em; text-transform:uppercase; margin-bottom:10px; font-weight:700; }}
    .{s}-cz div {{ font-size:46px; font-weight:600; line-height:1.2; }}
    .{s}-lnk {{ position:absolute; left:50%; width:6px; margin-left:-3px; height:46px; background:repeating-linear-gradient(#F26B4A 0 10px, transparent 10px 18px); }}
    """
        html, js = self._cab(s, tag, titulo, num=num)
        fim = R.speech_end(s)
        ts = []
        for i, (quando, rotulo, texto, tom) in enumerate(cartoes):
            c = TONS[tom]
            t = self._t(s, quando, .6 + i * (fim - .8) / max(n, 1))
            ts.append(t)
            html += f'<div class="{s}-cz" id="{s}-cz{i}" style="top:{540 + i * 250}px;background:{c["bg"]}"><small style="color:{c["fg"]}">{rotulo}</small><div>{texto}</div></div>'
            js += f'tl.fromTo("#{s}-cz{i}", {{ opacity: 0, x: {-80 if i % 2 == 0 else 80} }}, {{ opacity: 1, x: 0, duration: .4, ease: "power3.out" }}, {t - .1:.3f});\n'
            R.sfx("pop", s, t, f"{s}:cartao{i}")
        if tremer and n > 1:
            t_end = max(fim - .15, ts[-1] + .5)
            ids = [f"#{s}-cz{i}" for i in range(n)]
            for i in range(n - 1):
                html += f'<div class="{s}-lnk" id="{s}-lk{i}" style="top:{744 + i * 250}px"></div>'
            js += f'tl.fromTo(".{s}-lnk", {{ opacity: 0, scaleY: 0 }}, {{ opacity: 1, scaleY: 1, duration: .3, stagger: .1 }}, {t_end - .3:.3f});\n'
            js += f'tl.to({json.dumps(ids)}, {{ x: 8, duration: .06, yoyo: true, repeat: 5, stagger: .05 }}, {t_end:.3f});\n'
        return css, html, js

    def janelas(self, s, tag, titulo, janelas, texto, selo=None, num=None):
        """Três janelas de sistema e o mesmo dado sendo digitado em cada uma: retrabalho. (R2 · sinal 1)
        janelas: [(quando, título da janela), ...]; selo: texto do carimbo final, ex.: "3x"."""
        R = self.R
        css = f"""
    .{s}-win {{ left:70px; right:70px; height:230px; }}
    .{s}-fld {{ margin:28px 34px; padding:20px 26px; border-radius:16px; background:#0A0E16; border:2px solid rgba(55,229,196,.35); font-size:40px; font-weight:600; min-height:84px; }}
    #{s}-x {{ position:absolute; right:70px; top:470px; padding:14px 30px; border-radius:22px; background:#E5533C; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:56px; color:#fff; }}
    """
        html, js = self._cab(s, tag, titulo, num=num)
        fim, n, t = R.speech_end(s), len(janelas), 0
        for i, (quando, nome) in enumerate(janelas):
            t = self._t(s, quando, .6 + i * (fim - .8) / max(n, 1))
            spans, tjs, _ = R.typed(texto, t + .15, cps=34, caret=False, sel=f'"#{s}-f{i}"')
            html += f'<div class="panel {s}-win" id="{s}-w{i}" style="top:{640 + i * 260}px">{BARRA.format(nome)}<div class="{s}-fld" id="{s}-f{i}">{spans}</div></div>'
            js += f'tl.fromTo("#{s}-w{i}", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: .4, ease: "power3.out" }}, {t - .15:.3f});\n{tjs}\n'
            R.keys(s, t + .15, texto, 34, f"{s}:{i}")
        if selo:
            t_x = t + .15 + len(texto) / 34 + .3
            html += f'<div id="{s}-x">{selo}</div>'
            js += f'tl.fromTo("#{s}-x", {{ opacity: 0, scale: .4, rotation: -12 }}, {{ opacity: 1, scale: 1, rotation: -4, duration: .35, ease: "back.out(2.4)" }}, {t_x:.3f});\n'
            R.sfx("land", s, t_x + .05, f"{s}:selo")
        return css, html, js

    def conversa(self, s, tag, titulo, pergunta, resposta, espera=None, quando_pergunta=None, quando_resposta=None, janela="Conversa", num=None):
        """Chat: a pergunta é digitada, aparecem os três pontinhos, vem uma resposta vaga e o aviso de espera. (R2 · sinal 2)"""
        R = self.R
        fim = R.speech_end(s)
        t_q = self._t(s, quando_pergunta, .7)
        q, qjs, q_end = R.typed(pergunta, t_q, cps=26, caret=False, sel=f'"#{s}-q"')
        t_a = max(self._t(s, quando_resposta, fim - .4), q_end + .6)
        css = f"""
    #{s}-chat {{ top:600px; height:690px; }}
    .{s}-msg {{ position:absolute; max-width:640px; padding:26px 32px; font-size:44px; line-height:1.2; font-weight:500; }}
    #{s}-q {{ right:34px; top:100px; border-radius:30px 30px 8px 30px; background:#0B6E5F; color:#fff; }}
    #{s}-dots {{ left:34px; top:300px; border-radius:30px 30px 30px 8px; background:#1B2535; display:flex; gap:14px; }}
    #{s}-dots i {{ width:20px; height:20px; border-radius:50%; background:#93A1B5; display:block; }}
    #{s}-a {{ left:34px; top:300px; border-radius:30px 30px 30px 8px; background:#1B2535; }}
    #{s}-wait {{ position:absolute; left:0; right:0; bottom:44px; text-align:center; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:46px; color:#F26B4A; }}
    """
        html, js = self._cab(s, tag, titulo, num=num)
        html += f"""<div class="panel" id="{s}-chat">{BARRA.format(janela)}
      <div class="{s}-msg" id="{s}-q">{q}</div>
      <div class="{s}-msg" id="{s}-dots"><i></i><i></i><i></i></div>
      <div class="{s}-msg" id="{s}-a">{resposta}</div>
      {f'<div id="{s}-wait">{espera}</div>' if espera else ''}</div>"""
        js += f"""tl.fromTo("#{s}-chat", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: .45, ease: "power3.out" }}, .2);
    tl.fromTo("#{s}-q", {{ opacity: 0, scale: .9 }}, {{ opacity: 1, scale: 1, duration: .2, transformOrigin: "right bottom" }}, {max(t_q - .1, .3):.3f});
    {qjs}
    tl.fromTo("#{s}-dots", {{ opacity: 0 }}, {{ opacity: 1, duration: .2 }}, {q_end + .2:.3f});
    tl.fromTo("#{s}-dots i", {{ y: 0 }}, {{ y: -14, duration: .22, ease: "sine.inOut", yoyo: true, repeat: 5, stagger: .1 }}, {q_end + .25:.3f});
    tl.to("#{s}-dots", {{ opacity: 0, duration: .1 }}, {t_a:.3f});
    tl.fromTo("#{s}-a", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: .25 }}, {t_a:.3f});
    """
        R.keys(s, t_q, pergunta, 26, f"{s}:q")
        R.sfx("bell", s, t_a, f"{s}:resposta")
        if espera:
            js += f'tl.fromTo("#{s}-wait", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: .35, ease: "power3.out" }}, {t_a + .8:.3f});\n'
            R.sfx("tock", s, t_a + .8, f"{s}:espera")
        return css, html, js

    # =====================================================================
    # SOLUÇÃO / PROVA
    # =====================================================================
    def painel(self, s, tag, titulo, kpis, linhas, quando_lista=None, vivo="Atualizado agora", quando_vivo=None, selo=None, num=None):
        """Painel de gestão: três indicadores, uma lista com status e o aviso "atualizado agora". (R3 · depois)
        kpis: [(quando, rótulo, valor, tom), ...]; linhas: [(texto, status, tom), ...] (até 5)."""
        R = self.R
        fim = R.speech_end(s)
        css = f"""
    #{s}-kpis {{ position:absolute; left:70px; right:70px; top:560px; display:grid; grid-template-columns:repeat({len(kpis)},1fr); gap:18px; }}
    .{s}-kpi {{ padding:24px 22px; border-radius:26px; background:#121A27; border:2px solid rgba(255,255,255,.09); }}
    .{s}-kpi small {{ display:block; font-size:28px; color:#93A1B5; margin-bottom:8px; }}
    .{s}-kpi b {{ font-family:'Space Grotesk',sans-serif; font-size:78px; line-height:1; }}
    #{s}-list {{ top:800px; height:470px; padding:18px 24px; }}
    .{s}-li {{ display:flex; align-items:center; justify-content:space-between; padding:14px 18px; margin-bottom:8px; border-radius:16px; background:#1B2535; font-size:34px; }}
    .{s}-st {{ padding:8px 18px; border-radius:14px; font-size:28px; font-weight:700; }}
    #{s}-live {{ position:absolute; left:70px; top:1290px; display:flex; align-items:center; gap:16px; font-size:34px; font-weight:600; color:#37E5C4; }}
    #{s}-dot {{ width:22px; height:22px; border-radius:50%; background:#37E5C4; }}
    #{s}-selo {{ position:absolute; right:84px; top:262px; font-size:28px; color:#93A1B5; padding:6px 16px; border:2px solid rgba(147,161,181,.4); border-radius:12px; }}
    """
        html, js = self._cab(s, tag, titulo, num=num)
        if selo:
            html += f'<div id="{s}-selo">{selo}</div>'
        html += f'<div id="{s}-kpis">'
        t = .6
        for i, (quando, rotulo, valor, tom) in enumerate(kpis):
            t = self._t(s, quando, .6 + i * .35)
            html += f'<div class="{s}-kpi" id="{s}-k{i}"><small>{rotulo}</small><b style="color:{TONS[tom]["fg"]}">{valor}</b></div>'
            js += f'tl.fromTo("#{s}-k{i}", {{ opacity: 0, y: 40, scale: .9 }}, {{ opacity: 1, y: 0, scale: 1, duration: .35, ease: "back.out(2)" }}, {t - .08:.3f});\n'
            R.sfx("pop", s, t, f"{s}:kpi{i}")
        html += f'</div><div class="panel" id="{s}-list">' + "".join(
            f'<div class="{s}-li"><span>{txt}</span><span class="{s}-st" style="background:{TONS[tom]["bg"]};color:{TONS[tom]["fg"]}">{st}</span></div>'
            for txt, st, tom in linhas[:5]) + "</div>"
        t_l = self._t(s, quando_lista, t + .5)
        js += f"""tl.fromTo("#{s}-list", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: .45, ease: "power3.out" }}, {t_l - .2:.3f});
    tl.fromTo(".{s}-li", {{ opacity: 0, x: -40 }}, {{ opacity: 1, x: 0, duration: .3, ease: "power3.out", stagger: .08 }}, {t_l:.3f});
    """
        if vivo:
            t_v = self._t(s, quando_vivo, max(fim - .5, t_l + .8))
            html += f'<div id="{s}-live"><div id="{s}-dot"></div>{vivo}</div>'
            js += f"""tl.fromTo("#{s}-live", {{ opacity: 0 }}, {{ opacity: 1, duration: .3 }}, {t_v - .1:.3f});
    tl.fromTo("#{s}-dot", {{ scale: 1 }}, {{ scale: 1.5, duration: .35, ease: "sine.inOut", yoyo: true, repeat: 5 }}, {t_v:.3f});
    """
            R.sfx("click.confirm", s, t_v, f"{s}:vivo")
        return css, html, js

    def foto(self, s, tag, titulo, imagem, legenda=None, quando=None, janela=None, num=None):
        """Uma imagem SUA (print de sistema, foto, capa de reel antigo) numa moldura, com aproximação lenta.
        imagem: caminho do arquivo; é copiado para assets/img do reel. legenda: faixa sobre a imagem."""
        R = self.R
        src = self._imagem(imagem)
        t_i = self._t(s, quando, .35)
        dur_cena = R.DUR[s]
        css = f"""
    #{s}-fr {{ top:560px; height:760px; }}
    #{s}-clip {{ position:absolute; left:0; right:0; top:{64 if janela else 0}px; bottom:0; overflow:hidden; }}
    #{s}-img {{ position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }}
    #{s}-cap {{ position:absolute; left:28px; bottom:28px; padding:16px 26px; border-radius:18px; background:rgba(10,14,22,.88); border:2px solid rgba(55,229,196,.5);
      font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:40px; }}
    """
        html, js = self._cab(s, tag, titulo, num=num)
        html += f"""<div class="panel" id="{s}-fr">{BARRA.format(janela) if janela else ''}
      <div id="{s}-clip"><img id="{s}-img" src="{src}" alt="" data-layout-ignore>{f'<div id="{s}-cap">{legenda}</div>' if legenda else ''}</div></div>"""
        js += f"""tl.fromTo("#{s}-fr", {{ opacity: 0, y: 70, scale: .96 }}, {{ opacity: 1, y: 0, scale: 1, duration: .55, ease: "power3.out" }}, {t_i:.3f});
    tl.fromTo("#{s}-img", {{ scale: 1.0 }}, {{ scale: 1.12, duration: {max(dur_cena - t_i, 1):.2f}, ease: "none" }}, {t_i:.3f});
    """
        if legenda:
            js += f'tl.fromTo("#{s}-cap", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: .35, ease: "power3.out" }}, {t_i + .7:.3f});\n'
        R.sfx("land", s, t_i + .1, f"{s}:foto")
        return css, html, js

    # =====================================================================
    # VIRADA
    # =====================================================================
    def virada_risca(self, s, negado, afirmado, linhas, painel_titulo="Com um sistema:", quando_risca=None, quando_afirmado=None, quando_painel=None):
        """A frase errada é riscada, entra a frase certa e um painel com três confirmações. (R1 · virada)
        linhas: [(negrito, complemento), ...]"""
        R = self.R
        fim = R.speech_end(s)
        t_r = self._t(s, quando_risca, fim * .3)
        t_a = self._t(s, quando_afirmado, fim * .5)
        t_p = self._t(s, quando_painel, fim - .5)
        css = f"""
    #{s}-a {{ position:absolute; left:70px; right:70px; top:300px; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:80px; line-height:1.05; color:#93A1B5; }}
    #{s}-a span {{ position:relative; display:inline-block; }}
    #{s}-strike {{ position:absolute; left:-6px; right:-6px; top:52%; height:8px; background:#F26B4A; transform-origin:left center; display:block; }}
    #{s}-b {{ position:absolute; left:70px; right:70px; top:420px; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:84px; line-height:1; letter-spacing:-.03em; }}
    #{s}-sys {{ top:720px; height:520px; padding:40px; }}
    #{s}-sys h3 {{ font-family:'Space Grotesk',sans-serif; font-size:44px; margin-bottom:26px; }}
    .{s}-row {{ display:flex; align-items:center; gap:24px; padding:20px 26px; margin-bottom:16px; border-radius:22px; background:#1B2535; font-size:42px; font-weight:600; }}
    """
        rows = "".join(f'<div class="{s}-row"><span class="ok">✓</span><span><b>{a}</b> <span class="muted">{b}</span></span></div>' for a, b in linhas)
        html = f"""<div id="{s}-a"><span>{negado}<i id="{s}-strike"></i></span></div>
    <div id="{s}-b">{afirmado}</div>
    <div class="panel" id="{s}-sys"><h3>{painel_titulo}</h3>{rows}</div>"""
        js = f"""tl.fromTo("#{s}-a", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: .4, ease: "power3.out" }}, .05);
    tl.fromTo("#{s}-strike", {{ scaleX: 0 }}, {{ scaleX: 1, duration: .35, ease: "power2.inOut" }}, {t_r + .35:.3f});
    tl.fromTo("#{s}-b", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: .45, ease: "power3.out" }}, {t_a - .1:.3f});
    tl.fromTo("#{s}-sys", {{ opacity: 0, y: 70 }}, {{ opacity: 1, y: 0, duration: .5, ease: "power3.out" }}, {t_p - .1:.3f});
    tl.fromTo(".{s}-row", {{ opacity: 0, x: -50 }}, {{ opacity: 1, x: 0, duration: .35, ease: "power3.out", stagger: .22 }}, {t_p + .25:.3f});
    """
        R.sfx("click.confirm", s, t_r + .4, f"{s}:risca")
        for i in range(len(linhas)):
            R.sfx("pop", s, t_p + .3 + i * .22, f"{s}:linha{i}")
        return css, html, js

    def fluxo(self, s, titulo, sub, origens=("dado", "dado", "dado"), destino="um sistema", quando_sub=None, quando_origens=None, quando_destino=None):
        """Três origens soltas no alto e os dados descendo para um único destino. (R3 · virada)"""
        R = self.R
        fim = R.speech_end(s)
        t_s = self._t(s, quando_sub, fim * .3)
        t_o = self._t(s, quando_origens, fim * .55)
        t_d = self._t(s, quando_destino, fim - .3)
        xs = [110, 450, 790]
        css = f"""
    #{s}-h {{ position:absolute; left:70px; right:70px; top:300px; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:104px; line-height:1; letter-spacing:-.03em; }}
    #{s}-sub {{ position:absolute; left:70px; right:70px; top:420px; font-size:52px; line-height:1.2; color:#93A1B5; }}
    .{s}-hd {{ position:absolute; top:720px; width:180px; height:180px; border-radius:50%; background:#1B2535; border:3px solid #2A3546; display:grid; place-items:center;
      font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:40px; color:#C9D3E0; text-align:center; line-height:1.05; }}
    .{s}-pk {{ position:absolute; top:880px; width:34px; height:34px; border-radius:9px; background:#37E5C4; }}
    #{s}-db {{ position:absolute; left:50%; top:1090px; width:460px; margin-left:-230px; height:200px; border-radius:40px; background:linear-gradient(135deg,#E5533C,#12B39B);
      display:grid; place-items:center; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:60px; color:#fff; box-shadow:0 30px 80px rgba(18,179,155,.3); }}
    """
        html = f'<div id="{s}-h">{titulo}</div><div id="{s}-sub">{sub}</div>'
        html += "".join(f'<div class="{s}-hd" id="{s}-hd{i}" style="left:{xs[i]}px">{o}</div>' for i, o in enumerate(origens[:3]))
        html += "".join(f'<div class="{s}-pk" id="{s}-pk{i}" style="left:{xs[i] + 73}px"></div>' for i in range(len(origens[:3])))
        html += f'<div id="{s}-db">{destino}</div>'
        js = f"""tl.fromTo("#{s}-h", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: .45, ease: "power3.out" }}, .05);
    tl.fromTo("#{s}-sub", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: .4, ease: "power3.out" }}, {t_s:.3f});
    tl.fromTo(".{s}-hd", {{ opacity: 0, scale: .6 }}, {{ opacity: 1, scale: 1, duration: .35, ease: "back.out(2)", stagger: .1 }}, {t_o - .3:.3f});
    tl.fromTo("#{s}-db", {{ opacity: 0, y: 60, scale: .9 }}, {{ opacity: 1, y: 0, scale: 1, duration: .45, ease: "back.out(1.8)" }}, {t_d - .5:.3f});
    """
        for i in range(len(origens[:3])):
            dx = 523 - (xs[i] + 73)
            js += f'tl.fromTo("#{s}-pk{i}", {{ opacity: 0, x: 0, y: 0 }}, {{ opacity: 1, x: {dx}, y: 260, duration: .55, ease: "power2.in" }}, {t_d - .2 + i * .08:.3f});\n'
            js += f'tl.to("#{s}-pk{i}", {{ opacity: 0, duration: .1 }}, {t_d + .35 + i * .08:.3f});\n'
            js += f'tl.to("#{s}-hd{i}", {{ color: "#5B6880", borderColor: "#37E5C4", duration: .2 }}, {t_d + .2 + i * .08:.3f});\n'
        R.sfx("whoosh.short", s, t_d - .1, f"{s}:fluxo")
        R.sfx("land", s, t_d + .4, f"{s}:destino")
        return css, html, js

    # =====================================================================
    # PASSO A PASSO / OFERTA
    # =====================================================================
    def comentario(self, s, tag, titulo, palavra, quando=None, midia="este vídeo", botao="Publicar", num=None):
        """Um post com a caixa de comentário e a palavra-chave sendo digitada, depois o coração. (R4 · passo 1)"""
        R = self.R
        t_p = self._t(s, quando, R.speech_end(s) * .5)
        word, wjs, w_end = R.typed(palavra, max(t_p - .1, .3), cps=16, sel=f'"#{s}-in"')
        css = f"""
    #{s}-post {{ top:600px; height:640px; }}
    #{s}-media {{ margin:24px; height:340px; border-radius:22px; background:linear-gradient(135deg,#1B2535,#13302B); display:grid; place-items:center;
      font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:52px; color:#93A1B5; }}
    #{s}-row {{ display:flex; align-items:center; gap:22px; margin:0 24px; padding:20px 24px; border-radius:24px; background:#0A0E16; border:2px solid rgba(55,229,196,.45); }}
    #{s}-ava {{ width:72px; height:72px; border-radius:50%; background:#2A3546; flex:none; }}
    #{s}-in {{ flex:1; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:50px; color:#fff; min-height:60px; }}
    #{s}-send {{ padding:14px 26px; border-radius:18px; background:#E5533C; font-size:34px; font-weight:700; }}
    #{s}-heart {{ position:absolute; right:110px; top:1150px; font-size:90px; color:#F26B4A; }}
    """
        html, js = self._cab(s, tag, titulo, num=num)
        html += f"""<div class="panel" id="{s}-post"><div id="{s}-media">{midia}</div>
      <div id="{s}-row"><div id="{s}-ava"></div><div id="{s}-in">{word}</div><div id="{s}-send">{botao}</div></div></div>
    <div id="{s}-heart">♥</div>"""
        js += f"""tl.fromTo("#{s}-post", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: .45, ease: "power3.out" }}, .25);
    {wjs}
    tl.to("#{s}-in .caret", {{ opacity: 0, duration: .05 }}, {w_end + .1:.3f});
    tl.to("#{s}-send", {{ scale: .9, duration: .08, yoyo: true, repeat: 1 }}, {w_end + .2:.3f});
    tl.fromTo("#{s}-heart", {{ opacity: 0, scale: 0, y: 0 }}, {{ opacity: 1, scale: 1, y: -40, duration: .4, ease: "back.out(3)" }}, {w_end + .3:.3f});
    """
        R.keys(s, max(t_p - .1, .3), palavra, 16, s)
        R.sfx("click.confirm", s, w_end + .2, f"{s}:publicar")
        R.sfx("pop", s, w_end + .3, f"{s}:coracao")
        return css, html, js

    def mensagem(self, s, tag, titulo, texto, botao, remetente="garbatosolution", quando=None, quando_botao=None, num=None):
        """Chega a notificação, abre a mensagem direta e aparece o botão do link. (R4 · passo 2)"""
        R = self.R
        fim = R.speech_end(s)
        t_r = self._t(s, quando, fim * .3)
        t_b = max(self._t(s, quando_botao, fim - .5), t_r + 1.0)
        css = f"""
    #{s}-ban {{ position:absolute; left:110px; right:110px; top:560px; padding:22px 28px; border-radius:26px; background:#1B2535; border:2px solid rgba(255,255,255,.12);
      display:flex; align-items:center; gap:20px; font-size:34px; box-shadow:0 20px 50px rgba(0,0,0,.5); }}
    #{s}-ban b {{ width:60px; height:60px; border-radius:16px; background:linear-gradient(135deg,#E5533C,#12B39B); display:grid; place-items:center; font-family:'Space Grotesk',sans-serif; font-size:34px; flex:none; }}
    #{s}-dm {{ top:720px; height:560px; }}
    #{s}-msg {{ position:absolute; left:34px; top:100px; max-width:760px; padding:28px 32px; border-radius:30px 30px 30px 8px; background:#1B2535; font-size:42px; line-height:1.25; }}
    #{s}-btn {{ position:absolute; left:34px; top:350px; padding:28px 44px; border-radius:24px; background:#E5533C; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:46px; }}
    """
        html, js = self._cab(s, tag, titulo, num=num)
        html += f"""<div id="{s}-ban"><b>{remetente[:1].upper()}</b><span><strong>{remetente}</strong> enviou uma mensagem</span></div>
    <div class="panel" id="{s}-dm">{BARRA.format("Mensagens · " + remetente)}
      <div id="{s}-msg">{texto}</div>
      <div id="{s}-btn">{botao}</div></div>"""
        js += f"""tl.fromTo("#{s}-ban", {{ opacity: 0, y: -80 }}, {{ opacity: 1, y: 0, duration: .4, ease: "back.out(1.6)" }}, {t_r - .1:.3f});
    tl.fromTo("#{s}-dm", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: .45, ease: "power3.out" }}, {t_r + .3:.3f});
    tl.fromTo("#{s}-msg", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: .3 }}, {t_r + .55:.3f});
    tl.fromTo("#{s}-btn", {{ opacity: 0, scale: .8 }}, {{ opacity: 1, scale: 1, duration: .35, ease: "back.out(2.4)" }}, {t_b:.3f});
    tl.to("#{s}-btn", {{ scale: 1.05, duration: .35, ease: "sine.inOut", yoyo: true, repeat: 3 }}, {t_b + .5:.3f});
    """
        R.sfx("bell", s, t_r, f"{s}:notificacao")
        R.sfx("pop", s, t_b + .05, f"{s}:botao")
        return css, html, js

    def relogio(self, s, tag, titulo, valor, legenda, itens, quando=None, num=None):
        """Um relógio que se fecha (ex.: 30 minutos) e, embaixo, a lista do que a pessoa recebe. (R4 · passo 3)
        itens: [(texto, quando), ...]"""
        R = self.R
        fim = R.speech_end(s)
        t_m = self._t(s, quando, .6)
        css = f"""
    #{s}-clock {{ position:absolute; left:70px; top:580px; width:300px; height:300px; }}
    #{s}-clock svg {{ width:300px; height:300px; transform:rotate(-90deg); }}
    #{s}-v {{ position:absolute; inset:0; display:grid; place-items:center; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:76px; }}
    #{s}-cap {{ position:absolute; left:410px; right:70px; top:640px; font-size:44px; line-height:1.25; color:#93A1B5; }}
    #{s}-list {{ position:absolute; left:70px; right:70px; top:940px; display:flex; flex-direction:column; gap:20px; }}
    .{s}-i {{ display:flex; align-items:center; gap:28px; padding:24px 30px; border-radius:26px; background:#121A27; border:2px solid rgba(255,255,255,.09);
      font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:46px; }}
    """
        html, js = self._cab(s, tag, titulo, num=num)
        lst = "".join(f'<div class="{s}-i" id="{s}-i{i}"><span class="ok">✓</span>{t}</div>' for i, (t, _) in enumerate(itens))
        html += f"""<div id="{s}-clock"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="none" stroke="#1B2535" stroke-width="8"/>
      <circle id="{s}-arc" cx="50" cy="50" r="44" fill="none" stroke="#37E5C4" stroke-width="8" stroke-linecap="round" stroke-dasharray="276.5" stroke-dashoffset="276.5"/></svg>
      <div id="{s}-v">{valor}</div></div>
    <div id="{s}-cap">{legenda}</div>
    <div id="{s}-list">{lst}</div>"""
        js += f"""tl.fromTo(["#{s}-clock", "#{s}-cap"], {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: .4, ease: "power3.out", stagger: .1 }}, {max(t_m - .3, .2):.3f});
    tl.to("#{s}-arc", {{ strokeDashoffset: 0, duration: 1.4, ease: "power2.inOut" }}, {t_m:.3f});
    """
        n = len(itens)
        for i, (_, quando_i) in enumerate(itens):
            t = self._t(s, quando_i, t_m + 1.0 + i * max((fim - t_m - 1.0) / max(n, 1), .35))
            js += f'tl.fromTo("#{s}-i{i}", {{ opacity: 0, x: -50 }}, {{ opacity: 1, x: 0, duration: .35, ease: "power3.out" }}, {t - .05:.3f});\n'
            R.sfx("pop", s, t, f"{s}:item{i}")
        return css, html, js


# Catálogo: nome do modelo -> (para que serve, de qual reel veio). Usado para montar o CENAS.md.
CATALOGO = [
    ("gancho_carimbo", "Gancho", "Título grande e um carimbo que bate na palavra-chave", "R1"),
    ("gancho_lista", "Gancho", "Título grande e lista numerada em cascata", "R2, R4"),
    ("lado_a_lado", "Gancho", "Antes e depois em duas metades", "R3"),
    ("cartoes", "Dor", "Três cartões, um por palavra, que tremem no fim", "R1"),
    ("janelas", "Dor", "O mesmo dado digitado em três telas", "R2"),
    ("conversa", "Dor", "Pergunta no chat, resposta vaga e espera", "R2"),
    ("painel", "Solução", "Indicadores, lista com status e \"atualizado agora\"", "R3"),
    ("foto", "Prova", "Uma imagem sua na moldura, com aproximação lenta", "novo"),
    ("virada_risca", "Virada", "Frase errada riscada, frase certa e três confirmações", "R1"),
    ("fluxo", "Virada", "Dados soltos descendo para um único sistema", "R3"),
    ("comentario", "Passo", "Palavra-chave digitada no comentário", "R4"),
    ("mensagem", "Passo", "Notificação, mensagem direta e botão do link", "R4"),
    ("relogio", "Passo", "Relógio que se fecha e a lista do que se recebe", "R4"),
]
