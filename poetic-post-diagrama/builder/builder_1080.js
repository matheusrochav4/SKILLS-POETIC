// POETIC - POST DIAGRAMA · construtor nativo 1080×1080 (pen.dev). Carregar no execute com:
//   eval(ReadAsset("poetic_diagrama/builder_1080.js"));
// e montar um post com POST(ancoraId, ReadAsset("poetic_diagrama/<serie>/<post>.json")).
// Sistema (arquivo de erros M17-M35, P30, P31): card 1080×1080, margens 80 (área útil 920), título 54 px,
// nada abaixo de 24 px, rótulo centralizado e agrupado com o conteúdo, 1 ideia vermelha por card,
// etiqueta vermelha só em capa/síntese/CTA, escuro #280000 nunca sozinho, números em Fjalla One.
var PD={F:"IBM Plex Sans",FJ:"Fjalla One",MX:80,CW:920,NL:String.fromCharCode(10),NBSP:String.fromCharCode(160)};
var PAL={claro:{bg:"#F2F2F2",tx:"#050505",aux:"#606060",ln:"#050505",ln2:"#0505051F",r:"#E50914",chip:"#280000",chipT:"#FFFFFF",off:"#D4D4D4",offT:"#9C9C9C",card:"#FFFFFF"},
 escuro:{bg:"#280000",tx:"#FFFFFF",aux:"#9C9C9C",ln:"#FFFFFF66",ln2:"#FFFFFF33",r:"#E50914",chip:"#F2F2F2",chipT:"#280000",off:"#FFFFFF33",offT:"#FFFFFF66",card:"#FFFFFF"}};
var C=PAL.claro;
function GL(s){if(typeof s!=="string")return s;return s.split(PD.NL).map(function(p){var i=p.lastIndexOf(" ");return i>0?p.slice(0,i)+PD.NBSP+p.slice(i+1):p;}).join(PD.NL);}
function TX(p,o){return Insert(p,Object.assign({type:"text",fontFamily:PD.F,fill:C.tx},o));}
function PTX(p,s,fs,o){o=o||{};return TX(p,Object.assign({name:o.name||"Texto",content:GL(s),fontSize:fs,lineHeight:o.lh||1.3,textGrowth:"fixed-width",width:o.w||"fill_container",textAlign:o.al||"center",fill:o.c||C.tx,fontWeight:o.fw||"normal"},o.x||{}));}
// segmento: "texto" | {t, b:true(bold, padrão), red:true, tag:true(etiqueta vermelha)}
function LINE(p,segs,fs,o){o=o||{};var row=Insert(p,{type:"frame",name:o.name||"Linha",gap:Math.round(fs*0.26),alignItems:"center",justifyContent:"center"});
 segs.forEach(function(s){if(typeof s==="string"){TX(row,{name:"Texto",content:s,fontSize:fs,fontWeight:o.w||"normal",fill:o.c||C.tx});return;}
  if(s.tag){var f=Insert(row,{type:"frame",name:"Etiqueta",fill:C.r,padding:[Math.round(fs*0.02),Math.round(fs*0.2)]});TX(f,{name:"Etiqueta texto",content:s.t,fontSize:fs,fontWeight:"700",fill:"#FFFFFF"});return;}
  TX(row,{name:"Texto",content:s.t,fontSize:fs,fontFamily:s.fj?PD.FJ:PD.F,fontWeight:s.b===false||s.fj?"normal":"700",fill:s.red?C.r:(s.aux?C.aux:(o.c||C.tx))});});return row;}
function LINES(p,lines,fs,o){o=o||{};var g=Insert(p,{type:"frame",name:o.name||"Linhas",layout:"vertical",alignItems:"center",gap:Math.round(fs*(o.lg||0.16))});lines.forEach(function(l){LINE(g,typeof l==="string"?[l]:l,fs,o);});return g;}
function EYEBROW(p,t){var g=Insert(p,{type:"frame",name:"Rotulo",gap:16,alignItems:"center"});Insert(g,{type:"rectangle",name:"Traco rotulo",width:36,height:5,fill:C.tx});TX(g,{name:"Rotulo texto",content:t.toUpperCase(),fontSize:26,fontWeight:"600",letterSpacing:3.4,fill:C.aux});return g;}
function CHIPS(p,items,o){o=o||{};var row=Insert(p,{type:"frame",name:"Fluxo",gap:14,alignItems:"center"});
 items.forEach(function(it,i){if(i)TX(row,{name:"Seta",content:"→",fontSize:30,fill:C.offT});var st=typeof it==="string"?{t:it}:it;
  var on=st.off?{fill:"#00000000",stroke:C.offT,strokeWidth:2}:st.red?{fill:C.r}:{fill:C.chip};
  var f=Insert(row,Object.assign({type:"frame",name:"Etapa",padding:[10,24],cornerRadius:40},on));TX(f,{name:"Etapa texto",content:st.t,fontSize:30,fontWeight:"600",fill:st.off?C.offT:(st.red?"#FFFFFF":C.chipT)});});return row;}

