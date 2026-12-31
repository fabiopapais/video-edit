---
name: editar-video
description: Edita um vídeo cru em Reel pronto (cortes, legendas, artes, música, capa) pela esteira deste repositório. Use quando pedirem para editar, cortar, legendar ou finalizar um vídeo, escolher ou trocar estilo ou música, refazer a capa, ver em que pé está um vídeo, ou liberar espaço.
---

# Editar um vídeo

Você opera; a pessoa conversa e aprova. Avise em uma frase quando uma etapa demorar. Rode etapas pesadas (`transcrever`, `cortar`, `revisao`, `finalizar`) uma por vez e em segundo plano: levam minutos.

Tempos medidos em um computador de 20 núcleos, para um vídeo final de 45 s: transcrever 3 min, cortar 2 min, primeira revisão uns 10 min (recorta a pessoa do fundo), revisões seguintes 1 a 2 min, finalizar 3 a 6 min. Simulando um computador simples (4 processadores, 5,4 GB) com gravação 4K de 1:50: transcrever 9 min, cortar 3, primeira revisão 12, finalizar 5; em um processador antigo, conte com mais.

## Etapa 0: pedido

1. Rode `./esteira comecar`, se ainda não rodou nesta conversa; senão, `./esteira status`. Se já houver projeto desse vídeo, continue de onde parou.
2. Leia `REGRAS.md` e, se existirem, `marca/marca.json` e `marca/REGRAS.md`.
3. Falta o vídeo? Peça para colocar em `entrada/`. Se houver só um arquivo novo lá, use-o.
   O pedido pode vir da página `comece-aqui.html`, já com vídeo, estilo, música e marca: siga como está escrito. "Abre a página da esteira" é `./esteira abrir`.
4. Falta o estilo? Mostre `./esteira estilos` em poucas palavras, abra a página com `./esteira abrir` (as prévias estão lá) e recomende um pelo assunto. É a única pergunta obrigatória; música, fotos e textos têm padrão.
   Se a pessoa quiser mais opções, `./esteira estilos --heditor` lista os do heditor; leia `heditor.md` (nesta pasta) antes de usar um. Estilo que não existe: skill `criar-estilo`.
   Marca: sem pedido, fica o padrão do estilo. "Sem logo", "neutro" pedem `--marca sem`. Sem marca configurada, os vídeos já saem neutros; se a pessoa quiser logo, siga `marca/LEIA-ME.md`.
5. `./esteira novo "entrada/arquivo.mp4" --estilo circuito --nome "assunto curto" --instrucoes "o que a pessoa pediu"` (`--musica 126`, `--musica minha.mp3` ou `--musica sem`, se pedirem).

## Etapa 1: corte e plano

**1. Transcrever.** `./esteira transcrever <projeto>`. Antes de tudo, ele faz a cópia de trabalho: 4K vira 1080p, 30 quadros, cor normal. Depois transcreve com o maior modelo que cabe no computador. Se avisar que usou um modelo menor, espere mais erros: confira cada palavra pelo contexto e leve as duvidosas para a revisão. Leia a tabela de blocos inteira (`trabalho/blocos.md`).

**2. Escolher as tomadas.** O comando deixa uma proposta em `corte.json`; ela é só um começo. Reescreva:

```json
{"trechos": [{"blocos": [1]}, {"blocos": [2, 3]}, {"blocos": [9]}],
 "descartes": {"5": "começo falso", "6": "repetida; a 9 está completa"}}
```

- A pessoa repete a frase até acertar: em geral vale a **última tomada completa**, desde que diga tudo.
- Só junte no mesmo trecho blocos seguidos. Nunca monte uma frase com metades de tomadas diferentes.
- Confira se a fala final faz sentido lida em voz alta, com começo, meio e convite.
- Todo bloco que sai precisa de motivo em `descartes`, em português simples; aparece na página.
- Raros: `"inicio"`/`"fim"` (segundos do original) para cortar dentro de um bloco; `"pausa_intencional": true`.

