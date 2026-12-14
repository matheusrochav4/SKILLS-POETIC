# -*- coding: utf-8 -*-
"""Passos 4 e 8. Gera o JS que vai no mcp__pencil__execute (Post YT V4.pen). Cards 1080×1080 (v2.0, P32).

Uso (cada modo num execute SEPARADO: o layout só calcula depois que o execute termina):
  py -3 gerar_build.py CFG --ancora <id>        monta o board (cards quadrados, fonte 34, foto placeholder)
                                                 --ancora nenhum: arquivo novo ou sem board POETIC (põe abaixo do último nó, ou em 0,0)
  py -3 gerar_build.py CFG --medir <linha>      imprime, por card, altura da foto e do texto e a fonte
  py -3 gerar_build.py CFG --ajustar <linha>    baixa a fonte (34 até --fmin 32) só nos cards com foto < 380 px (L017; depois compacta respiros)
                                                (depois: --medir de novo; as alturas vão pro recortar.py)
  py -3 gerar_build.py CFG --sem-foto <linha> --cards 5,9   tira a foto dos cards que nem com 28 px couberam
                                                (o card fica só texto, centralizado; avisar o dono da skill no README)
  py -3 gerar_build.py CFG --trocar <linha> [--prefixo f] [--v 2]   põe as imagens finais
  py -3 gerar_build.py CFG --margens <linha>    aplica a margem atual (comum.MARGEM) num board já montado;
                                                depois: --ajustar, --medir, recortar.py --alturas ... --de auto, --trocar

Regras de design que o build segue: references/00_DESIGN.md.
Cabeçalho: --cabecalho yt (padrão, canal no YouTube: avatar redondo, Roboto, selo do YouTube; nome, @ e
avatar vêm de "canal" no carrossel.json, padrão V4) ou --cabecalho ig (antigo, anel de story).
Capa: título em --titulo-capa px (padrão 70).
CTA (card tweet, 00_DESIGN §7): "cta_destaque": "<trecho>" no card; o último parágrafo do "t" tem que
terminar nesse trecho. O build monta a "CTA linha" (texto Inter 700 36 + caixa #E50915 com o trecho).
Card com "foto": {"cheio": true, ...} = formato antigo (arte inteira sem cabeçalho): não usar mais.
Texto: cada parágrafo é um texto separado (respiro de 24 px em vez de linha em branco); as 2 últimas
palavras de cada parágrafo coladas por NBSP (3 quando termina em " >"); lista com "•" fica num parágrafo."""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comum import carregar, MARGEM as M

ap = argparse.ArgumentParser()
ap.add_argument("cfg")
g = ap.add_mutually_exclusive_group(required=True)
for k in ("ancora", "medir", "ajustar", "trocar", "sem_foto", "margens"):
    g.add_argument("--" + k.replace("_", "-"), dest=k)
ap.add_argument("--cards", default="")
ap.add_argument("--prefixo", default="f")
ap.add_argument("--v", default="")
ap.add_argument("--avatar", default="")  # vazio = canal.avatar do carrossel.json (yt) ou o avatar de story da V4 (ig)
ap.add_argument("--cabecalho", default="yt", choices=["yt", "ig"])  # yt = cabeçalho do canal no YouTube (M41); ig = antigo, anel de story
ap.add_argument("--titulo-capa", dest="titulo_capa", type=int, default=70)  # Muse aprovado: 70 px
ap.add_argument("--min", type=int, default=380)
ap.add_argument("--fmin", type=int, default=32)  # letra mínima do corpo com foto (L019: abaixo disso o dono da skill acha pequeno; quebrar em mais cards)
a = ap.parse_args()
cfg = carregar(a.cfg)

for i, c in enumerate(cfg["cards"], 1):
    for campo in ("h", "t"):
        if "—" in c.get(campo, "") or "–" in c.get(campo, ""):
            sys.exit(f"card {i}: travessão no texto (regra: sem travessão)")

if a.trocar:
    m = {f"Card {n}": f"./images/{cfg['slug']}/{a.prefixo}{n}_{c['foto']['nome']}.jpg" + (f"?v={a.v}" if a.v else "")
         for n, c in enumerate(cfg["cards"], 1) if c.get("foto") and not c["foto"].get("sem_foto")}
    print(f"""const M={json.dumps(m, ensure_ascii=False)};const ids=[];
Get("{a.trocar}",(n,c)=>{{
 if(n.name==="Foto"&&M[c.parentCtx.node.name])Update(n.id,{{fill:{{type:"image",url:M[c.parentCtx.node.name],mode:"cover"}}}});
 if(/^Card \\d+$/.test(n.name)&&c.parentCtx&&c.parentCtx.node.name==="Cards")ids.push(n.id);
}});
Print("cards",ids.join(","));""")
    sys.exit(0)

