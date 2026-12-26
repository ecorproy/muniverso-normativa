#!/usr/bin/env python3
"""Archivista: repara, describe y clasifica la jurisprudencia municipal bajada del TSE y de NexusPJ.

Cuadro de clasificación (TSE):
  Serie (tipo de asunto) → Subserie (cargo) · y en cada ficha: causal, resultado, municipalidad, órgano, fecha y hora.
Cuadro de clasificación (NexusPJ, Tribunal Contencioso Administrativo como jerarca impropio):
  Serie (veto, apelación contra acuerdos del Concejo, apelación contra actos del alcalde, otros asuntos de jerarquía
  impropia y, para lo que no es jerarquía impropia, otros procesos contencioso-administrativos) · y en cada ficha:
  resultado, municipalidad, sección.

Todo sale del texto de la resolución (encabezado, asunto, «Por tanto»); nada se inventa: lo que no consta queda vacío.
Uso: archivista.py              reclasifica todo y rehace los catálogos (README.md de cada colección)
     archivista.py --catalogos  solo rehace los catálogos
"""
import collections, datetime, json, pathlib, re, sys, unicodedata

try:
    import ftfy
except ImportError:  # sin ftfy no se repara la codificación, pero el resto funciona
    ftfy = None

RAIZ = pathlib.Path(__file__).resolve().parent.parent
TSE = RAIZ / "Jurisprudencia electoral (TSE)"
TCA = RAIZ / "Jurisprudencia contencioso administrativa (TCA)"

CANTONES = """San José|Escazú|Desamparados|Puriscal|Tarrazú|Aserrí|Mora|Goicoechea|Santa Ana|Alajuelita|Vázquez de Coronado|Vásquez de Coronado|Coronado|Acosta|Tibás|
Moravia|Montes de Oca|Turrubares|Dota|Curridabat|Pérez Zeledón|León Cortés|Alajuela|San Ramón|Grecia|San Mateo|Atenas|Naranjo|Palmares|Poás|
Orotina|San Carlos|Zarcero|Sarchí|Valverde Vega|Upala|Los Chiles|Guatuso|Río Cuarto|Cartago|Paraíso|La Unión|Jiménez|Turrialba|Alvarado|Oreamuno|
El Guarco|Heredia|Barva|Santo Domingo|Santa Bárbara|San Rafael|San Isidro|Belén|Flores|San Pablo|Sarapiquí|Liberia|Nicoya|Santa Cruz|Bagaces|
Carrillo|Cañas|Abangares|Tilarán|Nandayure|La Cruz|Hojancha|Puntarenas|Esparza|Buenos Aires|Montes de Oro|Osa|Quepos|Aguirre|Golfito|Coto Brus|
Parrita|Corredores|Garabito|Monteverde|Puerto Jiménez|Limón|Pococí|Siquirres|Talamanca|Matina|Guácimo|Cóbano|Lepanto|Paquera|Colorado|
Tucurrique|Peñas Blancas|Cervantes""".replace("\n", "").split("|")
CANTONES.sort(key=len, reverse=True)
NORMAL = {"Coronado": "Vázquez de Coronado", "Vásquez de Coronado": "Vázquez de Coronado", "Valverde Vega": "Sarchí", "Aguirre": "Quepos"}

# ---------------------------------------------------------------- reparación del texto
def reparar(t, vocab=None):
    """Texto UTF-8 que se leyó como windows-1252 («cancelaciÃ³n» → «cancelación»)."""
    if "Ã" not in t and "Â" not in t and "â€" not in t:
        return t
    # Comillas y rayas cuyo último byte tampoco existe en windows-1252 (” = E2 80 9D).
    t = re.sub("â€[\ufffd\x9d]", "”", t)
    # Los bytes 0x81, 0x8D, 0x8F, 0x90 y 0x9D no existen en windows-1252: «Á» e «Í» quedaron como «Ã» + carácter perdido.
    def perdido(m):
        if vocab:
            for c in "ÁÍ":
                pal = m.group(1) + c + m.group(2)
                if pal.lower() in vocab:
                    return c
        return "Á"
    t = re.sub(r"(\w*)Ã[\ufffd\x81\x8d\x8f\x90\x9d](\w*)", lambda m: m.group(1) + perdido(m) + m.group(2), t)
    if ftfy:
        t = ftfy.fix_text(t, unescape_html=False, fix_line_breaks=False)
    # «Â» suelta: resto de un espacio duro mal leído (no es letra del español).
    return re.sub(r"Â(?=\s|$)", "", t.replace("\u00c2\u00a0", " ").replace("Â°", "°").replace("Âº", "º"))


