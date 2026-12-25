#!/usr/bin/env python3
"""Baja de SINALEVI una lista cerrada de dictámenes de la PGR, cada uno a su carpeta temática.

Lee herramientas/pedido_pgr_lista.json:
  {"origen": "...", "dictamenes": [{"id": "21042", "numero": "C-017-2019", "carpeta": "11 Empleo público municipal",
                                    "materia": "Empleo público municipal", "temas": "..."}, ...]}
El «id» es el número de la ficha en SINALEVI (param1), el mismo que usa la lista anual de la PGR (nDictamen).
Salta los que ya están en la biblioteca. Una petición a la vez, con pausas. Reanudable: el avance queda en
herramientas/pgr_lista_estado.json. Resultado en herramientas/ultimo_pgr_lista.md.
"""
import json
import os
import re
import sys
import time
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))
from pgr_por_norma import PGR, RAIZ, iso, texto, tiempo, ya_en_biblioteca  # noqa: E402

PEDIDO = os.path.join(RAIZ, "herramientas", "pedido_pgr_lista.json")
ESTADO = os.path.join(RAIZ, "herramientas", "pgr_lista_estado.json")
INFORME = os.path.join(RAIZ, "herramientas", "ultimo_pgr_lista.md")
CABECERA = re.compile(r"(Dictamen|Opini[oó]n\s+Jur[ií]dica)\s*:\s*(\d+)\s*-\s*del\s*(\d\d/\d\d/\d{4})")
TIPOS = {"C": ("Dictamen", "Dictamen de la Procuraduría General de la República"),
         "OJ": ("Opinión jurídica", "Opinión jurídica de la Procuraduría General de la República")}


def en_biblioteca():
    """Dictámenes (C-) y opiniones jurídicas (OJ-) que ya están en la biblioteca, con cualquiera de los dos nombres de archivo."""
    vistos = set()
    for _, _, archivos in os.walk(PGR):
        for f in archivos:
            m = re.match(r"(?:Dictamen|Opinión jurídica) ((?:C|OJ)-\d+-\d{4})\.md$", f)
            if m:
                vistos.add(m.group(1))
    return vistos


def ficha(pg):
    """Consultante e institución de la pestaña «Ficha del pronunciamiento», si la página los muestra."""
    datos = {"consultante": "", "institucion": ""}
    try:
        pg.get_by_text("Ficha del pronunciamiento", exact=False).first.click(timeout=10000)
        pg.wait_for_timeout(3000)
        t = pg.evaluate("()=>document.body.innerText")
        for clave, etiqueta in (("consultante", r"Consultante"), ("institucion", r"Instituci[oó]n")):
            m = re.search(etiqueta + r"\s*:?\s*\n?\s*([^\n]+)", t)
            if m and len(m.group(1).strip()) < 200:
                datos[clave] = m.group(1).strip()
    except Exception as ex:
        print(f"  ficha: {str(ex)[:100]}", flush=True)
    return datos


def main():
    pedido = json.load(open(PEDIDO, encoding="utf-8"))
    estado = json.load(open(ESTADO, encoding="utf-8")) if os.path.exists(ESTADO) else {"bajados": {}, "fallas": {}}
    presentes = ya_en_biblioteca() | en_biblioteca()
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        pg = nav.new_page(locale="es-CR")
        for d in pedido["dictamenes"]:
            i, num = str(d["id"]), d["numero"]
            if i in estado["bajados"] or not tiempo():
                continue
            if num in presentes:
                estado["bajados"][i] = "ya estaba"
                continue
            try:
                url, c = texto(pg, i)
                if len(c) < 500:
                    raise RuntimeError("texto vacío")
                m = CABECERA.search(c)
                pref = "OJ" if m and m.group(1).lower().startswith("opini") else "C"
                if not m or f"{pref}-{m.group(2).zfill(3)}-{m.group(3)[-4:]}" != num:
                    raise RuntimeError(f"la ficha {i} no corresponde a {num} ({m.group(0) if m else 'sin cabecera'})")
                fecha = m.group(3)
                meta = ficha(pg)
                time.sleep(3)
            except Exception as ex:
                estado["fallas"][i] = f"{num}: {str(ex)[:160]}"
                print(f"  {num}: {str(ex)[:160]}", flush=True)
                json.dump(estado, open(ESTADO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
                try:
                    nav.close()
                except Exception:
                    pass
                nav = pw.chromium.launch()
                pg = nav.new_page(locale="es-CR")
                continue
            cuerpo = re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t ]+\n", "\n", c))
            q = lambda s: str(s or "").replace('"', "'")
            fm = ["---", f'numero: "{num}"', f'tipo: "{TIPOS[pref][1]}"', f'fecha: "{iso(fecha)}"',
                  f'consultante: "{q(meta["consultante"])}"', f'institucion: "{q(meta["institucion"])}"', f'materia: "{q(d["materia"])}"',
                  f'temas: "{q(d.get("temas", ""))}"', f'enlace: "{url}"', f'descargado: "{date.today().isoformat()}"', "---", ""]
            carpeta = os.path.join(PGR, d["carpeta"], "Por clasificar")   # la carpeta definitiva es el punto jurídico resuelto: se decide al leerlo
            os.makedirs(carpeta, exist_ok=True)
            open(os.path.join(carpeta, f"{TIPOS[pref][0]} {num}.md"), "w", encoding="utf-8").write("\n".join(fm) + f"# {TIPOS[pref][0]} {num}\n\n" + cuerpo + "\n")
            estado["bajados"][i] = num
            estado["fallas"].pop(i, None)
            presentes.add(num)
            print(f"  bajado {num}", flush=True)
            json.dump(estado, open(ESTADO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        nav.close()
    json.dump(estado, open(ESTADO, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    pendientes = [d["numero"] for d in pedido["dictamenes"] if str(d["id"]) not in estado["bajados"]]
    nuevos = [v for v in estado["bajados"].values() if v != "ya estaba"]
    open(INFORME, "w", encoding="utf-8").write(
        f"# Dictámenes de la PGR por lista · {date.today().isoformat()}\n\n"
        f"Origen: {pedido.get('origen', '')}\n\nPedidos: {len(pedido['dictamenes'])}. Bajados: {len(nuevos)}. "
        f"Ya estaban: {len(estado['bajados']) - len(nuevos)}. Pendientes: {len(pendientes)}.\n\n"
        + ("## Fallas\n\n" + "\n".join(f"- {v}" for v in estado["fallas"].values()) + "\n" if estado["fallas"] else ""))
    print(f"bajados {len(nuevos)}; pendientes {len(pendientes)}", flush=True)


if __name__ == "__main__":
    main()