// ---------- card ----------
function CARD(parent,o){C=o.dark?PAL.escuro:PAL.claro;var bleed=o.tipo==="bloco"&&o.modo==="metade";
 var S=Insert(parent,{type:"frame",name:"Slide",width:1080,height:1080,fill:C.bg,layout:"vertical",padding:[56,0,bleed?0:72,0],clip:true});
 var hd=Insert(S,{type:"frame",name:"Contador",width:"fill_container",height:52,justifyContent:"end",alignItems:"center",gap:18,padding:[0,PD.MX]});
 TX(hd,{name:"Contador texto",content:o.n+" de "+o.total,fontSize:32,fill:C.aux});if(o.n<o.total)TX(hd,{name:"Contador seta",content:"→",fontSize:38,fontWeight:"600",fill:C.tx});
 if(o.title){var tt=Insert(S,{type:"frame",name:"Titulo",width:"fill_container",layout:"vertical",alignItems:"center",padding:[28,PD.MX,0,PD.MX]});LINES(tt,o.title,o.tfs||54,{name:"Titulo linhas",lg:0.12});}
 var body=Insert(S,{type:"frame",name:"Corpo",width:"fill_container",height:"fill_container",layout:"vertical",alignItems:"center",justifyContent:"center",gap:o.gap||36,padding:bleed?[o.title?40:0,0,0,0]:[o.title?48:0,PD.MX,0,PD.MX]});
 return {S:S,body:body};}
function FOOT(S,lines){var ft=Insert(S,{type:"frame",name:"Rodape",width:"fill_container",layout:"vertical",alignItems:"center",gap:8,padding:[28,PD.MX,0,PD.MX]});
 lines.forEach(function(l,i){LINE(ft,typeof l==="string"?[l]:l,i===0?34:30,{c:i===0?C.tx:C.aux});});}

// ---------- tipos ----------
var T={};
T.frase=function(c,o){LINES(c.body,o.linhas,o.fs||68,{lg:0.14});if(o.sub)LINES(c.body,o.sub,o.sfs||40,{c:C.aux});};
T.capa=function(c,o){if(o.desenho)T.diagrama(c,o);};
T.diagrama=function(c,o){var D=Insert(c.body,{type:"frame",name:"Desenho",width:o.w||PD.CW,height:o.h||560,layout:"none"});
 if(o.desenho)(new Function("D","H","C",o.desenho))(D,HD,C);};
