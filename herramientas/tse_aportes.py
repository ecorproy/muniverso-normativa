#!/usr/bin/env python3
"""Aportes del TSE: resoluciones que la app Muniverso bajó en los teléfonos (el sitio del TSE bloquea las descargas
desde servidores, no las de una persona que navega). Las toma de la bandeja pública de solo lectura del servidor de
Muniverso, valida que vengan del sitio oficial del TSE, las clasifica por tema y las publica en
«Jurisprudencia electoral (TSE)/<tema>/». El avance queda en herramientas/tse_aportes_estado.json.
Uso: python herramientas/tse_aportes.py
"""
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tse_resoluciones as T  # noqa: E402

BANDEJA = os.environ.get("APORTES_URL", "https://tuvztydhamkictiiqzkd.supabase.co/functions/v1/muniverso-aportes")
ESTADO = os.path.join(T.RAIZ, "herramientas", "tse_aportes_estado.json")
OTROS = "Otros temas"


def main():
    est = T.cargar(ESTADO, {"desde": 0, "publicadas": 0, "rechazadas": 0})
    nuevas = rechazadas = 0
    while True:
        req = urllib.request.Request(f"{BANDEJA}?desde={est['desde']}", headers={"User-Agent": "Muniverso (aportes del TSE)"})
        lote = json.loads(urllib.request.urlopen(req, timeout=60).read()).get("aportes", [])
        if not lote:
            break
        for a in lote:
            est["desde"] = max(est["desde"], int(a["id"]))
            md = a.get("contenido", "")
            cab, _, cuerpo = md.partition("\n---\n") if md.startswith("---") else ("", "", "")
            enlace = re.search(r'enlace:\s*"(https://(?:www\.)?tse\.go\.cr/juris/[^"]+)"', cab)
            m = T.CODIGO.search(enlace.group(1)) if enlace else None
            if not (enlace and m and 'Tribunal Supremo de Elecciones' in cab and "TRIBUNAL SUPREMO DE ELECCIONES" in cuerpo.upper()):
                rechazadas += 1
                continue
            codigo = T.codigo_canonico(*m.groups())
            texto = cuerpo.strip()
            asu = T.asunto(texto)
            temas = T.clasificar(texto, asu) or [OTROS]
            T.guardar(codigo, enlace.group(1).split("?")[0], texto, asu, temas)
            nuevas += 1
    est["publicadas"] += nuevas
    est["rechazadas"] += rechazadas
    with open(ESTADO, "w", encoding="utf-8") as f:
        json.dump(est, f, ensure_ascii=False, indent=1)
    print(f"Aportes publicados: {nuevas} · rechazados: {rechazadas} · último id: {est['desde']}")


if __name__ == "__main__":
    main()