# ---------------------------------------------------------------- tildes separadas de la palabra
# Nexus entrega a veces la letra acentuada separada de su palabra («San Jos é», «resoluci ó n», «artí culo»). Solo se une
# cuando la palabra unida existe en el vocabulario de las sentencias limpias del acervo; lo dudoso se deja igual. El cambio
# únicamente quita espacios.
_ACC = "áéíóúñüÁÉÍÓÚÑÜ"
_LET = "A-Za-zÁÉÍÓÚÑÜáéíóúñü"
_SUELTA = re.compile(rf"(?<![{_LET}])([{_LET}]+) ([{_ACC}])(?: ([{_LET}]+))?(?![{_LET}])")
_PEGADA = re.compile(rf"(?<![{_LET}])([{_LET}]+[{_ACC}]) ([{_LET}]+)(?![{_LET}])")
_VOCAB = None


def vocabulario_sentencias(tope=1500):
    """Frecuencia de las palabras de las sentencias del acervo que no tienen ninguna tilde separada."""
    global _VOCAB
    if _VOCAB is None:
        v = collections.Counter(); n = 0
        for p in sorted(TCA.rglob("*.md")) + sorted(TSE.rglob("*.md")):
            if p.name == "README.md" or p.name.startswith("Índice "):
                continue
            t = p.read_text(encoding="utf-8").partition("\n---\n")[2]
            if re.search(rf"[{_LET}] [{_ACC}] [{_LET}]", t):
                continue
            v.update(w.lower() for w in re.findall(rf"[{_LET}]+", t)); n += 1
            if n >= tope:
                break
        _VOCAB = collections.Counter({k: c for k, c in v.items() if c >= 3})
    return _VOCAB


def unir_tildes(cuerpo, vocab=None):
    """Une las tildes separadas de un texto; devuelve el texto igual si no tiene el defecto de forma sistemática."""
    sueltas = len(re.findall(rf"[{_LET}] [{_ACC}] [{_LET}]", cuerpo))
    pegadas = len(_PEGADA.findall(cuerpo))
    if sueltas < 10 and pegadas < 10:
        return cuerpo
    V = vocab if vocab is not None else vocabulario_sentencias()
    original = cuerpo

    def suelta(m):
        izq, a, der = m.group(1), m.group(2), m.group(3)
        if der and V.get((izq + a + der).lower(), 0) >= 3:
            return izq + a + der
        fin = (izq + a).lower()
        if V.get(fin, 0) >= 5 and V.get(izq.lower(), 0) * 20 < V[fin] and a.lower() != "ñ":
            return izq + a + (" " + der if der else "")
        if der:
            ini = (a + der).lower()
            if V.get(ini, 0) >= 5 and V.get(der.lower(), 0) * 20 < V[ini] and V.get(izq.lower(), 0) >= 3:
                return izq + " " + a + der
        return m.group(0)

    if sueltas >= 10:
        previo = None
        while previo != cuerpo:
            previo = cuerpo
            cuerpo = _SUELTA.sub(suelta, cuerpo)

    def pegada(m):
        izq, der = m.group(1), m.group(2)
        return izq + der if V.get((izq + der).lower(), 0) >= 5 and V.get(izq.lower(), 0) < 3 else m.group(0)

    if sum(1 for m in _PEGADA.finditer(cuerpo) if pegada(m) != m.group(0)) >= 10:
        cuerpo = _PEGADA.sub(pegada, cuerpo)
    return cuerpo if cuerpo.replace(" ", "") == original.replace(" ", "") else original


# ---------------------------------------------------------------- números y fechas en letras
U = {"cero": 0, "primero": 1, "primer": 1, "un": 1, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8, "nueve": 9,
     "diez": 10, "once": 11, "doce": 12, "trece": 13, "catorce": 14, "quince": 15, "dieciséis": 16, "dieciseis": 16, "diecisiete": 17,
     "dieciocho": 18, "diecinueve": 19, "veinte": 20, "veintiún": 21, "veintiuno": 21, "veintiuna": 21, "veintidós": 22, "veintidos": 22,
     "veintitrés": 23, "veintitres": 23, "veinticuatro": 24, "veinticinco": 25, "veintiséis": 26, "veintiseis": 26, "veintisiete": 27,
     "veintiocho": 28, "veintinueve": 29, "treinta": 30, "cuarenta": 40, "cincuenta": 50, "sesenta": 60, "setenta": 70, "ochenta": 80,
     "noventa": 90, "cien": 100, "ciento": 100, "novecientos": 900}
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "setiembre", "octubre", "noviembre", "diciembre"]


