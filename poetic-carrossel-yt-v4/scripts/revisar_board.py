# -*- coding: utf-8 -*-
"""Revisão final do board antes de mostrar ao dono da skill (v2.7, 08/12/2026).

Junta num passo o que ele apontou card por card no Ferrari: foto mole, colagem estranha, linha estourada.
1. roda o nitidez.py --cfg (lista o que ainda precisa de Flow: MOLE ou FLOW PADRÃO);
2. imprime o JS pro mcp__pencil__execute que tira print de TODOS os cards da linha e mede, em cada frame
   "Linha", se a largura do conteúdo passa da largura do texto (linha estourada).

Uso: py -3 -I revisar_board.py CFG --linha <id da linha "Cards">
Depois de colar o JS: olhar cada print (texto inventado do Flow, borda interna, rosto, corte) e marcar o
09_DOD.md."""
import argparse, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ap = argparse.ArgumentParser(); ap.add_argument("cfg"); ap.add_argument("--linha", required=True)
a = ap.parse_args()
aqui = os.path.dirname(os.path.abspath(__file__))
from comum import carregar
_cfg = carregar(a.cfg)
_neg = sum(c.get("t", "").count("**") for c in _cfg["cards"])
if _neg == 0:
    print("AVISO: nenhum negrito (**) no carrossel.json; o post da V4 sempre tem negrito: marcar e rodar negrito.py", file=sys.stderr)
print("== nitidez ==", file=sys.stderr)
r = subprocess.run([sys.executable, "-I", os.path.join(aqui, "nitidez.py"), "--cfg", a.cfg], capture_output=True, text=True, encoding="utf-8")
pend = [l for l in r.stdout.splitlines() if "<<" in l]
print(r.stdout, file=sys.stderr)
print(f"{len(pend)} foto(s) ainda pedem Flow" if pend else "nitidez OK", file=sys.stderr)
print(f"""const est=[];const cards=[];
Get("{a.linha}",(n,c)=>{{if(c.depth===1&&/^Card /.test(n.name))cards.push(n);}});
cards.forEach(cd=>{{Get(cd.id,(n,c)=>{{if(n.name==="Linha"&&n.type==="frame"){{const kids=(Get(n.id,{{depth:1}}).children||[]);
 const txt=kids.map(k=>k.content||"").join("");if(txt.length>62)est.push(cd.name+": "+txt);}}}});TakeScreenshot(cd.id);}});
Print(est.length?"LINHAS LONGAS (conferir no print se estouraram):\\n"+est.join("\\n"):"nenhuma linha acima de 62 caracteres");""")

# v2.9 (L048): registra a etapa pro etapas.py
from comum import marcar as _m; _m(_cfg, "revisao_board", a.linha)
