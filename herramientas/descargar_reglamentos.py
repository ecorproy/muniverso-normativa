#!/usr/bin/env python3
"""Descarga los reglamentos municipales pedidos en herramientas/pedidos_reglamentos.json y los guarda en
Reglamentos municipales/<provincia>/<cantón>/<nombre> (<año>).md, con la misma ficha que los demás.
Una norma a la vez, con pausas. Se detiene antes del límite de tiempo de la acción; lo que falta queda en la lista
y la acción programada lo retoma. Resultado en herramientas/ultimo_pedido_reglamentos.md."""
import json, os, sys, time
from datetime import date
sys.path.insert(0, os.path.dirname(__file__))
from descargar_normas import descargar, limpiar, sin_texto, corresponde  # noqa: E402
from reglamentos_comun import REFORMA, RAIZ, inventario, archivo, dictada_por  # noqa: E402

PEDIDOS = os.path.join(RAIZ, "herramientas", "pedidos_reglamentos.json")
INFORME = os.path.join(RAIZ, "herramientas", "ultimo_pedido_reglamentos.md")
LIMITE = float(os.environ.get("MINUTOS", "250")) * 60


def bajar(pg, p, ids):
    if p["norma"] in ids: return None, "ya estaba en el repositorio"
    if REFORMA.match(p["nombre"]) and "integral" not in p["nombre"].lower(): return None, "descartada: es una reforma (solo se guardan textos consolidados)"
    d = descargar(pg, {"norma": p["norma"], "derogada": False})
    if sin_texto(d["vista"]): return False, "texto vacío"
    # SINALEVI devuelve a veces otra norma por ese identificador: no se guarda con la ficha de la pedida.
    if not corresponde(p["nombre"], d["vista"]): return False, "el texto descargado no corresponde al nombre pedido"
    # A veces el listado une el nombre y la fecha de una norma con el identificador de otra: una versión anterior a la
    # fecha de la propia norma lo delata.
    año = lambda f: int(f[-4:]) if str(f or "")[-4:].isdigit() else 0
    if año(d["fecha_version"]) and año(d["fecha_version"]) < año(p["fecha"]): return False, "la versión es anterior a la fecha pedida: el identificador es de otra norma"
    if d["derogada"]: return None, "descartada: SINALEVI la marca derogada"
    q = lambda s: str(s or "").replace('"', "'")
    otra = dictada_por(p["nombre"] + " " + limpiar(d["vista"]), p["carpeta"], inventario()[2]) if p["provincia"] != "Entes intermunicipales" else None
    nota = f'SINALEVI la registra como de {q(p["emisor"])}; el texto aprobado es de {otra[2]}.' if otra else ""
    if otra: p = dict(p, provincia=otra[0], carpeta=otra[1], emisor=otra[2])
    ruta = archivo(p["nombre"], p["fecha"], p["provincia"], p["carpeta"])
    canton = p["carpeta"]
    fm = ["---", f'numero: "Reglamento municipal {q(p["numero"])} ({p["fecha"]})"', f'nombre: "{q(p["nombre"])}"', 'materia: "municipal"',
          f'canton: "{q(canton)}"', f'estado: "{"vigente" if d["ficha_ok"] else "no indicado"}"', f'version_sinalevi: "{d["version"]}"',
          f'fecha_version: "{d["fecha_version"]}"', f'ente_emisor: "{q(p["emisor"])}"', f'fecha_norma: "{p["fecha"]}"', f'enlace: "{d["url"]}"',
          f'descargado: "{date.today().isoformat()}"', *([f'clasificacion_nota: "{nota}"'] if nota else []), "---", ""]
    notas = ("\n\n## Notas de SINALEVI sobre vigencia\n\n" + "\n".join(
        f"- {('Artículo ' + n['a']) if n['a'] else 'Nota general'}: {n['t']}" for n in d["notas"])) if d["notas"] else ""
    with open(ruta, "w", encoding="utf-8") as fh:
        fh.write("\n".join(fm) + limpiar(d["vista"]) + notas + "\n")
    ids.add(p["norma"])
    return True, f"{os.path.relpath(ruta, RAIZ)} · versión {d['version']}"


def main():
    pedidos = json.load(open(PEDIDOS, encoding="utf-8")) if os.path.exists(PEDIDOS) else []
    if not pedidos: print("Sin pedidos"); return
    ids, _, _ = inventario()
    from playwright.sync_api import sync_playwright
    t0, informe, quedan = time.time(), [], []
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(locale="es-CR")
        for i, p in enumerate(pedidos):
            if time.time() - t0 > LIMITE: quedan += pedidos[i:]; break
            if i: time.sleep(4)
            try:
                ok, det = bajar(pg, p, ids)
            except Exception as ex:
                ok, det = False, f"error: {str(ex)[:160]}"
                try: b.close()
                except Exception: pass
                b = pw.chromium.launch(); pg = b.new_page(locale="es-CR")
            if ok is False and p.get("intentos", 0) < 2: quedan.append(dict(p, intentos=p.get("intentos", 0) + 1, ultimo=det))
            et = "descargado" if ok else ("omitido" if ok is None else "PENDIENTE")
            informe.append(f"- {p['carpeta']} · {p['nombre'][:90]}: {et} · {det}"); print(informe[-1], flush=True)
    json.dump(quedan, open(PEDIDOS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    hechos = sum(1 for l in informe if ": descargado" in l)
    open(INFORME, "w", encoding="utf-8").write(f"# Reglamentos municipales pedidos · {date.today().isoformat()}\n\n{hechos} descargados en esta corrida; quedan {len(quedan)}.\n\n" + "\n".join(informe) + "\n")


if __name__ == "__main__":
    main()