**3. Cortar.** `./esteira cortar <projeto>`. Leia o que ele aponta:
- *Palavra com `?`* ou *DIFERENÇA*: decida pelo contexto. Corrija só o campo `word` em `palavras.json` (nunca os tempos nem a quantidade). Se o contexto não resolver, pergunte na revisão.
- *Palavra sumida na emenda*: volte ao `corte.json` e dê mais folga.
- Ruído de fundo: o comando mede, escolhe o nível (`leve` ou `forte`) e mostra quanto baixou. Se avisar que o redutor não está disponível, conte à pessoa que a limpeza foi a simples.

**4. Escrever o roteiro.** `roteiro.json` diz o que aparece e em qual palavra. Leia `roteiro.md` (nesta pasta) antes. Depois `./esteira conferir <projeto>` até dar "Roteiro válido".

**5. Gerar a revisão.** `./esteira revisao <projeto>`. Abra a folha de quadros e a capa e **olhe você mesmo** antes de mostrar:
- olhos e boca livres; nenhum texto cortado, sobreposto ou ilegível;
- nenhuma palavra errada, nenhuma repetição estranha entre legenda e arte;
- capa com rosto agradável, olhos abertos. Se não, escolha outro tempo em `capas-possiveis.jpg` e ponha em `roteiro.json` → `capa.tempo`.
Corrija e gere de novo. Para olhar outros instantes: `./esteira quadros <projeto> 3.2,8,14.5`.

**6. Pedir o ok e parar.** Rode `./esteira abrir <projeto>`, que mostra a revisão na página da esteira, e dê um resumo curto:
- de quanto para quanto ficou, o que saiu e por quê;
- os tempos que a pessoa deve **ouvir** (emendas e palavras duvidosas);
- o plano da tela, cena por cena, em uma linha cada; a música.

Pergunte se aprova o corte e o plano. Não avance por conta própria.

## Etapa 2: pronto

1. Com o ok: `./esteira aprovar <projeto> --disse "frase da pessoa"`. Se o corte, as palavras ou o roteiro mudarem depois, a esteira exige nova revisão.
2. `./esteira finalizar <projeto>` em segundo plano.
3. Olhe a folha de quadros e a capa finais. Leia o relatório: item `FALHOU` precisa ser resolvido; `CONFERIR` precisa ser olhado por você.
4. `./esteira abrir <projeto>` mostra o vídeo pronto. Entregue: caminho do vídeo e da capa, o que foi cortado, o que foi verificado, o que falhou (se falhou) e os tempos que a pessoa deve ouvir.

## Depois

| Pedido | Faça |
| --- | --- |
| Outro estilo | `./esteira estilo <projeto> karaoke`, depois `revisao`, ok e `finalizar`. As versões anteriores ficam. |
| Com ou sem a marca | `./esteira marca <projeto> sem` (ou `assinatura`, `completa`), depois `revisao`, ok e `finalizar` |
| Outra música | `./esteira musica <projeto> 126` e `finalizar`. Não pede nova aprovação do corte. |
| Tirar mais ruído, ou a voz ficou abafada | `./esteira ruido <projeto> forte` (ou `leve`, `sem`): refaz só a voz, a pessoa ouve a prévia, e `finalizar`. Não pede nova aprovação do corte. |
| Mudar texto ou arte | edite `roteiro.json`, `revisao`, ok, `finalizar` |
| Só a capa | ajuste `capa` no roteiro e rode `./esteira capa <projeto>` |
| Liberar espaço | `./esteira limpar <projeto>` mostra quanto; apague com `--sim` só depois do ok |
| "Sempre faça assim" | uma linha em `marca/REGRAS.md` |
| "Atualiza a esteira" | `./esteira atualizar` e conte as novidades |

## Quando der errado

- Mensagens `PARE:` já explicam o que corrigir. Corrija a causa; não edite `motor/` para passar por cima.
- "Killed" ou render interrompido é falta de memória: feche outros programas pesados e rode de novo com `ESTEIRA_PROCESSOS=1 ./esteira finalizar ...`. Se foi na transcrição ou no corte, use `ESTEIRA_MODELO=large-v3-turbo` (ou `small`, que erra mais) na frente do comando.
- Instalação incompleta: `./esteira checar`.
- Vídeo com duas pessoas, sem fala ou com mais de 15 minutos: a esteira não atende; diga isso.