if a.margens:
    print(f"""const out=[];Get("{a.margens}",(n,c)=>{{if(/^Card \\d+$/.test(n.name)&&c.parentCtx&&c.parentCtx.node.name==="Cards"){{
 let perfil=false;Get(n.id,(m,d)=>{{if(d.depth===1&&m.name==="Perfil")perfil=true;}});
 if(perfil){{Update(n.id,{{padding:[{M},{M},{M},{M}]}});out.push(n.name.replace("Card ",""));}}c.skipChildren();}}}});
Print("margem {M} nos cards",out.join(","));""")
    sys.exit(0)

if a.medir:
    print(f"""const out=[],alt=[];Get("{a.medir}",(n,c)=>{{if(/^Card \\d+$/.test(n.name)&&c.parentCtx&&c.parentCtx.node.name==="Cards"){{
 let foto=null,tx=0,fs=0,perfil=false;Get(n.id,(m,d)=>{{if(m.name==="Perfil")perfil=true;if(m.name==="Foto"&&d.depth===1)foto=Math.round(d.bounds.height);if(m.name==="Texto"&&d.depth===1)tx=Math.round(d.bounds.height);if(m.name==="Corpo"&&!fs)fs=m.fontSize;}});
 if(perfil&&foto!==null)alt.push(foto);out.push(n.name.replace("Card ","")+":"+(perfil?(foto===null?"-":foto):"cheio")+"/"+tx+"/"+fs);c.skipChildren();}}}});
Print("card:foto/texto/fonte",out.join(" "));Print("alturas",alt.join(","));""")
    sys.exit(0)

if a.ajustar:
    print(f"""const MIN={a.min};const FMIN={a.fmin};const log=[];Get("{a.ajustar}",(n,c)=>{{if(/^Card \\d+$/.test(n.name)&&c.parentCtx&&c.parentCtx.node.name==="Cards"){{
 let P=null,T=0,fs=0;const corp=[];Get(n.id,(m,d)=>{{if(m.name==="Foto"&&d.depth===1)P=d.bounds.height;if(m.name==="Texto"&&d.depth===1)T=d.bounds.height;if(m.name==="Corpo"){{corp.push(m.id);fs=m.fontSize;}}}});
 if(P!==null&&P<MIN&&T>0){{const A=P+T;let nf=Math.floor(fs*Math.sqrt(Math.max(0.1,(A-MIN)/T)));nf=Math.max(FMIN,Math.min(fs,nf));if(nf===fs&&fs>FMIN)nf=Math.max(FMIN,fs-2);
  if(fs===FMIN&&nf===FMIN){{Get(n.id,(m,d)=>{{if(d.depth===1&&m.name==="Texto")Update(m.id,{{gap:16}});if(d.depth===1&&m.name==="Respiro topo")Update(m.id,{{height:24}});if(d.depth===1&&m.name==="Respiro foto")Update(m.id,{{height:20}});}});log.push(n.name+" respiros compactados (foto "+Math.round(P)+")");}}
  else{{corp.forEach(id=>Update(id,{{fontSize:nf}}));log.push(n.name+" "+fs+"→"+nf+" (foto "+Math.round(P)+")");}}}}c.skipChildren();}}}});
Print(log.length?log.join(" | "):"nenhum card precisou");""")
    sys.exit(0)

if a.sem_foto:
    alvo = [f"Card {x}" for x in a.cards.split(",") if x]
    print(f"""const A={json.dumps(alvo)};Get("{a.sem_foto}",(n,c)=>{{if(A.includes(n.name)&&c.parentCtx&&c.parentCtx.node.name==="Cards"){{
 Get(n.id,(m,d)=>{{if(d.depth===1&&(m.name==="Foto"||m.name==="Respiro foto"))Delete(m.id);}});Update(n.id,{{justifyContent:"center"}});c.skipChildren();}}}});Print("sem foto:",A.join(","));""")
    sys.exit(0)

