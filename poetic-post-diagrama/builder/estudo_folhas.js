// POETIC - POST DIAGRAMA · construtor das FOLHAS DE ESTUDO da fonte (pen.dev), no visual das folhas
// "Livro 00" a "Livro 06" do Cientista do Marketing (Post YT V4.pen, x 5600).
// Carregar no execute com:
//   eval(ReadAsset("poetic_diagrama/estudo_folhas.js"));
//   var r=FOLHA("<id da folha anterior ou da página>",ReadAsset("poetic_diagrama/estudo/<fonte>/<NN>.json"));Print(r);
// Três tipos de folha (campo "tipo" do spec, modelo em templates/estudo_exemplo.json):
//   capa     capa da fonte + ficha (como ler, mapa dos capítulos, o que tem aqui, conceitos só em texto)
//   figuras  um cartão por figura: imagem, página, conceito, O QUE MOSTRA, NA FONTE, COMO APROVEITAR
//   pautas   as pautas escolhidas: diagrama + página + afirmação da capa + arco resumido + material rico
// Imagem: caminho RELATIVO ao .pen (ex.: "../estudos/livros/<fonte>/figuras/p020_1.jpeg").
var EF={W:2600,PAD:56,GAP:32,BG:"#E9E9EB",TX:"#141416",AUX:"#4A4A52",CINZA:"#9A9AA0",CORPO:"#33333A",R:"#E50914",PAPEL:"#F4F3F1",
 SANS:"Inter",MONO:"IBM Plex Mono",COND:"IBM Plex Sans Condensed",SERIF:"Playfair Display"};
function EFT(p,o){return Insert(p,Object.assign({type:"text",fontFamily:EF.SANS,fill:EF.TX},o));}
function EFP(p,s,fs,o){o=o||{};return EFT(p,Object.assign({content:s,fontSize:fs,textGrowth:"fixed-width",width:"fill_container",lineHeight:o.lh||1.4,fontWeight:o.fw||"normal",fill:o.c||EF.CORPO},o.x||{}));}
function EFROT(p,s,cor){return EFT(p,{name:"Rotulo",content:s,fontFamily:EF.MONO,fontSize:15,fontWeight:"600",fill:cor||EF.CINZA});}
function EFCAB(F,sp){var cab=Insert(F,{type:"frame",name:"Cabecalho livro",width:"fill_container",layout:"vertical",gap:14});
 var lt=Insert(cab,{type:"frame",name:"Linha titulo",gap:22,alignItems:"center"});
 var selo=Insert(lt,{type:"frame",name:"Selo livro",fill:EF.R,cornerRadius:8,padding:[6,16]});
 EFT(selo,{content:(sp.selo||"LIVRO").toUpperCase(),fontFamily:EF.COND,fontSize:40,fontWeight:"700",fill:"#FFFFFF"});
 EFT(lt,{name:"Codigo",content:sp.codigo,fontFamily:EF.MONO,fontSize:56,fill:EF.CINZA});
 EFT(lt,{name:"Titulo",content:sp.titulo,fontSize:68,fontWeight:"800",letterSpacing:-2});
 if(sp.acento)EFT(lt,{name:"Acento",content:sp.acento,fontFamily:EF.SERIF,fontSize:64,fontStyle:"italic"});
 if(sp.sub)EFP(cab,sp.sub,26,{c:EF.AUX,x:{name:"Sub"}});}
function EFIMG(p,url,h,nome){var box=Insert(p,{type:"frame",name:"Imagem",clip:true,width:"fill_container",height:h,fill:EF.PAPEL,cornerRadius:12,layout:"vertical",padding:16});
 Insert(box,{type:"rectangle",name:nome||"Figura do livro",width:"fill_container",height:h-32,fill:{type:"image",enabled:true,url:url,mode:"contain"}});return box;}
var EFTIPO={};
EFTIPO.capa=function(F,sp){var corpo=Insert(F,{type:"frame",name:"Corpo capa livro",width:"fill_container",gap:40});
 if(sp.capa_img)Insert(corpo,{type:"rectangle",name:"Capa do livro",width:420,height:616,cornerRadius:8,fill:{type:"image",enabled:true,url:sp.capa_img,mode:"cover"}});
 var fi=Insert(corpo,{type:"frame",name:"Ficha livro",width:"fill_container",fill:"#FFFFFF",cornerRadius:20,layout:"vertical",gap:18,padding:36});
 (sp.ficha||[]).forEach(function(b){var cor=b.cor==="vermelho"?EF.R:b.cor==="cinza"?EF.CINZA:EF.TX;
  EFT(fi,{name:"Rotulo ficha",content:b.rot.toUpperCase(),fontFamily:EF.MONO,fontSize:18,fontWeight:"600",fill:cor});
  EFP(fi,b.txt,b.mono?19:22,{c:b.cor==="cinza"?EF.AUX:EF.TX,x:b.mono?{fontFamily:EF.MONO}:{}});});};
