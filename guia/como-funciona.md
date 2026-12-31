# Como a esteira funciona por dentro

Para quem for mexer no código. O uso normal não precisa disto.

0. **Marca** (`marca.py`): lê `marca/marca.json`, completa as cores que faltam conferindo o contraste e gera cada versão do logo. É o único lugar do código que sabe de marca.
1. **Transcrição** (`midia.transcrever`): copia o original no tamanho necessário para o vídeo final (`tamanho_de_trabalho`: 4K em pé vira 1080x1920), a 30 quadros constantes, converte HDR se houver, mede o ruído, separa a fala em blocos entre silêncios e transcreve cada um com faster-whisper, no computador.
2. **Corte** (`midia.cortar`): junta os blocos escolhidos em `corte.json`, exato por quadro, com redução de ruído (`ruido.py`), 30 ms de suavização no som em cada emenda, voz em -14 LUFS e enquadramento 9:16 pelo rosto. Depois transcreve o resultado de novo, para achar palavras comidas pelo corte.
3. **Roteiro** (`roteiro.resolver`): troca as palavras citadas em `roteiro.json` por tempos e recusa o que não foi dito.
4. **Tela** (`construir` + motor + `estilos/<id>/tema.py`): gera uma página animada (HyperFrames) que o heditor renderiza quadro a quadro. Nos estilos `heditor:<id>`, a página vem de `motor/desenhos/<id>.py` ou de `videos/<projeto>/sob-medida/<id>/desenho.py`.
5. **Som** (`trilha`): alinha a subida da música com a virada do vídeo. A mixagem é transcrita e comparada com a voz limpa; onde a música atrapalha, ela abaixa só ali.
6. **Conferência** (`verificar`): formato, duração, decodificação, volume, pico, sincronia de voz e de imagem, fala entendida, legendas.

7. **Página** (`pagina`): a cada comando, refaz `videos/painel.js` com projetos, entrada e marca. `comece-aqui.html` lê esse arquivo e o fixo `guia/pagina/dados.js`; não há servidor.

## Dependências

- [heditor](https://github.com/pycodebr/heditor), versão fixada em `instalar.sh`. A esteira usa os comandos `produce`, `lint`, `preview`, `render` e `asr-check` e adapta dois trechos ao rodar, sem alterar os arquivos dele: o recorte da pessoa nas emendas (`midia.pessoa`) e o limitador de som em ffmpeg antigo (`acabamento.py`).
- [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet) 0.5.6, o redutor de ruído: um programa só, com o modelo dentro, baixado em `~/.heditor/redutor/` e conferido pela soma. Roda na máquina (7 s para 70 s de som, 70 MB de memória). O nível limita quanto o ruído baixa: `leve` 12 dB, `forte` 24 dB. Sem ele, entra o filtro do ffmpeg.
- Node 22, ffmpeg e o ambiente Python em `~/.heditor/venv`.

## Memória e disco

Uma etapa pesada por vez, garantido por `videos/.ocupado`. Os temporários do render ficam no disco. A quantidade de processos cai sozinha quando há pouca memória; `ESTEIRA_PROCESSOS=1` força o mínimo. 

O modelo de transcrição sai da memória e dos núcleos (`comum.modelo_de_transcricao`); `ESTEIRA_MODELO` manda em tudo:

| Computador | Modelo |
| --- | --- |
| 12 GB ou mais e mais de 4 núcleos | `large-v3` (pico medido de 4,1 GB) |
| de 6 a 12 GB, ou até 4 núcleos | `large-v3-turbo` (pico medido de 2,1 GB) |
| menos de 6 GB | `small` (pico medido de 0,8 GB) |

Abaixo de 12 GB, vídeo deitado também é reduzido a 1080 no lado menor.

## Limites conhecidos

- Testada com uma só gravação real: em pé, e uma versão deitada e reduzida dela mesma. Outras luzes, cenários, vozes e roupas ainda não foram vistos.
- Uma pessoa por vídeo, com o rosto visível o tempo todo, até 15 minutos, fala em português.
- O recorte da pessoa pode falhar em cabelo ou roupa da mesma cor do fundo. O estilo `classico` não usa recorte.
- Vídeo deitado aproxima muito o rosto; no `karaoke`, as palavras atrás da cabeça são desligadas nesse caso.
- Testada em Linux (Ubuntu 22.04 e um Ubuntu 24.04 limpo). No Windows, só pelo WSL, e ainda sem teste em um computador com Windows de verdade.
- Dos estilos do heditor que saem prontos, foram até o vídeo final `nativo`, `impacto`, `circuito` e `stories`. Os outros seis usam a mesma base e foram conferidos em quadros parados de uma gravação real, não em movimento.
