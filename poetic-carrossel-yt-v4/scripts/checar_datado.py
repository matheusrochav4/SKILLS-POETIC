# -*- coding: utf-8 -*-
"""Acha no carrossel.json o que envelhece (08/12/2026, CazéTV): "acabou de", "virou", "hoje", números
que mudam todo mês (seguidores, inscritos, %) e fatos sem ano. Imprime card a card o trecho e a sugestão.
Uso: py -3 -I checar_datado.py CFG
Regra (02_TEXTO.md, "Atemporal"): contar como história com o ano junto; número que muda vira ordem de
grandeza ou comparação; recorde fica com a data explícita. Mudança de texto só com ok do dono da skill."""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
PADROES = [
    (r"\bacab(ou|a|aram) de\b", "novidade que envelhece: contar no passado com o ano"),
    (r"\b(hoje|ontem|anteontem|agora|neste ano|este ano|recentemente|essa semana|esta semana|nesta semana|semana passada|este mês|neste mês|mês passado)\b", "referência ao presente: trocar pela data"),
    (r"valor de mercado|(US\$|R\$|€)\s?\d+([.,]\d+)?\s?(mil|mi|milhões|bi|bilhões|tri|trilhões)", "valor que muda (mercado, receita, movimentação): ano junto ou ordem de grandeza"),
    (r"\b(virou|vai|irá|será|serão)\b", "conferir se o fato já aconteceu (tempo verbal)"),
    (r"\d+([.,]\d+)?\s?(mil|mi|milhões|bilhões|k)\s+de\s+(seguidores|inscritos|views|visualizações|usuários)", "número que muda: ordem de grandeza ou comparação"),
    (r"\d+([.,]\d+)?\s?%", "percentual: conferir se é de uma data; senão generalizar"),
]
cfg = json.load(open(sys.argv[1], encoding="utf-8"))
achou = 0
for n, c in enumerate(cfg["cards"], 1):
    t = (c.get("h") or "") + " " + c.get("t", "")
    t = t.replace("**", "")
    for pad, dica in PADROES:
        for m in re.finditer(pad, t, re.I):
            ini = max(0, m.start() - 40); trecho = t[ini:m.end() + 40].replace("\n", " ")
            print(f"card {n:2d}: ...{trecho}...  -> {dica}"); achou += 1
    if re.search(r"(Copa|Olimp|Jogos)", t) and not re.search(r"20\d\d", t):
        print(f"card {n:2d}: evento sem ano -> pôr o ano"); achou += 1
print(f"\n{achou} pontos a revisar" if achou else "nada datado encontrado")

# v2.9 (L048): registra a etapa pro etapas.py
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from comum import carregar as _c, marcar as _m; _m(_c(sys.argv[1]), "datado", achou)
