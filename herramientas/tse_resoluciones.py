#!/usr/bin/env python3
"""Resoluciones del Tribunal Supremo de Elecciones por tema, desde su sitio oficial.

Cómo funciona (igual que una persona que busca, sigue el enlace y baja la resolución):
1. Parte de semillas: números de resolución hallados con un buscador web (herramientas/tse_semillas.json).
2. Baja cada resolución directo de su página oficial (www.tse.go.cr/juris/<municipales|electorales|relevantes>/<número>.html),
   una a la vez y con pausa. Solo pide páginas de resoluciones: el buscador interno del TSE y sus índices tienen protección
   contra robots y no se tocan. Si el sitio responde con su verificación, el programa se detiene: no la evade.
3. Lee de qué trata la resolución y la clasifica por tema. Si es de uno de los temas pedidos, la guarda en
   «Jurisprudencia electoral (TSE)/Por clasificar/Resolución TSE <número>.md» (la carpeta definitiva es su ratio decidendi)
   y agrega a la cola las resoluciones que cita.
4. Guarda el avance en herramientas/tse_estado.json: cada corrida sigue donde quedó la anterior.

Uso: python herramientas/tse_resoluciones.py [--max 400] [--pausa 1.5]
"""
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import date

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARPETA = os.path.join(RAIZ, "Jurisprudencia electoral (TSE)")
SEMILLAS = os.path.join(RAIZ, "herramientas", "tse_semillas.json")
ESTADO = os.path.join(RAIZ, "herramientas", "tse_estado.json")
UA = "Mozilla/5.0 (Muniverso; biblioteca jurídica municipal; https://github.com/ecorproy/muniverso-normativa)"

# Temas, en orden de prioridad para la carpeta. Cada uno mira el asunto (encabezado) y, si hace falta, el texto completo.
TEMAS = [
    ("Violencia política", re.compile(r"violencia (contra (las )?mujeres en la )?politica|ley (n\.?\s*[°º]?\s*)?10\.?235"), 2),
    ("Paridad de género", re.compile(r"paridad"), 3),
    ("Vicealcaldías", re.compile(r"vicealcald|viceintend"), 0),
    ("Alcaldías", re.compile(r"\balcald(e|esa|ia)\b|\bintendent[ea]\b|\bintendencia\b"), 0),
    ("Sindicaturas", re.compile(r"\bsindic[oa]s?\b|\bsindicatura|concejal(es|as)? (municipales )?de distrito"), 0),
    ("Regidurías", re.compile(r"\bregidor(es|as?)?\b|\bregidur"), 0),
]
# Temas que se reconocen por el asunto solo si es sobre credenciales o el ejercicio del cargo (las de cargo municipal).
DE_CARGO = re.compile(r"credencial|amparo|cancelaci|anulaci|ejercicio del cargo|renuncia|sustituci|consulta|interpretaci|nulidad")

CODIGO = re.compile(r"\b(\d{1,5})-(M|E\d?)(-SE)?-((?:19|20)\d{2})\b")
# Nombre del archivo en el sitio del TSE: admite también las de 1996 a 1999, sin letra («0464-1998»), las «bis», las E10 y E11
# y nombres con descuidos («0927-M -2008», «1475-M-2008l»). Solo para enlaces: en el texto, «1234-1998» puede ser un oficio.
ARCHIVO = re.compile(r"(\d{1,5})(?:-(BIS))?(?:-(M|E\d{0,2}))?(-SE)?-((?:19|20)\d{2})[a-z]?", re.I)


def norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


def codigo_canonico(n, letra, se, anio):
    return f"{int(n):04d}-{letra}{se or ''}-{anio}"


def codigo_de_enlace(url):
    """Código canónico de la resolución según el nombre de su archivo; None si no es una resolución del TSE
    (p. ej. «SSC-13270-2019», que es de la Sala Constitucional)."""
    nombre = urllib.parse.unquote(url.split("?")[0].rsplit("/", 1)[-1]).rsplit(".", 1)[0]
    m = CODIGO.search(nombre)
    if m:
        return codigo_canonico(*m.groups())
    m = ARCHIVO.fullmatch(re.sub(r"\s+", "", nombre))
    if not m:
        return None
    n, bis, letra, se, anio = m.groups()
    return "-".join([f"{int(n):04d}"] + [x.strip("-").upper() for x in (bis, letra, se) if x] + [anio])


def urls(codigo, conocidas=None):
    """Direcciones posibles de una resolución, en el orden más probable (la que dio el buscador va primero).
    Se prueban pocas para no cargar el sitio: la carpeta por tipo y la extensión según la época."""
    if conocidas and codigo in conocidas:
        return [conocidas[codigo]]
    letra = codigo.split("-")[1]
    anio = int(codigo[-4:])
    carpetas = ["municipales"] if letra == "M" else ["electorales", "relevantes"]
    exts = [".html"] if anio >= 2011 else ([".htm", ".HTM"] if anio >= 2009 else [".HTM"])
    return [f"https://www.tse.go.cr/juris/{c}/{codigo}{e}" for c in carpetas for e in exts]


