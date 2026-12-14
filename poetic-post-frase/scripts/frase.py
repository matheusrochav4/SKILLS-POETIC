# -*- coding: utf-8 -*-
"""POETIC POST FRASE · ferramenta única. Cada palestra vira um BLOCO (pasta com bloco.json, a fonte única).

  py -3 -I frase.py novo <slug> --nome "Dener Lippert" --arroba denerlippert --evento "M&GA Day 05/10" [--avatar <img>]
  py -3 -I frase.py transcrever <bloco.json> <video|audio|pasta> [--falantes N] [--nomes "A,B"] [--mic "LABEL=NOME"]...
        [--titulo "..."] [--idioma pt] [--force]   (usa junto/roi-transcrever/transcrever.py, a skill roi-transcrever que vai junto)
  py -3 -I frase.py usar-transcricao <bloco.json> <arquivo .txt [hh:mm:ss] ou .srt> [--titulo "..."] [--offset hh:mm:ss]
  py -3 -I frase.py localizar <bloco.json>      acha cada frase na transcrição: tempo, fala original, fidelidade
  py -3 -I frase.py checar <bloco.json>         gates: fala achada e fiel, quebra de linha, largura, órfã, descrição
  py -3 -I frase.py build <bloco.json>          JS do bloco + painel de descrição no pen.dev (grava em <pen>/poetic_frase/)
  py -3 -I frase.py ids <bloco.json> '<json>'   grava os ids que o build imprimiu (linha IDS ...)
  py -3 -I frase.py export-js <bloco.json>      JS que exporta um PNG 1080x1350 por frase pra uma pasta temporária
  py -3 -I frase.py entregar <bloco.json> --de <pasta do export>
  py -3 -I frase.py etapas <bloco.json> [--ate mostrar|entregar] [--manual <etapa> "<nota>"]
Detalhes: SKILL.md e references/."""
import argparse, datetime, json, re, shutil, subprocess, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")
import configurar as CF
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "destinos"))
import destino as DS  # pen.dev, Figma ou Artlab (destinos/DESTINOS.md)

SK = Path(__file__).resolve().parent.parent
FONTES = SK / "assets" / "fontes"
CARD = {"w": 1080, "h": 1350, "pad": 96, "fs": 54, "lh": 1.28, "avatar": 124, "gap": 48}
LARG_UTIL = CARD["w"] - 2 * CARD["pad"]


# ------------------------------------------------------------------ util
def agora():
    return datetime.datetime.now().isoformat(timespec="seconds")


