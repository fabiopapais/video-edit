"""Página visual com os estilos e as músicas: estilos/catalogo.html."""
import html
from comum import *
import marca, trilha

e = html.escape


def amostra(i):
    """Imagem do estilo: a da marca de quem usa (marca/amostras/) ou a neutra, que vem com a esteira."""
    return next((os.path.relpath(f, ESTILOS) for f in (MARCA / "amostras" / f"{i}.jpg", ESTILOS / i / "amostra.jpg") if f.exists()), None)


def gerar():
    est = "".join(f'<section><h2>{e(d["nome"])} <code>{i}</code></h2><p>{e(d["resumo"])}<br>Bom para: {e(d["bom_para"])}. Música: {e(musica(d["musica"]))}. Marca: {e(MARCAS[d.get("marca", "assinatura")])}.</p>' + (f'<img src="{a}" alt="Capa e três momentos do estilo {e(d["nome"])}">' if (a := amostra(i)) else "") + "</section>" for i, d in estilos().items())
    mus = "".join(f'<tr><td>{m["id"]}</td><td>{e(m["nome"])}</td><td>{e(m["clima"])}</td><td><audio controls preload="none" src="../musicas/arquivos/mixkit-{m["id"]}.mp3"></audio></td></tr>' for m in trilha.catalogo())
    rot = {"pronto": "Saem prontos", "sob-medida": "O Claude desenha para cada vídeo (demora mais)", "material": "Precisam de material seu"}
    hed = "".join(f"<h3>{t}</h3><table>" + "".join(f'<tr><td><b>{e(d["nome"])}</b><br><code>heditor:{i}</code></td><td>{e(d["resumo"])}</td><td>{e(d["bom_para"])}' + (f'<br>Precisa de: {e(d["precisa"])}' if d.get("precisa") else "") + "</td></tr>" for i, d in estilos_heditor().items() if d["situacao"] == s) + "</table>" for s, t in rot.items())
    f = ESTILOS / "catalogo.html"
    f.write_text(f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Estilos e músicas</title><style>
{marca.pagina_css('..')}
main{{max-width:1100px;margin:0 auto;padding:40px 24px 90px}}h1{{font-size:38px;margin:0;color:var(--titulo)}}h2{{font-size:26px;margin:0;color:var(--titulo)}}h3{{font-size:20px;margin:30px 0 6px;color:var(--titulo)}}td{{vertical-align:top}}
section{{padding:30px 0;border-bottom:1px solid var(--linha)}}section img{{width:100%;display:block}}code{{font-size:16px;background:var(--marca-texto);padding:2px 8px}}table{{border-collapse:collapse;width:100%}}td{{padding:8px 12px 8px 0;border-bottom:1px solid var(--linha)}}audio{{height:36px}}
@media(max-width:700px){{section{{overflow-x:auto}}section img{{width:900px;max-width:none}}}}</style></head><body><main>
<h1>Estilos e músicas</h1><p>Diga ao Claude o nome do estilo. Em cada um: a capa e três momentos do vídeo. Qualquer música pode ir com qualquer estilo.</p>{est}
<h2 style="margin-top:44px">Estilos do heditor</h2><p>São do programa que renderiza os vídeos. {'O logo e o @ da marca entram no encerramento, a não ser que você peça sem a marca.' if marca.existe() else 'Sem uma marca configurada, terminam só com a frase final.'}</p>{hed}
<h2 style="margin-top:44px">Músicas</h2><p>Se o som não tocar aqui, a faixa ainda não foi baixada neste computador; ela baixa sozinha quando for usada.</p><table>{mus}</table></main></body></html>""")
    return f


def musica(i):
    return next((f"{m['nome']} ({m['id']})" for m in trilha.catalogo() if str(m["id"]) == str(i)), "sem música")