T.colunas=function(c,o){var wrap=Insert(c.body,{type:"frame",name:"Colunas",layout:"vertical",width:PD.CW,gap:30});var cs=[o.L,o.R];
 var row=function(nm,al){return Insert(wrap,{type:"frame",name:nm,width:PD.CW,gap:80,alignItems:al||"start"});};
 var cell=function(r,g){return Insert(r,{type:"frame",name:"Celula",layout:"vertical",alignItems:"center",width:"fill_container",gap:g||4});};
 var hr=row("Cabecas");cs.forEach(function(k){var h=cell(hr,4);PTX(h,k.h,38,{fw:"700",name:"Cabeca"});if(k.sub)PTX(h,k.sub,26,{c:C.aux,name:"Sub"});});
 if(cs.some(function(k){return k.bar||k.ic;})){var vr=row("Visual","end");cs.forEach(function(k){var v=cell(vr,0);v&&Update(v,{justifyContent:"end"});
  if(k.bar)k.bar.forEach(function(b){var fc=b[2]==="r"?C.r:b[2]==="md"?"#9C9C9C":b[2]==="off"?C.off:b[2]==="claro"?"#F2F2F2":C.chip;var sg=Insert(v,{type:"frame",name:"Barra",width:180,height:b[1],fill:fc,justifyContent:"center",alignItems:"center"});if(b[0])TX(sg,{name:"Barra texto",content:b[0],fontSize:28,fontWeight:"600",fill:fc==="#F2F2F2"||fc===C.off?"#050505":"#FFFFFF"});});
  if(k.ic)TX(v,{name:"Icone",content:k.ic,fontFamily:k.icf===false?PD.F:PD.FJ,fontSize:k.is||120,fontWeight:k.icf===false?"700":"normal",fill:k.ir?C.r:C.tx});});}
 var n=Math.max((o.L.rows||[]).length,(o.R.rows||[]).length);
 for(var i=0;i<n;i++){var dr=row("Dado par");cs.forEach(function(k){var d=cell(dr,2);var x=(k.rows||[])[i];if(!x)return;PTX(d,x[0],26,{c:C.aux,name:"Dado rotulo"});PTX(d,x[1],36,{fw:"600",c:x[2]?C.r:C.tx,name:"Dado valor",lh:1.25});});}
 if(o.L.big||o.R.big){var br=row("Numeros","end");cs.forEach(function(k){var b=cell(br,0);if(k.bigsub)PTX(b,k.bigsub,26,{c:C.aux});if(k.big)TX(b,{name:"Numero",content:k.big,fontFamily:PD.FJ,fontSize:k.bs||96,fill:k.br?C.r:C.tx});});}
 Insert(wrap,{type:"rectangle",name:"Divisoria",layoutPosition:"absolute",x:PD.CW/2-1,y:0,width:2,height:10,fill:C===PAL.escuro?"#FFFFFF66":"#05050559"});
 return wrap;};
T.bloco=function(c,o){var metade=o.modo==="metade";
 o.secoes.forEach(function(s,i){if(i===1&&!metade)Insert(c.body,{type:"rectangle",name:"Divisoria",width:PD.CW,height:2,fill:C.ln2});
  var dark=metade&&i===1;var prevC=C;if(dark)C=PAL.escuro;
  var sec=Insert(c.body,{type:"frame",name:"Secao",layout:"vertical",width:"fill_container",height:"fill_container",alignItems:"center",justifyContent:"center",gap:28,fill:dark?C.bg:"#00000000",padding:metade?[0,PD.MX]:[0,0]});
  if(s.rot)EYEBROW(sec,s.rot);if(s.chips)CHIPS(sec,s.chips);if(s.big)TX(sec,{name:"Numero",content:s.big,fontFamily:PD.FJ,fontSize:s.bs||130,fill:s.br?C.r:C.tx});
  if(s.linhas)LINES(sec,s.linhas,s.fs||48);if(s.sub)LINES(sec,s.sub,32,{c:C.aux});C=prevC;});
 Update(c.body,{gap:metade?0:40,justifyContent:"start"});};
T.lista=function(c,o){var L=Insert(c.body,{type:"frame",name:"Lista",layout:"vertical",width:PD.CW,gap:0});
 o.itens.forEach(function(it,i){if(i)Insert(L,{type:"rectangle",name:"Linha lista",width:"fill_container",height:2,fill:C.ln2});
  var r=Insert(L,{type:"frame",name:"Item",width:"fill_container",gap:36,alignItems:"center",padding:[o.pad||26,0]});
  TX(r,{name:"Item numero",content:it.n,fontFamily:PD.FJ,fontSize:it.ns||(it.n.length>2?64:80),fill:it.red?C.r:C.tx,textGrowth:"fixed-width",width:o.nw||(it.n.length>2?250:80),textAlign:"left"});
  var tx=Insert(r,{type:"frame",name:"Item texto",layout:"vertical",width:"fill_container",gap:6});PTX(tx,it.t,38,{fw:"700",al:"left",name:"Item titulo"});if(it.d)PTX(tx,it.d,32,{c:C.aux,al:"left",name:"Item desc"});});
 if(o.fim)LINE(c.body,o.fim,34);};
