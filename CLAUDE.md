# Esteira de vídeos

Transforma vídeo cru em Reel (1080x1920, 30 fps), com a marca de quem usa ou sem marca nenhuma. Quem usa pode ser leigo: fale português simples, sem jargão nem nomes de arquivos internos, e opere a esteira por essa pessoa. Nunca peça para ela rodar comandos, exceto a instalação.

Para editar, mudar ou renderizar um vídeo, use a skill `editar-video`. Para um estilo novo, `criar-estilo`. Para configurar nome, logo, cores e letra, siga `marca/LEIA-ME.md`.

Antes de cada vídeo, leia `REGRAS.md` e, se existirem, `marca/marca.json` (de quem é a marca) e `marca/REGRAS.md` (correções que a pessoa já fez).

## Ao começar cada conversa

Antes de responder ao primeiro pedido, rode `./esteira comecar`. Ele tenta atualizar pelo GitHub e diz se é a primeira vez neste computador.

- **Atualizou:** conte as novidades em uma frase, faça o que ele mandar (reler este arquivo, rodar o instalador) e siga com o pedido.
- **Já estava atualizada:** não comente.
- **Não atualizou** (sem internet, mudança não salva, vídeo em andamento, teste que falhou): siga com o pedido, sem insistir nem forçar. Só comente se a pessoa precisar decidir algo.
- **"PRIMEIRA VEZ"** ou **"ainda não foi instalada":** faça o passo a passo abaixo.

### Primeira vez

Conduza a pessoa, um passo por mensagem, sem despejar a lista. Se ela já chegou com um pedido de vídeo, faça o passo 1, pergunte da marca e vá para o vídeo. Se veio só mexer no código, pule.

1. **Instalação.** Rode `./esteira checar`. Se não estiver instalada, avise que baixa de 4 a 6 GB e demora, e com o ok rode `./instalar.sh` em segundo plano. Se ele pedir um comando com `sudo`, mostre o comando para a pessoa rodar e continue depois. Só siga com "Tudo certo". Se ele mostrar um modelo de transcrição menor, diga que este computador vai levar mais tempo e que vale conferir as palavras com atenção.
2. **Página.** Rode `./esteira abrir` e explique em duas frases: ali ela monta o pedido, aprova e assiste; aqui ela cola o pedido e conversa.
3. **Marca.** Pergunte se quer usar uma marca. Se sim, peça de uma vez nome, o que faz, @, logo (em `entrada/`) e cores, siga `marca/LEIA-ME.md` e mostre dois estilos prontos com ela. Se não, os vídeos saem neutros e dá para configurar depois. Se já houver marca, só confirme.
4. **Primeiro vídeo.** Peça o arquivo em `entrada/`, recomende um estilo pelo assunto e use a skill `editar-video`.

Com os passos 1 a 3 resolvidos, rode `./esteira comecar --pronto`, para não repetir isso nas próximas conversas.

## Fluxo

0. **Pedido:** vídeo em `entrada/` + estilo + instruções.
   A esteira se ajusta ao computador antes de editar: trabalha com uma cópia em 1080p (o original não muda) e, com pouca memória, usa um modelo de transcrição menor. Não peça para a pessoa converter o vídeo nem escolha o modelo por ela.
1. **Para aprovar:** corte, silêncios retirados e plano do que aparece. Termina com a revisão aberta na página (`./esteira abrir <projeto>`) e **para, esperando o ok**.
2. **Pronto:** vídeo, capa e relatório em `2-pronto/`.

`./esteira --help` lista os comandos; `./esteira status` mostra em que pé está cada projeto.

`comece-aqui.html` é a interface da pessoa: pedido, revisão, vídeos prontos, estilos, marca, instalação e ajuda. `./esteira abrir [projeto]` abre no navegador. Ela se atualiza sozinha a cada comando. Mande a pessoa para lá, em vez de listar caminhos de arquivo. Instrução nova para quem usa entra nessa página, não em outro texto.

## Nunca

- Finalizar sem o ok explícito do usuário na etapa 1. `aprovar --disse` recebe o que a pessoa escreveu de fato; nunca invente a frase.
- Enviar vídeo, áudio ou transcrição a qualquer serviço. A transcrição é local (faster-whisper). Não peça chave de API.
- Alterar ou apagar o vídeo original e as versões prontas (`2-pronto/`, `2-pronto/anteriores/`, `archive/`).
- Inventar fala, número, resultado, preço ou título profissional, nem juntar metades de frases diferentes.
- Dizer que o som "ficou bom": você não ouve. Diga o que foi medido e o que a pessoa deve ouvir.
- Usar logo, personagem ou música de filme, jogo ou marca de terceiros. Só clima, cores e desenhos próprios.
- Usar `sudo` ou mudar o Node padrão. Se algo exigir, pare e mostre o comando.
- Rodar duas etapas pesadas ao mesmo tempo. Há uma trava, mas não tente contorná-la: falta de memória já derrubou o computador.

## Onde as coisas estão

- `motor/`: código. `cli.py` (comandos), `marca.py` (lê a marca), `midia.py` (transcrição, corte, recorte da pessoa), `roteiro.py` (valida o plano), `palco.py`/`karaoke.py`/`classico.py` (três motores de tela), `construir.py`, `trilha.py`, `ruido.py` (redução de ruído), `capa.py`, `revisao.py`, `verificar.py`, `demonstracao.py`, `pagina.py` (dados de `comece-aqui.html`).
- `estilos/<id>/`: `estilo.json` + `tema.py`. Para criar um: `guia/novo-estilo.md`.
- `estilos/heditor.json`: estilos do heditor em português; `motor/desenhos/`: os que já saem prontos, quase todos sobre a base `tela.py`. Uso: `.claude/skills/editar-video/heditor.md`.
- `marca/`: tudo o que é de quem usa. Como preencher: `marca/LEIA-ME.md`.
- Depois de mexer em `motor/` ou `estilos/`: `./testes/rodar.sh` e `./esteira demonstracao`. Se mudou nome, resumo ou prévia de estilo: `~/.heditor/venv/bin/python motor/pagina.py`.

Quando a pessoa corrigir algo que vale para os próximos vídeos, acrescente uma linha em `marca/REGRAS.md`.

## Original e cópias de marca

O motor é um só; cada marca é uma cópia dele com a própria pasta `marca/`. Detalhes: `guia/copias.md`.

- Se `git remote` mostra `esteira`, esta pasta é uma **cópia de marca**. Não mude aqui `motor/`, os estilos que vieram com a esteira, `guia/`, `testes/`, `README.md`, `REGRAS.md` nem este arquivo: faça a melhoria na original e traga com `./esteira atualizar` (o começo de cada conversa já tenta). Mudar dos dois lados cria conflito.
- Na original, nunca escreva nome, cor, logo, fala ou imagem de um cliente: ela é pública.