def numero(palabras):
    total, actual = 0, 0
    for p in re.findall(r"[a-záéíóúñ]+", palabras.lower().replace("veiti", "veinti")):
        if p == "y":
            continue
        if p == "mil":
            total += (actual or 1) * 1000; actual = 0
        elif p in U:
            actual += U[p]
        else:
            return None
    return total + actual


def fecha_hora(cuerpo):
    """Fecha y hora del encabezado («San José, a las catorce horas del veintitrés de enero de dos mil veintiséis»)."""
    cab = " ".join(cuerpo[:1200].split())
    cab = re.sub(r"minutos(?=del?\b)", "minutos ", cab)
    m = re.search(r"a\s+(?:las\s+)?(.{1,80}?)\s+(?:horas?|hrs\.?)\b(.{0,60}?)\s+del?\s+(\S+(?:\s+y\s+\S+)?)\s+de\s+(%s)\s+(?:de|del)\s+(.{4,40}?)[\.\-,;]" % "|".join(MESES + ["septiembre"]), cab, re.I)
    if not m:
        return "", ""
    hora_txt, minutos_txt, dia_txt, mes, anno_txt = m.groups()
    def num(s):
        s = s.strip()
        return int(s) if s.isdigit() else numero(s)
    mes_n = (MESES.index(mes.lower()) if mes.lower() in MESES else 8) + 1
    dia = num(re.sub(r"(?i)^(el|día)\s+", "", dia_txt))
    anno = num(anno_txt)
    hh = mm = None
    hm = re.match(r"(\d{1,2})[:.](\d{2})$", hora_txt.strip())
    if hm:
        hh, mm = int(hm.group(1)), int(hm.group(2))
    else:
        partes = re.split(r"\s+(?:horas?\s+)?(?:con\s+)?", hora_txt.strip(), maxsplit=0)
        hh = num(hora_txt.split(" con ")[0]) if " con " in hora_txt else num(partes[0]) if partes else None
        if hh is None:
            # «trece horas quince minutos»: la hora es la primera palabra y lo demás, minutos
            hh = num(hora_txt.split()[0]) if hora_txt.split() else None
        # «trece horas y treinta minutos»: si los minutos vienen después de «horas», se leen solo de ahí
        mm_txt = (re.search(r"^\s*(?:y\s+|con\s+)?((?:\S+\s+y\s+)?\S+)\s+minutos?", minutos_txt)
                  or re.search(r"(?:^|\s)(?:con\s+)?((?:\S+\s+y\s+)?\S+)\s+minutos?", hora_txt + " " + minutos_txt))
        mm = num(mm_txt.group(1)) if mm_txt else 0
    fecha = f"{anno:04d}-{mes_n:02d}-{dia:02d}" if (dia and anno and 1 <= dia <= 31 and 1900 < anno < 2100) else ""
    hora = f"{hh:02d}:{(mm or 0):02d}" if (hh is not None and 0 <= hh <= 23 and (mm or 0) < 60) else ""
    return fecha, hora


# ---------------------------------------------------------------- utilidades
def por_tanto(cuerpo):
    partes = re.split(r"(?i)\bpor\s+tanto\b\s*[:.\-]?", cuerpo)
    return " ".join(partes[-1].split())[:900] if len(partes) > 1 else ""


def municipalidad(*textos):
    for t in textos:
        if not t:
            continue
        cuenta = collections.Counter()
        for m in re.finditer(r"(?i)(?:municipalidad|concejo municipal(?:\s+de\s+distrito)?|cant[oó]n|alcald[ií]a|(?:vice)?alcald(?:e|esa)s?(?:\s+(?:municipal|propietari[oa]|suplente))?|regidor(?:a|es|as)?(?:\s+(?:propietari[oa]s?|suplentes?))?|s[ií]ndic[oa]s?(?:\s+(?:propietari[oa]s?|suplentes?))?|intendente)\s+(?:del?\s+)?(?:la\s+)?(?:cant[oó]n\s+(?:de\s+)?)?(" + "|".join(map(re.escape, CANTONES)) + r")\b", t):
            c = next(x for x in CANTONES if x.lower() == m.group(1).lower())
            cuenta[NORMAL.get(c, c)] += 1
        if cuenta:
            return cuenta.most_common(1)[0][0]
    return ""


def campo(cab, nombre):
    m = re.search(r'^%s:\s*"(.*)"\s*$' % nombre, cab, re.M)
    return m.group(1) if m else ""


def q(s):
    return " ".join(str(s or "").replace('"', "'").split())