def ler(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def gravar(p, d):
    Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def marcar(p, d, etapa, info=""):
    d.setdefault("marcas", {})[etapa] = {"quando": agora(), "info": info}
    gravar(p, d)


def seg(tc):
    h, m, s = [float(x) for x in tc.replace(",", ".").split(":")]
    return h * 3600 + m * 60 + s


def tc(s):
    s = int(round(s)); return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def norm(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Mn")
    return re.findall(r"[a-z0-9]+", t)


def pasta_bloco(bj):
    return Path(bj).resolve().parent


# ------------------------------------------------------------------ transcrição
LINHA = re.compile(r"^\[(\d{2}:\d{2}:\d{2})\]\s*(?:([A-ZÀ-Ý0-9][A-ZÀ-Ý0-9 .'-]{0,30}):\s)?(.*)$")


def ler_transcricao(arq, offset=0.0):
    """Lista de (seg, falante, texto). Aceita o TXT [hh:mm:ss] (padrão ROI) ou SRT."""
    txt = Path(arq).read_text(encoding="utf-8-sig", errors="ignore")
    out = []
    if Path(arq).suffix.lower() == ".srt":
        for bloco in re.split(r"\n\s*\n", txt):
            m = re.search(r"(\d{2}:\d{2}:\d{2}[,.]\d{3})\s*-->", bloco)
            if m:
                corpo = " ".join(l for l in bloco.splitlines()[2:] if l.strip())
                out.append((seg(m.group(1)) + offset, None, corpo))
        return out
    for l in txt.splitlines():
        m = LINHA.match(l.strip())
        if m:
            out.append((seg(m.group(1)) + offset, m.group(2), m.group(3)))
    return out


def registrar_transcricao(bj, d, arq, titulo, origem, offset="00:00:00"):
    dst_dir = pasta_bloco(bj) / "transcricoes"; dst_dir.mkdir(exist_ok=True)
    arq = Path(arq)
    if arq.parent.resolve() != dst_dir.resolve():
        shutil.copy2(arq, dst_dir / arq.name); arq = dst_dir / arq.name
    ts = d.setdefault("transcricoes", [])
    rel = str(arq.relative_to(pasta_bloco(bj))).replace("\\", "/")
    ts[:] = [t for t in ts if t["arquivo"] != rel]
    ts.append({"id": f"t{len(ts) + 1}", "arquivo": rel, "titulo": titulo, "origem": str(origem), "offset": offset})
    n = len(ler_transcricao(arq, seg(offset)))
    marcar(bj, d, "transcricao", f"{len(ts)} transcrição(ões); {n} linhas na última")
    print(f"registrada: {rel} ({n} linhas com tempo)")


# ------------------------------------------------------------------ localizar / fidelidade
def frases_sentencas(linhas):
    sent = []
    for s, fal, t in linhas:
        for p in re.split(r"(?<=[.!?…])\s+", t):
            if p.strip():
                sent.append((s, fal, p.strip()))
    return sent


def localizar_uma(fr, trans, d):
    alvo = norm(fr.get("normal", "") + " " + fr.get("negrito", ""))
    if not alvo:
        return None
    alvo_set = set(alvo); melhor = None
    dica = seg(fr["dica"]) if fr.get("dica") else None
    for t in trans:
        if fr.get("transcricao") and fr["transcricao"] != t["id"]:
            continue
        sent = frases_sentencas(ler_transcricao(pasta_bloco(d["_bj"]) / t["arquivo"], seg(t.get("offset", "00:00:00"))))
        toks = [set(norm(x[2])) for x in sent]
        for i in range(len(sent)):
            if dica is not None and abs(sent[i][0] - dica) > 300:
                continue
            acc = set()
            for j in range(i, min(i + 6, len(sent))):
                acc |= toks[j]
                cov = len(alvo_set & acc) / len(alvo_set)
                chave = (round(cov, 3), -(j - i))
                if melhor is None or chave > melhor[0]:
                    melhor = (chave, t, sent, i, j, cov)
    if not melhor:
        return None
    _, t, sent, i, j, cov = melhor
    span = sent[i:j + 1]
    fala = " ".join(x[2] for x in span)
    novas = [w for w in dict.fromkeys(alvo) if w not in set(norm(fala))]
    return {"transcricao": t["id"], "inicio": tc(span[0][0]), "fim": tc(span[-1][0]) if span[-1][0] != span[0][0] else "",
            "fala_original": fala, "falante": span[0][1], "cobertura": round(cov, 3), "palavras_novas": novas}


def cmd_localizar(bj):
    d = ler(bj); d["_bj"] = str(bj)
    trans = d.get("transcricoes", [])
    if not trans:
        sys.exit("Sem transcrição no bloco (transcrever ou usar-transcricao).")
    for k, fr in enumerate(d.get("frases", []), 1):
        r = localizar_uma(fr, trans, d)
        if not r:
            print(f"{k}. NÃO ACHEI"); continue
        fr.update(r)
        st = status_fidelidade(fr, d)
        print(f"{k}. [{r['inicio']}{'–' + r['fim'] if r['fim'] else ''}] {st}  cobertura {r['cobertura']:.0%}"
              + (f"  novas: {', '.join(r['palavras_novas'])}" if r["palavras_novas"] else ""))
        print(f"    fala: {r['fala_original'][:220]}")
    d.pop("_bj", None)
    marcar(bj, d, "localizacao", f"{len(d.get('frases', []))} frases")


def status_fidelidade(fr, d):
    rot = (d.get("pessoa") or {}).get("rotulo_transcricao")
    if fr.get("falante") and rot and fr["falante"] != rot:
        return f"FALHA (fala de {fr['falante']}, não de {rot})"
    cov, nov = fr.get("cobertura", 0), len(fr.get("palavras_novas", []))
    if cov >= 0.9 and nov <= 2:
        return "OK"
    return "AVISO (ler: card mexeu na fala)" if cov >= 0.7 else "FALHA (card não bate com a fala)"


# ------------------------------------------------------------------ checar
def fonte(peso):
    from PIL import ImageFont
    return ImageFont.truetype(str(FONTES / ("Inter-Bold.ttf" if peso == 700 else "Inter-Regular.ttf")), CARD["fs"])


def cmd_checar(bj, silencioso=False):
    d = ler(bj); erros, avisos = [], []
    frs = d.get("frases", [])
    if len(frs) < 3:
        erros.append(f"só {len(frs)} frase(s); o bloco padrão tem 5")
    fR, fB = fonte(400), fonte(700)
    for k, fr in enumerate(frs, 1):
        txt = fr.get("normal", "") + "\n" + fr.get("negrito", "")
        if re.search("[—–]", txt):
            erros.append(f"frase {k}: travessão")
        if not fr.get("negrito"):
            avisos.append(f"frase {k}: sem trecho em negrito (o fecho que pega)")
        n_lin = 0
        for parte, f in ((fr.get("normal", ""), fR), (fr.get("negrito", ""), fB)):
            for l in [x for x in parte.split("\n") if x.strip()]:
                n_lin += 1
                w = f.getlength(l)
                if w > LARG_UTIL:
                    erros.append(f"frase {k}: linha passa da largura ({w:.0f} > {LARG_UTIL} px): {l!r}")
                if len(l.split()) == 1:
                    erros.append(f"frase {k}: palavra sozinha na linha: {l!r}")
        alt = CARD["avatar"] + CARD["gap"] + n_lin * CARD["fs"] * CARD["lh"]
        if alt > CARD["h"] - 2 * CARD["pad"]:
            erros.append(f"frase {k}: texto não cabe no card ({n_lin} linhas)")
        if not fr.get("fala_original") or not fr.get("inicio"):
            erros.append(f"frase {k}: sem fala original/tempo (rodar localizar)")
        else:
            st = status_fidelidade(fr, d)
            (erros if st.startswith("FALHA") else avisos if st.startswith("AVISO") else []).append(f"frase {k}: {st}")
    desc = d.get("descricao", "")
    if not desc:
        erros.append("sem descrição")
    else:
        p1 = desc.strip().split("\n\n")[0]
        itens = re.findall(r"(?m)^(\d+)\. ", desc)
        if re.search("[—–]", desc):
            erros.append("descrição: travessão")
        if len(p1) > 280:
            avisos.append(f"descrição: abertura com {len(p1)} letras (só ~280 aparecem antes do Ler mais)")
        if not 1200 <= len(desc) <= 2200:
            avisos.append(f"descrição: {len(desc)} caracteres (alvo 1.500 a 2.200)")
        if itens != [str(i) for i in range(1, len(frs) + 1)]:
            erros.append(f"descrição: itens {itens} não seguem 1..{len(frs)} na ordem dos cards")
        ar = (d.get("pessoa") or {}).get("arroba", "")
        if ar and f"@{ar}" not in desc:
            avisos.append(f"descrição: sem @{ar} no crédito")
    if not silencioso:
        for e in erros:
            print("  ERRO ", e)
        for a in avisos:
            print("  AVISO", a)
        print("RESULTADO:", "OK" if not erros else f"{len(erros)} erro(s)", f"· {len(avisos)} aviso(s) pra ler")
    if not erros:
        marcar(bj, d, "checagem", f"{len(avisos)} avisos")
    return erros, avisos


# ------------------------------------------------------------------ pen.dev
SELO_FUNDO = ("M20.396 11c-.018-.646-.215-1.275-.57-1.816-.354-.54-.852-.972-1.438-1.246.223-.607.27-1.264.14-1.897"
              "-.131-.634-.437-1.218-.882-1.687-.47-.445-1.053-.75-1.687-.882-.633-.13-1.29-.083-1.897.14-.273-.587-.704"
              "-1.086-1.245-1.44S11.647 1.62 11 1.604c-.646.017-1.273.213-1.813.568s-.969.854-1.24 1.44c-.608-.223-1.267"
              "-.272-1.902-.14-.635.13-1.22.436-1.69.882-.445.47-.749 1.055-.878 1.688-.13.633-.08 1.29.144 1.896-.587.274"
              "-1.087.705-1.443 1.245-.356.54-.555 1.17-.574 1.817.02.647.218 1.276.574 1.817.356.54.856.972 1.443 1.245"
              "-.224.606-.274 1.263-.144 1.896.13.634.433 1.218.877 1.688.47.443 1.054.747 1.687.878.633.132 1.29.084 1.897"
              "-.136.274.586.705 1.084 1.246 1.439.54.354 1.17.551 1.816.569.647-.016 1.276-.213 1.817-.567s.972-.854 1.245"
              "-1.44c.604.239 1.266.296 1.903.164.636-.132 1.22-.447 1.68-.907.46-.46.776-1.044.908-1.681s.075-1.299-.165"
              "-1.903c.586-.274 1.084-.705 1.439-1.246.354-.54.551-1.17.569-1.816z")
SELO_CHECK = "M9.662 14.85l-3.429-3.428 1.293-1.302 2.072 2.072 4.4-4.794 1.347 1.246z"

JS = r"""
const P = __P__;
const page = (Pages().find(p => p.isActive) || Pages()[0]).id;
const blocos = [], codigos = [];
Get(page, (n, c) => { if (c.depth === 1) { c.skipChildren();
  if (/^Frases · /.test(n.name || "")) blocos.push({ x: n.x, y: n.y, h: c.bounds.height });
  const m = /^Descricao Q(\d+)/.exec(n.name || ""); if (m) codigos.push(+m[1]); } });
const cod = P.codigo || ("Q" + String((codigos.length ? Math.max(...codigos) : 0) + 1).padStart(2, "0"));
let x, y, par = page;
if (blocos.length) { x = Math.min(...blocos.map(b => b.x)); y = Math.max(...blocos.map(b => b.y + b.h)) + 236; }
else { const e = FindEmptySpace(page, { width: 6200, height: 1800, padding: 200 }); x = e.x; y = e.y; par = e.parentId; }
const mk = (pai, spec) => { const { children, ...rest } = spec; const id = Insert(pai, rest); (children || []).forEach(c => mk(id, c)); return id; };
const T = (name, content, o) => ({ type: "text", name, content, fontFamily: "Inter", fill: "#0F1419", ...o });
const board = mk(par, { type: "frame", name: "Frases · " + P.nome + " · " + P.evento, x, y, fill: "#E9E9EB", layout: "vertical", gap: 36, padding: 56, children: [
  { type: "frame", name: "Cabecalho frases", layout: "vertical", gap: 12, children: [
    { type: "frame", name: "Linha titulo", gap: 22, alignItems: "center", children: [
      { type: "frame", name: "Selo frases", fill: "#E50914", cornerRadius: 6, padding: [8, 16], children: [
        { type: "text", name: "Selo codigo", fill: "#FFFFFF", content: cod, fontFamily: "IBM Plex Mono", fontSize: 40 }] },
      T("Titulo frases", "Frases · " + P.nome + " · " + P.evento, { fill: "#141416", fontSize: 64, fontWeight: "700" })] },
    { type: "text", name: "Sub frases", fill: "#6B6B73", content: P.sub, fontFamily: "IBM Plex Mono", fontSize: 22 }] },
  { type: "frame", name: "Cards", gap: 40 }] });
const cards = Get(board, (n) => n.name === "Cards" && n.type === "frame" ? n.id : undefined)[0];
const slides = [];
P.frases.forEach((f, i) => {
  const card = mk(cards, { type: "frame", name: "Card " + (i + 1), layout: "vertical", gap: 14 });
  const s = mk(card, { type: "frame", name: "Slide tweet", clip: true, width: 1080, height: 1350, fill: "#FFFFFF", layout: "vertical", gap: 48, padding: 96, justifyContent: "center", children: [
    { type: "frame", name: "Perfil", gap: 26, alignItems: "center", children: [
      { type: "frame", name: "Avatar", width: 124, height: 124, cornerRadius: 62, fill: { type: "image", enabled: true, url: P.avatar, mode: "cover" } },
      { type: "frame", name: "Identidade", layout: "vertical", gap: 4, children: [
        { type: "frame", name: "Nome e selo", gap: 10, alignItems: "center", children: [
          T("Nome", P.nome, { fontSize: 44, fontWeight: "700" }),
          { type: "frame", name: "Selo verificado", width: 44, height: 44, layout: "none", children: [
            { type: "path", name: "Selo fundo", x: 0, y: 0, width: 44, height: 44, viewBox: [0, 0, 22, 22], fill: "#1D9BF0", geometry: P.selo[0] },
            { type: "path", name: "Selo check", x: 0, y: 0, width: 44, height: 44, viewBox: [0, 0, 22, 22], fill: "#FFFFFF", geometry: P.selo[1] }] }] },
        T("Arroba", "@" + P.arroba, { fill: "#536471", fontSize: 38 })] }] },
    { type: "frame", name: "Frase", width: "fill_container", layout: "vertical", children: [
      ...(f.normal ? [T("Frase linha normal", f.normal, { textGrowth: "fixed-width", width: "fill_container", lineHeight: 1.28, fontSize: 54 })] : []),
      ...(f.negrito ? [T("Frase negrito", f.negrito, { textGrowth: "fixed-width", width: "fill_container", lineHeight: 1.28, fontSize: 54, fontWeight: "700" })] : [])] }] });
  mk(card, { type: "text", name: "Tempo da fala", fill: "#E50914", content: (i + 1) + " · [" + f.inicio + "]", fontFamily: "IBM Plex Mono", fontSize: 26 });
  slides.push(s);
});
let bw = 0; Get(board, (n, c) => { if (n.id === board) bw = c.bounds.width; });
const desc = mk(par, { type: "frame", name: "Descricao " + cod, x: x + bw + 80, y, width: 880, fill: "#FFFFFF", cornerRadius: 18, layout: "vertical", gap: 12, padding: 28, children: [
  { type: "text", name: "Descricao rotulo", fill: "#141416", content: "DESCRIÇÃO DO POST " + cod + " · CARROSSEL DE FRASES", fontFamily: "IBM Plex Mono", fontSize: 17, fontWeight: "600" },
  T("Descricao nota", P.nota, { fill: "#606060", textGrowth: "fixed-width", width: "fill_container", lineHeight: 1.4, fontSize: 13 }),
  T("Descricao", P.descricao, { fill: "#33333A", textGrowth: "fixed-width", width: "fill_container", lineHeight: 1.45, fontSize: 16 })] });
Print("IDS " + JSON.stringify({ codigo: cod, board, descricao: desc, slides }));
TakeScreenshot([board]);
"""


def cmd_build(bj):
    d = ler(bj); P = CF.pastas(CF.ler())
    erros, _ = cmd_checar(bj, silencioso=True)
    if erros:
        print("Antes do build, resolver:"); [print("  ERRO", e) for e in erros]; sys.exit(1)
    pe = d["pessoa"]; ts = {t["id"]: t for t in d.get("transcricoes", [])}
    fontes_txt = " + ".join(dict.fromkeys(ts[f["transcricao"]]["titulo"] for f in d["frases"] if f.get("transcricao") in ts))
    par = {"nome": pe["nome"], "arroba": pe["arroba"], "avatar": pe["avatar"], "evento": d["evento"],
           "codigo": d.get("codigo"), "selo": [SELO_FUNDO, SELO_CHECK],
           "sub": f"Card estilo tweet · 1080×1350 · Transcrição {fontes_txt} · tempo da fala embaixo de cada card",
           "nota": f"{len(d['descricao'])} caracteres (limite do Instagram: 2.200). As primeiras ~280 letras aparecem antes do Ler mais.",
           "descricao": d["descricao"],
           "frases": [{"normal": f.get("normal", ""), "negrito": f.get("negrito", ""), "inicio": f["inicio"]} for f in d["frases"]]}
    js = JS.replace("__P__", json.dumps(par, ensure_ascii=False))
    pasta = P["pen_arquivo"].parent / "poetic_frase"; pasta.mkdir(parents=True, exist_ok=True)
    arq = pasta / f"{d['slug']}.js"; arq.write_text(js, encoding="utf-8")
    print(f"JS gravado: {arq}")
    dest = DS.destino_atual()
    if dest == "pen":
        print(f"No execute do pen.dev (uri do {P['pen_arquivo'].name}):\n  eval(ReadAsset(\"poetic_frase/{arq.name}\"))\n"
              f"Depois: frase.py ids {bj} '<o JSON da linha IDS>'")
        return
    out = DS.rodar_arquivo(arq, estado=d["slug"])
    ids = [x for x in DS.prints_do_resultado(out) if x.startswith("IDS ")]
    if ids:  # Artlab: grava sozinho
        cmd_ids(bj, ids[-1][4:])
    else:    # Figma: a pessoa roda o plugin e cola o resultado
        print(f"Depois de rodar o plugin: frase.py ids {bj} '<o JSON que a janela do plugin mostra>'")


def cmd_ids(bj, js):
    d = ler(bj)
    linhas = [x for x in DS.prints_do_resultado(js) if x.startswith("IDS ")]  # aceita o JSON do plugin do Figma inteiro
    ids = json.loads(linhas[-1][4:] if linhas else js)
    d["pen"] = ids; d["codigo"] = ids.get("codigo") or d.get("codigo")
    marcar(bj, d, "board", f"{ids.get('codigo')} board {ids.get('board')}")
    print("ids gravados:", ids.get("codigo"), ids.get("board"), len(ids.get("slides", [])), "slides")


def cmd_export_js(bj):
    d = ler(bj); sl = (d.get("pen") or {}).get("slides")
    if not sl:
        sys.exit("Sem ids do pen.dev (build + ids).")
    tmp = pasta_bloco(bj) / "_export"; tmp.mkdir(exist_ok=True)
    if DS.destino_atual() == "pen":
        print("No execute do pen.dev:\n" + f'Export({json.dumps(sl)},"png","{tmp.as_posix()}",{{scale:1}})')
    else:
        DS.exportar_ids(sl, tmp, estado=d["slug"])
    print(f"Depois: frase.py entregar {bj} --de \"{tmp}\"")


def onde_achar(d, bj):
    ts = {t["id"]: t for t in d.get("transcricoes", [])}
    L = [f"### BLOCO {d['slug']}", "=" * 78, f"{d['evento'].upper()}  ·  {d['pessoa']['nome']}", "=" * 78, ""]
    for k, f in enumerate(d["frases"], 1):
        t = ts.get(f.get("transcricao"), {})
        card = " ".join((f.get("normal", "") + " " + f.get("negrito", "")).split())
        L += [f"{nome_png(d, k)}", f"  Card: {card}",
              f"  Onde: [{f['inicio']}]" + (f" até [{f['fim']}]" if f.get("fim") else "") + f"  ·  {Path(t.get('arquivo', '?')).name}",
              f"  Fala original: \"{f['fala_original']}\"", ""]
    return "\n".join(L)


CAB = """ONDE ACHAR CADA FRASE
Cards de frase (PNG 1080x1350) e o ponto exato de cada um na transcrição da palestra.

COMO USAR
  - Abra a transcrição indicada e procure (Ctrl+F) o tempo entre colchetes, ex: [00:17:44].
  - O tempo é o do arquivo de vídeo original da palestra (o mesmo da linha da transcrição).
  - "Fala original" é o trecho literal da transcrição; o card às vezes enxuga a frase.

"""


def nome_png(d, k):
    return f"{d['pessoa']['nome']} - {d.get('evento_arquivo') or re.sub(r'[\\/:*?\"<>|]', '-', d['evento'])} - {k:02d}.png"


def pendentes_entrega(d):
    m = d.get("marcas", {})
    falta = [e for e, f, _ in ETAPAS if e not in ("configuracao", "entrega") and e not in m]
    if not (CF.ler() or {}).get("erros_md") and "conferencia_erros" in falta:
        falta.remove("conferencia_erros")
    return falta


def cmd_entregar(bj, de, forcar=False):
    d = ler(bj); P = CF.pastas(CF.ler())
    falta = pendentes_entrega(d)
    if falta and not forcar:
        sys.exit("Etapas pendentes antes de entregar: " + ", ".join(falta) + "\n(manuais: frase.py etapas <bloco> --manual <etapa> \"<nota>\")")
    sl = d["pen"]["slides"]; de = Path(de)
    dst = P["entrega"] / d["pessoa"].get("pasta_entrega", d["pessoa"]["nome"].split()[0].upper())
    dst.mkdir(parents=True, exist_ok=True)
    from PIL import Image
    for k, sid in enumerate(sl, 1):
        f = de / f"{sid}.png"
        if not f.exists():
            f = de / f"{sid.replace(':', '-')}.png"  # Figma: o id tem ":" e o arquivo exportado sai com "-"
        im = Image.open(f).convert("RGB")
        if im.size != (1080, 1350):
            sys.exit(f"{sid}.png com {im.size}, esperado 1080x1350")
        im.save(dst / nome_png(d, k)); print("png:", nome_png(d, k))
    for t in d.get("transcricoes", []):
        src = pasta_bloco(bj) / t["arquivo"]
        shutil.copy2(src, dst / src.name); print("transcrição:", src.name)
    arq = dst / "00 - ONDE ACHAR CADA FRASE.txt"
    sec = onde_achar(d, bj)
    if arq.exists():
        txt = arq.read_text(encoding="utf-8-sig")
        padrao = re.compile(rf"### BLOCO {re.escape(d['slug'])}\n.*?(?=\n### BLOCO |\Z)", re.S)
        txt = padrao.sub(sec.rstrip("\n"), txt) if padrao.search(txt) else txt.rstrip("\n") + "\n\n" + sec
    else:
        txt = CAB + sec
    arq.write_text(txt, encoding="utf-8"); print("índice:", arq.name)
    (dst / f"{d['pessoa']['nome']} - {d.get('evento_arquivo') or d['slug']} - descricao.txt").write_text(d["descricao"], encoding="utf-8")
    marcar(bj, d, "entrega", str(dst)); print("entregue em:", dst)


# ------------------------------------------------------------------ etapas
ETAPAS = [
    ("configuracao", "mostrar", "configurar.py --verificar dá PRONTO neste computador"),
    ("transcricao", "mostrar", "transcrição registrada no bloco (com [hh:mm:ss])"),
    ("leitura", "mostrar", "transcrição lida inteira (manual)"),
    ("mineracao", "mostrar", "frases escolhidas pelo critério (references/01_MINERACAO.md)"),
    ("localizacao", "mostrar", "cada frase achada: tempo + fala original"),
    ("contexto", "mostrar", "contexto de cada fala lido (±1 min): sentido não mudou, não é citação de outro (manual)"),
    ("checagem", "mostrar", "frase.py checar sem erro (avisos lidos)"),
    ("board", "mostrar", "bloco + descrição montados no pen.dev (ids gravados)"),
    ("prints_olhados", "mostrar", "screenshot de cada card olhado (manual)"),
    ("entrega", "entregar", "PNGs + transcrições + ONDE ACHAR + descrição na pasta de entrega (só com ok)"),
    ("conferencia_erros", "entregar", "arquivo de erros conferido, se configurado (manual)"),
]
MANUAIS = {"leitura", "contexto", "prints_olhados", "conferencia_erros", "mineracao"}


def cmd_etapas(bj, ate=None, manual=None):
    d = ler(bj)
    if manual:
        etapa, nota = manual
        if etapa not in MANUAIS:
            sys.exit(f"etapa manual inválida: {etapa} ({', '.join(sorted(MANUAIS))})")
        marcar(bj, d, etapa, nota); d = ler(bj)
    m = d.get("marcas", {})
    if CF.ler() and Path(CF.pastas(CF.ler())["pen_arquivo"]).exists():
        m.setdefault("configuracao", {"info": "config ok"})
    falta = []
    print(f"Etapas · {d['slug']} · {d['pessoa']['nome']} · {d['evento']}")
    for i, (e, fase, txt) in enumerate(ETAPAS, 1):
        ok = e in m
        print(f"{i:2d}. [{'OK' if ok else 'PENDENTE':8}] {e:18} {txt}")
        if not ok and (ate is None or fase == "mostrar" or ate == "entregar"):
            falta.append(e)
    if ate:
        alvo = [e for e, f, _ in ETAPAS if f == "mostrar" or ate == "entregar"]
        falta = [e for e in alvo if e not in m]
        if ate == "entregar":
            falta = [e for e in falta if e != "entrega"]
        print("TUDO OK pra", ate if not falta else f"\nFALTA pra {ate}: {', '.join(falta)}")
        sys.exit(0 if not falta else 1)


# ------------------------------------------------------------------ novo
def cmd_novo(slug, nome, arroba, evento, avatar=None, evento_arquivo=None):
    C = CF.ler()
    if not C:
        sys.exit("Rodar configurar.py --instalar antes.")
    P = CF.pastas(C)
    pasta = P["blocos"] / slug; pasta.mkdir(parents=True, exist_ok=True)
    bj = pasta / "bloco.json"
    if bj.exists():
        sys.exit(f"já existe: {bj}")
    av_rel = f"images/perfis/{arroba}.png"
    src = Path(avatar) if avatar else SK / "assets" / "perfis" / f"{arroba}.png"
    if not avatar and (P["perfis"] / f"{arroba}.png").exists():
        print("avatar já existe (mantido):", P["perfis"] / f"{arroba}.png")
    elif src.exists():
        from PIL import Image
        im = Image.open(src).convert("RGB"); lado = min(im.size)
        im = im.crop(((im.width - lado) // 2, (im.height - lado) // 2, (im.width + lado) // 2, (im.height + lado) // 2)).resize((400, 400))
        P["perfis"].mkdir(parents=True, exist_ok=True); im.save(P["perfis"] / f"{arroba}.png")
        print("avatar:", P["perfis"] / f"{arroba}.png")
    else:
        print(f"FALTA avatar: passar --avatar <imagem> (foto de perfil do canal/Instagram da pessoa). Vai em {av_rel}")
    d = {"slug": slug, "pessoa": {"nome": nome, "arroba": arroba, "avatar": av_rel, "rotulo_transcricao": None,
                                  "pasta_entrega": nome.split()[0].upper()},
         "evento": evento, "evento_arquivo": evento_arquivo or re.sub(r'[\\/:*?"<>|&]', "", evento).replace("  ", " ").replace("/", "-"),
         "codigo": None, "transcricoes": [],
         "frases": [{"normal": "", "negrito": "", "dica": "", "transcricao": ""}],
         "descricao": "", "pen": {}, "marcas": {}}
    gravar(bj, d); print("bloco:", bj)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("novo"); a.add_argument("slug"); a.add_argument("--nome", required=True)
    a.add_argument("--arroba", required=True); a.add_argument("--evento", required=True)
    a.add_argument("--avatar"); a.add_argument("--evento-arquivo")
    a = sp.add_parser("transcrever"); a.add_argument("bloco"); a.add_argument("midia")
    a.add_argument("--falantes", type=int); a.add_argument("--titulo"); a.add_argument("--idioma", default="pt")
    a.add_argument("--nomes"); a.add_argument("--mic", action="append")
    a.add_argument("--force", action="store_true")
    a = sp.add_parser("usar-transcricao"); a.add_argument("bloco"); a.add_argument("arquivo")
    a.add_argument("--titulo"); a.add_argument("--offset", default="00:00:00")
    for c in ("localizar", "checar", "build", "export-js"):
        sp.add_parser(c).add_argument("bloco")
    a = sp.add_parser("ids"); a.add_argument("bloco"); a.add_argument("json")
    a = sp.add_parser("entregar"); a.add_argument("bloco"); a.add_argument("--de", required=True)
    a.add_argument("--forcar", action="store_true", help="só pra teste: entrega mesmo com etapa pendente")
    a = sp.add_parser("etapas"); a.add_argument("bloco"); a.add_argument("--ate", choices=["mostrar", "entregar"])
    a.add_argument("--manual", nargs=2, metavar=("ETAPA", "NOTA"))
    a = ap.parse_args()
    if a.cmd == "novo":
        cmd_novo(a.slug, a.nome, a.arroba, a.evento, a.avatar, a.evento_arquivo)
    elif a.cmd == "transcrever":
        bj = Path(a.bloco); d = ler(bj); out = pasta_bloco(bj) / "transcricoes"; out.mkdir(exist_ok=True)
        cmd = [sys.executable, str(SK / "junto" / "roi-transcrever" / "transcrever.py"), a.midia,
               f"--out={out}", f"--idioma={a.idioma}"]
        if a.titulo: cmd.append(f"--titulo={a.titulo}")
        if a.falantes: cmd.append(f"--falantes={a.falantes}")
        if a.nomes: cmd.append(f"--nomes={a.nomes}")
        for m in a.mic or []: cmd.append(f"--mic={m}")
        if a.force: cmd.append("--force")
        antes = set(out.glob("Transcrição - *.txt"))
        r = subprocess.run(cmd)
        if r.returncode:
            sys.exit(r.returncode)
        novos = sorted(set(out.glob("Transcrição - *.txt")) - antes, key=lambda x: x.stat().st_mtime) or \
            sorted(out.glob("Transcrição - *.txt"), key=lambda x: x.stat().st_mtime)
        dst = novos[-1]
        registrar_transcricao(bj, d, dst, dst.stem.replace("Transcrição - ", ""), a.midia)
    elif a.cmd == "usar-transcricao":
        bj = Path(a.bloco); registrar_transcricao(bj, ler(bj), a.arquivo, a.titulo or Path(a.arquivo).stem, a.arquivo, a.offset)
    elif a.cmd == "localizar":
        cmd_localizar(Path(a.bloco))
    elif a.cmd == "checar":
        sys.exit(1 if cmd_checar(Path(a.bloco))[0] else 0)
    elif a.cmd == "build":
        cmd_build(Path(a.bloco))
    elif a.cmd == "ids":
        cmd_ids(Path(a.bloco), a.json)
    elif a.cmd == "export-js":
        cmd_export_js(Path(a.bloco))
    elif a.cmd == "entregar":
        cmd_entregar(Path(a.bloco), a.de, a.forcar)
    elif a.cmd == "etapas":
        cmd_etapas(Path(a.bloco), a.ate, a.manual)
