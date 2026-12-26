#!/usr/bin/env python3
"""Impide que una tanda de descarga pise lo que ya se clasificó por ratio decidendi.

Se corre después de «git rebase origin/main» y antes de «git push». Compara la tanda (HEAD) con lo publicado (origin/main):
- Si una sentencia ya clasificada cambió, se repone la versión publicada.
- Si la tanda agregó una sentencia que ya está publicada en otra carpeta de la misma colección, se retira la copia agregada.
Si hubo que corregir algo, se rehace el catálogo del TCA y se enmienda el commit de la tanda. Nunca toca lo que ya estaba publicado.
Uso: python herramientas/proteger_clasificadas.py [base]   (base por defecto: origin/main)
"""
import subprocess, sys, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
MARCA = '\nclasificacion: "Por '
PROPIOS = ("README.md", "Índice temático.md", "Índice por artículo del Código Municipal.md")


def git(*a, ok=False):
    r = subprocess.run(["git", "-c", "core.quotePath=false", *a], capture_output=True, text=True, cwd=RAIZ)
    if r.returncode and not ok:
        raise SystemExit(r.stderr)
    return r.stdout


def lista(*a):
    return [x for x in git(*a).split("\0") if x]


def main(base="origin/main"):
    publicados = [r for r in lista("ls-tree", "-r", "-z", "--name-only", base) if r.startswith("Jurisprudencia ") and r.endswith(".md")]
    donde = {}
    for r in publicados:
        donde.setdefault((r.split("/")[0], r.rsplit("/", 1)[-1]), []).append(r)
    repuestas, retiradas = [], []
    for r in lista("diff", "--no-renames", "--name-only", "--diff-filter=MD", "-z", base, "HEAD"):
        if r.startswith("Jurisprudencia ") and r.endswith(".md") and not r.endswith(PROPIOS):
            if MARCA in git("show", f"{base}:{r}").split("\n---\n")[0]:
                git("checkout", base, "--", r)
                repuestas.append(r)
    for r in lista("diff", "--no-renames", "--name-only", "--diff-filter=A", "-z", base, "HEAD"):
        otras = [x for x in donde.get((r.split("/")[0], r.rsplit("/", 1)[-1]), []) if x != r]
        if otras and r.endswith(".md") and not r.endswith(PROPIOS):
            if any(MARCA in git("show", f"{base}:{x}").split("\n---\n")[0] for x in otras):
                git("rm", "-q", "-f", "--", r)
                retiradas.append(r)
    if repuestas or retiradas:
        sys.path.insert(0, str(RAIZ / "herramientas"))
        import archivista
        for col in {r.split("/")[0] for r in repuestas + retiradas}:
            for nombre in PROPIOS:   # catálogo e índice vuelven a los publicados: los de la tanda apuntan a rutas que ya no existen
                if git("ls-tree", "--name-only", base, "--", f"{col}/{nombre}"):
                    git("checkout", base, "--", f"{col}/{nombre}")
        archivista.catalogo_tca()
        git("add", "-A", "--", *{r.split("/")[0] for r in repuestas + retiradas}, str(archivista.TCA))
        if subprocess.run(["git", "diff", "--quiet", base, "--cached"], cwd=RAIZ).returncode:
            git("commit", "-q", "--amend", "--no-edit")
        else:
            git("reset", "-q", "--hard", base)   # la tanda no aportaba nada nuevo
    print(f"Clasificadas protegidas: {len(repuestas)} repuestas, {len(retiradas)} copias retiradas")
    return repuestas, retiradas


if __name__ == "__main__":
    main(*sys.argv[1:2])
