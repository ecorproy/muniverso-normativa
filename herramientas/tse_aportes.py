#!/usr/bin/env python3
"""Aportes del TSE: resoluciones que la app Muniverso bajó en los teléfonos (el sitio del TSE bloquea las descargas
desde servidores, no las de una persona que navega). Las toma de la bandeja pública de solo lectura del servidor de
Muniverso, valida que vengan del sitio oficial del TSE, las describe y clasifica con herramientas/archivista.py y las publica en
«Jurisprudencia electoral (TSE)/Por clasificar/» (la carpeta definitiva es su ratio decidendi). El avance queda en herramientas/tse_aportes_estado.json.
Uso: python herramientas/tse_aportes.py
"""
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tse_resoluciones as T  # noqa: E402
import archivista as A  # noqa: E402

BANDEJA = os.environ.get("APORTES_URL", "https://tuvztydhamkictiiqzkd.supabase.co/functions/v1/muniverso-aportes")
ESTADO = os.path.join(T.RAIZ, "herramientas", "tse_aportes_estado.json")
PENDIENTES = os.path.join(T.RAIZ, "herramientas", "tse_pendientes.json")
LOTE = 300          # resoluciones que el teléfono baja por día, como máximo
INTENTOS = 3        # publicaciones de la lista sin que llegue: se da por no hallada


def main():
    est = T.cargar(ESTADO, {"desde": 0, "publicadas": 0, "rechazadas": 0})
    rastreo = T.cargar(T.ESTADO, {"cola": [], "vistos": {}, "guardados": {}})
    rastreo.setdefault("intentos", {})
    conocidas = {}
    for s in T.cargar(T.SEMILLAS, []):
        m = T.CODIGO.search(s)
        if m:
            c = T.codigo_canonico(*m.groups())
            if s.startswith("https://"):
                conocidas[c] = s.split("?")[0]
            if c not in rastreo["vistos"] and c not in rastreo["cola"]:
                rastreo["cola"].insert(0, c)
    nuevas = rechazadas = 0
    vocab = None        # palabras del acervo: deciden si una vocal perdida era «Á» o «Í»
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
            codigo = T.codigo_de_enlace(enlace.group(1)) if enlace else None
            if not (enlace and codigo and 'Tribunal Supremo de Elecciones' in cab and "TRIBUNAL SUPREMO DE ELECCIONES" in cuerpo.upper()):
                rechazadas += 1
                continue
            vocab = vocab or A.vocabulario()
            texto = A.reparar(cuerpo.strip(), vocab)
            asu = T.asunto(texto)
            temas = T.clasificar(texto, asu)
            if codigo in rastreo["cola"]:
                rastreo["cola"].remove(codigo)
            rastreo["intentos"].pop(codigo, None)
            # Ni municipal ni de los temas: no se publica ni se siguen sus citas. Las electorales que tratan de alcaldías,
            # concejos o municipalidades (veda publicitaria del art. 142, opiniones consultivas) sí son municipales.
            # Las E10 (liquidación de gastos de los partidos) nunca lo son.
            if "-E10-" in codigo or (not temas and "-M" not in codigo and not re.search(r"(?i)municipal|alcald|concejo", texto[:4000])):
                rastreo["vistos"][codigo] = "otro tema"
                continue
            # El archivista la describe (serie, cargo, causal, resultado, municipalidad, fecha) y la pone en su lugar.
            destino = A.archivar_tse(codigo, enlace.group(1).split("?")[0], texto)
            rastreo["guardados"][codigo] = destino.relative_to(A.RAIZ).as_posix()
            temas = temas or [A.leer_ficha(destino)["temas"]]
            rastreo["vistos"][codigo] = temas[0]
            nuevas += 1
            for c in T.CODIGO.finditer(texto):     # las resoluciones que cita pasan a la lista por bajar
                d = T.codigo_canonico(*c.groups())
                if d != codigo and d not in rastreo["vistos"] and d not in rastreo["cola"]:
                    rastreo["cola"].append(d)
    # Lista pública para los teléfonos: las primeras de la cola, con sus direcciones posibles. Las que no llegan
    # después de varias publicaciones se dan por no halladas.
    # Los intentos se cuentan una vez por día (el flujo corre cada hora; el teléfono baja una vez al día).
    hoy = __import__("datetime").date.today().isoformat()
    nuevo_dia = rastreo.get("dia_lista") != hoy
    rastreo["dia_lista"] = hoy
    lista = []
    for c in list(rastreo["cola"]):
        if len(lista) >= LOTE:
            break
        n = rastreo["intentos"].get(c, 0)
        if n >= INTENTOS:
            rastreo["cola"].remove(c); rastreo["vistos"][c] = "no hallada"; rastreo["intentos"].pop(c, None)
            continue
        if nuevo_dia:
            rastreo["intentos"][c] = n + 1
        lista.append({"codigo": c, "urls": T.urls(c, conocidas)})
    with open(PENDIENTES, "w", encoding="utf-8") as f:
        json.dump({"actualizado": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "pendientes": lista}, f, ensure_ascii=False, indent=0)
    with open(T.ESTADO, "w", encoding="utf-8") as f:
        json.dump(rastreo, f, ensure_ascii=False, indent=0, sort_keys=True)
    est["publicadas"] += nuevas
    est["rechazadas"] += rechazadas
    with open(ESTADO, "w", encoding="utf-8") as f:
        json.dump(est, f, ensure_ascii=False, indent=1)
    if nuevas:
        A.catalogo_tse()
    print(f"Aportes publicados: {nuevas} · rechazados: {rechazadas} · último id: {est['desde']} · por bajar: {len(rastreo['cola'])} (lista de hoy: {len(lista)})")


if __name__ == "__main__":
    main()