# ---------------------------------------------------------------- TSE
CARGOS = [  # (patrón, subserie) — el primero que aparece en el texto manda
    (r"vicealcald|alcald(?:e|esa)s?\s+(?:primer[oa]?\s+|segund[oa]\s+)?suplente|primer[oa]?\s+alcald(?:e|esa)\s+suplente", "Vicealcaldías"),
    (r"intendent", "Intendencias"),
    (r"concejal(?:es|as)?\s+(?:propietari|suplent|de\s+distrito)|concejo\s+municipal\s+de\s+distrito|concejos?\s+de\s+distrito", "Concejos de distrito"),
    (r"s[ií]ndic|sindicatura", "Sindicaturas"),
    (r"regidor|regidur", "Regidurías"),
    (r"alcald", "Alcaldías"),
]


def cargo(*textos):
    for t in textos:
        if not t:
            continue
        hallados = [(m.start(), sub) for pat, sub in CARGOS for m in [re.search(pat, t, re.I)] if m]
        if hallados:
            return min(hallados)[1]
    return ""


def serie_tse(asunto, pt, cuerpo):
    a = asunto.lower(); p = pt.lower()
    if "paridad" in a or ("paridad" in p and "interpret" in p) or cuerpo.lower().count("paridad") >= 8 \
            or "sexo de los encabezamientos" in a + p:
        return "Paridad de género"
    if "violencia política" in a or "violencia contra las mujeres en la política" in a or cuerpo.lower().count("violencia política") >= 3:
        return "Violencia política"
    if "amparo electoral" in a:
        return "Recursos de amparo electoral"
    if re.search(r"^(solicitud de )?(consulta|interpretaci[oó]n|opini[oó]n consultiva)", a) or re.search(r"evacua la consulta|se aclara la consulta|se interpreta", p):
        return "Consultas e interpretaciones"
    if re.search(r"^(recursos?\s+de\s+(reconsideraci|revocatoria|revisi|adici|aclaraci)|incidente|gesti[oó]n\s+de\s+(adici|aclaraci)|solicitud\s+de\s+(adici|aclaraci))", a):
        return "Recursos contra resoluciones del TSE"
    if "recurso de apelación" in a:
        return "Recursos de apelación electoral"
    if "demanda de nulidad" in a:
        return "Demandas de nulidad"
    if "cancelación de credencial" in a or "cancelacion de credencial" in a or a.startswith("denuncia") or re.search(r"cancel[ae]\w*\s+(la|las)?\s*credencial", p):
        return "Cancelación de credenciales"
    if re.search(r"declaratoria|sustituci[oó]n|designaci[oó]n", a):
        return "Declaratorias y sustituciones"
    if "credencial" in cuerpo[:3000].lower():
        return "Cancelación de credenciales"
    return "Otros asuntos municipales"


CAUSALES = [   # causales que la ley define; se buscan en el asunto, el «Por tanto» y el inicio de la resolución
    (r"falleci|deceso|defunci", "Fallecimiento"),
    (r"\brenunci", "Renuncia"),
    (r"a partir del 1\.?\s?[°º]?\s?de mayo de 2026|resultó electa?\s+(?:como\s+)?diputad|asumir\w*\s+(?:el cargo|como)\s+(?:de\s+)?diputad", "Elección a otro cargo"),
    (r"ausencia|ausent[oa]|inasistencia|dejó de asistir|no ha asistido", "Ausencias injustificadas"),
    (r"cambio de domicilio|traslad\w+ (?:su )?(?:domicilio|residencia)|domicilio electoral", "Cambio de domicilio"),
    (r"hostigamiento sexual|acoso sexual", "Hostigamiento sexual"),
    (r"violencia pol[ií]tica", "Violencia política"),
    (r"inhabilitaci|sentencia penal|condenad", "Condena penal o inhabilitación"),
]
CAUSALES_INICIO = [   # se buscan solo en el asunto y los resultandos (no en el «Por tanto», donde se notifica a todos)
    (r"procuradur[ií]a de la [eé]tica|incoad\w* por la procuradur", "Gestión de la Procuraduría de la Ética Pública"),
    (r"enriquecimiento il[ií]cito|ley contra la corrupci|control interno|hacienda p[uú]blica|contralor[ií]a general de la rep[uú]blica\W.{0,120}(?:recomend|informe|solicit|remit)", "Faltas a la probidad (gestión de la Contraloría)"),
    (r"incompatib|prohibici[oó]n|parentesco", "Incompatibilidad o prohibición"),
]


