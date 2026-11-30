# Créditos e licenças de terceiros

O código deste repositório é MIT (veja [LICENSE](LICENSE)). Os itens abaixo têm licença própria.

## Fontes (em `_engine/fonts`)

| Fonte | Autores | Licença |
|---|---|---|
| Space Grotesk | The Space Grotesk Project Authors | SIL Open Font License 1.1 ([texto](_engine/fonts/OFL-SpaceGrotesk.txt)) |
| DM Sans | The DM Sans Project Authors | SIL Open Font License 1.1 ([texto](_engine/fonts/OFL-DMSans.txt)) |

## Músicas (em `_engine/music`)

Todas em domínio público (CC0 1.0), encontradas pelo Openverse. Os dados de cada faixa estão no `.json` ao lado
do `.mp3`.

| Faixa | Autor | Origem |
|---|---|---|
| Unpretentious Reveal (no drums) | Drakensson | https://freesound.org/people/Drakensson/sounds/529381 |
| April Showers | kjartan_abel | https://freesound.org/people/kjartan_abel/sounds/608392 |
| Tropicorp Advertisement | code_box | https://freesound.org/people/code_box/sounds/561190 |

## Ferramentas usadas em tempo de execução (não incluídas)

| Ferramenta | Uso | Observação |
|---|---|---|
| [HyperFrames](https://hyperframes.heygen.com) | composição, checagem e renderização | baixado por `npx`; licença própria |
| [GSAP](https://gsap.com) | animação das cenas | carregado por CDN; licença própria |
| [edge-tts](https://github.com/rany2/edge-tts) | narração | acesso não oficial ao serviço de voz do Microsoft Edge |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | tempos de palavra | modelo `small`, baixado na primeira execução |
| pyloudnorm, soundfile, soxr, numpy, scipy | trilha | baixados pelo `uv` quando se usa `--mix` |

## Efeitos sonoros

Não incluídos. Veja a seção "Trilha" do [README](README.md).
