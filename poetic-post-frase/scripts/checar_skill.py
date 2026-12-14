# -*- coding: utf-8 -*-
"""Autoteste da skill POETIC POST FRASE. Rodar depois de qualquer mudança: py -3 -I checar_skill.py
1. scripts compilam; 2. arquivos citados existem; 3. portabilidade (nenhum caminho desta máquina);
4. VERSION bate com o CHANGELOG; 5. SKILL.md sem travessão e com o frontmatter; 6. teste de ponta a ponta do
frase.py num bloco temporário (usar-transcricao, localizar, checar, build, entregar) com config temporário."""
import json, os, py_compile, re, subprocess, sys, tempfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
SK = Path(__file__).resolve().parent.parent
ok = True


def linha(nome, bom, extra=""):
    global ok
    ok &= bool(bom)
    print(("  OK    " if bom else "  FALHA ") + nome + (f"  ({extra})" if extra and not bom else ""))


print("1. scripts")
for f in list((SK / "scripts").glob("*.py")) + list((SK / "junto").rglob("*.py")):
    try:
        py_compile.compile(str(f), doraise=True); linha(f.name + " compila", True)
    except Exception as e:
        linha(f.name + " compila", False, str(e)[:200])

print("2. arquivos")
for f in ["SKILL.md", "VERSION", "CHANGELOG.md", "INSTALAR.md", "assets/fontes/Inter-Regular.ttf",
          "assets/fontes/Inter-Bold.ttf", "junto/roi-transcrever/SKILL.md",
          "junto/roi-cortes-virais/SKILL.md", "junto/roi-cortes-virais/references/regua_100k.md",
          "junto/roi-cortes-virais/vendor/podcastcutter_backend/xml_generator.py",
          "junto/roi-cortes-virais/curadoria/pontuar_potencial.py"] + \
        [f"references/{x}" for x in ("01_MINERACAO.md", "02_REGUA_VIRAL.md", "03_CARD.md", "04_DESCRICAO.md",
                                      "05_ENTREGA.md", "08_LICOES.md", "09_DOD.md", "10_CASOS.md")]:
    linha(f, (SK / f).exists())
sk = (SK / "SKILL.md").read_text(encoding="utf-8")
for ref in sorted(set(re.findall(r"`(\d\d_[A-Z_]+\.md)`", sk))):
    linha(f"SKILL.md cita {ref}", (SK / "references" / ref).exists())

print("3. portabilidade")
proib = ["<pasta do dono da skill>", "<pasta do dono da skill>", "<usuario>", "<pasta de estudos>", "_TOOLS", "<drive>"]
achados = []
for f in [x for x in (SK / "scripts").glob("*.py") if x.name != "checar_skill.py"] + list((SK / "junto").rglob("*.py")) + list((SK / "junto").rglob("*.md")):
    t = f.read_text(encoding="utf-8", errors="ignore")
    achados += [f"{f.name}: {p}" for p in proib if p in t]
linha("nenhum caminho fixo deste computador nos scripts e nas skills de junto/", not achados, "; ".join(achados))

r = subprocess.run([sys.executable, "-I", "-c", "import sys; sys.path.insert(0, sys.argv[1]); import eplib; "
                    "sys.path.insert(0, str(eplib.BACKEND)); import xml_generator, srt_generator, premiere_xml, audio_extractor; "
                    "assert eplib.CURADORIA.exists()", str(SK / "junto" / "roi-cortes-virais" / "scripts")], capture_output=True, text=True)
linha("roi-cortes-virais acha o backend e a curadoria dentro dela", r.returncode == 0, r.stderr[-300:])

print("4. versão")
ver = (SK / "VERSION").read_text().strip()
cl = (SK / "CHANGELOG.md").read_text(encoding="utf-8")
m = re.search(r"^## v?(\d+\.\d+\.\d+)", cl, re.M)
linha(f"VERSION {ver} = 1ª entrada do CHANGELOG", m and m.group(1) == ver, m.group(1) if m else "?")

print("5. SKILL.md")
linha("frontmatter name: poetic-post-frase", sk.startswith("---\nname: poetic-post-frase"))
linha("sem travessão", not re.search("[—–]", sk))
linha("fala do arquivo de erros opcional (erros_md)", "erros_md" in sk)

print("5e. contexto e exemplos")
for _f in ("LEIA_PRIMEIRO.md", "exemplos"):
    linha(f"vai junto: {_f}", (SK / _f).exists() and ((SK / _f).is_file() or any((SK / _f).rglob("*.*"))))
_leia = (SK / "LEIA_PRIMEIRO.md").read_text(encoding="utf-8") if (SK / "LEIA_PRIMEIRO.md").exists() else ""
linha("LEIA_PRIMEIRO.md sem travessão", not re.search("[\u2014\u2013]", _leia))
linha("SKILL.md manda ler o LEIA_PRIMEIRO.md", "LEIA_PRIMEIRO.md" in (SK / "SKILL.md").read_text(encoding="utf-8"))

