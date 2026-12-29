# Sua marca (opcional)

Sem nada aqui, os vídeos saem sem logo, com as cores e letras de cada estilo.

**O jeito fácil:** coloque o logo em `entrada/` e diga ao Claude: "configura a minha marca". Ele pergunta o que faltar e mostra como fica em cada estilo, sem precisar de vídeo.

Só o **nome** é obrigatório. O resto a esteira completa:

| Falta | A esteira |
| --- | --- |
| logo | escreve o nome |
| logo para fundo escuro | clareia o que você deu (precisa ser SVG ou PNG sem fundo) |
| segunda cor, tons claros e escuros | calcula a partir da principal, conferindo a leitura |
| letra | usa a de cada estilo |
| @ | não mostra |

**Para o Claude:** junte de uma vez o que a pessoa tem (nome, o que faz, @, logo, cores) e grave com o comando abaixo. Ele copia os arquivos, que podem estar em `entrada/`, e pode ser repetido para mudar só uma parte. Depois monte dois ou três estilos sobre a pessoa desenhada, olhe o contraste e o logo nos fundos claro e escuro, e mostre as imagens.

```bash
./esteira minha-marca --nome "Café da Serra" --descricao "Cafés especiais" --perfil @cafedaserra \
  --cor "#1f4e79" --destaque "#e4572e" --logo logo.svg     # opcionais: --logo-escuro, --letra
./esteira demonstracao marca-viva
```

## marca.json

Fica nesta pasta. Os caminhos são a partir dela.

```json
{
 "nome": "Sua Marca",
 "descricao": "O que você faz",
 "perfil": "@suamarca",
 "cores": {"principal": "#1f4e79", "destaque": "#e4572e"},
 "letra": {"normal": "fonts/letra.ttf", "italico": "fonts/letra-italico.ttf"},
 "logos": {"horizontal": "logos/logo.svg", "horizontal_fundo_escuro": "logos/logo-branco.svg"},
 "animacao": "video/logo-animado.mp4"
}
```

| Campo | Opções |
| --- | --- |
| `cores` | `principal` e `destaque`. Para mandar em tudo: `claro`, `escura`, `forte` (títulos sobre a clara), `suave`, `sobre_principal`, `sobre_destaque`, `escura2`, `destaque_claro`, `realce` (destaque sobre a escura), `icone` |
| `letra` | `normal`, `italico` (.ttf ou .otf) e, em letras com esse ajuste, `tamanho_optico` |
| `logos` | `horizontal` (comprido), `horizontal_descricao` (com a profissão), `central` (empilhado), `nome`, `simbolo`, `marcador` (sinal das listas), `avatar` (PNG quadrado). As quatro primeiras aceitam `_fundo_escuro` |
| `animacao` | vídeo em pé de 4 s com o logo, sobre a cor `claro`; o logo fica acima do meio |

Também ficam nesta pasta as regras da marca (`REGRAS.md`) e as imagens do catálogo com ela (`amostras/`). Assim, atualizar a esteira nunca mexe no que é seu.
