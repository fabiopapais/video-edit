# roteiro.json: o que aparece e quando

Um roteiro serve para qualquer estilo. Os tempos nunca são digitados: você cita a **palavra falada** e a esteira acha o instante. `./esteira conferir` lista todos os problemas de uma vez.

```json
{
 "titulo": "Café amargo",
 "gancho": {"pequena": "Seu café está", "grande": "amargo?"},
 "virada_em": "fervendo",
 "fortes": ["amargo", "água", "moagem"],
 "selo": {"antes": "Café: amargo", "depois": "Café: no ponto", "vira_em": "pronto"},
 "cenas": [
  {"de": "Você comprou um café bom",
   "chapeu": "Você já tem tudo?",
   "itens": [{"texto": "Café", "icone": "coffee"}, {"texto": "Filtro", "icone": "funnel"}],
   "ja_visiveis": true,
   "palavras": [{"texto": "fervendo", "clima": "alerta", "chapeu": "Mas a água está", "chapeu_em": "água"}]},
  {"de": "Então, se você quer", "clima": "destaque", "chapeu": "Você quer",
   "palavras": [{"texto": "aprender"}, {"texto": "provar"}],
   "mensagem": {"texto": "Me chama no direct"}}
 ],
 "final": {"frase": "Me chama no direct"},
 "capa": {"apoio": "Três ajustes simples."}
}
```

## No topo

| Campo | O que é |
| --- | --- |
| `gancho` | texto da abertura e da capa. `grande`: uma ou duas palavras. `pequena`: a frase que leva até ela. Obrigatório. |
| `virada_em` | palavra em que a música sobe e a imagem "vira". Escolha a revelação do vídeo, de preferência nos primeiros 6 s. |
| `fortes` | palavras que a legenda destaca. Umas 2 por frase. |
| `selo` | opcional: etiqueta que acompanha o vídeo e muda em `vira_em`. Só quando há um antes e depois real. |
| `cenas` | uma por ideia. Podem juntar ou dividir trechos do corte. |
| `final` | cartela de 4 s com o logo: `frase` e, se quiser, `extra`. |
| `capa` | opcional: `pequena`, `grande`, `apoio`, `clima`, `tempo` (segundo do vídeo cortado para a foto). |

## Em cada cena

| Campo | O que é | Limite |
| --- | --- | --- |
| `de` | primeiras palavras da cena, como foram ditas (3 ou 4 bastam) | |
| `clima` | `normal`, `alerta` (problema, risco) ou `destaque` (solução, convite) | |
| `chapeu` | frase pequena acima. Entra no começo da cena ou em `chapeu_em` | 32 letras |
| `itens` | lista que se monta conforme a pessoa fala: `texto`, `em` (palavra falada, se diferente do texto), `icone`, `estado` (`certo` ou `errado`) | 4 itens, 24 letras |
| `ja_visiveis` | `true`: os itens já estão na tela e acendem quando ditos. Bom para a abertura. | |
| `palavras` | palavras gigantes, uma por vez: `texto`, `em`, `clima`, e `chapeu`/`chapeu_em` para trocar a frase de cima | 16 letras |
| `marca` | `true` mostra o logo; `marca_em` escolhe a palavra. Use quando a pessoa se apresenta. | |
| `mensagem` | balão de conversa: `texto`, `em`, `icone` | |
| `imagem` | foto de `fotos/` do projeto: `arquivo`, `em`, `ate` | |
| `nota` | lembrete seu; não aparece | |

Ícones: nomes de [lucide.dev/icons](https://lucide.dev/icons), como `coffee`, `timer`, `flame`, `tag`, `heart`.

## Como escrever bem

- **Mostre o que é dito, na hora em que é dito.** Nada de resumo inventado, número que não foi falado ou promessa nova. A esteira recusa número não dito.
- **Primeiro segundo:** já precisa ter gancho na tela. `ja_visiveis` ajuda.
- **Uma ideia por vez.** Cena com lista não precisa de três palavras gigantes. Nem toda cena precisa de peça: só a pessoa e a legenda também descansa a vista.
- **Varie.** Duas cenas seguidas com a mesma estrutura cansam.
- Escolha para `palavras` a que carrega o sentido ("fervendo"), não a de ligação ("também").
- O chapéu mais a palavra devem formar uma frase natural: "A água está / fervendo".
- Mantenha o jeito da pessoa de falar ("teu", "pra").
- Aviso de "fica só 0,3 s na tela": tire a palavra ou junte ideias.
- Texto corrido em minúsculas, maiúscula só no começo e em nomes. O estilo cuida do resto.
