# Estilos do heditor

`./esteira estilos --heditor` lista todos. No projeto, o nome é `heditor:<id>` (só `<id>` também serve). Quatro situações:

| Situação | O que fazer |
| --- | --- |
| sai pronto (`nativo`, `impacto`, `circuito`, `manual-de-montagem`, `lousa-de-aula`, `chat`, `podcast`, `documentario`, `revista`, `stories`) | igual aos estilos da casa: `estilo`, `revisao`, ok, `finalizar`. Para mudar algo só neste vídeo, copie `motor/desenhos/<id>.py` para `sob-medida/<id>/desenho.py` e edite |
| o Claude desenha para o vídeo | seguir esta página; avise que demora bem mais que um estilo da casa, porque a tela é feita do zero |
| precisa de material seu | peça o material antes de começar; sem ele, sugira outro |
| não disponível | depende de geração paga fora do computador; ofereça o parecido mais próximo |

O corte, as palavras, a aprovação e a entrega são os mesmos. Só muda quem desenha a tela.

## Desenhar para o vídeo

1. `./esteira estilo <projeto> heditor:<id>`. O comando mostra a **receita** do estilo e cria `videos/<projeto>/sob-medida/<id>/` com um modelo em `desenho.py`.
2. Leia a receita inteira (`~/.heditor/kit/../../references/styles/<id>.md`): formas, cores, medidas, legenda, sons, armadilhas.
3. Escreva `roteiro.json` como sempre. Ele é o plano que a pessoa aprova, e o desenho deve mostrar **o que está nele**, não outra coisa.
4. Reescreva `desenho.py`. O caminho curto é partir da base `motor/desenhos/tela.py`, que já cuida de tempos, tamanho de letra, câmera, sons, legenda e encerramento: copie `motor/desenhos/revista.py` e troque cores, posições, formas e entradas. Para algo que não cabe nela, veja `motor/desenhos/impacto.py`, que faz tudo sozinho. Se a pasta tiver `beats.example.json`, a montagem já existe: escreva `beats.json` com as palavras deste vídeo.
5. `./esteira quadros <projeto> 1,3,5.2,12` até ficar bom. Depois `revisao`, e pare para o ok.

O que `desenho.py` encontra na própria pasta (`WORK`):

- `roteiro-resolvido.json`: cenas com tempos (`t0`, `t1`, `chapeus`, `itens`, `palavras`, `mensagem`, `marca`, `imagem`), `palavras`, `emendas`, `ve` (fim da fala), `virada`, `final`.
- `obra.json`: `marca` (`completa`, `assinatura`, `sem`) e `cores` da marca. `brand.json`: nome, @ e logo, vazios quando é sem marca.
- `composition/assets/`: `camera-hd.mp4`, `camera-src.mp4`, `camera-alpha.webm` (pessoa recortada), `matte-person.mp4`, `voice-raw.wav` e os logos: `logo-horizontal.svg`, `logo-central.svg`, `logo-nome.svg` (fundo claro) e os mesmos com `-escuro` (fundo escuro).
- Imagens suas: em `sob-medida/<id>/arte/`; vão para `assets/`.

`build(track, drop)` grava `composition/index.html`, `plan.json` e `captions.json` e devolve o plano. `track` é a música já preparada, ou `none`; `drop` é o segundo em que ela cresce. Comece a trilha em `drop - virada` para as duas coincidirem. Se a câmera muda de altura na tela, a base `tela.py` já avisa a conferência de sincronia (`plan["camera"]`); num desenho só seu, ponha em `plan["camera_desce"]` quantos pixels ela desceu.

A capa usa `sob-medida/<id>/capa.json`: `fundo` (cor ou gradiente), `letra`, `peso`, `caixa`, `cor`, `destaque`, `contorno`, `logo` (`escuro` ou `claro`, conforme o fundo).

## Não abrir mão

- Regras de `REGRAS.md`: olhos e boca livres, área segura de y=270 a y=1570, nada que não foi dito.
- Marca `sem`: nenhum logo, nome ou @. Marca `assinatura`: logo e @ no encerramento. `completa`: também as cores.
- Não use `heditor gen`, `heditor key`, ElevenLabs, HeyGen ou qualquer serviço que receba a gravação.
- Nestes estilos a música não abaixa sozinha onde a fala ficou difícil. Se o relatório acusar fala abaixo do ideal, abaixe em `plan["music"]` ou tire a música.
- Enquanto o desenho for o modelo original, a esteira recusa a revisão.
- Ficou bom e a pessoa quer repetir em outros vídeos? Se o desenho só depende do roteiro, copie para `motor/desenhos/<id>.py` mude a situação para `pronto` em `estilos/heditor.json`, com `musica` e `capa`, e gere a prévia: `./esteira demonstracao <id> --amostra`.
