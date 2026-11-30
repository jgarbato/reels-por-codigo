# Biblioteca de cenas — reels Garbato

Modelos tirados dos reels R1 a R4, prontos para reusar. Código: `_engine/cenas.py`. Imagem de cada um: `_engine/cenas.jpg`.
Exemplo de uso de todos: `_demo-cenas/build.py`.

| # | modelo | para que serve | o que mostra | veio de |
|---|---|---|---|---|
| 1 | `gancho_carimbo` | Gancho | Título grande e um carimbo que bate na palavra-chave | R1 |
| 2 | `gancho_lista` | Gancho | Título grande e lista numerada em cascata | R2, R4 |
| 3 | `lado_a_lado` | Gancho | Antes e depois em duas metades | R3 |
| 4 | `cartoes` | Dor | Três cartões, um por palavra, que tremem no fim | R1 |
| 5 | `janelas` | Dor | O mesmo dado digitado em três telas | R2 |
| 6 | `conversa` | Dor | Pergunta no chat, resposta vaga e espera | R2 |
| 7 | `painel` | Solução | Indicadores, lista com status e "atualizado agora" | R3 |
| 8 | `foto` | Prova | Uma imagem sua na moldura, com aproximação lenta | novo |
| 9 | `virada_risca` | Virada | Frase errada riscada, frase certa e três confirmações | R1 |
| 10 | `fluxo` | Virada | Dados soltos descendo para um único sistema | R3 |
| 11 | `comentario` | Passo | Palavra-chave digitada no comentário | R4 |
| 12 | `mensagem` | Passo | Notificação, mensagem direta e botão do link | R4 |
| 13 | `relogio` | Passo | Relógio que se fecha e a lista do que se recebe | R4 |

## Como usar

```python
from engine import Reel
from cenas import Cenas
R = Reel(__file__, legenda={...}); R.prepare()
C = Cenas(R)
R.main({"hook": lambda: C.gancho_lista("hook", tag="CHECKLIST", titulo="...", itens=[...])})
```

O primeiro argumento é sempre o nome da cena (o mesmo da legenda). `quando` aceita uma palavra da fala,
segundos, ou nada. Cena que não está na biblioteca continua podendo ser escrita à mão no build.py.

## Parâmetros de cada modelo

### `gancho_carimbo(s, tag, titulo, carimbo, quando=None, selo=None, quando_selo=None, fundo=True)`

Título grande, planilha apagada ao fundo e um carimbo que bate na palavra-chave. (R1 · hook)
selo: ("?", "só ela sabe") — círculo com um rótulo embaixo, opcional.

### `gancho_lista(s, tag, titulo, itens, quando=None, acender=None, tom='teal')`

Título grande e uma lista numerada que entra em cascata. (R2 e R4 · hook)
acender: palavra em que os textos passam de apagados para acesos (opcional).

### `lado_a_lado(s, tag, titulo, esquerda='ANTES', direita='DEPOIS', quando_direita=None, selo=None)`

Duas metades frente a frente: o jeito ruim (coral) e o jeito bom (teal). (R3 · hook)
selo: texto pequeno no canto, ex.: "exemplo ilustrativo".

### `cartoes(s, tag, titulo, cartoes, tremer=True, num=None)`

Até três cartões empilhados, cada um entrando na sua palavra; no fim, todos tremem. (R1 · caos)
cartoes: [(quando, rótulo, texto, tom), ...]

### `janelas(s, tag, titulo, janelas, texto, selo=None, num=None)`

Três janelas de sistema e o mesmo dado sendo digitado em cada uma: retrabalho. (R2 · sinal 1)
janelas: [(quando, título da janela), ...]; selo: texto do carimbo final, ex.: "3x".

### `conversa(s, tag, titulo, pergunta, resposta, espera=None, quando_pergunta=None, quando_resposta=None, janela='Conversa', num=None)`

Chat: a pergunta é digitada, aparecem os três pontinhos, vem uma resposta vaga e o aviso de espera. (R2 · sinal 2)

### `painel(s, tag, titulo, kpis, linhas, quando_lista=None, vivo='Atualizado agora', quando_vivo=None, selo=None, num=None)`

Painel de gestão: três indicadores, uma lista com status e o aviso "atualizado agora". (R3 · depois)
kpis: [(quando, rótulo, valor, tom), ...]; linhas: [(texto, status, tom), ...] (até 5).

### `foto(s, tag, titulo, imagem, legenda=None, quando=None, janela=None, num=None)`

Uma imagem SUA (print de sistema, foto, capa de reel antigo) numa moldura, com aproximação lenta.
imagem: caminho do arquivo; é copiado para assets/img do reel. legenda: faixa sobre a imagem.

### `virada_risca(s, negado, afirmado, linhas, painel_titulo='Com um sistema:', quando_risca=None, quando_afirmado=None, quando_painel=None)`

A frase errada é riscada, entra a frase certa e um painel com três confirmações. (R1 · virada)
linhas: [(negrito, complemento), ...]

### `fluxo(s, titulo, sub, origens=('dado', 'dado', 'dado'), destino='um sistema', quando_sub=None, quando_origens=None, quando_destino=None)`

Três origens soltas no alto e os dados descendo para um único destino. (R3 · virada)

### `comentario(s, tag, titulo, palavra, quando=None, midia='este vídeo', botao='Publicar', num=None)`

Um post com a caixa de comentário e a palavra-chave sendo digitada, depois o coração. (R4 · passo 1)

### `mensagem(s, tag, titulo, texto, botao, remetente='garbatosolution', quando=None, quando_botao=None, num=None)`

Chega a notificação, abre a mensagem direta e aparece o botão do link. (R4 · passo 2)

### `relogio(s, tag, titulo, valor, legenda, itens, quando=None, num=None)`

Um relógio que se fecha (ex.: 30 minutos) e, embaixo, a lista do que a pessoa recebe. (R4 · passo 3)
itens: [(texto, quando), ...]

## Como acrescentar um modelo

Quando uma cena escrita à mão der certo num reel, passe para `cenas.py`: troque os textos fixos por parâmetros,
prefixe todos os ids com o nome da cena (`#{s}-...`) e inclua uma linha no `CATALOGO` e uma cena no mostruário.
Depois rode `python3 build.py --catalogo` na pasta `_demo-cenas` para atualizar a imagem.
