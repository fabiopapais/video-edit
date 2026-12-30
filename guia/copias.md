# Uma esteira, várias marcas

O motor é o mesmo para todo mundo. Cada marca é uma **cópia** da esteira que recebe as melhorias da original e guarda só para si o que é dela.

```
video-edit (original, pública)  ──  ./esteira atualizar  ──▶  video-edit-suamarca (particular)
motor, estilos, guias, testes                                 o mesmo + marca/, vídeos e estilos próprios
```

O que é da marca fica em arquivos que a original não tem. Por isso atualizar não dá conflito:

| Só da cópia | Vem da original |
| --- | --- |
| `marca/` (menos `LEIA-ME.md`): logo, cores, letra, regras, amostras | `motor/`, `esteira`, `instalar.sh` |
| `estilos/<estilo criado só para ela>/` | os estilos da casa |
| `entrada/`, `videos/`, `archive/` (nem vão para o GitHub) | `guia/`, `testes/`, `README.md`, `comece-aqui.html`, `REGRAS.md`, `CLAUDE.md` |

## Criar uma cópia de marca

```bash
git clone -o esteira https://github.com/fabiopapais/video-edit.git video-edit-suamarca
cd video-edit-suamarca
git remote set-url --push esteira nao-enviar      # impede mandar a marca para a pública sem querer
gh repo create video-edit-suamarca --private --source=. --remote=origin --push
```

Depois diga ao Claude, nessa pasta: "configura a minha marca".

## Trazer as melhorias

No começo de cada conversa o Claude roda `./esteira comecar`, que tenta atualizar sozinho. Para fazer na hora, peça "atualiza a esteira" ou rode `./esteira atualizar` (`--ver` só mostra as novidades). O comando:

1. para se houver mudança não salva;
2. traz o que houver de novo no GitHub da própria cópia (útil em dois computadores) e na original;
3. roda os testes com a marca da cópia e, se falharem, volta para a versão anterior.

A atualização do começo da conversa nunca impede o uso: sem internet ou com algum problema, a esteira segue na versão que está. Ela também espera se houver vídeo em andamento nos últimos 7 dias, para não mudar a cara de algo já aprovado.

Uma mudança no motor pode mudar a cara dos próximos vídeos. Na dúvida, olhe um estilo com `./esteira demonstracao`. Para guardar a versão atualizada no GitHub da cópia, `git push`.

## Onde fazer cada mudança

- **Melhoria ou conserto que serve a qualquer um:** na original. Commit, push e `./esteira atualizar` em cada cópia.
- **Logo, cor, letra, regra de texto:** na cópia, em `marca/`.
- **Estilo novo só de uma marca:** na cópia, com um nome que a original não use (por exemplo `suamarca-natal`).
- **Estilo novo que serve a todos:** na original.
