# Reels por código

**English:** a small Python engine that turns a script (a dict of sentences) into a narrated vertical video
(1080×1920) with word-by-word captions and animated scenes. It ships a library of 13 reusable scene templates,
neural pt-BR narration, automatic word alignment and a measured pre-render review. Built on top of
[HyperFrames](https://hyperframes.heygen.com). Docs and scene names are in Brazilian Portuguese. MIT licensed.

---

Motor em Python que transforma um roteiro em um reel narrado, sem gravar nem editar à mão.
Você escreve as falas e escolhe as cenas; ele gera a narração, descobre em que instante cada palavra é dita,
monta a legenda palavra por palavra e anima cada cena no momento certo da fala.

![Exemplo de reel gerado](docs/exemplo-tres-coisas.jpg)

## O que ele faz

- **Narração** em português do Brasil com voz neural (edge-tts). A grafia falada pode ser diferente da legenda
  (número por extenso, sigla soletrada).
- **Alinhamento**: cada palavra da legenda recebe o tempo exato em que é falada (Whisper).
- **Legenda palavra por palavra**, com a palavra da vez destacada.
- **13 modelos de cena** prontos (ganchos, dor, solução, virada, passo a passo). Catálogo em
  [_engine/CENAS.md](_engine/CENAS.md).
- **Entradas no tempo da fala**: em qualquer modelo, um elemento pode aparecer quando uma palavra é dita
  (`quando="risco"`), em um segundo fixo, ou no padrão do modelo.
- **Revisão antes de renderizar** (`--revisar`): mede texto cortado ou sobreposto, contraste e trechos parados, e
  gera folhas de imagem de cada cena e de cada corte.
- **Trilha opcional** (`--mix`): música com volume que cede sob a voz e efeitos sonoros nos quadros certos,
  entregue em −14 LUFS.

![Os 13 modelos de cena](_engine/cenas.jpg)

## Do que precisa

| Ferramenta | Para quê |
|---|---|
| Python 3.10 ou mais novo | rodar o motor |
| Node.js 18 ou mais novo | o HyperFrames, que roda por `npx` |
| ffmpeg e ffprobe | áudio e vídeo |
| [uv](https://docs.astral.sh/uv/) | baixar sob demanda a voz, o Whisper e as bibliotecas de áudio |

Funciona em macOS e Windows. Foi desenvolvido no macOS; os desvios para Windows foram testados no Windows 10.

## Como usar

```bash
git clone https://github.com/jgarbato/reels-por-codigo.git
cd reels-por-codigo/exemplo-tres-coisas
python build.py --revisar
npx hyperframes@0.9.17 render . -o exemplo.mp4
```

A primeira execução baixa o modelo de voz e o Whisper, por isso demora alguns minutos.

## Um reel mínimo

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "_engine"))
from engine import Reel
from cenas import Cenas

R = Reel(__file__,
    legenda={
        "hook": "3 sinais de que a sua empresa já precisa de um sistema.",
        "cta":  "Comente SISTEMA e receba o checklist.",
    },
    tts={"hook": "Três sinais de que a sua empresa já precisa de um sistema."},   # grafia para a voz
    marca="Minha Empresa", palavra="SISTEMA", url="minhaempresa.com.br",
)
R.prepare()
C = Cenas(R)

R.main({
    "hook": lambda: C.gancho_lista("hook", tag="CHECKLIST", titulo='<span class="coral">3 sinais</span>',
        itens=["Dado digitado duas vezes", "Status só perguntando", "Fechamento do mês sofrido"]),
    # a cena "cta" usa o cartão final padrão
})
```

Cada modelo devolve `(css, html, js)`. Uma cena que não existe na biblioteca pode ser escrita à mão no próprio
`build.py` e misturada com as outras: veja `scene_mapa` em
[exemplo-tres-coisas/build.py](exemplo-tres-coisas/build.py).

## Estrutura

| Pasta | O que tem |
|---|---|
| `_engine/engine.py` | narração, alinhamento, legenda, cartão final, montagem e revisão |
| `_engine/cenas.py` | os 13 modelos de cena |
| `_engine/mix.py` | a trilha: música, efeitos e masterização |
| `_engine/transcreve.py` | tempos de palavra quando o HyperFrames não tem Whisper (Windows) |
| `_demo-cenas/` | mostruário que usa todos os modelos e regenera o catálogo |
| `exemplo-tres-coisas/` | um reel completo de 50 segundos |

## Trilha

Sem `--mix`, o reel sai com a narração e as cenas. Com `--mix`, o motor mistura uma música de `_engine/music`
(três faixas CC0 incluídas) e efeitos sonoros de um kit em `_engine/kit`. **O kit de efeitos não vem neste
repositório**, porque a licença dos arquivos originais ainda não foi confirmada. O formato esperado é um
`kit.lock.json` com os papéis (`pop`, `hit`, `whoosh.short`…) e as tomadas de cada um; os campos usados estão no
topo de `_engine/mix.py`.

## Avisos

- A narração usa o **edge-tts**, que acessa o serviço de voz do Microsoft Edge de forma não oficial. Para uso
  comercial contínuo, troque por um serviço de voz com contrato próprio.
- O **HyperFrames** e o **GSAP** são ferramentas de terceiros, com licenças próprias. Veja [CREDITOS.md](CREDITOS.md).
- Os textos e a marca dos exemplos são da Garbato Solution e servem só de demonstração.

## Como contribuir

Modelos de cena novos são a contribuição mais útil. Quando uma cena escrita à mão der certo num reel, passe para
`_engine/cenas.py`: troque os textos fixos por parâmetros, prefixe os ids com o nome da cena (`#{s}-...`), inclua
uma linha no `CATALOGO` e uma cena no mostruário. Depois rode `python build.py --catalogo` em `_demo-cenas`.

## Licença

Código sob licença [MIT](LICENSE). Fontes e músicas têm licenças próprias, listadas em [CREDITOS.md](CREDITOS.md).

Feito por [Garbato Solution](https://www.garbatosolution.com.br), Londrina, PR.
