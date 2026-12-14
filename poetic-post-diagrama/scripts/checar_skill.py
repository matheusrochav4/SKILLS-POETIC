# -*- coding: utf-8 -*-
"""AUTOTESTE da skill POETIC - POST DIAGRAMA. Rodar depois de mexer no builder, num script ou numa
referência, e antes de subir a versão.

Uso: py -3 checar_skill.py
Confere:
  1. todos os .py compilam; builder_1080.js é JS válido; materiais.json é JSON válido com os campos certos
  2. todo tipo de card que o validador aceita existe no builder (T.<tipo>) e vice-versa
  3. o validador reprova o exemplo de formatos (de propósito: falta curiosidade e descrição) e aprova
     um post completo gerado pelo novo_post + preenchimento mínimo
  4. a cópia do builder ao lado do .pen (do config deste computador) é igual à da skill (senão: sync_builder.py)
  5. SKILL.md e referências: sem travessão, falam do arquivo de erros opcional (erros_md), todo script citado existe
  5b. portabilidade: nenhum caminho fixo deste computador fora de artlab/casos, 08_LICOES e 10_CASOS; o que precisa vai junto
  5c. ponta a ponta num config temporário: --instalar, --verificar, novo_post, sync
  6. VERSION = primeira entrada do CHANGELOG"""
import json, os, py_compile, re, subprocess, sys, tempfile
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
SK = Path(__file__).resolve().parent.parent
SC = SK / "scripts"
sys.path.insert(0, str(SC))
from configurar import pastas, ARQ
PEN = pastas()["specs"]
ok_total = True


def item(nome, ok, det=""):
    global ok_total
    ok_total &= bool(ok)
    print(("  OK   " if ok else "  FALHA") + f" {nome}" + (f"  → {det}" if det else ""))


print("1. sintaxe")
for f in sorted(SC.glob("*.py")):
    try:
        py_compile.compile(str(f), doraise=True); item(f.name, True)
    except py_compile.PyCompileError as e:
        item(f.name, False, str(e).splitlines()[-1])
b = SK / "builder" / "builder_1080.js"
r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(process.argv[1],'utf8'))", str(b)], capture_output=True, text=True)
item("builder_1080.js", r.returncode == 0, r.stderr.strip()[:200])
e = SK / "builder" / "estudo_folhas.js"
r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(process.argv[1],'utf8'))", str(e)], capture_output=True, text=True)
item("estudo_folhas.js", r.returncode == 0, r.stderr.strip()[:200])
tipos_folha = set(re.findall(r"^EFTIPO\.(\w+)=function", e.read_text(encoding="utf-8"), re.M))
for t_ in sorted((SK / "templates").glob("estudo_exemplo_*.json")):
    try:
        js = json.loads(t_.read_text(encoding="utf-8"))
        item(t_.name, js.get("tipo") in tipos_folha, f"tipo {js.get('tipo')} fora de {sorted(tipos_folha)}")
    except Exception as ex:
        item(t_.name, False, str(ex)[:120])
mats = json.loads((SK / "builder" / "materiais.json").read_text(encoding="utf-8"))
falta = [k for k, v in mats.items() if not all(c in v for c in ("titulo", "tag", "tipo", "tempo", "img", "desc"))]
item(f"materiais.json ({len(mats)} materiais)", not falta, ", ".join(falta))

print("2. tipos")
src = b.read_text(encoding="utf-8")
no_builder = set(re.findall(r"^T\.(\w+)=function", src, re.M))
val = (SC / "validar_post.py").read_text(encoding="utf-8")
no_val = set(re.findall(r'"(\w+)": \[', val.split("REQ = {", 1)[1].split("}", 1)[0]))
item("validador x builder", no_builder == no_val, f"builder {sorted(no_builder)} | validador {sorted(no_val)}")