print("6. ponta a ponta (bloco temporário)")
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp); env = dict(os.environ, POETIC_FRASE_CONFIG=str(tmp / "config.json"), PYTHONIOENCODING="utf-8")
    F = [sys.executable, "-I", str(SK / "scripts" / "frase.py")]
    run = lambda *a: subprocess.run([*a], capture_output=True, text=True, env=env, encoding="utf-8")
    r = run(sys.executable, "-I", str(SK / "scripts" / "configurar.py"), "--instalar", "--trabalho", str(tmp / "w"))
    linha("configurar --instalar", r.returncode == 0, r.stderr[-300:])
    r = run(*F, "novo", "teste", "--nome", "Dener Lippert", "--arroba", "denerlippert", "--evento", "Teste 01/01")
    bj = tmp / "w" / "blocos" / "teste" / "bloco.json"
    linha("novo", bj.exists(), r.stdout[-300:] + r.stderr[-300:])
    tr = tmp / "Transcrição - teste.txt"
    tr.write_text("[00:00:05] Bom dia a todos.\n[00:17:44] O papel do marketing não é fazer posts bonitos, não é fazer uma "
                  "marca bonita. O papel do marketing é usar esses recursos pra entregar mais retorno sobre o capital "
                  "investido.\n[00:23:23] Receita e nada é a mesma coisa. Preciso produzir margem.\n"
                  "[00:30:00] Mídia é carne de vaca, é commodity, qualquer um compra.\n", encoding="utf-8")
    r = run(*F, "usar-transcricao", str(bj), str(tr)); linha("usar-transcricao", r.returncode == 0, r.stderr[-300:])
    d = json.loads(bj.read_text(encoding="utf-8"))
    d["frases"] = [{"normal": "O papel do marketing\nnão é fazer posts bonitos.", "negrito": "É entregar mais retorno\nsobre o capital investido."},
                   {"normal": "Receita e nada\né a mesma coisa.", "negrito": "Preciso produzir margem."},
                   {"normal": "Mídia é carne de vaca,\né commodity,", "negrito": "qualquer um compra."}]
    d["descricao"] = ("Abertura forte.\n\n1. um.\n\n2. dois.\n\n3. três.\n\nFrases do Dener Lippert (@denerlippert) no Teste.")
    bj.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    r = run(*F, "localizar", str(bj)); d = json.loads(bj.read_text(encoding="utf-8"))
    tempos = [f.get("inicio") for f in d["frases"]]
    linha("localizar acha os tempos certos", tempos == ["00:17:44", "00:23:23", "00:30:00"], str(tempos) + r.stderr[-200:])
    r = run(*F, "checar", str(bj)); linha("checar sem erro", r.returncode == 0, r.stdout[-400:])
    r = run(*F, "build", str(bj)); js = list((tmp / "w" / "pen" / "poetic_frase").glob("*.js"))
    linha("build grava o JS", r.returncode == 0 and js, r.stdout[-300:] + r.stderr[-300:])
    if js:
        nd = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(process.argv[1],'utf8'))", str(js[0])],
                            capture_output=True, text=True)
        linha("JS do build é válido (node)", nd.returncode == 0, nd.stderr[-200:])
        sys.path.insert(0, str(SK / "destinos")); import checar_destinos
        checar_destinos.checar(linha, js[0], base=tmp / "w" / "pen")
    r = run(*F, "ids", str(bj), json.dumps({"codigo": "Q99", "board": "b", "descricao": "d", "slides": ["s1", "s2", "s3"]}))
    exp = tmp / "exp"; exp.mkdir()
    from PIL import Image
    for s in ("s1", "s2", "s3"):
        Image.new("RGB", (1080, 1350), "white").save(exp / f"{s}.png")
    r = run(*F, "entregar", str(bj), "--de", str(exp))
    linha("entregar recusa com etapa manual pendente", r.returncode != 0 and "pendentes" in (r.stderr + r.stdout))
    for e in ("leitura", "mineracao", "contexto", "prints_olhados"):
        run(*F, "etapas", str(bj), "--manual", e, "teste")
    r = run(*F, "entregar", str(bj), "--de", str(exp))
    ent = tmp / "w" / "entrega" / "DENER"
    idx = ent / "00 - ONDE ACHAR CADA FRASE.txt"
    linha("entregar: 3 PNGs + índice + transcrição + descrição",
          len(list(ent.glob("*.png"))) == 3 and idx.exists() and (ent / tr.name).exists(), r.stdout[-300:] + r.stderr[-300:])
    if idx.exists():
        linha("índice traz tempo e fala original", "[00:23:23]" in idx.read_text(encoding="utf-8") and "Fala original" in idx.read_text(encoding="utf-8"))
        r = run(*F, "entregar", str(bj), "--de", str(exp))
        linha("entregar de novo não duplica a seção", idx.read_text(encoding="utf-8").count("### BLOCO teste") == 1)

print("RESULTADO:", "SKILL OK" if ok else "SKILL COM FALHA")
sys.exit(0 if ok else 1)
