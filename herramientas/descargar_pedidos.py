#!/usr/bin/env python3
"""Descarga desde SINALEVI las normas pedidas en herramientas/pedidos_descarga.json y las guarda en el repositorio.

Cada pedido: {"tipo": "Ley" | "Decreto Ejecutivo" | ..., "numero": "7130", "carpeta": "Civil",
              "estado": (opcional, sustituye al de la ficha), "articulos_vigentes": (opcional, p. ej. "709-818,825-870"),
              "nombre_contiene": (opcional: elige entre normas del mismo número, p. ej. «Código Fiscal» frente a la Ley 8 de 1937),
              "anio": (opcional: año de la norma, para elegir entre normas del mismo número),
              "archivo": (opcional: nombre del archivo cuando el número ya lo usa otra norma, p. ej. "Ley 8 (1885) Código Fiscal")}
Una norma a la vez y con pausas, igual que la descarga diaria. Los pedidos resueltos salen de la lista;
los que fallan quedan con el motivo para el siguiente intento. Resultado en herramientas/ultimo_pedido.md.
"""
import json, os, sys, time
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))
from reglamentos_comun import REFORMA  # noqa: E402
from descargar_normas import BASE, JS_AMPLIAR, JS_TARJETAS, buscar_numero, descargar, esperar, limpiar, norm, sin_texto, tarjeta, ultima_reforma  # noqa: E402
from urllib.parse import quote  # noqa: E402


def buscar_numero_y_nombre(pg, tipo, numero, nombre):
    """Búsqueda selectiva por número y nombre a la vez: para números que comparten muchas normas (Ley 8, Ley 10)."""
    pg.goto(f"{BASE}/Resultados?TipoBusqueda=2&Pagina=1&Numero={numero}&Nombre={quote(nombre)}&NormasHistoricas=true&CantidadResultados=-1",
            wait_until="domcontentloaded", timeout=40000)
    esperar(pg, 20)
    if pg.evaluate(JS_AMPLIAR) > 10: pg.wait_for_timeout(1500)
    cands = [dict(c, **tj) for c in pg.evaluate(JS_TARJETAS) for tj in [tarjeta(c["tarjeta"])] if tj]
    ok = [c for c in cands if norm(c["tipo"]).startswith(norm(tipo)) and c["numero"].split("-")[0] == numero and norm(nombre) in norm(c.get("nombre", ""))]
    # «Código Fiscal» y «Reforma Código Fiscal» comparten número: si hay varias, vale la de nombre exacto.
    if len(ok) > 1: ok = [c for c in ok if norm(c.get("nombre", "")) == norm(nombre)] or ok
    return (ok[0] if len(ok) == 1 else None), cands
from gaceta_diaria import materia  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NACIONALES = os.path.join(RAIZ, "Leyes y decretos nacionales")
PEDIDOS = os.path.join(RAIZ, "herramientas", "pedidos_descarga.json")
INFORME = os.path.join(RAIZ, "herramientas", "ultimo_pedido.md")


def existente(etiqueta):
    # Hay leyes distintas con el mismo número (Ley 2 de 1887 y de 1943; Ley 8 de 1885 y de 1937): el archivo «Ley N.md»
    # es el de la norma principal y tiene preferencia; las homónimas antiguas llevan el año en el nombre.
    for carpeta, _, archivos in os.walk(NACIONALES):
        if f"{etiqueta}.md" in archivos: return os.path.join(carpeta, f"{etiqueta}.md")
    for carpeta, _, archivos in os.walk(NACIONALES):
        for a in archivos:
            if a.endswith(".md"):
                with open(os.path.join(carpeta, a), encoding="utf-8") as fh:
                    if f'numero: "{etiqueta}"' in fh.read(400): return os.path.join(carpeta, a)
    return None


def por_anio(cands, tipo, numero, anio):
    """Varias normas con el mismo tipo y número: el año de la norma las distingue."""
    ok = [c for c in cands if norm(c.get("tipo", "")).startswith(norm(tipo)) and c.get("numero", "").split("-")[0] == numero and str(c.get("fecha", ""))[-4:] == str(anio)]
    return ok[0] if len(ok) == 1 else None