class Verificacion(Exception):
    pass


def bajar(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        r = urllib.request.urlopen(req, timeout=60)
    except urllib.error.HTTPError as e:
        if e.code in (403, 429):
            raise Verificacion(f"{e.code} en {url}")
        return None
    # Si el sitio redirige fuera de tse.go.cr (su verificación), se detiene.
    if "tse.go.cr" not in urllib.parse.urlparse(r.geturl()).netloc:
        raise Verificacion(f"redirigido a {urllib.parse.urlparse(r.geturl()).netloc} desde {url}")
    datos = r.read()
    muestra = datos[:3000].decode("latin-1")
    if "<title>302 Found</title>" in muestra or "validate.perfdrive.com" in muestra and "TRIBUNAL SUPREMO" not in datos.decode("latin-1").upper():
        raise Verificacion(f"verificación anti-robots en {url}")
    m = re.search(r"charset=[\"']?([\w-]+)", r.headers.get("Content-Type", "") + muestra, re.I)
    cod = (m.group(1) if m else "windows-1252").lower()
    if cod in ("iso-8859-1", "latin1", "us-ascii"):
        cod = "windows-1252"
    try:
        return datos.decode(cod)
    except (LookupError, UnicodeDecodeError):
        return datos.decode("windows-1252", errors="replace")


def a_texto(h):
    h = re.sub(r"(?is)<(head|script|style)[^>]*>.*?</\1>|<!--.*?-->", " ", h)
    h = re.sub(r"(?i)<br\s*/?>|</p>|</h\d>|</div>|</li>|</tr>|</blockquote>", "\n", h)
    h = re.sub(r"<[^>]+>", " ", h)
    t = html.unescape(h).replace("\xa0", " ")
    lineas = [re.sub(r"[ \t]+", " ", l).strip() for l in t.split("\n")]
    out = []
    for l in lineas:
        if l or (out and out[-1]):
            out.append(l)
    return "\n".join(out).strip()


UNIDADES = {"un": 1, "uno": 1, "primero": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9,
            "diez": 10, "once": 11, "doce": 12, "trece": 13, "catorce": 14, "quince": 15, "dieciseis": 16, "diecisiete": 17,
            "dieciocho": 18, "diecinueve": 19, "veinte": 20, "veintiuno": 21, "veintiun": 21, "veintidos": 22, "veintitres": 23,
            "veinticuatro": 24, "veinticinco": 25, "veintiseis": 26, "veintisiete": 27, "veintiocho": 28, "veintinueve": 29,
            "treinta": 30, "treinta y uno": 31}
MESES = {m: i for i, m in enumerate(["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "setiembre",
                                     "octubre", "noviembre", "diciembre"], 1)}
MESES["septiembre"] = 9


def fecha(texto, anio):
    """«… del dos de julio de dos mil veinticinco» → 2025-07-02 (el año se confirma con el del número)."""
    t = norm(texto[:1500])
    m = re.search(r"del? ((?:[a-z]+ y )?[a-z]+|\d{1,2})(?:º|°)? (?:de|del mes de) (" + "|".join(MESES) + r") (?:del? )?(?:ano )?(dos mil [a-z ]+?|mil novecientos [a-z ]+?|\d{4})\b", t)
    if not m:
        return f"{anio}"
    dia = m.group(1)
    d = int(dia) if dia.isdigit() else UNIDADES.get(dia)
    if not d:
        return f"{anio}"
    return f"{anio}-{MESES[m.group(2)]:02d}-{d:02d}"


def asunto(texto):
    """La línea que dice de qué trata (después del encabezado «N.° … TRIBUNAL SUPREMO DE ELECCIONES …»)."""
    lineas = [l.strip(" *") for l in texto.split("\n") if l.strip()]
    for i, l in enumerate(lineas[:40]):
        if re.search(r"TRIBUNAL SUPREMO DE ELECCIONES", l, re.I) and re.search(r"\d{1,5}-[ME]", l):
            for s in lineas[i + 1:i + 4]:
                if len(s) > 30 and not re.match(r"(?i)resultando|considerando", s):
                    return s[:600]
    for l in lineas[:12]:
        if re.match(r"(?i)(diligencias|cancelaci|recurso|solicitud|gesti|consulta|interpretaci|demanda|acci|denuncia)", l):
            return l[:600]
    return ""


def clasificar(texto, asu):
    a, t = norm(asu), norm(texto)
    temas = []
    for nombre, rx, minimo in TEMAS:
        if minimo:   # violencia política y paridad: por el asunto o por varias menciones en el texto
            if rx.search(a) or len(rx.findall(t)) >= minimo:
                temas.append(nombre)
        elif rx.search(a) and DE_CARGO.search(a):
            temas.append(nombre)
    # «Alcaldías» no cuando el asunto es de la vicealcaldía o el alcalde solo comunica la renuncia de otro.
    if "Vicealcaldías" in temas and "Alcaldías" in temas and not re.search(r"\balcald(e|esa)\b(?! (municipal )?de .{0,40}inform)", re.sub(r"vicealcald\w*", "", a)):
        temas.remove("Alcaldías")
    return temas


def guardar(codigo, url, texto, asu, temas):
    carpeta = os.path.join(CARPETA, "Por clasificar")   # la carpeta es la ratio decidendi y se decide al leerla; el tema queda en la ficha
    os.makedirs(carpeta, exist_ok=True)
    anio = codigo[-4:]
    q = lambda s: s.replace('"', "'")
    corto = re.sub(r"\s+", " ", asu).strip().rstrip(".")
    if len(corto) > 180:
        corto = corto[:180].rsplit(" ", 1)[0] + "…"
    md = ["---", f'numero: "{codigo}"', f'codigo: "{codigo}"',
          f'nombre: "{q("Tribunal Supremo de Elecciones, N.° " + codigo + (" — " + corto if corto else ""))}"',
          'ente_emisor: "Tribunal Supremo de Elecciones"', 'tipo: "Resolución"', f'fecha: "{fecha(texto, anio)}"',
          'materia: "Electoral"', f'temas: "{", ".join(temas)}"', f'enlace: "{url}"',
          f'descargado: "{date.today().isoformat()}"', 'fuente: "Tribunal Supremo de Elecciones, sitio oficial (www.tse.go.cr/juris)"',
          "---", "", f"# Resolución N.° {codigo} del Tribunal Supremo de Elecciones", "", texto, ""]
    ruta = os.path.join(carpeta, f"Resolución TSE {codigo}.md")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return os.path.relpath(ruta, RAIZ)


def cargar(ruta, defecto):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return defecto


def main():
    maximo = int(sys.argv[sys.argv.index("--max") + 1]) if "--max" in sys.argv else 400
    pausa = float(sys.argv[sys.argv.index("--pausa") + 1]) if "--pausa" in sys.argv else 1.5
    est = cargar(ESTADO, {"cola": [], "vistos": {}, "guardados": {}})
    conocidas = {}
    for s in cargar(SEMILLAS, []):
        m = CODIGO.search(s)
        if m:
            c = codigo_canonico(*m.groups())
            if s.startswith("https://"):
                conocidas[c] = s.split("?")[0]
            if c not in est["vistos"] and c not in est["cola"]:
                est["cola"].insert(0, c)
    pedidas, nuevas = 0, 0
    limite = time.time() + 60 * float(os.environ.get("MINUTOS", "1e9"))
    try:
        while est["cola"] and pedidas < maximo and time.time() < limite:
            c = est["cola"].pop(0)
            if c in est["vistos"]:
                continue
            texto, url = None, None
            for u in urls(c, conocidas):
                pedidas += 1
                h = bajar(u)
                time.sleep(pausa)
                if h and "TRIBUNAL SUPREMO DE ELECCIONES" in h.upper() and c.split("-")[0].lstrip("0") in h:
                    texto, url = a_texto(h), u
                    break
            if not texto:
                est["vistos"][c] = "no hallada"
                continue
            asu = asunto(texto)
            temas = clasificar(texto, asu)
            if not temas:
                est["vistos"][c] = "otro tema"
                continue
            est["guardados"][c] = guardar(c, url, texto, asu, temas)
            est["vistos"][c] = temas[0]
            nuevas += 1
            # Seguir las resoluciones que cita (las del mismo tipo primero).
            for m in CODIGO.finditer(texto):
                d = codigo_canonico(*m.groups())
                if d != c and d not in est["vistos"] and d not in est["cola"]:
                    est["cola"].append(d)
    except Verificacion as e:
        print(f"ALTO: el TSE pidió verificación ({e}); se detiene sin evadirla. La cola queda para la próxima corrida.")
        est["cola"].insert(0, c)
    finally:
        with open(ESTADO, "w", encoding="utf-8") as f:
            json.dump(est, f, ensure_ascii=False, indent=0, sort_keys=True)
    porTema = {}
    for r in est["guardados"].values():
        t = r.split("/")[1]
        porTema[t] = porTema.get(t, 0) + 1
    print(f"Pedidas {pedidas} páginas · {nuevas} resoluciones nuevas · en cola {len(est['cola'])} · vistas {len(est['vistos'])}")
    print("Guardadas por tema:", json.dumps(porTema, ensure_ascii=False))


if __name__ == "__main__":
    main()