def causal(serie, asunto, pt, cuerpo):
    if serie != "Cancelación de credenciales":
        return ""
    for t in (asunto, pt[:400]):
        for pat, nombre in CAUSALES:
            if re.search(pat, t or "", re.I):
                return nombre
    inicio = cuerpo[: (re.search(r"(?i)\bconsiderando\b", cuerpo) or re.search(r"$", cuerpo)).start()][:6000]
    for pat, nombre in CAUSALES + CAUSALES_INICIO:
        if re.search(pat, inicio, re.I | re.S):
            return nombre
    if re.search(r"(?i)formulad|interpuest|promovid|presentad|gesti[oó]n confidencial|denuncia", asunto):
        return "Denuncia de parte por faltas en el cargo"
    # Último recurso: la causal que la resolución discute en sus considerandos (la primera de la lista que aparezca).
    hallados = [(m.start(), n) for pat, n in CAUSALES for m in [re.search(pat, cuerpo, re.I)] if m]
    return min(hallados)[1] if hallados else "Otra causal"


def resultado_tse(pt):
    p = pt.lower()[:400]
    for pat, r in [(r"^\W*se var[ií]a", "Variación de criterio"), (r"rechaz\w* de plano", "Rechazo de plano"), (r"rechaz\w* por el fondo", "Rechazada"), (r"\bcanc[eé]l(?:a|an|e|ese|ense|ar|ase|aron)\b|se ordena cancelar", "Se cancela la credencial"),
                   (r"con lugar", "Con lugar"), (r"sin lugar", "Sin lugar"), (r"rechaz\w* por el fondo|se rechaza", "Rechazada"),
                   (r"evacua|se aclara la consulta|se contesta la (?:opini[oó]n )?consult", "Consulta evacuada"), (r"interpret|establece las siguientes reglas", "Interpretación"),
                   (r"archív|archiv", "Archivo"), (r"improcedente", "Improcedente"), (r"téngase|designa", "Designación o sustitución"),
                   (r"^\W*comun[ií]quese|rem[ií]tase", "Remisión a otra autoridad")]:
        if re.search(pat, p):
            return r
    return "Otro"


def fichas_revisadas():
    """Datos de ficha corregidos a mano tras leer la resolución; mandan sobre lo que deduce el programa."""
    global _REVISADAS
    if _REVISADAS is None:
        p = RAIZ / "herramientas" / "tse_fichas_revisadas.json"
        _REVISADAS = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    return _REVISADAS


_REVISADAS = None


def ficha_tse(cuerpo, codigo):
    lineas = [l.strip() for l in cuerpo.split("\n") if l.strip() and not l.startswith("#")]
    asunto = ""
    for l in lineas[1:6]:
        if re.match(r"(?i)^(resultando|considerando)", l):
            break
        if not re.match(r"(?i)^n\.?\s*[°º]", l) and len(l) > 25:
            asunto = l; break
    pt = por_tanto(cuerpo)
    serie = serie_tse(asunto, pt, cuerpo)
    if serie == "Cancelación de credenciales":
        sub = cargo(pt[:300], re.split(r"(?i)\bcontra\b|\bque ostenta\b", asunto)[-1], asunto, cuerpo[:4000])
    elif serie == "Recursos de amparo electoral":
        sub = cargo(re.split(r"(?i)\bcontra\b", asunto)[0], asunto)
    else:
        sub = cargo(asunto, pt[:300])
    fecha, hora = fecha_hora(cuerpo)
    organo = "Sección Especializada" if re.search(r"SECCI[OÓ]N ESPECIALIZADA", cuerpo[:600], re.I) else "Pleno"
    ficha = {
        "serie": serie, "cargo": sub or "Varios cargos", "causal": causal(serie, asunto, pt, cuerpo), "resultado": resultado_tse(pt),
        "municipalidad": municipalidad(asunto, pt, cuerpo[:5000]), "organo": organo, "fecha": fecha, "hora": hora,
        "asunto": asunto, "por_tanto": pt[:400],
    }
    ficha.update(fichas_revisadas().get(codigo, {}))
    return ficha


