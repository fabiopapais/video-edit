# Criar um estilo novo

Um estilo é uma pasta em `estilos/<id>/` com `estilo.json` e `tema.py`. O roteiro e o corte não mudam; o estilo só decide como as peças são desenhadas.

O caminho mais curto: partir do estilo mais parecido, trocar cores, fundos e formas, e rodar em um projeto que já existe. O Claude faz isso com a skill `criar-estilo`.

```bash
./esteira criar-estilo meu-estilo --base karaoke --marca sem --nome "Meu estilo" --letra Fredoka-VF.ttf
./esteira estilo <projeto> meu-estilo
./esteira quadros <projeto> 1,3,5.2,12        # olhar antes de tudo
./esteira revisao <projeto>
```

## estilo.json

| Campo | O que é |
| --- | --- |
| `nome`, `resumo`, `bom_para` | aparecem na página |
| `motor` | `palco` (pessoa recortada sobre cenário, palavras atrás da cabeça), `karaoke` (fala inteira gigante) ou `classico` (imagem real) |
| `musica` | número de `musicas/catalogo.json` ou `sem` |
| `marca` | `completa` (logo, @, letra e cores), `assinatura` (logo, @ e letra; cores do estilo) ou `sem` |
| `letra_sem_marca` | letra usada quando o vídeo é sem marca: arquivo em `arte/` ou uma das letras livres do heditor |
| `final_proprio` | `true` se `final()` já funciona sem logo e sem @. Sem isso, o vídeo sem marca termina com um encerramento simples, só com a frase |

Um vídeo sem marca não mostra logo, @, tarja com o nome nem a letra da marca, inclusive na capa. Qualquer estilo da casa, menos `marca-viva`, pode ser usado assim: `./esteira marca <projeto> sem`.

## tema.py no motor `palco`

| Nome | O que é |
| --- | --- |
| `ID`, `PESO`, `ITALICO`, `CAIXA` | nome, peso da letra gigante, itálico, tudo em maiúsculas |
| `CONTORNO`, `PILULA` | cor do contorno e (fundo, letra) da palavra acesa na legenda |
| `FUNDOS` | para cada clima (`normal`, `alerta`, `destaque`), lista de imagens de `arte/` ou de cores |
| `LOGO_PLACA`, `CARTAO_ENTRA`, `SOM_ITEM` | logo usado na placa (veja "Logos"), entrada dos cartões, som dos itens |
| `CSS` | aparência de `.chapeu`, `.titulo`, `.cartao` (`.k1`, `.k2`, `.nao`, `.ok`, `.off`), `.placa`, `.msg`, `#pe` |
| `troca(r, novo, t, clima)` | o que acontece quando o fundo muda |
| `enfeites(r)` | movimento de fundo (fagulhas, chuva) |
| `final(r, frase, perfil)` | cartela final |

No `karaoke` basta `CORES`. No `classico`, `CSS` com `:root{--claro:…;--destaque:…;--forte:…;--escura:…}` troca a paleta. Um estilo com as cores da marca usa `from marca import cores` (veja `marca-viva`).

Cenários desenhados por código ficam em `arte.py`, que grava imagens em `arte/`. Guarde os dois: o programa e a imagem.

## Estilo com a pessoa em uma janela

Os estilos `heditor:<id>` ficam em `motor/desenhos/<id>.py`, sobre a base `tela.py`. Cada um diz onde ficam a pessoa, o título, o conteúdo e a legenda, em três arranjos (`fala`, `lista`, `so`), e muda formas e entradas. `revista.py` é o exemplo mais curto. O que é preciso registrar está em `.claude/skills/editar-video/heditor.md`.

## Logos

Os nomes são sempre estes, seja qual for a marca. A esteira cria os que faltarem.

| Arquivo | Proporção | Uso |
| --- | --- | --- |
| `assets/logo-horizontal.svg` | a partir de 4,6 por 1 | placa, faixas |
| `assets/logo-descricao.svg` | a partir de 4,6 por 1 | o mesmo, com a profissão, se a marca tiver |
| `assets/logo-central.svg` | 2,3 por 1 | encerramento |
| `assets/logo-nome.svg` | livre | tarja |

Com `-escuro` no fim (`logo-central-escuro.svg`), a versão para fundo escuro. Em `final`, use `alt="{r.alt}"` e `r.logo_final(trilha)` se quiser a animação do logo.

## Cuidados

- Nunca escreva nome, cor ou arquivo de uma marca no estilo: ele precisa servir a qualquer uma, e também sem marca.
- Com a marca: a letra dela (ou `letra_sem_marca`, se ela não tiver) e o logo no final. Sem a marca: `letra_sem_marca`, e nada dela na tela.
- No CSS, não escreva o nome da letra: ela se chama `Letra` e muda conforme a marca.
- Contraste: as letras precisam ser lidas no celular ao sol. Olhe cada fundo com texto claro e escuro. A frase de cima (`.chapeu`) pode continuar na tela quando o fundo muda de clima: dê a ela contorno, ou troque a cor em `troca()`, como em `minimalista`.
- Nada de logo, personagem ou música de terceiros.
- Teste com um roteiro que tenha lista de 1 e de 4 itens, item `certo`/`errado`, palavra comprida ("responsabilidade"), palavra com cedilha, mensagem, foto e logo.
- Depois rode `./testes/rodar.sh`, atualize a prévia com `./esteira amostra <projeto>` e só então faça um vídeo completo.
- Na original, depois de mudar nome, resumo ou prévia: `~/.heditor/venv/bin/python motor/pagina.py`, que refaz `guia/pagina/dados.js`.
