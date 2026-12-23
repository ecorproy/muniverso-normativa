#!/usr/bin/env python3
"""Genera herramientas/app/catalogo.tsv.gz a partir de las fichas del propio repositorio (sin Supabase).

Una línea por documento indexable, con las mismas columnas y las mismas reglas que usa la carga del índice
(herramientas/cerebro/actualizar.py): ruta, fuente (primera carpeta), serie (carpetas intermedias), título (nombre o
titulo de la ficha; si no, el nombre del archivo), número, fecha y enlace oficial. No entran los README, los índices
temáticos, herramientas/ ni la práctica administrativa interna.

Uso: python herramientas/app/generar_catalogo.py            escribe el catálogo
     python herramientas/app/generar_catalogo.py --revisar  solo informa cuántas líneas tendría y qué cambia
"""
import gzip, io, os, re, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SALIDA = os.path.join(RAIZ, "herramientas", "app", "catalogo.tsv.gz")


def indexables():
    archivos = subprocess.run(["git", "-C", RAIZ, "-c", "core.quotepath=off", "ls-files", "*.md"], capture_output=True, text=True, check=True).stdout.split("\n")
    for rel in sorted(archivos):
        if not rel or "/" not in rel or rel.startswith(("herramientas/", ".github/")):
            continue
        f = os.path.basename(rel)
        if f == "README.md" or f.startswith("Índice") or rel.startswith("Práctica administrativa"):
            continue
        if os.path.exists(os.path.join(RAIZ, rel)):
            yield rel


def fila(rel):
    with open(os.path.join(RAIZ, rel), encoding="utf-8", errors="ignore") as fh:
        t = fh.read(20000)
    meta = {}
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    if m:
        for l in m.group(1).splitlines():
            mm = re.match(r'([A-Za-z_áéíóúñ]+):\s*"?(.*?)"?\s*$', l)
            if mm:
                meta[mm.group(1)] = mm.group(2)
    titulo = (meta.get("nombre") or meta.get("titulo") or os.path.basename(rel)[:-3])[:500]
    campos = [rel, rel.split("/")[0], "/".join(rel.split("/")[1:-1]), titulo, meta.get("numero", ""), meta.get("fecha", ""), meta.get("enlace", "")]
    return "\t".join(re.sub(r"[\t\r\n]+", " ", c) for c in campos)


def main():
    lineas = [fila(rel) for rel in indexables()]
    texto = "\n".join(lineas) + "\n"
    previo = ""
    if os.path.exists(SALIDA):
        with gzip.open(SALIDA, "rt", encoding="utf-8") as gz:
            previo = gz.read()
    antes = {l.split("\t")[0] for l in previo.split("\n") if l}
    ahora = {l.split("\t")[0] for l in lineas}
    print(f"catálogo: {len(lineas)} documentos (antes {len(antes)}) · entran {len(ahora - antes)} · salen {len(antes - ahora)}")
    if "--revisar" in sys.argv or texto == previo:
        return
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0) as gz:   # mtime fijo: el mismo contenido da el mismo archivo
        gz.write(texto.encode("utf-8"))
    with open(SALIDA, "wb") as fh:
        fh.write(buf.getvalue())


if __name__ == "__main__":
    main()
