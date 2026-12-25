"""Utilidades compartidas para los reglamentos municipales: qué hay ya en el repositorio y a qué carpeta va cada ente emisor."""
import os, re
from descargar_normas import norm

# Normas que solo reforman a otra: no se guardan; vale el texto consolidado de la norma reformada.
REFORMA = re.compile(r"^\s*(reforma|reformas|modificaci[oó]n|modifica |adici[oó]n|adiciona|deroga|fe de erratas|aclaraci[oó]n|correcci[oó]n|enmienda|ad[eé]ndum)", re.I)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGL = os.path.join(RAIZ, "Reglamentos municipales")


def inventario():
    """Ids de SINALEVI ya descargados y mapa ente emisor → (provincia, carpeta), tomado de los archivos existentes."""
    ids, mapa, cantones = set(), {}, {}
    for r, _, fs in os.walk(REGL):
        rel = os.path.relpath(r, REGL).split(os.sep)
        if len(rel) >= 2: cantones.setdefault(norm(rel[1]), (rel[0], rel[1]))
        for f in fs:
            if not f.endswith(".md"): continue
            t = open(os.path.join(r, f), encoding="utf-8").read(1500)
            p = re.search(r"param1=(\d+)", t); e = re.search(r'^ente_emisor: "([^"]*)"', t, re.M)
            if p: ids.add(p.group(1))
            if e and len(rel) >= 2: mapa.setdefault(norm(e.group(1)), (rel[0], rel[1]))
    return ids, mapa, cantones


# Entes que aún no tienen carpeta en el repositorio (o que SINALEVI escribe distinto).
EXTRA = {"municipalidad de orotina": ("Alajuela", "Orotina"), "municipalidad de poas": ("Alajuela", "Poás"),
         "municipalidad de alfaro ruiz": ("Alajuela", "Zarcero"),
         "concejo municipal distrito de penas blancas": ("Alajuela", "Concejo Municipal de Distrito de Peñas Blancas")}


def destino(emisor, mapa, cantones):
    """Provincia y carpeta para un ente emisor, o None si no se puede ubicar con certeza."""
    e = norm(emisor or "")
    if not e: return None
    if e in mapa: return mapa[e]
    if e in EXTRA: return EXTRA[e]
    m = re.match(r"(?:municipalidad|concejo municipal) (?:del? )?(?:canton (?:central )?(?:de )?)?(.+)$", e)
    if m and m.group(1) in cantones: return cantones[m.group(1)]
    if e.startswith("concejo municipal de distrito"):
        for k, v in cantones.items():
            if k.startswith("concejo municipal de distrito") and k.split()[-1] == e.split()[-1]: return v
    return None


def dictada_por(texto, carpeta, cantones):
    """SINALEVI registra a veces un reglamento a nombre de otra municipalidad (los de Puerto Jiménez, como de Jiménez).
    Devuelve (provincia, carpeta, ente) si el encabezado del texto es de otra municipalidad y la registrada no aparece
    en él; None si coincide o si no se puede decidir con certeza."""
    t = norm(texto)
    corto = {re.sub(r"^concejo municipal (?:de|del) distrito (?:de )?", "", k): v for k, v in cantones.items()}
    corto = {re.sub(r" de heredia$", "", k): v for k, v in corto.items()}
    nombres = "|".join(re.escape(k) for k in sorted(corto, key=len, reverse=True))
    m = re.search(r"\b(?:municipalidad|concejo municipal(?: de distrito)?)(?: de(?:l)?)?(?: canton)?(?: central)?(?: de)? (" + nombres + r")\b", t[:1200])
    if not m or corto[m.group(1)][1] == carpeta: return None
    propio = re.sub(r" de heredia$", "", re.sub(r"^concejo municipal (?:de|del) distrito (?:de )?", "", norm(carpeta)))
    if re.search(r"\b" + re.escape(propio) + r"\b", re.sub(r"\b" + re.escape(m.group(1)) + r"\b", " ", t)): return None
    prov, otra = corto[m.group(1)]
    return prov, otra, otra if otra.startswith("Concejo Municipal") else f"Municipalidad de {otra}"


def archivo(nombre, fecha, prov, carpeta):
    base = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", re.sub(r"\s+", " ", nombre)).strip(" .")[:150] or "Reglamento"
    anio = (fecha or "")[-4:]
    d = os.path.join(REGL, prov, carpeta); os.makedirs(d, exist_ok=True)
    ruta = os.path.join(d, f"{base} ({anio}).md"); k = 2
    while os.path.exists(ruta):
        ruta = os.path.join(d, f"{base} ({anio}) ({k}).md"); k += 1
    return ruta
