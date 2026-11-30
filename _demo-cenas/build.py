"""Mostruário da biblioteca de cenas (_engine/cenas.py): um reel com os 13 modelos, um por cena.
Serve de exemplo de uso e gera o catálogo com imagem (_engine/cenas.jpg e _engine/CENAS.md).

  python3 build.py              monta as cenas
  python3 build.py --revisar    + checagem medida e folhas de imagem
  python3 build.py --catalogo   + folha com um quadro de cada modelo e o CENAS.md

Não é um reel para publicar: as falas só existem para dar tempo às cenas.
"""
import inspect, json, subprocess, sys
from pathlib import Path
ENGINE_DIR = Path(__file__).resolve().parent.parent / "_engine"
sys.path.insert(0, str(ENGINE_DIR))
from engine import Reel, HF
from cenas import Cenas, CATALOGO

R = Reel(__file__,
    legenda={
        "carimbo":    "Se só uma pessoa entende a sua planilha, a sua empresa tem um risco.",
        "lista":      "Três sinais de que já passou da hora de ter um sistema.",
        "lados":      "Mesma empresa. Dois jeitos de enxergar o negócio.",
        "cartoes":    "O pedido está no WhatsApp, o preço na planilha, e o prazo na cabeça de alguém.",
        "janelas":    "Você digita o mesmo dado no pedido, no financeiro, e de novo na nota.",
        "conversa":   "Pra saber o status de um pedido, você precisa perguntar pra alguém.",
        "painel":     "Pedidos, prazos e pendências numa tela só, atualizados na hora.",
        "foto":       "Esta é uma tela real de um sistema que a gente construiu.",
        "risca":      "Isso não é falta de esforço. É operação que cresceu sem sistema.",
        "fluxo":      "Não é mágica. É tirar o dado da cabeça das pessoas e colocar num sistema.",
        "comentario": "Passo um: comente a palavra OPERAÇÃO neste vídeo.",
        "mensagem":   "Passo dois: você recebe na DM o link pra agendar o diagnóstico.",
        "relogio":    "Em trinta minutos, a gente mapeia o retrabalho e o que vale automatizar primeiro.",
        "cta":        "Quer ver na sua empresa? Comente OPERAÇÃO.",
    },
    holds={"janelas": 1.0, "conversa": 1.4, "painel": 1.2, "risca": 1.4, "relogio": 1.0},
)
R.prepare()
C = Cenas(R)
FOTO = ENGINE_DIR / "cenas.jpg"   # imagem de exemplo; troque por um print do seu sistema ou uma foto sua