T.fase=function(c,o){var w=Insert(c.body,{type:"frame",name:"Fase",layout:"vertical",width:PD.CW,gap:28});
 var bars=Insert(w,{type:"frame",name:"Segmentos",width:"fill_container",gap:16});var labs=Insert(w,{type:"frame",name:"Segmentos rotulos",width:"fill_container",gap:16});
 for(var i=1;i<=o.total;i++){Insert(bars,{type:"rectangle",name:"Segmento",width:"fill_container",height:16,cornerRadius:8,fill:i===o.ativa?C.r:i<o.ativa?C.chip:C.off});
  TX(labs,{name:"Segmento texto",content:"Fase "+i,fontSize:28,fontWeight:i===o.ativa?"700":"normal",fill:i===o.ativa?C.tx:C.aux,textGrowth:"fixed-width",width:"fill_container",textAlign:"center"});}
 TX(w,{name:"Numero grande",content:String(o.ativa),fontFamily:PD.FJ,fontSize:260,fill:C.tx,lineHeight:1});
 var tx=Insert(w,{type:"frame",name:"Texto fase",layout:"vertical",width:"fill_container",gap:14});EYEBROW(tx,o.rot);PTX(tx,o.texto,40,{al:"left"});if(o.sub)PTX(tx,o.sub,30,{al:"left",c:C.aux});};
T.barras=function(c,o){var w=Insert(c.body,{type:"frame",name:"Barras",layout:"vertical",width:PD.CW,gap:26});
 var lg=Insert(w,{type:"frame",name:"Legenda",width:"fill_container",gap:30,justifyContent:"end"});var cor=["#BDBDBD","#7A7A7A",C.chip];
 o.series.forEach(function(s,i){var it=Insert(lg,{type:"frame",name:"Legenda item",gap:10,alignItems:"center"});Insert(it,{type:"rectangle",name:"Amostra",width:28,height:14,cornerRadius:7,fill:cor[i]});TX(it,{name:"Legenda texto",content:s,fontSize:26,fill:C.aux});});
 o.grupos.forEach(function(g){var G=Insert(w,{type:"frame",name:"Grupo",layout:"vertical",width:"fill_container",gap:12});TX(G,{name:"Grupo titulo",content:g.t,fontSize:32,fontWeight:"700"});
  g.v.forEach(function(v,i){var r=Insert(G,{type:"frame",name:"Barra linha",width:"fill_container",gap:24,alignItems:"center"});var tr=Insert(r,{type:"frame",name:"Trilho",width:"fill_container",height:22,cornerRadius:11,fill:C===PAL.escuro?"#FFFFFF14":"#0505050F",layout:"none"});
   Insert(tr,{type:"rectangle",name:"Valor",x:0,y:0,width:Math.round(760*v/100),height:22,cornerRadius:11,fill:(g.red&&i===g.v.length-1)?C.r:cor[i]});
   TX(r,{name:"Barra numero",content:v+"%",fontFamily:PD.FJ,fontSize:38,fill:(g.red&&i===g.v.length-1)?C.r:C.tx,textGrowth:"fixed-width",width:110,textAlign:"right"});});});};
T.cta=function(c,o){LINES(c.body,o.pergunta,50);var g=Insert(c.body,{type:"frame",name:"Material",layout:"vertical",alignItems:"center",gap:18});
 PTX(g,"Material gratuito:",36,{c:C.aux,w:PD.CW});LINE(g,[{t:o.material.titulo,tag:true}],66);PTX(c.body,"Link no primeiro comentário",34,{c:C.aux,w:PD.CW});};
T.cta_v2=function(c,o){var M=o.material;LINES(c.body,o.pergunta,44);
 var k=Insert(c.body,{type:"frame",name:"Card material",layout:"vertical",width:600,fill:"#FFFFFF",cornerRadius:26,clip:true,stroke:"#0505051A",strokeWidth:2});
 Insert(k,{type:"frame",name:"Capa material",width:600,height:315,fill:{type:"image",url:M.img,mode:"cover"}});
 var inn=Insert(k,{type:"frame",name:"Info",layout:"vertical",width:"fill_container",gap:16,padding:[26,32,26,32]});
 var tg=Insert(inn,{type:"frame",name:"Tags",gap:16,alignItems:"center"});var pill=Insert(tg,{type:"frame",name:"Tag",padding:[6,18],cornerRadius:30,fill:{type:"gradient",gradientType:"linear",rotation:90,colors:[{color:"#E50914",position:0},{color:"#8A0610",position:1}]}});
 TX(pill,{name:"Tag texto",content:M.tag,fontSize:26,fontWeight:"700",fill:"#FFFFFF"});TX(tg,{name:"Tipo",content:M.tipo,fontSize:24,letterSpacing:2,fill:"#9C9C9C"});
 TX(inn,{name:"Titulo material",content:M.titulo,fontSize:38,fontWeight:"700",fill:"#050505"});PTX(inn,M.desc,28,{al:"left",c:"#606060",lh:1.4});
 var ft=Insert(inn,{type:"frame",name:"Pe",width:"fill_container",justifyContent:"space_between",alignItems:"center"});TX(ft,{name:"Tempo",content:M.tempo,fontSize:24,letterSpacing:2,fill:"#9C9C9C"});
 var ar=Insert(ft,{type:"frame",name:"Seta material",width:52,height:52,cornerRadius:26,fill:"#E509141F",justifyContent:"center",alignItems:"center"});TX(ar,{name:"Seta texto",content:"↗",fontSize:30,fontWeight:"700",fill:"#E50914"});
 PTX(c.body,"Link no primeiro comentário",30,{c:C.aux,w:PD.CW});Update(c.body,{gap:26});};