def bajar(pg, p):
    tipo, numero = p["tipo"], p["numero"]
    etiqueta = f"{tipo} {numero}"
    # Varias normas comparten número (la Ley 8 de 1885 es el Código Fiscal; la Ley 8 de 1937, la Orgánica del Poder Judicial).
    if p.get("nombre_contiene"): elegido, cands = buscar_numero_y_nombre(pg, tipo, numero, p["nombre_contiene"])
    else: elegido, cands, _ = buscar_numero(pg, tipo, numero)
    if not elegido and p.get("anio"): elegido = por_anio(cands, tipo, numero, p["anio"])
    if not elegido:
        return False, "sin coincidencia única en SINALEVI: " + "; ".join(f"{c.get('tipo')} {c.get('numero')} {c.get('nombre', '')[:60]} ({c.get('fecha')})" for c in cands[:6])
    if REFORMA.match(elegido["nombre"]) and "integral" not in elegido["nombre"].lower() and not p.get("aceptar_reforma"):
        return None, f"descartada: es una reforma; vale el texto consolidado de la norma reformada ({elegido['nombre']})"
    d = descargar(pg, elegido)
    if sin_texto(d["vista"]): return False, "texto vacío"
    if p.get("solo_vigentes") and d["derogada"]:
        return None, f"descartada: SINALEVI la marca derogada ({elegido['nombre']})"
    if not p.get("carpeta"): p["carpeta"] = materia(elegido["nombre"])
    q = lambda s: str(s or "").replace('"', "'")
    estado = p.get("estado") or ("derogada" if d["derogada"] else ("vigente" if d["ficha_ok"] else "no indicado"))
    # Con «archivo» propio no se busca por número: el número ya lo usa otra norma y no se la debe sobrescribir.
    ruta = (os.path.join(NACIONALES, p.get("carpeta", "Administrativo"), f'{p["archivo"]}.md') if p.get("archivo")
            else existente(etiqueta) or os.path.join(NACIONALES, p.get("carpeta", "Administrativo"), f"{etiqueta}.md"))
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    fm = ["---", f'numero: "{etiqueta}"', f'nombre: "{q(elegido["nombre"])}"', f'materia: "{q(p.get("carpeta", "Administrativo")).lower()}"',
          f'estado: "{q(estado)}"', f'version_sinalevi: "{d["version"]}"', f'fecha_version: "{d["fecha_version"]}"',
          f'ultima_reforma: "{ultima_reforma(d["vista"], numero)}"', f'ente_emisor: "{q(elegido.get("emisor"))}"',
          f'fecha_norma: "{elegido["fecha"]}"', f'enlace: "{d["url"]}"', f'descargado: "{date.today().isoformat()}"']
    if p.get("articulos_vigentes"): fm.append(f'articulos_vigentes: "{p["articulos_vigentes"]}"')
    fm += ["---", ""]
    notas = ("\n\n## Notas de SINALEVI sobre vigencia\n\n" + "\n".join(
        f"- {('Artículo ' + n['a']) if n['a'] else 'Nota general'}: {n['t']}" for n in d["notas"])) if d["notas"] else ""
    with open(ruta, "w", encoding="utf-8") as fh:
        fh.write("\n".join(fm) + limpiar(d["vista"]) + notas + "\n")
    return True, f"{os.path.relpath(ruta, RAIZ)} · {elegido['nombre']} · versión {d['version']} ({'última' if d['ultima'] else 'revisar versión'})"


def main():
    pedidos = json.load(open(PEDIDOS, encoding="utf-8")) if os.path.exists(PEDIDOS) else []
    if not pedidos: print("Sin pedidos"); return
    from playwright.sync_api import sync_playwright
    informe, quedan = [], []
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(locale="es-CR")
        for i, p in enumerate(pedidos):
            if i: time.sleep(5)
            try:
                ok, det = bajar(pg, p)
            except Exception as ex:
                ok, det = False, f"error: {str(ex)[:160]}"
                try: b.close()
                except Exception: pass
                b = pw.chromium.launch(); pg = b.new_page(locale="es-CR")
            etiqueta = 'descargada' if ok else ('descartada' if ok is None else 'PENDIENTE')
            print(f"{p['tipo']} {p['numero']}: {etiqueta} · {det}", flush=True)
            informe.append(f"- {p['tipo']} {p['numero']}: {etiqueta} · {det}")
            if ok is False: quedan.append(dict(p, ultimo=det))
    json.dump(quedan, open(PEDIDOS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(INFORME, "w", encoding="utf-8").write(f"# Descarga de normas pedidas · {date.today().isoformat()}\n\n" + "\n".join(informe) + "\n")


if __name__ == "__main__":
    main()