CENAS = {
    "carimbo": ("gancho_carimbo", lambda: C.gancho_carimbo("carimbo", tag="ALERTA DE RISCO",
        titulo='Só <span class="coral">1 pessoa</span> entende a sua planilha?', carimbo="RISCO", quando="risco",
        selo=("?", "só ela sabe"), quando_selo="pessoa")),
    "lista": ("gancho_lista", lambda: C.gancho_lista("lista", tag="CHECKLIST",
        titulo='<span class="coral">3 sinais</span> de que já passou da hora',
        itens=["Dado digitado mais de uma vez", "Status só perguntando", "Fechamento do mês sofrido"], acender="sistema")),
    "lados": ("lado_a_lado", lambda: C.lado_a_lado("lados", tag="MESMO DADO",
        titulo='Mesmo dado. <span class="grad">Dois mundos.</span>', quando_direita="dois", selo="exemplo ilustrativo")),
    "cartoes": ("cartoes", lambda: C.cartoes("cartoes", tag="ONDE ESTÁ CADA COISA", titulo="Cada dado num lugar.", cartoes=[
        ("pedido", "WhatsApp", "Oi! Quero 300 unidades pra sexta", "teal"),
        ("preço", "Planilha · aba “final 2”", "R$ 18,40 a unidade… ou era 19,10?", "neutro"),
        ("prazo", "Na cabeça de alguém", "sexta? segunda? quem combinou?", "coral")])),
    "janelas": ("janelas", lambda: C.janelas("janelas", tag="SINAL 1", titulo="O mesmo dado,<br>de novo e de novo.", num=1,
        janelas=[("pedido", "Pedido de venda"), ("financeiro", "Financeiro · contas a receber"), ("nota", "Emissão de nota")],
        texto="Loja Central · R$ 1.280,00", selo="3x")),
    "conversa": ("conversa", lambda: C.conversa("conversa", tag="SINAL 2", titulo="Status?<br>Só perguntando.", num=2,
        pergunta="O pedido 1042 já saiu?", resposta="Vou ver e te falo…", espera="2 horas depois: sem resposta",
        quando_pergunta="status", quando_resposta="alguém", janela="Conversa · Produção")),
    "painel": ("painel", lambda: C.painel("painel", tag="DEPOIS · PAINEL", titulo='O mesmo dado,<br><span class="grad">numa tela só.</span>',
        kpis=[("pedidos", "Pedidos abertos", "18", "teal"), ("prazos", "Atrasados", "3", "coral"), ("pendências", "Pendências", "5", "ambar")],
        linhas=[("#1038 · Cliente A · 02/11", "Atrasado", "coral"), ("#1039 · Cliente B · 05/11", "Em produção", "teal"),
                ("#1040 · Cliente C · 06/11", "Atrasado", "coral"), ("#1041 · Cliente D · 08/11", "Entregue", "neutro"),
                ("#1042 · Cliente E · 09/11", "Em produção", "teal")],
        quando_lista="tela", quando_vivo="hora", selo="exemplo ilustrativo")),
    "foto": ("foto", lambda: C.foto("foto", tag="NA PRÁTICA", titulo='Uma tela <span class="grad">de verdade.</span>',
        imagem=FOTO, legenda="Sua imagem aqui", janela="seusite.com.br", quando="tela")),
    "risca": ("virada_risca", lambda: C.virada_risca("risca", negado="Não é falta de esforço.",
        afirmado='É operação que cresceu <span class="grad">sem sistema.</span>', quando_risca="esforço", quando_afirmado="operação",
        quando_painel="sistema", linhas=[("Pedido", "chega e já entra no sistema"), ("Preço", "um só, sempre atualizado"),
                                         ("Prazo", "registrado e visível pra todos")])),
    "fluxo": ("fluxo", lambda: C.fluxo("fluxo", titulo='Não é <span class="grad">mágica.</span>', sub="É tirar o dado da cabeça das pessoas…",
        quando_sub="tirar", quando_origens="cabeça", quando_destino="sistema")),
    "comentario": ("comentario", lambda: C.comentario("comentario", tag="PASSO 1", titulo='Comente<br><span class="grad">OPERAÇÃO.</span>',
        palavra="OPERAÇÃO", quando="operação", num=1)),
    "mensagem": ("mensagem", lambda: C.mensagem("mensagem", tag="PASSO 2", titulo='Receba o link<br><span class="grad">na DM.</span>',
        texto="Oi! Aqui está o link do seu Diagnóstico de Operação gratuito:", botao="Agendar diagnóstico",
        quando="recebe", quando_botao="link", num=2)),
    "relogio": ("relogio", lambda: C.relogio("relogio", tag="PASSO 3", titulo='30 minutos.<br><span class="grad">Um mini-plano.</span>',
        valor="30", legenda="minutos de conversa com a equipe da Garbato", quando="minutos", num=3,
        itens=[("Onde está o retrabalho", "retrabalho"), ("O que automatizar primeiro", "automatizar"), ("Mini-plano na mão", None)])),
}


