"""Exemplo completo: "150 funcionários de IA? Precisa de 3 coisas ligadas" (50 s, 7 cenas).
Mistura modelos da biblioteca (gancho_carimbo, conversa, fluxo, painel, virada_risca) com uma cena escrita à mão
(o diagrama `mapa`) e mostra como ajustar um modelo sem mexer na biblioteca.
Ideia única do roteiro: empresa pequena não precisa de um exército de agentes; precisa de três coisas ligadas
num sistema, e a decisão continua com o dono.
  python build.py [--revisar]
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "_engine"))
from engine import Reel
from cenas import Cenas

R = Reel(__file__,
    legenda={
        "hook":      "150 funcionários de IA? Sua empresa não precisa disso. Precisa de 3 coisas ligadas.",
        "mapa":      "Atender, organizar e enxergar. Tudo ligado num sistema só.",
        "atender":   "Primeiro: atender. O cliente chama de madrugada, recebe resposta e já fica agendado.",
        "organizar": "Segundo: organizar. Venda, estoque e caixa no mesmo lugar. Ninguém digita duas vezes.",
        "enxergar":  "Terceiro: enxergar. Um painel mostra o que vendeu, o que atrasou e o que espera você.",
        "virada":    "A IA não decide por você. Ela faz o repetitivo. O OK continua sendo seu.",
        "cta":       "Comente OPERAÇÃO e a gente manda o diagnóstico gratuito.",
    },
    tts={   # grafia para a voz: números por extenso, sigla soletrada e pausa na palavra-chave
        "hook":   "Cento e cinquenta funcionários de I.A.? Sua empresa não precisa disso. Precisa de três coisas ligadas.",
        "virada": "A I.A. não decide por você. Ela faz o repetitivo. O ok continua sendo seu.",
        "cta":    "Comente: OPERAÇÃO. E a gente manda o diagnóstico gratuito.",
    },
    music=("2d3e2484-5518-4c9c-ab64-706e0297db6d.mp3", 17.05, "virada"),   # a parte cheia da música entra na virada (só com --mix)
    holds={"mapa": 0.5, "atender": 0.3, "enxergar": 0.4, "virada": 1.2},
    marca="Garbato Solution", palavra="OPERAÇÃO", url="garbatosolution.com.br",   # cartão final: troque pelos seus
)
R.prepare()
C = Cenas(R)


def scene_hook():
    """modelo `gancho_carimbo` sem a planilha de fundo, com o título já na tela no primeiro quadro (capa)."""
    s = "hook"
    css, html, js = C.gancho_carimbo(s, tag="VOCÊ VIU ESSE NÚMERO?",
        titulo='<span class="coral">150</span> funcionários de IA?', carimbo="NÃO PRECISA", quando="precisa",
        selo=("3", "coisas ligadas"), quando_selo="3", fundo=False)
    entrada = R.intro([f"#{s}-tag", f"#{s}-tit"]) + "\n"
    assert entrada in js
    js = js.replace(entrada, f'tl.fromTo("#{s}-tit", {{ scale: 1.06 }}, {{ scale: 1, duration: .5, ease: "power3.out", transformOrigin: "left top" }}, 0);\n')
    css += f"#{s}-who {{ top:1010px; }}\n"      # desce o selo: o carimbo inclinado encostava no círculo
    return css, html, js


def scene_atender():
    """modelo `conversa` com final bom: o rodapé confirma o agendamento (em teal, não em alerta)."""
    s = "atender"
    css, html, js = C.conversa(s, tag="1 · ATENDER", titulo='Ninguém fica <span class="grad">esperando.</span>',
        pergunta="Tem horário amanhã?", resposta="Tem sim! Agendei você às 10h.", espera="✓ Já está na sua agenda",
        quando_pergunta="chama", quando_resposta="resposta", janela="WhatsApp · 02:14")
    css += f"#{s}-wait {{ color:#37E5C4; }}\n"
    return css, html, js


def scene_enxergar():
    """modelo `painel`, com o selo um pouco acima para não encostar no título."""
    s = "enxergar"
    css, html, js = C.painel(s, tag="3 · ENXERGAR", titulo='O dia num <span class="grad">painel.</span>',
        kpis=[("vendeu", "Vendas hoje", "18", "teal"), ("atrasou", "Atrasados", "3", "coral"), ("espera", "Esperando você", "2", "ambar")],
        linhas=[("Orçamento da Ana", "Aprovar", "ambar"), ("Entrega 1042", "Atrasada", "coral"),
                ("Pedido 1043", "Pago", "teal"), ("Agenda de amanhã", "3 horários", "neutro")],
        selo="exemplo ilustrativo")
    css += f"#{s}-selo {{ top:222px; }}\n"
    return css, html, js


def scene_mapa():
    """diagrama: três blocos numerados no alto, os fios descem e se juntam num único sistema."""
    s = "mapa"
    nos = [("atender", "1", "Atender", "quem te procura", "teal"),
           ("organizar", "2", "Organizar", "o dia a dia", "ambar"),
           ("enxergar", "3", "Enxergar", "os números", "coral")]
    cor = {"teal": "#37E5C4", "ambar": "#F2C94C", "coral": "#F26B4A"}
    xs = [70, 395, 720]                       # blocos de 290 px; centros em 215, 540 e 865
    t_fio, t_sis = R.wt(s, "ligado"), R.wt(s, "sistema")
    css = f"""
    .{s}-no {{ position:absolute; top:560px; width:290px; height:250px; border-radius:30px; background:#121A27; border:3px solid #2A3546;
      display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; }}
    .{s}-n {{ width:76px; height:76px; border-radius:50%; display:grid; place-items:center; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:44px; color:#0A0E16; }}
    .{s}-no b {{ font-family:'Space Grotesk',sans-serif; font-size:46px; letter-spacing:-.02em; }}
    .{s}-no small {{ font-size:28px; color:#93A1B5; }}
    .{s}-fv {{ position:absolute; top:810px; width:6px; height:90px; margin-left:-3px; background:#37E5C4; transform-origin:center top; }}
    #{s}-fh {{ position:absolute; left:215px; top:897px; width:650px; height:6px; background:#37E5C4; transform-origin:center center; }}
    #{s}-fd {{ position:absolute; left:537px; top:900px; width:6px; height:90px; background:#37E5C4; transform-origin:center top; }}
    #{s}-sis {{ position:absolute; left:50%; top:990px; width:620px; margin-left:-310px; height:200px; border-radius:40px;
      background:linear-gradient(135deg,#E5533C,#12B39B); display:grid; place-items:center; font-family:'Space Grotesk',sans-serif;
      font-weight:700; font-size:64px; color:#fff; box-shadow:0 30px 80px rgba(18,179,155,.3); }}
    #{s}-pe {{ position:absolute; left:0; right:0; top:1230px; text-align:center; font-size:40px; color:#93A1B5; }}
    """
    html, js = C._cab(s, "AS 3 COISAS", 'Tudo <span class="grad">ligado.</span>')
    for i, (quando, n, nome, sub, tom) in enumerate(nos):
        t = R.wt(s, quando)
        html += (f'<div class="{s}-no" id="{s}-no{i}" style="left:{xs[i]}px"><div class="{s}-n" style="background:{cor[tom]}">{n}</div>'
                 f'<b>{nome}</b><small>{sub}</small></div>')
        html += f'<div class="{s}-fv" id="{s}-fv{i}" style="left:{xs[i] + 145}px"></div>'
        js += f'tl.fromTo("#{s}-no{i}", {{ opacity: 0, y: 50, scale: .85 }}, {{ opacity: 1, y: 0, scale: 1, duration: .38, ease: "back.out(2)" }}, {t - .08:.3f});\n'
        js += f'tl.fromTo("#{s}-fv{i}", {{ scaleY: 0 }}, {{ scaleY: 1, duration: .22, ease: "power2.in" }}, {t_fio + i * .06:.3f});\n'
        js += f'tl.to("#{s}-no{i}", {{ borderColor: "{cor[tom]}", duration: .25 }}, {t_sis + .1 + i * .08:.3f});\n'
        R.sfx("pop", s, t, f"{s}:no{i}")
    html += f'<div id="{s}-fh"></div><div id="{s}-fd"></div><div id="{s}-sis">um sistema só</div>'
    html += f'<div id="{s}-pe">feito para a sua operação</div>'
    js += f"""tl.fromTo("#{s}-fh", {{ scaleX: 0 }}, {{ scaleX: 1, duration: .25, ease: "power2.inOut" }}, {t_fio + .22:.3f});
    tl.fromTo("#{s}-fd", {{ scaleY: 0 }}, {{ scaleY: 1, duration: .2, ease: "power2.in" }}, {t_fio + .45:.3f});
    tl.fromTo("#{s}-sis", {{ opacity: 0, y: 40, scale: .9 }}, {{ opacity: 1, y: 0, scale: 1, duration: .45, ease: "back.out(1.8)" }}, {max(t_sis - .25, t_fio + .55):.3f});
    tl.fromTo("#{s}-pe", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: .35, ease: "power3.out" }}, {max(t_sis, t_fio + .8) + .35:.3f});
    """
    R.sfx("whoosh.short", s, t_fio + .1, f"{s}:fios")
    R.sfx("land", s, max(t_sis - .25, t_fio + .55) + .2, f"{s}:sistema")
    return css, html, js


def scene_organizar():
    """modelo `fluxo` + a etiqueta numerada da parte 2."""
    s = "organizar"
    css, html, js = C.fluxo(s, titulo='No <span class="grad">mesmo lugar.</span>',
        sub="Ninguém digita a mesma coisa duas vezes.",
        origens=("venda", "estoque", "caixa"), destino="um sistema",
        quando_sub="ninguém", quando_origens="venda", quando_destino="lugar")
    css += f".{s}-hd {{ font-size:34px; }}\n"      # "estoque" encostava na borda do círculo
    html = f'<div class="tag" id="{s}-tag" style="color:#F2C94C">2 · ORGANIZAR</div>' + html
    js += f'tl.fromTo("#{s}-tag", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: .4, ease: "power3.out" }}, 0);\n'
    return css, html, js


CENAS = {
    "hook": scene_hook,
    "mapa": scene_mapa,
    "atender": scene_atender,
    "organizar": scene_organizar,
    "enxergar": scene_enxergar,
    "virada": lambda: C.virada_risca("virada", negado="A IA decide por você.",
        afirmado='A IA faz o <span class="grad">repetitivo.</span>', painel_titulo="Continua sendo seu:",
        quando_risca="não", quando_afirmado="repetitivo", quando_painel="continua",
        linhas=[("Aprovar", "o que vai pro cliente"), ("Decidir", "o que vem primeiro"), ("Conferir", "o que a IA entregou")]),
}

if __name__ == "__main__":
    R.main(CENAS)