def archivar_tse(codigo, enlace, cuerpo, descargado=None):
    """Escribe la resolución en su lugar del cuadro y devuelve la ruta. Borra copias del mismo código en otro lugar."""
    for viejo in TSE.rglob(f"Resolución TSE {codigo}.md"):
        if campo(viejo.read_text(encoding="utf-8").split("\n---\n", 1)[0], "clasificacion").startswith("Por ratio"):
            return viejo   # ya se leyó y se ubicó por su ratio: la descarga no la toca
    cuerpo = reparar(cuerpo)
    f = ficha_tse(cuerpo, codigo)
    carpeta = TSE / POR_CLASIFICAR   # la carpeta es la ratio decidendi: se decide al leerla; el tipo de asunto queda en `temas`
    carpeta.mkdir(parents=True, exist_ok=True)
    destino = carpeta / f"Resolución TSE {codigo}.md"
    for viejo in TSE.rglob(f"Resolución TSE {codigo}.md"):
        if viejo != destino:
            viejo.unlink()
    nombre = f"Tribunal Supremo de Elecciones, N.° {codigo}" + (f" — {f['asunto'][:160]}" if f["asunto"] else "")
    cab = [
        "---", f'numero: "{codigo}"', f'codigo: "{codigo}"', f'nombre: "{q(nombre)}"', 'ente_emisor: "Tribunal Supremo de Elecciones"',
        f'organo: "{f["organo"]}"', 'tipo: "Resolución"', f'fecha: "{f["fecha"]}"', f'hora: "{f["hora"]}"', 'materia: "Electoral municipal"',
        f'serie: "{POR_CLASIFICAR}"', f'cargo: "{f["cargo"]}"', f'causal: "{f["causal"]}"', f'resultado: "{f["resultado"]}"',
        f'municipalidad: "{f["municipalidad"]}"', f'temas: "{f["serie"]}"', f'enlace: "{enlace}"',
        f'descargado: "{descargado or datetime.date.today().isoformat()}"', 'fuente: "Tribunal Supremo de Elecciones, sitio oficial (www.tse.go.cr/juris)"',
        "---", "",
    ]
    texto = cuerpo.strip()
    if not texto.startswith("# "):
        texto = f"# Resolución N.° {codigo} del Tribunal Supremo de Elecciones\n\n" + texto
    destino.write_text("\n".join(cab) + texto + "\n", encoding="utf-8")
    return destino


# ---------------------------------------------------------------- NexusPJ (TCA)
SERIES_TCA = ["Veto municipal", "Apelación contra acuerdos del Concejo", "Apelación contra actos del alcalde",
              "Apelación contra actos de funcionarios municipales", "Apelación por inadmisión", "Jerarquía impropia municipal",
              "Otros procesos contencioso-administrativos"]

# La serie «Jerarquía impropia municipal» no es un cajón por defecto: solo recibe lo que el propio documento identifica como
# jerarquía impropia (por la clase del asunto o por el texto). Lo demás (procesos de conocimiento, amparos de legalidad,
# medidas cautelares, ejecuciones de sentencia…) va a «Otros procesos contencioso-administrativos».
JERARQUIA = re.compile(r"jerarqu\s*[ií]\s*a\s+impropia|jerarca\s+impropi|contralor\w*\s+no\s+jer\s*[aá]\s*rquic|control\s+no\s+jer\s*[aá]\s*rquic|impropi[oa]", re.I)
CLASES_JERARQUIA = {"jerarquía impropia", "jerarquía impropia (municipal)", "recurso jerárquico impropio", "apelación municipal",
                    "recurso de apelación", "veto", ""}


def es_jerarquia_impropia(clase, cuerpo):
    return clase.strip().lower() in CLASES_JERARQUIA or bool(JERARQUIA.search(clase) or JERARQUIA.search(cuerpo))


def serie_tca(clase, cuerpo):
    c = clase.lower(); t = cuerpo.lower()
    if "veto" in c or ("apelaci" not in c and len(re.findall(r"\bveto", t)) >= 3):
        return "Veto municipal"
    inicio = t[:5000]
    if "inadmisi" in c or re.search(r"apelaci[oó]n\s+por\s+inadmisi[oó]n", inicio):
        return "Apelación por inadmisión"
    if re.search(r"acto\s+(?:administrativo\s+)?(?:dictado|emitido)\s+por\s+(?:el|la)\s+alcald|resoluci[oó]n\s+(?:n[°º.]?\s*\S+\s+)?de\s+la\s+alcald|apelaci[oó]n\s+contra\s+(?:lo\s+resuelto\s+por\s+)?(?:el|la)\s+alcald", inicio):
        return "Apelación contra actos del alcalde"
    if re.search(r"acuerdo", inicio) and re.search(r"apelaci", inicio + c):
        return "Apelación contra acuerdos del Concejo"
    if re.search(r"apelaci", inicio + c) and re.search(r"(?:funcionari[oa]|servidor[a]?|trabajador[a]?)\s+municipal|departamento\s+de\s+|jefatura\s+de\s+|direcci[oó]n\s+de\s+", inicio):
        return "Apelación contra actos de funcionarios municipales"
    return "Jerarquía impropia municipal" if es_jerarquia_impropia(clase, cuerpo) else "Otros procesos contencioso-administrativos"


def resultado_tca(pt):
    p = pt.lower()[:300]
    for pat, r in [(r"mal elevad", "Mal elevado"), (r"inadmisib|extempor", "Inadmisible"), (r"rechaz\w* de plano|ad portas", "Rechazo de plano"),
                   (r"se acoge|con lugar|se anula", "Con lugar (se acoge)"), (r"sin lugar|se rechaza|se confirma", "Sin lugar (se rechaza o confirma)"),
                   (r"improcedente", "Improcedente"), (r"archiv", "Archivo")]:
        if re.search(pat, p):
            return r
    return "Otro"


