# -*- coding: utf-8 -*-
"""Monta um post (spec JSON) no destino do config: pen.dev, Figma ou Artlab (destinos/DESTINOS.md). E exporta.

Uso:
  py -3 -I montar.py post <spec.json> [--ancora <id>] [--destino pen|figma|artlab]
      pen    → sync do construtor e os dois execute (POST; depois FINALIZE + AUDIT) pra colar no pen.dev
      figma  → grava o plugin POETIC montar com POST + FINALIZE + AUDIT (uma execução só no Figma)
      artlab → monta (brand book ligado), roda FINALIZE + AUDIT com as medidas reais e imprime a auditoria
  py -3 -I montar.py exportar <board,board...> --pasta "<aprovacao>/<pasta>/_raw" [--estado <COD>] [--destino ...]
      grava <pasta do .pen>/poetic_diagrama/export_map.json e os PNG 1080×1080 (nome = id do Slide)
      figma: o plugin seleciona os Slides e renomeia pro id; exportar a seleção em PNG 1x pra _raw e
             colar o resultado do plugin em: montar.py mapa '<JSON da janela do plugin>'
  py -3 -I montar.py mapa '<JSON>'     (figma) grava o export_map.json a partir do resultado do plugin
Depois: organizar_aprovacao.py "<_raw>" "<pasta>" "<pasta dos specs da série>" (05_EXPORT.md)."""
import argparse, json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
SK = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SK / "scripts")); sys.path.insert(0, str(SK / "destinos"))
import configurar as CF  # noqa: E402
import destino as DS  # noqa: E402

BUILDER = SK / "builder" / "builder_1080.js"
MAPA_JS = """var __m={},__ids=[];__B.forEach(function(b){var cod=null;Get(b,function(n,c){if(c.depth===0)cod=n.name.split(" ")[1];
 if(n.name==="Slide"){__ids.push(n.id);__m[n.id]=[cod,c.parentCtx.node.name];c.skipChildren();}});});
Print("MAPA "+JSON.stringify(__m));"""


def ids_de(out):
    for x in DS.prints_do_resultado(out):
        if x.startswith("IDS "):
            return json.loads(x[4:])
    return None


def post(a):
    P = CF.pastas(); CF.sync()
    spec = Path(a.spec).resolve(); sp = json.loads(spec.read_text(encoding="utf-8")); cod = sp["codigo"]
    dest = a.destino or DS.destino_atual()
    assets = [f"poetic_diagrama/materiais.json={SK / 'builder' / 'materiais.json'}", f"spec.json={spec}"]
    if dest == "pen":
        try:
            rel = spec.relative_to(P["pen_pasta"]).as_posix()
        except ValueError:
            sys.exit(f"o spec tem que estar dentro da pasta do .pen ({P['pen_pasta']}); use novo_post.py")
        anc = a.ancora or "<id do board anterior ou da página>"
        print("pen.dev, execute 1:\n" f'  eval(ReadAsset("poetic_diagrama/builder_1080.js"));var r=POST("{anc}",ReadAsset("{rel}"));Print(r.board,r.row);')
        print("pen.dev, execute 2 (separado):\n" '  eval(ReadAsset("poetic_diagrama/builder_1080.js"));FINALIZE("<board>");Print(AUDIT("<board>"));')
        return
    b = BUILDER.read_text(encoding="utf-8")
    anc = json.dumps(a.ancora) if a.ancora else "Pages()[0].id"
    js1 = spec.with_suffix(".montar.js")
    if dest == "figma":
        js1.write_text(b + f'\nvar __r=POST({anc},ReadAsset("spec.json"));FINALIZE(__r.board);Print("IDS "+JSON.stringify(__r));'
                       'Print("AUDIT "+JSON.stringify(AUDIT(__r.board)));\n', encoding="utf-8")
        DS.rodar_arquivo(js1, estado=cod, assets=assets)
        print("A janela do plugin mostra IDS (board) e AUDIT: a lista do AUDIT tem que vir vazia ([]).")
        return
    js1.write_text(b + f'\nvar __r=POST({anc},ReadAsset("spec.json"));Print("IDS "+JSON.stringify(__r));\n', encoding="utf-8")
    ids = ids_de(DS.rodar_arquivo(js1, estado=cod, assets=assets, marca=True))
    if not ids:
        sys.exit("não veio o IDS do POST")
    js2 = spec.with_suffix(".final.js")
    js2.write_text(b + f'\nFINALIZE("{ids["board"]}");Print("AUDIT "+JSON.stringify(AUDIT("{ids["board"]}")));\n', encoding="utf-8")
    out = DS.rodar_arquivo(js2, estado=cod, assets=assets, marca=True)
    aud = [x for x in DS.prints_do_resultado(out) if x.startswith("AUDIT ")]
    print(f"board {cod}: {ids['board']} (id do estado) · AUDIT {aud[-1][6:] if aud else '?'} (tem que ser [])")


def exportar(a):
    P = CF.pastas(); dest = a.destino or DS.destino_atual(); boards = [x for x in a.boards.split(",") if x]
    if dest == "pen":
        print("pen.dev: ver references/05_EXPORT.md (EXPORT de até 3 boards por execute)"); return
    js = P["specs"] / "_mapa.js"; P["specs"].mkdir(parents=True, exist_ok=True)
    if dest == "figma":
        js.write_text(f"var __B={json.dumps(boards)};\n{MAPA_JS}\nSelecionar(__ids, true);\n", encoding="utf-8")
        DS.rodar_arquivo(js, estado=a.estado or "mapa")
        print(f"Figma: rodar POETIC montar; exportar a seleção em PNG 1x pra {a.pasta}; depois montar.py mapa '<JSON da janela>'")
        return
    js.write_text(f"var __B={json.dumps(boards)};\n{MAPA_JS}\n", encoding="utf-8")
    if not a.estado:
        sys.exit("--estado <COD> (o mesmo do montar.py post)")
    mp = gravar_mapa(DS.rodar_arquivo(js, estado=a.estado))
    DS.exportar_ids(list(mp), a.pasta, estado=a.estado)


def gravar_mapa(txt):
    P = CF.pastas()
    linhas = [x for x in DS.prints_do_resultado(txt) if x.startswith("MAPA ")]
    if not linhas:
        sys.exit("o resultado não tem a linha MAPA")
    mp = json.loads(linhas[-1][5:])
    mp = {k.replace(":", "-"): v for k, v in mp.items()}  # Figma: o arquivo exportado sai com "-" no lugar de ":"
    arq = P["specs"] / "export_map.json"; arq.write_text(json.dumps(mp, ensure_ascii=False), encoding="utf-8")
    print("mapa:", arq, f"({len(mp)} cards)"); return mp


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("post"); p.add_argument("spec"); p.add_argument("--ancora"); p.add_argument("--destino", choices=DS.DESTINOS)
    e = sp.add_parser("exportar"); e.add_argument("boards"); e.add_argument("--pasta", required=True); e.add_argument("--estado")
    e.add_argument("--destino", choices=DS.DESTINOS)
    m = sp.add_parser("mapa"); m.add_argument("json")
    a = ap.parse_args()
    {"post": post, "exportar": exportar, "mapa": lambda a: gravar_mapa(a.json)}[a.cmd](a)
