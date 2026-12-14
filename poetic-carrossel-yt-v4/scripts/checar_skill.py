# -*- coding: utf-8 -*-
"""AUTOTESTE da skill POETIC - Carrossel YT V4. Rodar depois de mexer em qualquer script ou referência
e antes de subir a versão. Se algo falhar, a skill não está pronta.

Uso: py -3 checar_skill.py

Confere:
  1. todos os .py compilam e o ig_coletar.js é JS válido
  2. o gerar_build.py gera JS válido (build e troca) a partir do templates/carrossel_exemplo.json
  3. o exemplo é coerente: todo card com foto tem nome/src/altura; o último card é o CTA sem foto;
     sem travessão nos textos
  4. o recortar.py roda no exemplo (pasta temporária) se as fontes existirem nesta máquina
  5. SKILL.md e referências: sem travessão, apontam pro arquivo de erros (erros_md), todo script citado existe
  6. VERSION bate com a primeira entrada do CHANGELOG"""
import os, json, py_compile, re, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8")

SK = Path(__file__).resolve().parent.parent
SC = SK / "scripts"
EX = SK / "templates" / "carrossel_exemplo.json"
ok_total = True


def item(nome, ok, detalhe=""):
    global ok_total
    ok_total &= bool(ok)
    print(("  OK   " if ok else "  FALHA") + f" {nome}" + (f"  → {detalhe}" if detalhe else ""))


def js_ok(codigo):
    r = subprocess.run(["node", "-e", "new Function(require('fs').readFileSync(0,'utf8'))"], input=codigo,
                       capture_output=True, text=True, encoding="utf-8")
    return r.returncode == 0, (r.stderr.strip().splitlines() or [""])[0]


print("1. sintaxe")
for f in sorted(SC.glob("*.py")):
    try:
        py_compile.compile(str(f), doraise=True); item(f.name, True)
    except py_compile.PyCompileError as e:
        item(f.name, False, str(e).splitlines()[-1])
ok, err = js_ok("return (" + (SC / "ig_coletar.js").read_text(encoding="utf-8") + ")")
item("ig_coletar.js", ok, err)

r = subprocess.run(["node", "--check", str(SC / "flow_cdp" / "flow.mjs")], capture_output=True, text=True)
item("flow_cdp/flow.mjs é JS válido", r.returncode == 0, (r.stderr.strip().splitlines() or [""])[0])
skill_txt = (SK / "SKILL.md").read_text(encoding="utf-8")
item("SKILL.md tem o protocolo de etapas (§0b + etapas.py)", "## 0b." in skill_txt and "etapas.py" in skill_txt)

