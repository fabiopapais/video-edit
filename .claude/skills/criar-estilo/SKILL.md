---
name: criar-estilo
description: Cria um estilo novo de vídeo para a esteira, com ou sem a marca de quem usa, a partir de um estilo da casa. Use quando pedirem um estilo novo, uma variação de estilo, um tema (festa junina, Natal, retrô...) ou um visual sem logo.
---

# Criar um estilo

Um estilo muda só a aparência. Corte, roteiro e conferência são os mesmos.

1. **Entenda o pedido.** Clima, cores, referência, e se é com a marca. Se a pessoa não disser nada sobre a marca, use `assinatura` (logo, @ e letra da marca, cores livres) e avise.

   | Marca | Aparece |
   | --- | --- |
   | `completa` | logo, @, letra e cores |
   | `assinatura` | logo, @ e letra; cores do estilo |
   | `sem` | nada da marca; letra e cores do estilo |

2. **Veja se já existe.** Às vezes basta um estilo da casa com `--marca sem`, ou um do heditor (`./esteira estilos --heditor`). Se resolver, proponha isso.
3. **Escolha o ponto de partida:** `minimalista` (pessoa recortada sobre um fundo ou cenário), `marca-viva` (cores cheias e a sala ao fundo), `karaoke` (fala gigante), `classico` (imagem real).
4. **Crie:** `./esteira criar-estilo <id> --base minimalista --marca sem --nome "Nome" --resumo "..." --bom-para "..." [--letra Fredoka-VF.ttf] [--musica 33]`.
5. **Redesenhe** `estilos/<id>/tema.py` seguindo `guia/novo-estilo.md`: paleta, cenários, forma dos cartões, transições, encerramento. Trocar só as cores deixa com cara de cópia; mude também as formas. Cenário novo se desenha em `arte.py` (código próprio, nunca imagem baixada).
6. **Olhe:** `./esteira demonstracao <id>` mostra capa, palavra, lista, logo e encerramento sem precisar de vídeo. Depois, em um projeto que já tenha corte: `./esteira estilo <projeto> <id>` e `./esteira quadros <projeto> ...`. Confira contraste, rosto livre, texto inteiro e encerramento.
7. `./testes/rodar.sh`, depois `./esteira amostra <projeto>` (com a pessoa) ou `./esteira demonstracao <id> --amostra` (com o desenho): é a prévia dele na página.
   Em uma cópia de marca, estilo novo só dela ganha um nome próprio, que a original não use; o que serve a todos nasce na original (`guia/copias.md`).
8. Mostre à pessoa e ajuste. Depois devolva o projeto usado ao estilo em que estava.

Nunca use logo, personagem, música ou imagem de filme, jogo ou marca de terceiros: só o clima, com desenhos próprios.