# Series ya ordenadas por ratio decidendi: la búsqueda no decide la carpeta. Lo nuevo entra a «Por clasificar» y se ubica
# después de leerlo (ver «clasificacion» y «ratio» en la ficha).
POR_CLASIFICAR = "Por clasificar"
TCA_POR_RATIO = {"Apelación contra acuerdos del Concejo", "Veto municipal", "Jerarquía impropia municipal",
                 "Apelación contra actos del alcalde", "Apelación contra actos de funcionarios municipales",
                 "Apelación por inadmisión", "Otros procesos contencioso-administrativos"}


def carpeta_tca(serie):
    return POR_CLASIFICAR if serie in TCA_POR_RATIO else serie


def archivar_tca(ruta):
    t = ruta.read_text(encoding="utf-8")
    cab, _, cuerpo = t[3:].partition("\n---\n")
    if campo(cab, "clasificacion").startswith("Por ratio"):
        return ruta   # ya se leyó y se ubicó por su ratio: la descarga no la mueve
    clase = campo(cab, "clase")
    serie = serie_tca(clase, cuerpo)
    pt = por_tanto(cuerpo)
    extra = {"serie": carpeta_tca(serie), "resultado": resultado_tca(pt), "municipalidad": municipalidad(cuerpo[:6000], cuerpo),
             "materia": f"Contencioso administrativo ({serie})" if serie == SERIES_TCA[-1] else f"Municipal ({serie})"}
    lineas = [l for l in cab.strip("\n").split("\n") if not re.match(r"^(serie|resultado|municipalidad|materia):", l)]
    pos = next((i for i, l in enumerate(lineas) if l.startswith("descriptores:")), len(lineas))
    for k in ("materia", "serie", "resultado", "municipalidad"):
        lineas.insert(pos, f'{k}: "{q(extra[k])}"'); pos += 1
    destino = TCA / carpeta_tca(serie) / ruta.name
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text("---\n" + "\n".join(lineas) + "\n---\n" + cuerpo, encoding="utf-8")
    if destino != ruta:
        ruta.unlink()
    return destino


# ---------------------------------------------------------------- catálogos
def leer_ficha(p):
    cab = p.read_text(encoding="utf-8").split("\n---\n", 1)[0]
    return {k: campo(cab, k) for k in ("codigo", "numero", "fecha", "serie", "temas", "cargo", "causal", "resultado", "municipalidad", "organo", "expediente", "nombre", "ente_emisor",
                                       "sentido_del_fallo", "ratio", "clasificacion")}


def catalogo_tse():
    fichas = [(p, leer_ficha(p)) for p in TSE.glob("*/*.md")]
    clave = lambda x: unicodedata.normalize("NFD", x).encode("ascii", "ignore").lower()
    por_ratio = collections.defaultdict(list)
    for p, f in fichas:
        por_ratio[p.parent.name].append((p, f))
    orden = sorted(por_ratio, key=clave)
    out = ["# Jurisprudencia electoral municipal del Tribunal Supremo de Elecciones", "",
           "Resoluciones del TSE sobre cargos municipales de elección popular, ordenadas por ratio decidendi: la carpeta es la razón que",
           "decidió el caso. La ficha resume esa razón en `ratio`, con su considerando y el resultado; el tipo de asunto queda en `temas` y,",
           "cuando corresponde, el cargo y la causal en sus campos. Lo nuevo entra a «Por clasificar» hasta que se lee.", "",
           f"Total: {len(fichas)} resoluciones · actualizado {datetime.date.today().isoformat()}", "",
           "| Carpeta | Resoluciones |", "|---|---|"] + [f"| {s} | {len(por_ratio[s])} |" for s in orden] + [""]
    for s in orden:
        out += [f"## {s} ({len(por_ratio[s])})", "", "| Resolución | Fecha | Municipalidad | Resultado | Ratio |", "|---|---|---|---|---|"]
        for p, f in sorted(por_ratio[s], key=lambda x: (x[1]["fecha"], x[0].name), reverse=True):
            rel = p.relative_to(TSE).as_posix().replace(" ", "%20").replace("(", "%28").replace(")", "%29")
            out.append(f"| [{f['codigo']}]({rel}) | {f['fecha']} | {f['municipalidad']} | {f['sentido_del_fallo'] or f['resultado']} | {f['ratio'].replace('|', '/')} |")
        out.append("")
    (TSE / "README.md").write_text("\n".join(out), encoding="utf-8")
    return len(fichas)


