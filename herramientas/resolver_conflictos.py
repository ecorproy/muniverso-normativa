#!/usr/bin/env python3
"""Resuelve, durante un «git rebase», los conflictos que dejan dos tandas que corrieron a la vez.

- herramientas/nexus_estado.json: se unen las sentencias ya bajadas y, por consulta, se toma la página más avanzada.
- README.md de las colecciones (catálogos): se rehacen con el archivista.
- Cualquier otro archivo: se queda la versión de esta tanda.
Uso (dentro del rebase detenido): python herramientas/resolver_conflictos.py && GIT_EDITOR=true git rebase --continue
"""
import json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def git(*a, ok=False):
    r = subprocess.run(["git", "-c", "core.quotePath=false", *a], capture_output=True, text=True)
    if r.returncode and not ok:
        raise SystemExit(r.stderr)
    return r.stdout


def version(etapa, ruta):
    return git("show", f":{etapa}:{ruta}", ok=True)


catalogos = False
for ruta in [l for l in git("diff", "--name-only", "-z", "--diff-filter=U").split("\0") if l]:
    if ruta.endswith("nexus_estado.json") or ruta.endswith("nexus_estado_examen.json"):
        a = json.loads(version(2, ruta) or "{}"); b = json.loads(version(3, ruta) or "{}")
        paginas = dict(a.get("paginas", {}))
        for k, v in b.get("paginas", {}).items():
            paginas[k] = max(v, paginas.get(k, 1))
        fusion = {"hechos": sorted(set(a.get("hechos", [])) | set(b.get("hechos", []))), "paginas": paginas}
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump(fusion, f, ensure_ascii=False, indent=1)
    elif ruta.endswith("README.md"):
        git("checkout", "--theirs", "--", ruta); catalogos = True
    else:
        git("checkout", "--theirs", "--", ruta)
    git("add", "--", ruta)
if catalogos:
    import archivista
    archivista.catalogo_tse(); archivista.catalogo_tca()
    git("add", "-A", "--", str(archivista.TSE), str(archivista.TCA))
print("Conflictos resueltos")
