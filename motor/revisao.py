"""Página que o usuário abre no navegador para aprovar a etapa 1: corte, silêncios retirados e plano visual."""
import html, shutil
from comum import *
import marca, midia, roteiro

e = html.escape


def fim_s(p):
    """Segundos de encerramento depois da fala."""
    d = ler(p.obra() / "plan.json", {}); return max(0, d["duration"] - d["voice_end"]) if d else 4


def tempos(R):
    """Um quadro por momento importante de cada cena, com tudo o que a cena traz já na tela."""
    out = []
    for s in R["cenas"]:
        marcos = sorted([x["t"] for x in s["itens"]] + [x["t"] for x in s["palavras"]] + ([s["marca"]] if s["marca"] else []) + ([s["mensagem"]["t"]] if s["mensagem"] else []) + ([s["imagem"]["t"]] if s["imagem"] else []))
        fins = marcos[1:] + [s["t1"]]; t = []
        if s["itens"]:
            u = max(x["t"] for x in s["itens"]); prox = min([m for m in marcos if m > u + .01] + [s["t1"]]); t.append(u + min(.45, (prox - u) * .7))
        for x in s["palavras"]:
            prox = min([m for m in marcos if m > x["t"] + .01] + [s["t1"]]); t.append(x["t"] + min(.5, (prox - x["t"]) * .6))
        if s["marca"]: t.append(s["marca"] + .7)
        if s["mensagem"]: t.append(min(s["mensagem"]["t"] + .5, s["t1"] - .1))
        if s["imagem"]: t.append(s["imagem"]["t"] + .5)
        out.append(sorted({round(min(x, max(s["t1"] - .5, x - .25)), 2) for x in t}) or [round((s["t0"] + s["t1"]) / 2, 2)])
    return out