D = []
for c in cfg["cards"]:
    f = c.get("foto") or {}
    paras = [p.replace("**", "") for p in c.get("t", "").split("\n\n")]  # "**trecho**" = negrito, aplicado depois pelo negrito.py
    cta = c.get("cta_destaque") or ""
    if cta:  # CTA card tweet (00_DESIGN §7): último parágrafo = linha de ação; o trecho cta_destaque vai na caixa vermelha
        ult = paras.pop()
        if not ult.endswith(cta):
            sys.exit(f"cta_destaque '{cta}' tem que ser o fim do último parágrafo: '{ult}'")
        cta = [ult[: -len(cta)].rstrip(), cta]
    D.append({"h": c.get("h"), "p": paras, "cta": cta, "img": 1 if f and not f.get("cheio") and not f.get("sem_foto") else 0, "cheio": 1 if f.get("cheio") else 0})
canal = cfg.get("canal") or {}
NOME, ARROBA = canal.get("nome", "V4 Company"), canal.get("arroba", "@v4company")
AVATAR = a.avatar or (canal.get("avatar", "./images/perfis/yt_v4company.jpg") if a.cabecalho == "yt" else "./images/_poetic/v4_avatar.jpg")
titulo = cfg.get("titulo_board") or cfg["slug"]
sub = f"{titulo} ({cfg['codigo']}) · {len(D)} cards 1080×1080"
print(f"""const NB=String.fromCharCode(160);
const fix=p=>p.split("\\n").map(l=>{{if(!l.trim())return l;let s=l.replace(/R\\$ /g,"R$"+NB).replace(/(\\d) (milhões|milhão|bilhões|bilhão|mil|reais|anos|meses|dias|pontos|vezes)/g,(m,a,b)=>a+NB+b);const k=l.endsWith(" >")?2:1;for(let j=0;j<k;j++){{const i=s.lastIndexOf(" ");if(i>0)s=s.slice(0,i)+NB+s.slice(i+1);}}return s;}}).join("\\n");
const D={json.dumps(D, ensure_ascii=False)};
const F="Inter";
const ESP={{width:{len(D) * 1140 + 200},height:1400,direction:"bottom",padding:200}};
let pos;if("{a.ancora}"==="nenhum"){{const pg=Pages()[0];const kids=(Get(pg.id,{{depth:1}}).children||[]);pos=kids.length?FindEmptySpace(kids[kids.length-1].id,ESP):{{parentId:pg.id,x:0,y:0}};}}else{{pos=FindEmptySpace("{a.ancora}",ESP);}}
const board=Insert(pos.parentId,{{type:"frame",name:{json.dumps(titulo, ensure_ascii=False)},x:pos.x,y:pos.y,layout:"vertical",gap:48,padding:80,fill:"#E6E6E6"}});
Insert(board,{{type:"text",name:"Titulo board",content:{json.dumps(sub, ensure_ascii=False)},fontFamily:F,fontSize:40,fontWeight:"700",fill:"#111111"}});
const row=Insert(board,{{type:"frame",name:"Cards",gap:60}});
const ids=[];
D.forEach((d,i)=>{{
if(d.cheio){{const cc=Insert(row,{{type:"frame",name:"Card "+(i+1),width:1080,height:1080,fill:"#000000",layout:"vertical",clip:true}});ids.push(cc);
 Insert(cc,{{type:"frame",name:"Foto",width:"fill_container",height:"fill_container",fill:"#2A2A2A"}});return;}}
const card=Insert(row,{{type:"frame",name:"Card "+(i+1),width:1080,height:1080,fill:"#000000",layout:"vertical",padding:[{M},{M},{M},{M}],gap:0,clip:true,justifyContent:d.img?"start":"center"}});
ids.push(card);
const hd=Insert(card,{{type:"frame",name:"Perfil",gap:16,alignItems:"center"}});
if("{a.cabecalho}"==="yt"){{
Insert(hd,{{type:"frame",name:"Avatar foto",width:124,height:124,cornerRadius:62,fill:{{type:"image",url:{json.dumps(AVATAR)},mode:"cover"}}}});
const nc=Insert(hd,{{type:"frame",name:"Nome e arroba",layout:"vertical",gap:6}});
const nr=Insert(nc,{{type:"frame",name:"Linha nome",gap:12,alignItems:"center"}});
Insert(nr,{{type:"text",name:"Nome",content:{json.dumps(NOME, ensure_ascii=False)},fontFamily:"Roboto",fontSize:36,fontWeight:"700",fill:"#FFFFFF"}});
const vb=Insert(nr,{{type:"frame",name:"Selo verificado",width:30,height:30,cornerRadius:15,fill:"#F1F1F1",layout:"vertical",justifyContent:"center",alignItems:"center"}});
Insert(vb,{{type:"text",name:"Selo check",content:"✓",fontFamily:F,fontSize:19,fontWeight:"700",fill:"#0F0F0F"}});
Insert(nc,{{type:"text",name:"Arroba",content:{json.dumps(ARROBA, ensure_ascii=False)},fontFamily:"Roboto",fontSize:26,fontWeight:"500",fill:"#F1F1F1"}});
}}else{{
const av=Insert(hd,{{type:"frame",name:"Avatar",width:124,height:124,cornerRadius:62,fill:{{type:"gradient",gradientType:"linear",rotation:45,colors:[{{color:"#FEDA75",position:0}},{{color:"#FA7E1E",position:0.3}},{{color:"#D62976",position:0.6}},{{color:"#962FBF",position:0.85}},{{color:"#4F5BD5",position:1}}]}},layout:"vertical",justifyContent:"center",alignItems:"center"}});
const av2=Insert(av,{{type:"frame",name:"Avatar fresta",width:114,height:114,cornerRadius:57,fill:"#000000",layout:"vertical",justifyContent:"center",alignItems:"center"}});
Insert(av2,{{type:"frame",name:"Avatar foto",width:106,height:106,cornerRadius:53,fill:{{type:"image",url:{json.dumps(AVATAR)},mode:"cover"}}}});
const nc=Insert(hd,{{type:"frame",name:"Nome e arroba",layout:"vertical",gap:4}});
const nr=Insert(nc,{{type:"frame",name:"Linha nome",gap:8,alignItems:"center"}});
Insert(nr,{{type:"text",name:"Nome",content:"V4 Company",fontFamily:F,fontSize:28,fontWeight:"700",fill:"#FFFFFF"}});
const vb=Insert(nr,{{type:"frame",name:"Selo verificado",width:28,height:28,cornerRadius:14,fill:"#1D9BF0",layout:"vertical",justifyContent:"center",alignItems:"center"}});
Insert(vb,{{type:"text",name:"Selo check",content:"✓",fontFamily:F,fontSize:18,fontWeight:"700",fill:"#FFFFFF"}});
Insert(nc,{{type:"text",name:"Arroba",content:{json.dumps(ARROBA, ensure_ascii=False)},fontFamily:F,fontSize:28,fill:"#838588"}});
}}
Insert(card,{{type:"frame",name:"Respiro topo",width:10,height:40}});
const tb=Insert(card,{{type:"frame",name:"Texto",layout:"vertical",gap:24,width:"fill_container"}});
if(d.h)Insert(tb,{{type:"text",name:"Titulo",content:fix(d.h),fontFamily:F,fontSize:{a.titulo_capa},fontWeight:"700",lineHeight:1.2,fill:"#FFFFFF",textGrowth:"fixed-width",width:"fill_container"}});
const fsz=d.img?34:(d.p.join(" ").length<200?44:36);
d.p.forEach(p=>Insert(tb,{{type:"text",name:"Corpo",content:fix(p),fontFamily:F,fontSize:fsz,lineHeight:1.3,fill:"#F2F2F2",textGrowth:"fixed-width",width:"fill_container"}}));
if(d.cta){{const longo=(d.cta[0].length+d.cta[1].length)>50;const ln=Insert(tb,longo?{{type:"frame",name:"CTA linha",layout:"vertical",gap:10,alignItems:"start"}}:{{type:"frame",name:"CTA linha",gap:12,alignItems:"center"}});
 Insert(ln,{{type:"text",name:"CTA texto",content:d.cta[0],fontFamily:F,fontSize:36,fontWeight:"700",lineHeight:1.2,fill:"#FFFFFF"}});
 const hl=Insert(ln,{{type:"frame",name:"Destaque",layout:"vertical",fill:"#E50915",cornerRadius:12,padding:[4,14,7,14]}});
 Insert(hl,{{type:"text",name:"Destaque texto",content:d.cta[1].replace(/ (\\S+)$/,NB+"$1"),fontFamily:F,fontSize:36,fontWeight:"700",lineHeight:1.2,fill:"#FFFFFF"}});}}
if(d.img){{Insert(card,{{type:"frame",name:"Respiro foto",width:10,height:30}});
Insert(card,{{type:"frame",name:"Foto",width:"fill_container",height:"fill_container",cornerRadius:20,fill:"#2A2A2A"}});}}
}});
Print("board",board,"linha",row,"cards",ids.join(","));""")
