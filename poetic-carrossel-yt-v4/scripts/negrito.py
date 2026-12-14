# -*- coding: utf-8 -*-
"""Negrito igual ao do post da V4, num board já montado (passo 8b).

O pen.dev não tem negrito em parte do texto: o estilo vale pro nó inteiro. Então:
  - parágrafo todo entre ** **  -> o nó "Corpo" vira fontWeight 700 (continua quebrando linha sozinho);
  - negrito no meio do parágrafo -> o nó vira "Corpo misto": uma linha por frame horizontal, com os
    trechos normal/negrito lado a lado. A quebra é calculada aqui com a Inter (Regular e Bold medidas
    em escala grande; bate com o pen.dev em ±3 px) na largura do texto (920), com as 2 últimas
    palavras coladas (3 quando termina em " >"), igual ao build.

Marcação no carrossel.json: "**trecho**" dentro de cards[].t (o gerar_build.py ignora os **).

Uso (DEPOIS do --ajustar e do --medir, porque a quebra depende da fonte final de cada card):
  1. no pen.dev:  py -3 negrito.py CFG --dump <linha>     -> cole no execute; grava poetic_carrossel/<slug>_textos.json
  2. py -3 negrito.py CFG --aplicar <linha> [<linha2> ...] -> cole no execute (vale pra cópias do board, ex.: V2
     com outro perfil: o casamento é pelo texto, não pelo id)
Refazer: --ajustar ou --margens depois do negrito exigem rodar o negrito de novo (a quebra muda)."""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar
from pathlib import Path
from PIL import ImageFont

sys.stdout.reconfigure(encoding="utf-8")
from comum import CASCATA as PEN, ASSETS  # v2.10: sem caminho fixo
FONTES = ASSETS / "fontes"  # Inter (SIL OFL 1.1) vai junto com a skill
NB = "\u00a0"
_F = {}


def larg(txt, bold, fs):
    k = bold
    if k not in _F:
        _F[k] = ImageFont.truetype(str(FONTES / ("Inter-Bold.ttf" if bold else "Inter-Regular.ttf")), 1000)
    return _F[k].getlength(txt) * fs / 1000


def norm(s):
    return re.sub(r"\s+", " ", s.replace(NB, " ")).strip()


def segmentos(par):
    """'a **b c** d' -> [(palavra, bold)] por palavra; pontuação colada fica na palavra."""
    out, bold = [], False
    for parte in re.split(r"(\*\*)", par):
        if parte == "**":
            bold = not bold; continue
        for i, w in enumerate(re.split(r"( )", parte)):
            if w and w != " ":
                out.append([w, bold, False])
            elif w == " " and out:
                out[-1][2] = True  # espaço depois desta palavra
    return out


def quebra(linha_logica, fs, W):
    ws = segmentos(linha_logica)
    if not ws:
        return [[]]
    # colar as 2 últimas palavras (3 se termina em ">")
    k = 2 if ws[-1][0] == ">" else 1
    for j in range(k):
        i = len(ws) - 2 - j
        if i >= 0 and ws[i][2]:  # só onde havia espaço ("anos." não vira "anos .")
            ws[i][2] = "nb"
    # trecho em negrito de até 3 palavras não se separa ("o Muse Charm." não deixa o "o" sozinho)
    i = 0
    while i < len(ws):
        if ws[i][1]:
            j = i
            while j + 1 < len(ws) and ws[j + 1][1]:
                j += 1
            if j - i + 1 <= 3:
                for q in range(i, j):
                    if ws[q][2]:
                        ws[q][2] = "nb"
            i = j + 1
        else:
            i += 1
    # tokens inseparáveis = palavras unidas por NBSP
    blocos, cur = [], []
    for w in ws:
        cur.append(w)
        if w[2] is True:  # só quebra onde há espaço comum; sem espaço (pontuação colada) ou NBSP fica junto
            blocos.append(cur); cur = []
    if cur:
        blocos.append(cur)
    def w_bloco(b, com_espaco_antes):
        t = sum(larg(x[0], x[1], fs) for x in b) + sum(larg(" ", x[1], fs) for x in b[:-1])
        return t + (larg(" ", b[0][1], fs) if com_espaco_antes else 0)
    linhas, atual, w_at = [], [], 0
    for b in blocos:
        wb = w_bloco(b, bool(atual))
        if atual and w_at + wb > W:
            linhas.append(atual); atual, w_at = [], 0; wb = w_bloco(b, False)
        atual.extend(b); w_at += wb
    linhas.append(atual)
    return linhas