def gerar(p, erros_pagina=()):
    B, C, R = ler(p.trab / "blocos.json"), ler(p.comum / "corte-medido.json"), roteiro.resolver(p)
    ch, W, q = B["chunks"], R["palavras"], p.aprovar / "quadros"
    asr = ler(p.trab / "palavras-asr.json"); usados = {b for t in C["trechos"] for b in t["blocos"]}; dc = ler(p.f_corte).get("descartes", {}); dif = ler(p.trab / "diferencas.json", [])
    duv = [(w, a) for w, a in zip(W, asr) if a["p"] < .6 or w["word"] != a["word"]]
    fala = " ".join(f'<mark title="{a["p"]:.0%} de confiança; ouvi {e(a["word"])}">{e(w["word"])}</mark>' if (w, a) in duv else e(w["word"]) for w, a in zip(W, asr))
    lin = "".join(f'<tr class="{"" if i in usados else "fora"}"><td>{relogio(c["a"])}</td><td>{e(c["text"])}</td><td>{"fica" if i in usados else "sai: " + e(dc.get(str(i), "não escolhido"))}</td></tr>' for i, c in enumerate(ch))
    falado = sum(ch[b]["b"] - ch[b]["a"] for b in usados); jogado = sum(c["b"] - c["a"] for i, c in enumerate(ch) if i not in usados)
    cenas, E = "", dados_estilo(p.estilo)
    for n, (s, ts) in enumerate(zip(R["cenas"], tempos(R))):
        tem = [f"“{e(t)}”" for t, _ in s["chapeus"] if t] + (["lista: " + e(", ".join(x["texto"] for x in s["itens"]))] if s["itens"] else []) + ["palavra grande: " + e(x["texto"]) for x in s["palavras"]] + (["logo"] if s["marca"] else []) + ([f"mensagem: {e(s['mensagem']['texto'])}"] if s["mensagem"] else []) + ([f"foto: {e(s['imagem']['arquivo'])}"] if s["imagem"] else [])
        fr = " ".join(w["word"] for w in W if s["t0"] - .05 <= w["start"] < s["t1"] - .05)
        im = "".join(f'<figure><img src="quadros/{t:06.2f}.jpg" alt="Quadro em {relogio(t)}"><figcaption>{relogio(t)}</figcaption></figure>' for t in ts if (q / f"{t:06.2f}.jpg").exists())
        if p.estilo == "heditor:nativo": tem = []   # estilo só com legenda: o roteiro não vai para a tela
        cenas += f'<section class="cena"><h3>Cena {n + 1}, {relogio(s["t0"])} a {relogio(s["t1"])}</h3><p class="fala">{e(fr)}</p><p>{"; ".join(tem) or "só a pessoa e a legenda"}</p><div class="fotos">{im}</div></section>'
    escuta = "".join(f"<li><b>{relogio(t['saida'][0])}</b> emenda antes de “{e(' '.join(t['fala'].split()[:4]))}…”{' (corte bem rente à fala)' if max(t['borda_db'][0], C['trechos'][i - 1]['borda_db'][1]) > -26 else ''}</li>" for i, t in enumerate(C["trechos"]) if i)
    dv = "".join(f"<li><b>{relogio(w['start'])}</b> “{e(w['word'])}”" + (f" (a máquina ouviu “{e(a['word'])}”)" if w["word"] != a["word"] else "") + "</li>" for w, a in duv) or "<li>Nenhuma.</li>"
    df = "".join(f"<li><b>{relogio(d['tempo'])}</b> antes do corte: “{e(d['antes'])}”; depois: “{e(d['no_corte'])}”</li>" for d in dif)
    ps = "".join(f"<li><b>{relogio(t)}</b> pausa de {d:.1f} s".replace(".", ",") + "</li>" for t, d in C["pausas_longas"])
    f4 = fim_s(p); m = p.pedido.get("musica") or E["musica"]; tj = ler(p.obra() / "trilha.json", {})
    (p.aprovar / "revisao.html").write_text(f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Revisão: {e(p.nome)}</title><style>
{marca.pagina_css('../../..')}
main{{max-width:980px;margin:0 auto;padding:40px 24px 90px}}h1{{font-size:38px;line-height:1.15;margin:0 0 8px;color:var(--titulo)}}h2{{font-size:26px;margin:52px 0 12px;color:var(--titulo);border-top:2px solid var(--destaque);padding-top:18px}}h3{{font-size:19px;margin:0}}
.topo{{display:grid;grid-template-columns:300px 1fr;gap:36px;align-items:start;margin-top:26px}}video{{width:300px;border-radius:0 48px 0 0;background:var(--tinta)}}.nums{{list-style:none;margin:0;padding:0}}.nums li{{padding:10px 0;border-bottom:1px solid var(--linha)}}.nums b{{font-size:24px}}
mark{{background:var(--marca-texto);color:inherit;padding:0 .15em}}table{{border-collapse:collapse;width:100%;font-size:16px}}td{{padding:7px 10px 7px 0;border-bottom:1px solid var(--linha);vertical-align:top}}td:first-child{{white-space:nowrap}}.fora{{color:var(--apagado)}}.fora td:nth-child(2){{text-decoration:line-through;text-decoration-color:var(--destaque)}}
.cena{{padding:20px 0;border-bottom:1px solid var(--linha)}}.cena p{{margin:4px 0}}.fala{{font-style:italic}}.fotos{{display:flex;gap:12px;overflow-x:auto;padding:12px 0}}figure{{margin:0;flex:none}}figure img{{width:180px;display:block}}figcaption{{font-size:14px}}
@media(max-width:700px){{.topo{{grid-template-columns:1fr}}}}</style></head><body><main>
<h1>Revisão antes do vídeo final</h1><p>Projeto <b>{e(p.nome)}</b>, estilo <b>{e(E['nome'])}</b>, marca: {e(p.marca_txt)}, música: {e(tj.get('nome', 'sem música' if m == 'sem' else str(m)))}. Nada foi finalizado ainda. Assista ao corte, confira as palavras marcadas e os quadros, e responda no Claude com “aprovado” ou com o que quer mudar.</p>
<div class="topo"><video src="previa-do-corte.mp4" controls preload="metadata"></video><div><ul class="nums"><li><b>{relogio(C['original_s'])}</b> no vídeo original</li><li><b>{relogio(C['duracao'])}</b> depois do corte ({f"mais {f4:.0f} s de encerramento" if f4 > .5 else "sem cartela no fim"})</li><li><b>{jogado:.0f} s</b> de falas repetidas ou descartadas</li><li><b>{max(0, C['original_s'] - jogado - C['duracao']):.0f} s</b> de silêncio retirado</li><li><b>{len(C['trechos']) - 1}</b> emendas</li></ul></div></div>
<h2>Fala final</h2><p>{fala}</p><p>As palavras marcadas são as que a transcrição teve dúvida ou que foram corrigidas:</p><ul>{dv}</ul>{f'<p>Diferenças entre a transcrição antes e depois do corte; vale ouvir:</p><ul>{df}</ul>' if df else ''}
<h2>O que ouvir</h2><p>O Claude não ouve o áudio. Confira se nenhuma palavra ficou cortada nestes pontos:</p><ul>{escuta}</ul>{f'<p>Pausas que ficaram:</p><ul>{ps}</ul>' if ps else ''}
<h2>O que aparece na tela</h2>{cenas}
<h2>O que ficou e o que saiu</h2><table>{lin}</table></main></body></html>""")
    return p.aprovar / "revisao.html"
