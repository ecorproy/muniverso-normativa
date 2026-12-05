#!/usr/bin/env python3
"""Reordena las leyes y decretos nacionales según la política de herramientas/materias.py.

Solo mueve cuando la carpeta actual no tiene ningún respaldo en el nombre de la ley y el NOMBRE decide la materia con una regla inequívoca y la carpeta actual no es esa; lo que el nombre no
decide se queda donde está (no se mueve por adivinanza). Las cinco leyes núcleo y las que la app cita por ruta no se tocan.
Uso: reordenar_materias.py            → informe (no mueve nada)
     reordenar_materias.py --todo     → informa también los cambios entre otras carpetas
     reordenar_materias.py --aplicar  → mueve con git mv y corrige «materia:» del encabezado
"""
import pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from materias import por_nombre, norm, REGLAS, EXCEPCIONES
APOYO = dict(REGLAS)

RAIZ = pathlib.Path(__file__).resolve().parent.parent
NAC = RAIZ / "Leyes y decretos nacionales"
FIJAS = {"Municipal/Ley 7794.md.md", "Municipal/Ley 7794.md", "Laboral/Ley 10159.md", "Laboral/Ley 2166.md", "Laboral/Ley 2.md", "Administrativo/Ley 6227.md",
         "Constitucional/Constitución Política.md"}
aplicar = "--aplicar" in sys.argv
mov = []
for f in sorted(NAC.rglob("*.md")):
    rel = f.relative_to(NAC).as_posix()
    if rel in FIJAS or rel.count("/") != 1:
        continue
    cab = f.read_text(encoding="utf-8", errors="ignore")[:1500]
    m = re.search(r'^nombre:\s*"(.*)"', cab, re.M)
    if not m:
        continue
    actual, nueva = rel.split("/")[0], por_nombre(m.group(1))
    num = re.search(r'^numero:\s*"(.*)"', cab, re.M)
    if num and num.group(1) in EXCEPCIONES:
        if EXCEPCIONES[num.group(1)] != actual:
            mov.append((rel, EXCEPCIONES[num.group(1)], m.group(1)))
        continue
    # Eficiente y conservador: solo se mueve lo que está claramente mal. Si el nombre respalda la carpeta actual, o la
    # carpeta es la general (Administrativo), se queda: una ley puede tocar dos materias y no se reordena por gusto.
    if actual == "Administrativo" or (actual in APOYO and re.search(APOYO[actual], norm(m.group(1)))):
        continue
    # Alcance de esta pasada: lo que entra a la carpeta Municipal o sale de ella (lo que distorsiona la búsqueda municipal).
    # El resto se informa con --todo y se decide aparte.
    if nueva and nueva != actual and ("--todo" in sys.argv or "Municipal" in (actual, nueva)):
        mov.append((rel, nueva, m.group(1)))
print(f"{len(mov)} leyes cambian de carpeta")
for rel, nueva, nombre in mov:
    print(f"  {rel} → {nueva}/ · {nombre[:90]}")
if aplicar:
    for rel, nueva, _ in mov:
        origen = NAC / rel; destino = NAC / nueva / origen.name
        if destino.exists():
            print("  YA EXISTE, se deja:", destino.relative_to(RAIZ)); continue
        destino.parent.mkdir(exist_ok=True)
        subprocess.run(["git", "-C", str(RAIZ), "mv", str(origen), str(destino)], check=True)
        t = destino.read_text(encoding="utf-8")
        destino.write_text(re.sub(r'^materia:\s*".*"', f'materia: "{nueva.lower()}"', t, count=1, flags=re.M), encoding="utf-8")
    print("Aplicado.")
