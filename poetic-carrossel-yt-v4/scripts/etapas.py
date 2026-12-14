# -*- coding: utf-8 -*-
"""Controle de etapas do carrossel (v2.9, 13/12/2026, L048). O dono da skill: "melhore a skill para ela seguir
sempre todos os passos, pq teve uns que ela pulou" (Neymar x Santos: máscara antes do Flow, foto crua no
board, cabeça cortada, revisão e auditoria puladas).

Cada etapa é conferida por ARQUIVO ou pela marca que o próprio script grava em <projeto>/etapas.json.
Nada aqui confia em memória: se a marca não existe ou é mais velha que o que ela confere, está pendente.

Uso:
  py -3 -I etapas.py CFG                 -> tabela de todas as etapas (OK / PENDENTE / --) e a próxima a fazer
  py -3 -I etapas.py CFG --ate mostrar   -> exit 1 se faltar qualquer etapa antes de mostrar o board
  py -3 -I etapas.py CFG --ate entregar  -> exit 1 se faltar qualquer etapa antes do relatório final
  py -3 -I etapas.py CFG --manual <etapa> "<nota>"  -> marca etapa de olho (leitura, prévia olhada, conferência)

Protocolo (SKILL.md §0b): no início, rodar e copiar as etapas pro TodoWrite; antes de mostrar o board,
--ate mostrar sem pendência; antes de dizer pronto, --ate entregar sem pendência."""
import argparse, re, sys
from pathlib import Path
import os as _os
sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from comum import carregar, fotos, pasta_flow_out, CARROSSEIS, marcar, marcas

ap = argparse.ArgumentParser(); ap.add_argument("cfg"); ap.add_argument("--ate", choices=["mostrar", "entregar"])
ap.add_argument("--manual", nargs=2, metavar=("ETAPA", "NOTA"))
a = ap.parse_args()
cfg = carregar(a.cfg)
SK = Path(__file__).resolve().parent.parent

MANUAIS = {"leitura": "cada slide aberto (Read) e anotado: texto, faixa, texto dentro da arte, imagem; fotos que atravessam slides",
           "leitura_refs": "00_DESIGN, 02_TEXTO, 03_IMAGENS e 06_PROCESSO lidos nesta sessão",
           "previa_olhada": "previa_recortes.jpg aberta: cabeças inteiras com folga, nada de texto/logo/emenda",
           "prints_olhados": "screenshot de TODOS os cards olhado contra o 09_DOD",
           "conferencia_erros": "09_DOD (e o erros_md do config, se houver) lidos e batidos item a item"}
if a.manual:
    if a.manual[0] not in MANUAIS:
        sys.exit("etapas manuais: " + ", ".join(MANUAIS))
    marcar(cfg, a.manual[0], a.manual[1]); print("marcado:", a.manual[0])
    sys.exit(0)

M = marcas(cfg)
D = cfg["_dir"]
fs = [x for x in fotos(cfg)]
fs_mask = [x for x in fs if not x[2].get("cheio")]
up = {f["nome"]: pasta_flow_out(cfg) / f"up_{f['nome']}.jpg" for _, _, f in fs}
t_cfg = cfg["_path"].stat().st_mtime
t_up = max([p.stat().st_mtime for p in up.values() if p.exists()] or [0])


def t(et):
    return M.get(et, {}).get("t", 0)


def depois(et, *refs):
    """marca existe e é mais nova que todas as referências (timestamps)"""
    return bool(M.get(et)) and t(et) >= max(refs or [0]) - 1


ref = CARROSSEIS / f"ref_{cfg.get('codigo', '')}"
readme = (D / "README.md").read_text(encoding="utf-8") if (D / "README.md").exists() else ""
casos = (SK / "references" / "10_CASOS.md").read_text(encoding="utf-8")
pen = cfg.get("pen") or {}
textos = [c.get("t", "") for c in cfg["cards"]]
sem_flow = [n for n, c, f in fs if not up[f["nome"]].exists() and not f.get("sem_flow")]

try:
    from configurar import ler as _ler_cfg_local
    _cl = _ler_cfg_local() or {}
except Exception:
    _cl = {}