print("2. JS do pen.dev")
for args, nome in ((["--ancora", "X"], "build"), (["--trocar", "Y"], "troca")):
    r = subprocess.run([sys.executable, SC / "gerar_build.py", EX, *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        item(nome, False, r.stderr.strip()[-200:]); continue
    ok, err = js_ok(r.stdout)
    item(f"{nome} gera JS válido", ok, err)

print("3. exemplo")
cfg = json.loads(EX.read_text(encoding="utf-8"))
cards = cfg["cards"]
falta = [i + 1 for i, c in enumerate(cards) if c.get("foto") and not all(k in c["foto"] for k in ("nome", "src", "origem")) or (c.get("foto") and not c["foto"].get("cheio") and "altura" not in c["foto"])]
item("cards com foto têm nome/src/altura/origem", not falta, str(falta))
item("último card é o CTA da V4 (cheio)", cards[-1].get("foto", {}).get("cheio") is True)
trav = [i + 1 for i, c in enumerate(cards) if re.search("[—–]", c.get("h", "") + c["t"])]
item("sem travessão nos textos", not trav, str(trav))
item("todo card de texto termina em ' >'", all(c["t"].endswith(" >") for c in cards if c.get("t")))

print("4. recorte")
from comum import CARROSSEIS as _CAR
src = _CAR / cards[0]["foto"]["src"]
if src.exists():
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([sys.executable, SC / "recortar.py", EX, "--saida", tmp], capture_output=True, text=True, encoding="utf-8")
        n = len(list(Path(tmp).glob("f*.jpg")))
        item(f"recortar.py gera {n} fotos", r.returncode == 0 and n == sum(1 for c in cards if c.get("foto")), r.stderr.strip()[-200:])
else:
    print("  (pulado: fontes do exemplo não estão nesta máquina)")

print("5. documentação")
docs = [SK / "SKILL.md", *sorted((SK / "references").glob("*.md"))]
for d in docs:
    t = d.read_text(encoding="utf-8")
    item(f"{d.name} sem travessão", not re.search("[—–]", t))
skill = (SK / "SKILL.md").read_text(encoding="utf-8")
item("SKILL.md fala do arquivo de erros opcional (erros_md)", "erros_md" in skill)
citados = set(re.findall(r"\b(\w+\.(?:py|js))\b", " ".join(d.read_text(encoding="utf-8") for d in docs)))
externos = {"Node.js", "flow_baixar_2k.mjs", "registrar_erro.py", "flow_baixar_por_nome.mjs", "flow_baixar_historico.mjs"}
faltam = sorted(c for c in citados if c not in externos and not (SC / c).exists() and not (SK / "destinos" / c).exists())
item("todo script citado existe", not faltam, ", ".join(faltam))

print("5b. portabilidade (a skill vai pra outros computadores)")
fixos = []
for f in [*SC.glob("*.py"), *SC.glob("*.js"), *(SC / "flow_cdp").glob("*.mjs"), *(SK / "templates").glob("*")]:
    t = f.read_text(encoding="utf-8", errors="ignore")
    for pad in ("<pasta do dono da skill>", "<pasta do dono da skill>", "<projeto de vídeo>", "<pasta de estudos> CONTEUDO", "<usuario>"):
        if pad in t and f.name != "checar_skill.py":
            fixos.append(f"{f.name}: {pad}")
item("nenhum caminho fixo deste computador nos scripts/modelos", not fixos, "; ".join(fixos))
for f in ("assets/cta_padrao.jpg", "assets/fontes/Inter-Regular.ttf", "assets/fontes/Inter-Bold.ttf",
          "assets/images/perfis/yt_v4company.jpg", "scripts/flow_cdp/package.json", "INSTALAR.md"):
    item(f"vai junto: {f}", (SK / f).exists())

print("5c. destinos (pen.dev, Figma, Artlab)")
sys.path.insert(0, str(SK / "destinos"))
import checar_destinos, tempfile as _tf
with _tf.TemporaryDirectory() as _tmp:
    _js = Path(_tmp) / "build.js"
    _r = subprocess.run([sys.executable, "-I", str(SK / "scripts" / "gerar_build.py"), str(SK / "templates" / "carrossel_exemplo.json"), "--ancora", "nenhum"],
                        capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    _js.write_text(_r.stdout, encoding="utf-8")
    checar_destinos.checar(item, _js, base=SK / "assets")

print("5e. contexto e exemplos")
for _f in ("LEIA_PRIMEIRO.md", "exemplos"):
    item(f"vai junto: {_f}", (SK / _f).exists() and ((SK / _f).is_file() or any((SK / _f).rglob("*.*"))))
_leia = (SK / "LEIA_PRIMEIRO.md").read_text(encoding="utf-8") if (SK / "LEIA_PRIMEIRO.md").exists() else ""
item("LEIA_PRIMEIRO.md sem travessão", not re.search("[\u2014\u2013]", _leia))
item("SKILL.md manda ler o LEIA_PRIMEIRO.md", "LEIA_PRIMEIRO.md" in (SK / "SKILL.md").read_text(encoding="utf-8"))

print("6. versão")
v = (SK / "VERSION").read_text().strip()
m = re.search(r"^## v([\d.]+)", (SK / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)
item(f"VERSION {v} = CHANGELOG", m and m.group(1) == v, f"CHANGELOG diz {m.group(1) if m else '?'}")

print("\nRESULTADO:", "SKILL OK" if ok_total else "SKILL COM FALHA (corrigir antes de subir versão)")
sys.exit(0 if ok_total else 1)
