# -*- coding: utf-8 -*-
"""Copia o construtor dos cards, o das folhas de estudo, a lista de materiais e as capas dos materiais da skill
pra pasta do .pen (o pen.dev só lê arquivo ao lado do documento, via ReadAsset). Rodar SEMPRE antes de montar,
e depois de mexer no builder.

Uso: py -3 sync_builder.py [pasta_do_pen]
Padrão: a pasta do pen_arquivo do config (configurar.py --mostrar)."""
import sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from configurar import sync

dest = sync(destino=sys.argv[1] if len(sys.argv) > 1 else None)
print("ok", dest, "(builder_1080.js, materiais.json, estudo_folhas.js, estudo/exemplo, ../images/materiais)")