print("3. validador")
r = subprocess.run([sys.executable, SC / "validar_post.py", SK / "templates" / "post_exemplo.json"], capture_output=True, text=True, encoding="utf-8")
item("reprova o exemplo de formatos", r.returncode == 1 and "curiosidade" in r.stdout)
with tempfile.TemporaryDirectory() as tmp:
    sp = json.loads((SK / "templates" / "post_exemplo.json").read_text(encoding="utf-8"))
    sp["cards"][1]["rotulo"] = "curiosidade"
    sp["descricao"] = "Texto completo de descrição. " * 20
    p = Path(tmp) / "ok.json"; p.write_text(json.dumps(sp, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([sys.executable, SC / "validar_post.py", p], capture_output=True, text=True, encoding="utf-8")
    item("aprova um post completo", r.returncode == 0, r.stdout.strip()[-300:])

print(f"4. cópia ao lado do .pen ({PEN})")
for f in ("builder_1080.js", "materiais.json", "estudo_folhas.js"):
    c = PEN / f
    item(f, c.exists() and c.read_bytes() == (SK / "builder" / f).read_bytes(), "rodar scripts/sync_builder.py")
for f in sorted((SK / "templates").glob("estudo_exemplo_*.json")):
    c = PEN / "estudo" / "exemplo" / f.name
    item(f.name, c.exists() and c.read_bytes() == f.read_bytes(), "rodar scripts/sync_builder.py")

print("5. documentação")
docs = [SK / "SKILL.md", *sorted((SK / "references").glob("*.md"))]
for d in docs:
    item(f"{d.name} sem travessão", not re.search("[\u2014\u2013]", d.read_text(encoding="utf-8")))
item("SKILL.md fala do arquivo de erros opcional (erros_md)", "erros_md" in (SK / "SKILL.md").read_text(encoding="utf-8"))
cit = set(re.findall(r"\b([\w]+\.(?:py|js))\b", " ".join(d.read_text(encoding="utf-8") for d in docs)))
ext = {"registrar_erro.py", "sincronizar.py", "destino.py", "quadrado_1080.js", "redesign_1080.js", "carrossel_v4_formatos.js", "carrossel_v4_builder.js"}
faltam = sorted(c for c in cit - ext if not (SC / c).exists() and not (SK / "builder" / c).exists())
item("todo script citado existe", not faltam, ", ".join(faltam))

print("5b. portabilidade (a skill vai pra outros computadores)")
proib = ["<pasta do dono da skill>", "<pasta do dono da skill>", "<usuario>", "<pasta de estudos>", "<drive>", "/c/CLAUDE"]
olhar = [x for x in SC.glob("*.py") if x.name != "checar_skill.py"] + list((SK / "builder").glob("*")) + \
        [x for x in (SK / "artlab").glob("*") if x.is_file()] + list((SK / "templates").glob("*")) + \
        [SK / "SKILL.md", SK / "INSTALAR.md"] + [x for x in (SK / "references").glob("*.md") if x.name not in ("08_LICOES.md", "10_CASOS.md")]
achados = []
for f in olhar:
    if f.exists():
        tx = f.read_text(encoding="utf-8", errors="ignore")
        achados += [f"{f.name}: {p_}" for p_ in proib if p_ in tx]
item("nenhum caminho fixo deste computador (fora de artlab/casos, 08_LICOES, 10_CASOS)", not achados, "; ".join(achados))
mats_png = {f.stem for f in (SK / "assets" / "materiais").glob("*.png")}
item("vai junto: capa de cada material do materiais.json", set(mats) <= mats_png, ", ".join(sorted(set(mats) - mats_png)))
for f in ("INSTALAR.md", "scripts/configurar.py", "scripts/empacotar.py", "artlab/desenhos.mjs", "templates/artlab_post_exemplo.mjs"):
    item(f"vai junto: {f}", (SK / f).exists())
r = subprocess.run(["node", "--check", str(SK / "artlab" / "desenhos.mjs")], capture_output=True, text=True)
item("artlab/desenhos.mjs é JS válido", r.returncode == 0, r.stderr[-200:])

print("5c. ponta a ponta (config temporário)")
with tempfile.TemporaryDirectory() as tmp:
    env = {**os.environ, "POETIC_DIAGRAMA_CONFIG": str(Path(tmp) / "config.json")}
    run = lambda *a: subprocess.run([sys.executable, "-I", *map(str, a)], capture_output=True, text=True, encoding="utf-8", env=env)
    r = run(SC / "configurar.py", "--instalar", "--trabalho", Path(tmp) / "w")
    item("configurar --instalar", r.returncode == 0 and (Path(tmp) / "w" / "pen" / "Post YT V4.pen").exists(), (r.stdout + r.stderr)[-300:])
    item("capas dos materiais ao lado do .pen", all((Path(tmp) / "w" / "pen" / "images" / "materiais" / f"{m}.png").exists() for m in mats))
    r = run(SC / "configurar.py", "--verificar")
    item("configurar --verificar", r.returncode == 0, r.stdout[-400:])
    mat1 = next(iter(mats))
    r = run(SC / "novo_post.py", "teste", "T01", "Um titulo de teste", mat1)
    novo = Path(tmp) / "w" / "pen" / "poetic_diagrama" / "teste" / "T01.json"
    item("novo_post grava ao lado do .pen do config", r.returncode == 0 and novo.exists(), (r.stdout + r.stderr)[-300:])
    r = run(SC / "validar_post.py", novo)
    item("validar_post roda no esqueleto (reprova o que falta preencher)", r.returncode == 1, r.stdout[-200:])
    r = run(SC / "sync_builder.py", Path(tmp) / "outro")
    item("sync_builder com pasta explícita", r.returncode == 0 and (Path(tmp) / "outro" / "poetic_diagrama" / "builder_1080.js").exists(), r.stderr[-200:])

print("5d. destinos (pen.dev, Figma, Artlab)")
sys.path.insert(0, str(SK / "destinos"))
import checar_destinos
with tempfile.TemporaryDirectory() as tmp:
    js = Path(tmp) / "post.js"
    js.write_text((SK / "builder" / "builder_1080.js").read_text(encoding="utf-8") + '\nvar __r=POST(Pages()[0].id,ReadAsset("spec.json"));FINALIZE(__r.board);Print("IDS "+JSON.stringify(__r));\n', encoding="utf-8")
    (Path(tmp) / "images").mkdir(); import shutil as _sh; _sh.copytree(SK / "assets" / "materiais", Path(tmp) / "images" / "materiais")
    checar_destinos.checar(item, js, assets=[f"poetic_diagrama/materiais.json={SK / 'builder' / 'materiais.json'}", f"spec.json={SK / 'templates' / 'post_exemplo.json'}"], base=tmp)

print("5e. contexto e exemplos")
for _f in ("LEIA_PRIMEIRO.md", "exemplos"):
    item(f"vai junto: {_f}", (SK / _f).exists() and ((SK / _f).is_file() or any((SK / _f).rglob("*.*"))))
_leia = (SK / "LEIA_PRIMEIRO.md").read_text(encoding="utf-8") if (SK / "LEIA_PRIMEIRO.md").exists() else ""
item("LEIA_PRIMEIRO.md sem travessão", not re.search("[\u2014\u2013]", _leia))
item("SKILL.md manda ler o LEIA_PRIMEIRO.md", "LEIA_PRIMEIRO.md" in (SK / "SKILL.md").read_text(encoding="utf-8"))

print("6. versão")
v = (SK / "VERSION").read_text().strip()
m = re.search(r"^## v([\d.]+)", (SK / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)
item(f"VERSION {v} = CHANGELOG", m and m.group(1) == v)
print("\nRESULTADO:", "SKILL OK" if ok_total else "SKILL COM FALHA")
sys.exit(0 if ok_total else 1)