def catalogo():
    """um quadro de cada modelo (perto do fim da cena, quando tudo já entrou) numa folha só + CENAS.md."""
    out = R.root / ".catalogo"
    tempos = [round(R.START[s] + R.DUR[s] - 0.35, 2) for s in CENAS]
    subprocess.run(HF + ["snapshot", str(R.root), "--at", ",".join(map(str, tempos)), "--no-end", "-o", str(out)], check=True, capture_output=True, text=True)
    pngs = sorted(out.glob("frame-*.png"))
    if len(pngs) != len(CENAS):
        raise RuntimeError(f"esperava {len(CENAS)} quadros, vieram {len(pngs)}: {[p.name for p in pngs]}")
    from PIL import Image, ImageDraw, ImageFont          # pip install pillow
    fonte = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 26)
    cols, tw, th, cab, gap = 5, 360, 473, 52, 12           # quadro cortado em 1080x1420 (sem a faixa da legenda), reduzido a 1/3
    rows = -(-len(pngs) // cols)
    folha = Image.new("RGB", (cols * tw + (cols + 1) * gap, rows * (th + cab) + (rows + 1) * gap), "#05080D")
    d = ImageDraw.Draw(folha)
    for i, (p, (s, (modelo, _))) in enumerate(zip(pngs, CENAS.items())):
        x, y = gap + (i % cols) * (tw + gap), gap + (i // cols) * (th + cab + gap)
        d.rectangle([x, y, x + tw, y + cab], fill="#121A27")
        d.text((x + 12, y + 12), f"{i + 1}. {modelo}", font=fonte, fill="#37E5C4")
        folha.paste(Image.open(p).convert("RGB").crop((0, 0, 1080, 1420)).resize((tw, th), Image.LANCZOS), (x, y + cab))
    folha.save(ENGINE_DIR / "cenas.jpg", quality=88)
    md = ["# Biblioteca de cenas — reels Garbato", "",
          "Modelos tirados dos reels R1 a R4, prontos para reusar. Código: `_engine/cenas.py`. Imagem de cada um: `_engine/cenas.jpg`.",
          "Exemplo de uso de todos: `_demo-cenas/build.py`.", "",
          "| # | modelo | para que serve | o que mostra | veio de |", "|---|---|---|---|---|"]
    md += [f"| {i + 1} | `{n}` | {fase} | {desc} | {origem} |" for i, (n, fase, desc, origem) in enumerate(CATALOGO)]
    md += ["", "## Como usar", "", "```python", "from engine import Reel", "from cenas import Cenas",
           "R = Reel(__file__, legenda={...}); R.prepare()", "C = Cenas(R)",
           'R.main({"hook": lambda: C.gancho_lista("hook", tag="CHECKLIST", titulo="...", itens=[...])})', "```", "",
           "O primeiro argumento é sempre o nome da cena (o mesmo da legenda). `quando` aceita uma palavra da fala,",
           "segundos, ou nada. Cena que não está na biblioteca continua podendo ser escrita à mão no build.py.", "",
           "## Parâmetros de cada modelo", ""]
    for n, _, desc, _ in CATALOGO:
        fn = getattr(Cenas, n)
        md += [f"### `{n}{inspect.signature(fn)}`".replace("(self, ", "("), "", inspect.getdoc(fn), ""]
    md += ["## Como acrescentar um modelo", "",
           "Quando uma cena escrita à mão der certo num reel, passe para `cenas.py`: troque os textos fixos por parâmetros,",
           "prefixe todos os ids com o nome da cena (`#{s}-...`) e inclua uma linha no `CATALOGO` e uma cena no mostruário.",
           "Depois rode `python3 build.py --catalogo` na pasta `_demo-cenas` para atualizar a imagem.", ""]
    (ENGINE_DIR / "CENAS.md").write_text("\n".join(md))
    print("catálogo:", ENGINE_DIR / "cenas.jpg", "·", ENGINE_DIR / "CENAS.md")


if __name__ == "__main__":
    R.main({s: fn for s, (_, fn) in CENAS.items()})
    if "--catalogo" in sys.argv:
        catalogo()