EFTIPO.figuras=function(F,sp){var n=sp.por_linha||4,inner=EF.W-2*EF.PAD,w=Math.floor((inner-(n-1)*EF.GAP)/n),row=null;
 sp.figuras.forEach(function(f,i){if(i%n===0)row=Insert(F,{type:"frame",name:"Linha figuras",width:"fill_container",gap:EF.GAP});
  var k=Insert(row,{type:"frame",name:"Figura "+(f.nome||("p"+(f.pagina||i+1))),width:w,fill:"#FFFFFF",cornerRadius:20,layout:"vertical",gap:12,padding:28});
  EFIMG(k,f.img,f.h||300);
  EFT(k,{name:"Local",content:f.local,fontFamily:EF.MONO,fontSize:17,fontWeight:"600",fill:EF.R});
  EFP(k,f.conceito,34,{lh:1.15,fw:"800",c:EF.TX,x:{name:"Conceito",letterSpacing:-1}});
  [["O QUE MOSTRA",f.mostra,EF.CINZA,"normal",EF.CORPO],[sp.rot_fonte||"NO LIVRO",f.fonte,EF.CINZA,"normal",EF.CORPO],["COMO APROVEITAR",f.aproveitar,EF.R,"600",EF.TX]].forEach(function(b){
   if(!b[1])return;EFROT(k,b[0],b[2]);EFP(k,b[1],20,{fw:b[3],c:b[4],x:{name:"Texto"}});});});};
EFTIPO.pautas=function(F,sp){var n=sp.por_linha||2,inner=EF.W-2*EF.PAD,w=Math.floor((inner-(n-1)*EF.GAP)/n),row=null;
 sp.pautas.forEach(function(p,i){if(i%n===0)row=Insert(F,{type:"frame",name:"Linha pautas",width:"fill_container",gap:EF.GAP});
  var k=Insert(row,{type:"frame",name:"Pauta "+(i+1),width:w,fill:"#FFFFFF",cornerRadius:20,gap:28,padding:32});
  var dg=Insert(k,{type:"frame",name:"Diagrama do livro",width:360,height:420,fill:EF.PAPEL,cornerRadius:12,layout:"vertical",padding:14});
  Insert(dg,{type:"rectangle",name:"Figura",width:"fill_container",height:392,fill:{type:"image",enabled:true,url:p.img,mode:"contain"}});
  var tx=Insert(k,{type:"frame",name:"Texto pauta",width:"fill_container",layout:"vertical",gap:10});
  EFT(tx,{name:"Local",content:"PAUTA "+(i+1)+(p.local?" · "+p.local:""),fontFamily:EF.MONO,fontSize:17,fontWeight:"600",fill:EF.R});
  EFP(tx,p.capa,38,{lh:1.15,fw:"800",c:EF.TX,x:{name:"Capa"}});
  (p.arco||[]).forEach(function(l,j){var r=Insert(tx,{type:"frame",name:"Card "+(j+1),width:"fill_container",gap:14});
   EFT(r,{name:"Numero",content:String(j+1),fontFamily:EF.MONO,fontSize:17,fontWeight:"600",fill:EF.CINZA});EFP(r,l,19,{x:{name:"Texto"}});});
  if(p.material){EFROT(tx,"MATERIAL RICO DO CTA",EF.R);EFP(tx,p.material,19,{fw:"600",c:EF.TX,x:{name:"Material"}});}});};
function FOLHA(ancora,specTxt){var sp=JSON.parse(specTxt);if(!EFTIPO[sp.tipo])return "tipo desconhecido: "+sp.tipo;
 var pos=FindEmptySpace(ancora,{width:EF.W,height:2400,direction:"bottom",padding:140});
 var F=Insert(pos.parentId,{type:"frame",name:(sp.selo?sp.selo.charAt(0).toUpperCase()+sp.selo.slice(1).toLowerCase():"Livro")+" "+sp.codigo+" "+sp.titulo,x:pos.x,y:pos.y,width:EF.W,fill:EF.BG,cornerRadius:32,layout:"vertical",gap:40,padding:EF.PAD});
 EFCAB(F,sp);EFTIPO[sp.tipo](F,sp);return F;}