def catalogo_tca():
    fichas = [(p, leer_ficha(p)) for s in SERIES_TCA for p in (TCA / s).glob("*.md")]
    previo = (TCA / "README.md").read_text(encoding="utf-8") if (TCA / "README.md").exists() else ""
    previo = previo.split("\n## Catálogo de jerarquía impropia municipal (NexusPJ)")[0].rstrip()
    out = [previo, "", "## Catálogo de jerarquía impropia municipal (NexusPJ)", "",
           "Sentencias del Tribunal Contencioso Administrativo como jerarca impropio de las municipalidades, bajadas de NexusPJ,",
           "clasificadas por serie; el resultado sale del «Por tanto».", "", f"Total: {len(fichas)} · actualizado {datetime.date.today().isoformat()}", ""]
    for s in SERIES_TCA:
        its = [x for x in fichas if x[1]["serie"] == s]
        if not its:
            continue
        out += [f"### {s} ({len(its)})", "", "| Sentencia | Fecha | Municipalidad | Resultado | Expediente |", "|---|---|---|---|---|"]
        for p, f in sorted(its, key=lambda x: x[1]["fecha"], reverse=True):
            rel = p.relative_to(TCA).as_posix().replace(" ", "%20")
            out.append(f"| [{p.stem}]({rel}) | {f['fecha']} | {f['municipalidad']} | {f['resultado']} | {f['expediente']} |")
        out.append("")
    ratio = collections.defaultdict(list)
    for p in TCA.glob("*/*.md"):
        f = leer_ficha(p)
        if f["clasificacion"].startswith("Por ratio") or p.parent.name == POR_CLASIFICAR:
            ratio[p.parent.name].append((p, f))
    if ratio:
        n = sum(map(len, ratio.values()))
        out += ["## Sentencias ordenadas por ratio decidendi", "",
                f"{n} sentencias. La carpeta es la razón que decidió el caso; la búsqueda de origen queda en el campo `materia` de la ficha.", ""]
        for s in sorted(ratio, key=lambda x: unicodedata.normalize("NFD", x).encode("ascii", "ignore").lower()):
            out += [f"### {s} ({len(ratio[s])})", "", "| Sentencia | Fecha | Municipalidad | Resultado | Ratio |", "|---|---|---|---|---|"]
            for p, f in sorted(ratio[s], key=lambda x: (x[1]["fecha"], x[0].name), reverse=True):
                rel = p.relative_to(TCA).as_posix().replace(" ", "%20").replace("(", "%28").replace(")", "%29")
                out.append(f"| [{p.stem}]({rel}) | {f['fecha']} | {f['municipalidad']} | {f['sentido_del_fallo'] or f['resultado']} | {f['ratio'].replace('|', '/')} |")
            out.append("")
    (TCA / "README.md").write_text("\n".join(out), encoding="utf-8")
    return len(fichas)


def vocabulario():
    v = set()
    for p in TSE.rglob("*.md"):
        t = p.read_text(encoding="utf-8")
        if "Ã" not in t:
            # Sin las palabras todas en mayúscula: ahí es donde una «Í» perdida pudo quedar como «Á» («ARTÁCULO»).
            v.update(w.lower() for w in re.findall(r"\w+", t) if not w.isupper())
    return v


def main():
    if "--catalogos" in sys.argv:
        print(f"Catálogos: TSE {catalogo_tse()} · NexusPJ (TCA) {catalogo_tca()}")
        return
    vocab = vocabulario()
    n = 0
    for p in sorted(TSE.rglob("Resolución TSE *.md")):
        if not p.exists():      # ya se movió: era copia de otra con el mismo código
            continue
        t = p.read_text(encoding="utf-8")
        cab, _, cuerpo = t[3:].partition("\n---\n")
        codigo = campo(cab, "codigo") or campo(cab, "numero")
        cuerpo = reparar(cuerpo, vocab)
        destino = archivar_tse(codigo, campo(cab, "enlace"), cuerpo, campo(cab, "descargado"))
        if p.exists() and p != destino:
            p.unlink()
        n += 1
    for d in sorted(TSE.rglob("*"), key=lambda x: -len(x.parts)):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    m = 0
    for p in sorted(TCA.rglob("*.md")):
        if p.name != "README.md" and "NexusPJ (Poder Judicial)" in p.read_text(encoding="utf-8")[:2500]:
            archivar_tca(p); m += 1
    for d in sorted(TCA.rglob("*"), key=lambda x: -len(x.parts)):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    print(f"TSE: {n} reclasificadas · catálogo con {catalogo_tse()}")
    print(f"NexusPJ (TCA): {m} reclasificadas · catálogo con {catalogo_tca()}")


if __name__ == "__main__":
    main()
