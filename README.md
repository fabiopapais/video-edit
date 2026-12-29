# Esteira de vídeos

Você entrega o vídeo cru, escolhe um estilo e recebe o Reel pronto: cortado, com legendas, artes, música e capa. Com a sua marca ou sem marca nenhuma. Quem opera a esteira é o [Claude Code](https://code.claude.com/docs/en/setup); você só conversa e aprova.

O vídeo e a voz **não saem do computador** para transcrever, cortar ou renderizar. O Claude vê a transcrição e alguns quadros parados para montar o plano.

## Começar

```bash
git clone https://github.com/fabiopapais/video-edit.git
cd video-edit
./instalar.sh
```

Leva alguns minutos e baixa cerca de 6 GB. Funciona em Linux. **No Windows**, siga [`guia/windows.md`](guia/windows.md): não precisa instalar Python, mas precisa do WSL, o Linux que vem dentro do Windows. Precisa de 16 GB de memória e uns 5 GB livres por vídeo. Para conferir a instalação: `./esteira checar`.

**Sua marca (opcional).** Coloque o logo em `entrada/`, abra o Claude nesta pasta e diga "configura a minha marca". Só o nome é obrigatório: sem logo, ele entra escrito; com uma cor, as outras são calculadas. Você vê o resultado em cada estilo sem precisar de vídeo. Detalhes em [`marca/LEIA-ME.md`](marca/LEIA-ME.md).

## Como usar

1. **Coloque o vídeo** na pasta `entrada/`. De preferência gravado em pé; deitado também funciona, mas o rosto fica bem mais próximo. Use o arquivo original do celular, não o que passou pelo WhatsApp.
2. **Abra o Claude Code nesta pasta** (aplicativo ou `claude` no terminal).
3. **Peça**, do seu jeito. Por exemplo:

   > Edita o vídeo `cafe.mp4` no estilo vitral.

   > Edita o vídeo novo que está na entrada. Quero algo que chame atenção e sem música.

   > Que estilos eu tenho?

4. **Aprove o corte e o plano.** O Claude abre uma página com o vídeo já cortado, o que saiu, os pontos para você ouvir e imagens do que vai aparecer na tela. Responda "aprovado" ou diga o que mudar.
5. **Receba o vídeo.** Ele fica em `videos/<data-nome>/2-pronto/`, com a capa e um relatório do que foi conferido.

Nada vira vídeo final sem o seu ok no passo 4.

## Estilos

Em cada um: a capa, uma palavra de impacto, uma lista, o logo e o encerramento, com uma marca inventada e uma pessoa desenhada.

**`vitral`**: trailer épico, vidro verde iluminado, letras de metal. Para gancho forte, revelação, autoridade.
![Estilo vitral](estilos/vitral/amostra.jpg)

**`suspense`**: mural de detetive; a luz acende na resposta. Para mitos e erros comuns.
![Estilo suspense](estilos/suspense/amostra.jpg)

**`litoral`**: pôr do sol neon, placas acesas. Para listas, dicas leves, público jovem.
![Estilo litoral](estilos/litoral/amostra.jpg)

**`karaoke`**: a fala inteira em letras enormes, palavra por palavra. Para vídeo curto, ritmo rápido.
![Estilo karaokê](estilos/karaoke/amostra.jpg)

**`marca-viva`**: as suas cores em blocos cheios, palavras atrás da cabeça. Para chamar atenção sem sair da identidade. Precisa de uma marca configurada.
![Estilo marca viva](estilos/marca-viva/amostra.jpg)

**`classico`**: imagem real, legenda nas suas cores, peças discretas, sem música. Para explicação calma, conteúdo institucional.
![Estilo clássico](estilos/classico/amostra.jpg)

**`minimalista`**: branco, preto e um só vermelho, sempre sem marca. Para um visual neutro.
![Estilo minimalista](estilos/minimalista/amostra.jpg)

Dá para pedir o mesmo vídeo em mais de um estilo. O corte aprovado é reaproveitado.

**Estilos do heditor.** O programa que renderiza os vídeos traz mais 50 estilos. Dois já saem prontos: `nativo` (só cortes e legenda) e `impacto` (quadro com cartões em cima, a pessoa embaixo). Outros 36 o Claude desenha para cada vídeo, o que demora mais. Nove pedem material seu, como a imagem de uma notícia, e três não estão disponíveis porque dependem de serviço pago. Peça: "que estilos do heditor combinam com este vídeo?"

**Com ou sem a marca.** Com a marca configurada, os estilos da casa usam o seu logo e a sua letra. Para um vídeo sem ela, diga "sem a marca" (só o `marca-viva` não aceita).

**Estilo novo.** Descreva o clima e o Claude cria: "quero um estilo de festa junina, com a marca" ou "um estilo de jornal antigo, sem logo". Ele fica guardado para os próximos vídeos.

## O que dá para pedir

- **Música:** a do estilo, outra do catálogo, um arquivo seu (coloque em `entrada/`) ou nenhuma.
- **Fotos:** coloque em `entrada/` e diga em que momento da fala devem aparecer.
- **Texto da capa** e a frase final.
- **Mudanças depois de pronto:** "troca a música", "tira a palavra tal", "refaz no estilo karaokê". A versão antiga fica guardada em `2-pronto/anteriores/`.
- **Regra permanente:** "nunca escreva o nome da loja em maiúsculas". O Claude anota em `marca/REGRAS.md` e segue nos próximos.

## Para gravar bem

- Uma pessoa, falando para a câmera, com o rosto sempre visível.
- Errou? Pare um segundo e repita a frase inteira. A esteira acha as repetições.
- Deixe um espaço acima da cabeça: é onde entram as palavras grandes.
- Até 15 minutos de gravação. O ideal é o vídeo final ter menos de 90 segundos.

## Se algo der errado

Diga ao Claude "deu erro, veja o que aconteceu". Nada do que já foi entregue é apagado. Se faltar espaço em disco, peça "limpa os arquivos intermediários": vídeos prontos, capas e originais ficam.

## O que há em cada pasta

| Pasta | Conteúdo |
| --- | --- |
| `entrada/` | os vídeos crus, fotos e músicas que você coloca |
| `videos/` | um projeto por vídeo: `1-para-aprovar/` e `2-pronto/` |
| `marca/` | seu logo, cores, letra e regras |
| `estilos/` | os estilos disponíveis |
| `musicas/` | catálogo de músicas |
| `motor/` | os programas (não precisa mexer) |
| `guia/` | textos técnicos: [como funciona](guia/como-funciona.md), [criar um estilo](guia/novo-estilo.md), [uma cópia para cada marca](guia/copias.md) |

Os vídeos e as músicas não vão para o GitHub: faça cópia de segurança deles à parte.

## Créditos

A renderização é do [heditor](https://github.com/pycodebr/heditor) e do HyperFrames; a transcrição, do faster-whisper; o recorte da pessoa, do MediaPipe. As músicas são do [Mixkit](https://mixkit.co/license/#musicFree), baixadas na hora do uso.
