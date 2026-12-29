"""Vitral: trailer épico, vidro verde iluminado, letras de metal. Clima de filme, sem nada de nenhuma franquia."""
ID, PESO, ITALICO, CAIXA = "vitral", 900, False, True
CONTORNO, PILULA = "#03140b", ("#03140b", "#6dffa5")
FUNDOS = {"normal": ["vitral-verde.jpg"], "alerta": ["vitral-rubro.jpg"], "destaque": ["vitral-luz.jpg"]}
LOGO_PLACA, CARTAO_ENTRA, SOM_ITEM = "logo-horizontal-escuro.svg", "scale:1.2", "pop"
CSS = """
#bg{background:#020806}
#pessoa{filter:contrast(1.06) brightness(.94)}
.chapeu{color:#eafff0;letter-spacing:.02em;text-shadow:0 0 6px #02140b,0 3px 10px #02140b,0 0 26px #02140b}
.titulo{font-weight:900;letter-spacing:.005em;filter:drop-shadow(0 5px 0 #02140b) drop-shadow(0 0 16px rgba(2,20,11,.95))}
.titulo span{background:linear-gradient(180deg,#ffffff 22%,#c9f7d6 46%,#5fdc93 60%,#e9fff0 78%);-webkit-background-clip:text;background-clip:text;color:transparent}
.titulo.alerta span{background-image:linear-gradient(180deg,#fff 22%,#ffd9cf 46%,#ff7a63 60%,#fff0ea 78%)}
.cartao{color:#f2fff6;background:linear-gradient(160deg,#0f6b3f,#052a1a 75%);clip-path:polygon(0 14%,11% 0,100% 5%,96% 88%,86% 100%,4% 94%)}
.cartao.k1{clip-path:polygon(4% 4%,92% 0,100% 16%,97% 100%,10% 95%,0 82%)}.cartao.k2{clip-path:polygon(0 8%,88% 0,100% 12%,100% 90%,90% 100%,6% 96%)}
.cartao svg{color:#8dffb8}
.cartao.nao{background:linear-gradient(160deg,#a51f28,#3a070e 75%)}.cartao.nao svg{color:#ffd0c4}
.cartao.off{background:#04140d;color:#a9c9b6}.cartao.off svg{color:#5d8a71}
.brasa{position:absolute;width:7px;height:7px;border-radius:50%;background:#b6ffcf;z-index:3;opacity:0}
#clarao{position:absolute;inset:0;z-index:3;opacity:0;background:radial-gradient(circle at 45% 40%,#eafff0 0,rgba(110,255,165,.75) 26%,rgba(20,120,70,0) 68%)}
#pe{background:linear-gradient(180deg,rgba(2,8,6,0),rgba(2,8,6,.45) 30%,rgba(2,8,6,.62) 60%,#020806 100%)}
.placa{background:#04190f;clip-path:polygon(0 10%,5% 0,97% 4%,100% 90%,94% 100%,3% 96%)}.placa img{width:640px}
.msg{background:#6dffa5;color:#03140b;clip-path:polygon(0 12%,4% 0,98% 6%,100% 86%,95% 100%,2% 94%)}
"""


def troca(r, novo, t, clima):
    f = {"normal": .4, "alerta": .8, "destaque": .9}[clima]
    r.js.append(f'tl.fromTo("#clarao",{{opacity:{f}}},{{opacity:0,duration:.5,ease:"power2.out",immediateRender:false}},{t:.3f});')
    r.som("bass_impact", t, -14 if clima == "normal" else -6, .6)


def enfeites(r):
    r.html.append('<div id="clarao"></div>')
    for n in range(26):   # fagulhas subindo
        x, t, d = (n * 397) % 1040 + 20, (n * 1.71) % 6, 5 + n % 4
        r.html.append(f'<i class="brasa" id="b{n}" style="left:{x}px;top:1700px"></i>')
        r.js.append(f'tl.fromTo("#b{n}",{{y:0,x:0,opacity:.85}},{{y:-1650,x:{(n % 5 - 2) * 40},opacity:0,duration:{d},ease:"none",repeat:{max(0, int((r.ve - t) // d) - 1)},immediateRender:false}},{t:.2f});')


def final(r, frase, perfil):
    for s, t in (("#f1", .1), ("#f2", 1.0), ("#f3", 1.5)): r.entra(s, r.ve + t, "scale:1.08", .45)
    r.som("bass_impact", r.ve + .05, -8, .9)
    _, px = r.cabe(r.R["final"]["frase"], 900, 80, 40, 800, 1)
    return ('<img class="f" src="assets/vitral-luz.jpg" alt=""><div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 42%,rgba(2,8,6,.9) 18%,rgba(2,8,6,.6) 80%)"></div>'
            f'<div class="c" id="f1" style="top:480px"><img src="assets/logo-central-escuro.svg" alt="{r.alt}" style="width:760px"></div>'
            f'<div class="c" id="f2" style="top:1050px;font-size:{px}px;font-weight:800;color:#eafff0">{frase}</div>'
            f'<div class="c" id="f3" style="top:1210px"><span style="display:inline-block;padding:20px 50px 26px;background:#6dffa5;color:#03140b;font-size:50px;font-weight:700;letter-spacing:.03em;clip-path:polygon(0 12%,5% 0,97% 6%,100% 86%,94% 100%,3% 94%)">{perfil}</span></div>')