// ---------- helpers de desenho (diagrama livre, coordenadas do frame "Desenho") ----------
var HD={
 rect:function(D,x,y,w,h,f,o){return Insert(D,Object.assign({type:"rectangle",name:"Forma",x:x,y:y,width:w,height:h,fill:f||C.tx},o||{}));},
 dot:function(D,x,y,r,f,o){return Insert(D,Object.assign({type:"ellipse",name:"Ponto",x:x-r,y:y-r,width:2*r,height:2*r,fill:f||C.tx},o||{}));},
 path:function(D,d,vb,o){return Insert(D,Object.assign({type:"path",name:"Traco",x:0,y:0,width:vb[2],height:vb[3],viewBox:vb,geometry:d,fill:"#00000000",stroke:C.tx,strokeWidth:4,strokeLinecap:"round",strokeLinejoin:"round"},o||{}));},
 // rótulo ancorado: al = left | center | right (x é o ponto de âncora), y é o topo
 lbl:function(D,t,x,y,o){o=o||{};var fs=o.fs||30;var w=o.w||Math.max(60,Math.round(String(t).split(PD.NL).reduce(function(a,l){return Math.max(a,l.length);},0)*fs*0.62));var al=o.al||"left";
  return TX(D,{name:"Texto",content:t,fontSize:fs,fontWeight:o.b?"700":"normal",fill:o.c||C.tx,fontFamily:o.fj?PD.FJ:PD.F,textGrowth:"fixed-width",width:w,textAlign:al,lineHeight:1.2,x:al==="left"?x:al==="right"?x-w:x-w/2,y:y});}
};

// ---------- post inteiro ----------
function POST(ancora,specTxt){var sp=JSON.parse(specTxt);var MAT=JSON.parse(ReadAsset("poetic_diagrama/materiais.json"));
 sp.cards.forEach(function(k){if(typeof k.material==="string"){if(!MAT[k.material])throw new Error("material desconhecido: "+k.material);k.material=MAT[k.material];}});
 var total=sp.cards.filter(function(k){return !k.alt;}).length;
 var pos=FindEmptySpace(ancora,{width:14000,height:4400,direction:"bottom",padding:200});
 var bd=Insert(pos.parentId,{type:"frame",name:"Post "+sp.codigo+" · 1080 quadrado",x:pos.x,y:pos.y,layout:"vertical",gap:80,padding:120,fill:"#E6E6E6"});
 Insert(bd,{type:"text",name:"Titulo board",content:sp.codigo+" · "+sp.titulo+" · cards 1080×1080",fontFamily:PD.F,fontSize:64,fontWeight:"700",fill:"#111111"});
 if(sp.sub)Insert(bd,{type:"text",name:"Sub board",content:sp.sub,fontFamily:PD.F,fontSize:32,fill:"#555555",textGrowth:"fixed-width",width:4000});
 var row=Insert(bd,{type:"frame",name:"Laminas",gap:60});var n=0;
 sp.cards.forEach(function(k){if(!k.alt)n++;var w=Insert(row,{type:"frame",name:"Lamina "+(k.alt?n+" V2":n)+" · "+k.rotulo,layout:"vertical",gap:24});
  var c=CARD(w,Object.assign({},k,{n:k.alt?total:n,total:total}));T[k.tipo](c,k);if(k.rodape)FOOT(c.S,k.rodape);C=PAL.claro;
  TX(w,{name:"Rotulo lamina",content:(k.alt?n+" V2":n)+" · "+k.rotulo,fontSize:36,fill:"#555555"});});
 var bot=Insert(bd,{type:"frame",name:"Checagem e descricao",gap:120});
 var ck=Insert(bot,{type:"frame",name:"Checagem",layout:"vertical",gap:18,width:6000,padding:40,fill:"#FFFFFF"});
 TX(ck,{name:"Checagem rotulo",content:"CHECAGEM CONTRA A FONTE",fontSize:30,fontWeight:"700",letterSpacing:3,fill:"#111111"});
 (sp.checagem||[]).forEach(function(s){TX(ck,{name:"Checagem item",content:s,fontSize:30,fill:"#222222",textGrowth:"fixed-width",width:"fill_container",lineHeight:1.4});});
 var ds=Insert(bot,{type:"frame",name:"Descricao "+sp.codigo,layout:"vertical",gap:18,width:2640,padding:40,fill:"#FFFFFF"});
 TX(ds,{name:"Descricao rotulo",content:"DESCRIÇÃO DO POST "+sp.codigo,fontSize:30,fontWeight:"700",letterSpacing:3,fill:"#111111"});
 if(sp.nota_descricao)TX(ds,{name:"Descricao nota",content:sp.nota_descricao,fontSize:26,fill:"#777777",textGrowth:"fixed-width",width:"fill_container"});
 TX(ds,{name:"Descricao",content:sp.descricao||"",fontSize:30,fill:"#222222",textGrowth:"fixed-width",width:"fill_container",lineHeight:1.45});
 return {board:bd,row:row};}