E = [  # (id, fase, descrição, ok?, como resolver)
 ("configuracao", "mostrar", "onde gerar imagens e fazer upscale neste computador (1ª execução pergunta)",
  bool(_cl.get("gerar") and _cl.get("upscale")), "perguntar com AskUserQuestion e gravar: configurar.py --gerar X --upscale Y"),
 ("coleta", "mostrar", "slides + meta.json baixados", (ref / "meta.json").exists() and any((ref / "slides").glob("*.jpg")),
  "novo_carrossel.py + coleta no Chrome + baixar_slides.py"),
 ("leitura", "mostrar", "slides lidos um a um (manual)", bool(M.get("leitura")), "etapas.py --manual leitura \"...\""),
 ("leitura_refs", "mostrar", "referências de design/texto/imagem lidas (manual)", bool(M.get("leitura_refs")), "ler e marcar"),
 ("texto", "mostrar", "textos de todos os cards, sem travessão, ' >' nos cards com foto",
  len([c for c in cfg["cards"] if not c.get("cta_destaque")]) >= 2 and all(textos) and not any(re.search("[—–]", x) for x in textos) and
  all(c["t"].rstrip().endswith(">") for c in cfg["cards"][:-1] if c.get("foto") and not c.get("cta_destaque")),
  "preencher cards[].t (02_TEXTO.md)"),
 ("datado", "mostrar", "checar_datado.py rodado depois do último texto", depois("datado", 0), "checar_datado.py CFG"),
 ("mood", "mostrar", "mood escrito", bool(cfg.get("mood")), "carrossel.json -> mood"),
 ("origem", "mostrar", "toda foto com origem (e motivo se externa/gerada)",
  all(f.get("origem") and (f.get("motivo") or "v4" in f["origem"].lower() or "arte do cta" in f["origem"].lower()) for _, _, f in fs),
  "06_PROCESSO etapas A a F por card"),
 ("board", "mostrar", "board montado e ids em carrossel.json -> pen", bool(pen.get("linha")), "gerar_build.py --ancora/--ajustar/--medir"),
 ("recorte", "mostrar", "recortar.py rodado (alturas do --medir)", bool(M.get("recorte_fonte") or M.get("recorte_auto") or M.get("recorte_flow")),
  "recortar.py CFG --alturas ..."),
 ("flow", "mostrar", "TODA foto com flow_2k/up_<nome>.jpg, do Flow ou de outro provedor (nenhuma crua, P54)", not sem_flow,
  f"Flow (ou provedor + importar_imagens.py) nos cards {sem_flow}"),
 ("flow_conferido", "mostrar", "conferir_upscale.py depois do último download/importação", depois("flow_conferido", t_up), "conferir_upscale.py CFG + olhar contato_up.jpg"),
 ("previa", "mostrar", "previa_recortes.py depois do último ajuste", depois("previa", t_cfg, t_up), "previa_recortes.py CFG --alturas ..."),
 ("previa_olhada", "mostrar", "prévia OLHADA (manual)", depois("previa_olhada", t("previa")), "abrir a folha e marcar"),
 ("mascara", "mostrar", "máscara aplicada depois da prévia", depois("mascara", t("previa")), "mascara.py ... e eval no execute"),
 ("negrito", "mostrar", "negrito.py --aplicar depois do build", bool(M.get("negrito")), "negrito.py --dump / --aplicar"),
 ("nitidez", "mostrar", "nitidez.py --cfg depois do Flow", depois("nitidez", t_up), "nitidez.py --cfg CFG"),
 ("auditoria", "mostrar", "auditar_fotos.py depois da máscara", depois("auditoria", t("mascara")), "auditar_fotos.py CFG --pasta <pasta da máscara>"),
 ("revisao_board", "mostrar", "revisar_board.py depois da máscara", depois("revisao_board", t("mascara")), "revisar_board.py CFG --linha <id>"),
 ("prints_olhados", "mostrar", "screenshot de todos os cards olhado (manual)", depois("prints_olhados", t("mascara")), "TakeScreenshot de todos e marcar"),
 ("readme", "entregar", "README sem '...' e com Auditoria das fotos", bool(readme) and "..." not in readme and "Auditoria das fotos" in readme,
  "completar o README"),
 ("casos", "entregar", "linha no 10_CASOS com o id da linha", bool(pen.get("linha")) and pen.get("linha", "#") in casos, "acrescentar a linha"),
 ("conferencia_erros", "entregar", "09_DOD + erros_md do config conferidos (manual)", depois("conferencia_erros", t("mascara")), "ler e marcar"),
]
alvo = {"mostrar": ["mostrar"], "entregar": ["mostrar", "entregar"]}.get(a.ate, ["mostrar", "entregar"])
pend = []
print(f"Etapas · {cfg.get('titulo_board', cfg['slug'])}")
for i, (eid, fase, desc, ok, como) in enumerate(E, 1):
    estado = "OK      " if ok else "PENDENTE"
    print(f"{i:2d}. [{estado}] {eid:18s} {desc}" + ("" if ok else f"   → {como}"))
    if not ok and fase in alvo:
        pend.append(eid)
if pend:
    print(f"\nPRÓXIMA: {pend[0]}  ·  {len(pend)} pendente(s): {', '.join(pend)}")
    if a.ate:
        print(f"NÃO {'mostrar o board' if a.ate == 'mostrar' else 'entregar'} ainda.")
        sys.exit(1)
else:
    print("\nTUDO OK" + (f" pra {a.ate}" if a.ate else ""))