def runs(linha):
    """palavras de uma linha -> [(texto, bold)] juntando estilos iguais; espaço de fronteira vira NBSP no
    começo do trecho seguinte (o pen.dev não come espaço no fim do texto)."""
    out = []
    for i, (w, b, _) in enumerate(linha):
        # espaço só se havia espaço no texto (pontuação colada ao negrito, "**nada**,", não ganha espaço antes)
        sep = " " if i and linha[i - 1][2] else ""
        if out and out[-1][1] == b:
            out[-1][0] += sep + w
        else:
            out.append([(NB if sep else "") + w, b])
    return [(t.replace(" ", NB) if False else t, b) for t, b in out]


ap = argparse.ArgumentParser()
ap.add_argument("cfg")
ap.add_argument("--dump")
ap.add_argument("--aplicar", nargs="+")
ap.add_argument("--largura", type=int, default=920)
ap.add_argument("--folga", type=int, default=6, help="px de segurança na quebra")
a = ap.parse_args()
cfg = carregar(a.cfg)
slug = cfg["slug"]
arq = f"poetic_carrossel/{slug}_textos.json"

if a.dump:
    print(f"""var out=[];Get("{a.dump}",function(n,c){{if(/^Card \\d+$/.test(n.name)&&c.parentCtx&&c.parentCtx.node.name==="Cards"){{var card=n.name;
 Get(n.id,function(m,d){{if(m.type==="text"&&m.name==="Corpo")out.push({{card:card,fs:m.fontSize,fill:m.fill,c:m.content}});}});c.skipChildren();}}}});
WriteAsset("{arq}",JSON.stringify(out));Print(out.length,"parágrafos");""")
    sys.exit(0)

dump = json.loads((PEN / arq).read_text(encoding="utf-8"))
spec = {}
for n, card in enumerate(cfg["cards"], 1):
    for par in card.get("t", "").split("\n\n"):
        if "**" not in par:
            continue
        plano = norm(par.replace("**", ""))
        alvos = [d for d in dump if d["card"] == f"Card {n}" and norm(d["c"]) == plano]
        if not alvos:
            print(f"// AVISO card {n}: parágrafo não achado no board: {plano[:60]}", file=sys.stderr); continue
        fs = alvos[0]["fs"]
        if par.startswith("**") and par.endswith("**") and par.count("**") == 2:
            spec[plano] = {"modo": "todo"}
            continue
        linhas = []
        for ll in par.split("\n"):
            for l in quebra(ll, fs, a.largura - a.folga):
                linhas.append(runs(l))
        spec[plano] = {"modo": "misto", "fs": fs, "fill": alvos[0]["fill"], "linhas": linhas}
        print(f"// card {n}: {len(linhas)} linhas a {fs}px: {plano[:50]}", file=sys.stderr)

print(f"""const SPEC={json.dumps(spec, ensure_ascii=False)};
const NBc=String.fromCharCode(160);const norm=s=>String(s).split(NBc).join(" ").replace(/\\s+/g," ").trim();
const log=[];
{json.dumps(a.aplicar)}.forEach(row=>{{const alvo=[];
 Get(row,(n,c)=>{{if(n.type==="text"&&n.name==="Corpo"&&SPEC[norm(n.content)])alvo.push({{id:n.id,par:c.parentCtx.node.id,idx:c.index,k:norm(n.content),fs:n.fontSize,lh:n.lineHeight||1.3}});}});
 alvo.forEach(t=>{{const s=SPEC[t.k];
  if(s.modo==="todo"){{Update(t.id,{{fontWeight:"700"}});log.push(row+":todo");return;}}
  const f=Insert(t.par,{{type:"frame",name:"Corpo misto",layout:"vertical",width:"fill_container"}});Move(f,t.par,t.idx);
  s.linhas.forEach(l=>{{const r=Insert(f,{{type:"frame",name:"Linha"}});
   l.forEach(([tx,b])=>Insert(r,{{type:"text",name:b?"Trecho negrito":"Trecho",content:tx,fontFamily:"Inter",fontSize:t.fs,fontWeight:b?"700":"normal",lineHeight:t.lh,fill:s.fill}}));}});
  Delete(t.id);log.push(row+":misto");}});}});
Print(log.length,"parágrafos com negrito",log.join(" "));""")

# v2.9 (L048): registra a etapa pro etapas.py
from comum import marcar as _m; _m(cfg, "negrito", " ".join(a.aplicar or []))