// ---------- acabamento (rodar num execute SEPARADO, depois do layout calculado) ----------
function FINALIZE(board){Get(board,function(n,c){if(n.name==="Colunas"&&n.type==="frame"){var h=c.bounds.height,top=0;Get(n.id,function(q,cc){if(q.name==="Cabecas")top=cc.bounds.height+20;cc.depth>=1&&cc.skipChildren();});
  Get(n.id,function(q,cc){if(q.name==="Divisoria")Update(q.id,{y:top,height:Math.max(10,h-top)});if(cc.depth>=1)cc.skipChildren();});c.skipChildren();}});}
// ---------- auditoria (rodar num execute SEPARADO, depois do FINALIZE) ----------
function AUDIT(board){var out=[];Get(board,function(n,c){if(n.name==="Slide"){var S=n.id;var lab=c.parentCtx.node.name;
  Get(S,function(q,cc){if(cc.depth===0)return;if(q.type!=="text")return;var x=cc.bounds.x,y=cc.bounds.y,p=cc.parentCtx;while(p&&p.depth>0){x+=p.bounds.x;y+=p.bounds.y;p=p.parentCtx;}
   var dark=false;if(q.fontSize<24)out.push(lab+" · fonte "+q.fontSize+" · "+String(q.content).slice(0,24));
   if(q.name!=="Contador texto"&&q.name!=="Contador seta"&&(x<79||x+cc.bounds.width>1001||y+cc.bounds.height>1040))out.push(lab+" · fora da área · "+String(q.content).slice(0,24)+" ("+Math.round(x)+","+Math.round(y)+")");
   if(cc.problems)out.push(lab+" · "+cc.problems+" · "+String(q.content).slice(0,24));});c.skipChildren();}});return out;}

// ---------- export (só com ok do dono da skill) ----------
// boards: ids dos boards "Post CXX · 1080 quadrado"; dir: pasta absoluta de saída (PNG 1080×1080, nome = id do Slide)
// EXPORT em lotes de até 3 boards por execute (10 de uma vez estoura o tempo do pen.dev). juntar=true soma ao mapa do lote anterior.
function EXPORT(boards,dir,juntar){var map={},ids=[];if(juntar){try{map=JSON.parse(ReadAsset("poetic_diagrama/export_map.json"));}catch(e){map={};}}boards.forEach(function(b){var cod=null;Get(b,function(n,c){if(c.depth===0)cod=n.name.split(" ")[1];
  if(n.name==="Slide"){ids.push(n.id);map[n.id]=[cod,c.parentCtx.node.name];c.skipChildren();}});});
 WriteAsset("poetic_diagrama/export_map.json",JSON.stringify(map));Export(ids,"png",dir,{scale:1});return ids.length;}
