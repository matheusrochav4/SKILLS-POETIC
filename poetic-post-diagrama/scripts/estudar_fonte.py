# -*- coding: utf-8 -*-
"""Passo 1 da POETIC - POST DIAGRAMA: dissecar a fonte (PDF de livro, ebook, material).

Gera, na pasta do estudo:
  dados/texto_paginas.json   texto de cada página ({"1": "...", ...}), pra buscar e checar número
  figuras/pNNN_k.<ext>       cada imagem do PDF com o nome = página do PDF (logo/vinheta repetida sai)
  paginas/pNNN.png           a página inteira de cada figura, pra ver a figura no contexto
  INDICE_rascunho.md         tabela página | capítulo | arquivo | conceito (a preencher) + páginas
                             com fórmula ou tabela em texto (candidatas a recorte)

Uso:
  py -3 estudar_fonte.py extrair <livro.pdf> <pasta do estudo> [--min 200] [--dpi 110]
  py -3 estudar_fonte.py recortar <livro.pdf> <página> "<texto do início>" [--ate "<texto do fim>"] <saida.png> [--dpi 220]
      recorta fórmula ou tabela que é TEXTO no PDF (não imagem): acha a linha com search_for e
      corta da linha do início até a do fim, na largura do texto.

Regras (ver references/00_ESTUDO.md):
  - página citada = página do PDF (ebook não tem número impresso);
  - figura que é vinheta, logo ou QR fica fora da tabela de conceitos ("outras imagens");
  - o PDF da fonte NUNCA vai em pacote compartilhado."""
import argparse, json, re, sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
try:
    import pymupdf as fitz
except ImportError:
    import fitz  # versões antigas


def capitulos(doc):
    """página do PDF -> título do capítulo (nível 1 do sumário)."""
    toc = [(p, t) for lv, t, p in doc.get_toc() if lv == 1 and p > 0]
    mapa = {}
    for i, (p, t) in enumerate(toc):
        fim = toc[i + 1][0] if i + 1 < len(toc) else doc.page_count + 1
        for q in range(p, fim):
            mapa[q] = t
    return mapa


def extrair(a):
    doc = fitz.open(a.pdf)
    out = Path(a.pasta)
    for sub in ("dados", "figuras", "paginas"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    texto = {str(i + 1): doc[i].get_text() for i in range(doc.page_count)}
    (out / "dados" / "texto_paginas.json").write_text(json.dumps(texto, ensure_ascii=False), encoding="utf-8")

    # imagem que aparece em muitas páginas é vinheta/logo: fica fora
    uso = Counter(x[0] for i in range(doc.page_count) for x in doc[i].get_images(full=True))
    cap = capitulos(doc)
    linhas, salvas = [], 0
    for i in range(doc.page_count):
        pg, k = i + 1, 0
        for img in doc[i].get_images(full=True):
            xref = img[0]
            if uso[xref] > 3:
                continue
            info = doc.extract_image(xref)
            if min(info["width"], info["height"]) < a.min:
                continue
            k += 1
            nome = f"p{pg:03d}_{k}.{info['ext']}"
            (out / "figuras" / nome).write_bytes(info["image"])
            linhas.append((pg, cap.get(pg, ""), nome, info["width"], info["height"]))
            salvas += 1
        if k:
            doc[i].get_pixmap(dpi=a.dpi).save(str(out / "paginas" / f"p{pg:03d}.png"))

    # fórmula/tabela em texto: linhas com "=" ou "÷" ou muitas colunas de número
    cand = []
    for pg, t in texto.items():
        n_eq = len(re.findall(r"[=÷×]", t)) + 2 * len(re.findall(r"^[^=\n]{2,60} = ", t, re.M))
        n_num = len(re.findall(r"R\$\s?\d|\d+%", t))
        if n_eq >= 2 or n_num >= 8:
            cand.append((int(pg), n_eq, n_num))

    md = [f"# {Path(a.pdf).stem} · rascunho do estudo", "",
          "Gerado por estudar_fonte.py. Página = página do PDF. Preencher o conceito de cada figura olhando",
          "`paginas/pNNN.png` (a figura no contexto) e passar as que não são conceito (capa, logo, foto,",
          "QR) para \"Outras imagens\". Depois renomear para INDICE.md.", "",
          "## Figuras", "| pág. | capítulo | arquivo | tamanho | conceito (preencher) |", "|---|---|---|---|---|"]
    md += [f"| {p} | {c} | figuras/{n} | {w}×{h} |  |" for p, c, n, w, h in linhas]
    md += ["", "## Fórmulas e tabelas em texto (candidatas a recorte)",
           "Conferir a página e recortar com `estudar_fonte.py recortar`.", "",
           "| pág. | capítulo | sinais de conta | valores |", "|---|---|---|---|"]
    md += [f"| {p} | {cap.get(p, '')} | {e} | {n} |" for p, e, n in sorted(cand)]
    md += ["", "## Conceitos só em texto", "(listar com página: leis, listas, vieses, modelos sem figura)", "",
           "## Outras imagens (não são conceito)", "", "## Pautas", "(10 pautas: conceito, página, afirmação da capa, material rico)", "",
           "## Armadilhas achadas", "(conta que não fecha, typo, termo trocado: vira CORRIGIDO na checagem)", ""]
    (out / "INDICE_rascunho.md").write_text("\n".join(md), encoding="utf-8")
    print(f"páginas: {doc.page_count} · figuras salvas: {salvas} · candidatas a recorte: {len(cand)}")
    print("ok", out / "INDICE_rascunho.md")


def recortar(a):
    doc = fitz.open(a.pdf)
    page = doc[a.pagina - 1]
    ini = page.search_for(a.inicio)
    if not ini:
        sys.exit(f"não achei \"{a.inicio}\" na página {a.pagina}")
    y0 = ini[0].y0 - 6
    y1 = ini[0].y1 + 6
    if a.ate:
        fim = [r for r in page.search_for(a.ate) if r.y0 >= ini[0].y0]
        if not fim:
            sys.exit(f"não achei \"{a.ate}\" depois do início na página {a.pagina}")
        y1 = fim[0].y1 + 6
    blocos = [b for b in page.get_text("blocks") if b[3] >= y0 and b[1] <= y1]
    x0 = min(b[0] for b in blocos) - 8
    x1 = max(b[2] for b in blocos) + 8
    clip = fitz.Rect(max(0, x0), max(0, y0), min(page.rect.x1, x1), min(page.rect.y1, y1))
    Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
    page.get_pixmap(dpi=a.dpi, clip=clip).save(a.saida)
    print("ok", a.saida, f"(p. {a.pagina}, y {clip.y0:.0f} a {clip.y1:.0f})")


ap = argparse.ArgumentParser()
sp = ap.add_subparsers(dest="cmd", required=True)
e = sp.add_parser("extrair")
e.add_argument("pdf"); e.add_argument("pasta")
e.add_argument("--min", type=int, default=200, help="lado mínimo da imagem em px")
e.add_argument("--dpi", type=int, default=110)
r = sp.add_parser("recortar")
r.add_argument("pdf"); r.add_argument("pagina", type=int); r.add_argument("inicio")
r.add_argument("saida"); r.add_argument("--ate"); r.add_argument("--dpi", type=int, default=220)
a = ap.parse_args()
extrair(a) if a.cmd == "extrair" else recortar(a)
